#!/usr/bin/env python3
"""Idea referee, stage 1 (free): does a CORTEX change improve what reaches the agent, by how much, on every dev set?

usage: ablate.py --base NAME --configs configs.json [--sets dev] [--budget 8000] [--out DIR] [--only a,b]

configs.json: {"v8": {"CORTEX_PACK": "v8"}, "v9pack": {"CORTEX_PACK": "v9", "CORTEX_LINES": "0"}, ...}; a config with
"ABLATE_MODE": "grep-ranked" is the plain-grep baseline at the same budget (see grep_ranked). Each config is
run in its own process (so constants read at import time follow the config) over the development sets:
  D-shop, D-hack, D-bb semantic sets (each question searched with the alternatives the agent actually wrote in its
  first memory_search call of round 2, when one exists), the old D-bb literal dev sets (questions.json,
  questions-graph.json), and LongMemEval-S dev100 (one project per question; question text only).
Per question it renders the search pack, truncates it to --budget characters (so no config wins by showing more), and
measures evidence seen (share of the cited evidence text present, as tests/tools/evidence_seen.py), any-evidence
(at least one cited line present), pointer recall (cited lines pointed at, +-3), characters shown and latency.
Every config is compared with --base by paired bootstrap 95% intervals over the per-question differences, pooled
over all sets and per set. Decision rule (pre-registered, research/EXPERIMENTS.md "Idea ledger"): keep if the pooled
lower bound >= 0 and the target-set estimate > 0; drop if any pooled or target-set upper bound < 0; neutral + costlier
= drop. Prints a markdown table; writes per-question rows and the summary to --out.
"""
import argparse, ast, hashlib, json, os, random, re, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOLS = REPO / 'tests' / 'tools'
E = REPO / 'tests' / 'eval-data'
R2 = REPO / 'tests' / 'results' / '2026-11-05' / 'answers'


def dev_sets():
    shop = E / 'public' / 'D-shop-project' / 'project'
    return [
        ('D-shop', shop, E / 'semantic' / 'D-shop.json', [R2 / 'D-shop' / 'cortex-hybrid-r1', R2 / 'D-shop' / 'cortex-kw-r1']),
        ('D-hack', E / 'D-hack' / 'project', E / 'semantic' / 'D-hack.json', [R2 / 'D-hack' / 'cortex-hybrid-r1', R2 / 'D-hack' / 'cortex-kw-r1']),
        ('D-bb', E / 'real' / 'project-v7b', E / 'semantic' / 'D-bb.json', [R2 / 'D-bb' / 'cortex-hybrid-r1']),
        ('D-bb-lit', E / 'real' / 'project-v7b', E / 'real' / 'questions.json', []),
        ('D-bb-graph', E / 'real' / 'project-v7b', E / 'real' / 'questions-graph.json', []),
        ('LME-dev100', None, E / 'public' / 'longmemeval' / 'questions-dev100.json', []),
    ]


def logged_alts(dirs):
    """{question id: alternatives of the agent's first memory_search call}, from round-2 transcripts."""
    sys.path.insert(0, str(TOOLS))
    from replay_searches import calls_in
    out = {}
    for d in dirs:
        for s in sorted(Path(d).glob('*.stream.jsonl')) if Path(d).exists() else []:
            qid = s.name.split('.')[0]
            if qid in out:
                continue
            calls = calls_in(str(s))
            if calls and calls[0]['alts']:
                out[qid] = calls[0]['alts']
    return out


def strict_frac(u, hay):
    """Strict co-metric (pre-registered 2026-11-08): share of a cited line's non-overlapping 30-char slices that are
    visible, so a line counts in proportion to how much of it was shown (the primary metric needs any one of 3 slices)."""
    sl = [u[i:i + 30] for i in range(0, max(1, len(u) - 29), 30)]
    return sum(1 for x in sl if x in hay) / len(sl)


def grep_ranked(root, question, budget, S, alts=()):
    """Plain-grep baseline at the same budget: archive + notes lines that contain question words, ranked by how many
    distinct question words they hold (then idf), shown as grep prints them (file:line:text) until the budget is used.
    Same ranking as lme_retrieval.py's grep:ranked@budget; no alternatives (a grep agent's first pass)."""
    import grep_baseline as G, cortex_index as I, cortex_lib as L
    R = I.Reader(str(root))
    lines = G.load_lines(str(root))
    terms = [t for t in dict.fromkeys(L.tokens(' '.join([question, *alts]))) if t not in S.COMMON and len(t) > 2]
    idf = {t: R.idf(t) for t in terms}
    match = {}
    for i, (chat, blk, _, text) in enumerate(lines):
        low = text.lower()
        hit = {t for t in terms if t in low}
        if hit:
            match[i] = hit
    ranked = sorted(match, key=lambda i: (-len(match[i]), -sum(idf[t] for t in match[i])))
    out, used = [], 0
    for i in ranked:
        chat, blk, _, text = lines[i]
        row = f'memory/chats/{chat}.txt:{text}' if chat else text
        if used + len(row) + 1 > budget:
            continue
        out.append(row)
        used += len(row) + 1
    return '\n'.join(out)


def worker(a):
    sys.path.insert(0, str(TOOLS))
    sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
    import evidence_seen as ES
    import cortex_search as S
    from eval_retrieval import parse_ref
    rows = []
    for name, root, qfile, alt_dirs in dev_sets():
        if not qfile.exists():
            continue
        alts = logged_alts(alt_dirs)
        split = os.environ.get('ABLATE_SPLIT')
        if (split or os.environ.get('ABLATE_NO_LME')) and root is None:
            continue                                          # #19/#22: no keys for LongMemEval projects
        for q in json.load(open(qfile)):
            refs = q.get('refs') or []
            if not refs:
                continue
            if split == 'eval' and int(hashlib.sha1(q['id'].encode()).hexdigest(), 16) % 2 == 0:
                continue                                      # LEARN-half questions built the keys
            proot = root or (E / 'public' / 'longmemeval' / 'projects' / q['id'])
            if not (Path(proot) / 'memory').exists():
                continue
            ES._BLOCKS.clear() if root is None else None
            us = ES.units(proot, refs)
            if not us:
                continue
            t0 = time.perf_counter()
            p = None
            if os.environ.get('ABLATE_MODE') == 'grep-ranked':
                out = grep_ranked(proot, q['question'], a.budget, S, alts.get(q['id'], []))
            else:
                p = S.search(proot, q['question'], alts.get(q['id'], []))
                out = S.render(p)[:a.budget]
            ms = (time.perf_counter() - t0) * 1000
            hay = ES.norm(out)
            seen = sum(ES.seen(u, hay) for u in us) / len(us)
            strict = sum(strict_frac(u, hay) for u in us) / len(us)
            fact = None                               # LME co-primary: expected answer strings present in the evidence
            raw = q.get('expected_facts') or []
            try:                                      # LongMemEval stores a list; older sets a list literal string
                facts = raw if isinstance(raw, list) else ast.literal_eval(raw)
                facts = [f for f in facts if isinstance(f, str) and f.strip()]
            except (ValueError, SyntaxError):
                facts = []
            ev_text = ' '.join(us)
            facts = [ES.norm(f) for f in facts if ES.norm(f) and ES.norm(f) in ev_text]
            if facts:
                fact = sum(1 for f in facts if f in hay) / len(facts)
            strip = (p or {}).get('strip') or []
            strip_shown = (sum(1 for x in strip if f'chat {x["chat"]} L{x["line"]}: {x["text"][:40]}' in out) / len(strip)) \
                if strip else None
            n_chats = len({e.get('chat') for e in (p or {}).get('evidence', []) if e.get('chat')}) if p else None
            # pointer recall within what is shown: cited ranges pointed at by a shown item (+-3 lines)
            shown_ptrs = [(c, int(x), int(y or x)) for c, x, y in re.findall(r'chat ([0-9a-f]{8}) L(\d+)(?:-(\d+))?', out)]
            prs = [r for r in (parse_ref(x) for x in refs) if r]
            hit = [any(pc == rc and pa - 3 <= hi and lo <= pb + 3 for pc, pa, pb in shown_ptrs) for rc, lo, hi in prs]
            rows.append({'set': name, 'id': q['id'], 'cat': q.get('category'), 'seen': round(seen, 4), 'any': int(seen > 0),
                         'strict': round(strict, 4), 'fact': None if fact is None else round(fact, 4),
                         'strip_shown': strip_shown, 'chats': n_chats,
                         'ptr': round(sum(hit) / len(hit), 4) if hit else None, 'chars': len(out), 'ms': round(ms, 1),
                         'alts': len(alts.get(q['id'], []))})
    json.dump(rows, open(a.worker_out, 'w'))


def boot(d, n=4000, seed=0):
    if not d:
        return None, None, None
    m = sum(d) / len(d)
    rnd = random.Random(seed)
    bs = sorted(sum(rnd.choice(d) for _ in d) / len(d) for _ in range(n))
    return round(m, 4), round(bs[int(.025 * n)], 4), round(bs[int(.975 * n)], 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base')
    ap.add_argument('--configs')
    ap.add_argument('--only', default='')
    ap.add_argument('--budget', type=int, default=8000)
    ap.add_argument('--out', default=str(REPO / 'tests' / 'results' / 'ablation'))
    ap.add_argument('--worker-out')
    a = ap.parse_args()
    if a.worker_out:
        return worker(a)
    cfgs = json.load(open(a.configs))
    want = [c for c in cfgs if not a.only or c in a.only.split(',') or c == a.base]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for c in want:
        f = out / f'{c}.rows.json'
        if not f.exists():
            env = dict(os.environ)
            for k in [k for k in env if k.startswith('CORTEX_')]:
                env.pop(k)
            env.update({k: str(v) for k, v in cfgs[c].items()})
            t0 = time.time()
            subprocess.run([sys.executable, __file__, '--worker-out', str(f), '--budget', str(a.budget)], env=env, check=True)
            print(f'{c}: {time.time() - t0:.0f}s', file=sys.stderr)
        res[c] = {(r['set'], r['id']): r for r in json.load(open(f))}
    base = res[a.base]
    sets = sorted({k[0] for k in base})
    lines = [f'Stage 1 (offline, budget {a.budget} chars, logged alternatives where available). Δ vs `{a.base}`: '
             'mean [95% CI] over paired questions.', '',
             '| config | set | n | evidence seen | Δ seen | strict seen | Δ strict | any-evidence | Δ any | pointer recall | chars | ms |',
             '|---|---|---:|---:|---|---:|---|---:|---|---:|---:|---:|']
    summary = {}
    for c in want:
        for s in ['ALL'] + sets:
            keys = [k for k in base if (s == 'ALL' or k[0] == s) and k in res[c]]
            if not keys:
                continue
            cur = [res[c][k] for k in keys]
            ds = [res[c][k]['seen'] - base[k]['seen'] for k in keys]
            da = [res[c][k]['any'] - base[k]['any'] for k in keys]
            dt = [res[c][k].get('strict', 0) - base[k].get('strict', 0) for k in keys]
            df_ = [res[c][k]['fact'] - base[k]['fact'] for k in keys
                   if res[c][k].get('fact') is not None and base[k].get('fact') is not None]
            mf, lo_f, hi_f = boot(df_)
            ss = [x['strip_shown'] for x in (res[c][k] for k in keys) if x.get('strip_shown') is not None]
            ch = [x['chats'] for x in (res[c][k] for k in keys) if x.get('chats') is not None]
            mseen, lo_s, hi_s = boot(ds)
            mst, lo_t, hi_t = boot(dt)
            many, lo_a, hi_a = boot(da)
            pr = [x['ptr'] for x in cur if x['ptr'] is not None]
            row = {'n': len(keys), 'seen': round(sum(x['seen'] for x in cur) / len(cur), 3),
                   'd_seen': [mseen, lo_s, hi_s], 'any': round(sum(x['any'] for x in cur) / len(cur), 3),
                   'd_any': [many, lo_a, hi_a], 'ptr': round(sum(pr) / len(pr), 3) if pr else None,
                   'strict': round(sum(x.get('strict', 0) for x in cur) / len(cur), 3), 'd_strict': [mst, lo_t, hi_t],
                   'any_count': sum(x['any'] for x in cur),
                   'fact_n': len(df_), 'fact': round(sum(x['fact'] for x in cur if x.get('fact') is not None) /
                                                    max(1, sum(1 for x in cur if x.get('fact') is not None)), 3),
                   'd_fact': [mf, lo_f, hi_f], 'strip_shown': round(sum(ss) / len(ss), 3) if ss else None,
                   'chats_per_pack': round(sum(ch) / len(ch), 2) if ch else None,
                   'chars': int(sum(x['chars'] for x in cur) / len(cur)), 'ms': int(sum(x['ms'] for x in cur) / len(cur))}
            summary.setdefault(c, {})[s] = row
            fmt = lambda t: '—' if c == a.base else f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]'
            lines.append(f"| {c} | {s} | {row['n']} | {row['seen']:.3f} | {fmt(row['d_seen'])} | {row['strict']:.3f} | "
                         f"{fmt(row['d_strict'])} | {row['any']:.3f} | "
                         f"{fmt(row['d_any'])} | {row['ptr'] if row['ptr'] is not None else '—'} | {row['chars']} | {row['ms']} |")
    md = '\n'.join(lines)
    (out / 'summary.md').write_text(md + '\n')
    (out / 'summary.json').write_text(json.dumps(summary, indent=1))
    print(md)


if __name__ == '__main__':
    main()
