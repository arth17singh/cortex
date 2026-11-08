#!/usr/bin/env python3
"""Judge-free retrieval run over LongMemEval-S, one project per question (built by longmemeval_adapter.py).

usage: python3 -I lme_retrieval.py [--modes kw,grep] [--env K=V ...] [--label NAME] [--limit N] [--out DIR]
                                   [--data DIR] [--budgets 6000,9000]

kw   : cortex_search.search(project, question) rendered with cortex_search.render (env flags such as
       CORTEX_EMBED=all-minilm:l6-v2 / CORTEX_EMBED_ONLY=1 pick the semantic modes; needs vectors from lme_embed.py).
grep : grep_baseline.py's modes on the project's archive: all-words, rarest-3, ranked@<budget> for each budget.
Metrics per mode: ref recall at +-0 and +-2 turns (a gold ref = one has_answer turn), any-hit at both windows,
evidence-text seen (evidence_seen units/seen over the rendered output), chars shown, latency (kw: search+render).
Overall and per question_type; abstention questions are reported as their own row when they have refs.
Writes <out>/<label>.rows.jsonl, <label>.summary.json and <label>.md.
"""
import argparse, json, os, sys, time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
sys.path.insert(0, str(HERE))
DATA = REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval'
WINDOWS = (0, 2)


def metrics(refs, covered_fn, hay_text, units_fn):
    out = {}
    for w in WINDOWS:
        res = [covered_fn(r, w) for r in refs]
        out[f'hit{w}'], out[f'n{w}'], out[f'any{w}'] = sum(res), len(res), int(any(res))
    us = units_fn()
    out['units'] = len(us)
    if us:
        import evidence_seen as E
        hay = E.norm(hay_text)
        out['seen'] = sum(E.seen(u, hay) for u in us) / len(us)
    return out


def run_kw(project, q, refs, E, EV, S):
    t = time.perf_counter()
    p = S.search(str(project), q['question'])
    text = S.render(p)
    lat = time.perf_counter() - t
    m = metrics(refs, lambda r, w: EV.covered(r, p, w), text, lambda: E.units(str(project), q['refs']))
    m.update(chars=len(text), lat=lat)
    return {'kw': m}


def run_grep(project, q, refs, E, G, L, I, S, budgets):
    t0 = time.perf_counter()
    R = I.Reader(str(project))
    lines = G.load_lines(str(project))
    low = [x[3].lower() for x in lines]
    terms = [t for t in dict.fromkeys(L.tokens(q['question'])) if t not in S.COMMON and len(t) > 2]
    idf = {t: R.idf(t) for t in terms}
    rare = sorted(terms, key=lambda t: -idf[t])[:3]
    match = defaultdict(set)
    for i, s in enumerate(low):
        for t in terms:
            if t in s:
                match[i].add(t)
    modes = {'grep:all-words': sorted(match),
             'grep:rarest-3': sorted(i for i, ts in match.items() if ts & set(rare))}
    ranked = sorted(match, key=lambda i: (-len(match[i]), -sum(idf[t] for t in match[i])))
    for b in budgets:
        pick, used = [], 0
        for i in ranked:
            n = len(lines[i][3])
            if used + n <= b:
                pick.append(i)
                used += n
        modes[f'grep:ranked@{b}'] = pick
    lat = time.perf_counter() - t0
    out = {}
    us = E.units(str(project), q['refs'])
    for name, idx in modes.items():
        hits = [lines[i] for i in idx]
        m = metrics(refs, lambda r, w: G.covered(r, hits, w), '\n'.join(h[3] for h in hits), lambda: us)
        m.update(chars=sum(len(h[3]) for h in hits), lat=lat)
        out[name] = m
    return out


def aggregate(rows):
    """rows: [(qtype, group, {mode: metrics})] -> {mode: {slice: stats}}"""
    agg = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for qtype, group, res in rows:
        for mode, m in res.items():
            for sl in ('ALL', qtype, 'group:' + group):
                a = agg[mode][sl]
                a['n_q'] += 1
                for w in WINDOWS:
                    a[f'hit{w}'] += m[f'hit{w}']; a[f'refs{w}'] += m[f'n{w}']
                    if m[f'n{w}']:
                        a[f'any{w}'] += m[f'any{w}']; a[f'q_refs{w}'] += 1
                if 'seen' in m:
                    a['seen'] += m['seen']; a['n_seen'] += 1
                a['chars'] += m['chars']; a['lat'] += m['lat']
    out = {}
    for mode, sls in agg.items():
        out[mode] = {}
        for sl, a in sls.items():
            r = lambda x, y: round(x / y, 3) if y else None
            out[mode][sl] = {'n': int(a['n_q']), 'recall0': r(a['hit0'], a['refs0']), 'recall2': r(a['hit2'], a['refs2']),
                             'any0': r(a['any0'], a['q_refs0']), 'any2': r(a['any2'], a['q_refs2']),
                             'evidence_seen': r(a['seen'], a['n_seen']), 'chars_mean': int(a['chars'] / a['n_q']),
                             'latency_ms_mean': round(1000 * a['lat'] / a['n_q'], 1)}
    return out


def table(summary):
    lines = []
    for sl in ['ALL'] + sorted({s for m in summary.values() for s in m if s not in ('ALL',)}):
        lines += [f'\n### {sl}', '| mode | n | recall +-0 | recall +-2 | any-hit +-2 | evidence seen | chars | ms |', '|---|---|---|---|---|---|---|---|']
        for mode, sls in summary.items():
            if sl in sls:
                s = sls[sl]
                lines.append(f"| {mode} | {s['n']} | {s['recall0']} | {s['recall2']} | {s['any2']} | {s['evidence_seen']} | {s['chars_mean']} | {s['latency_ms_mean']} |")
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', default=str(DATA))
    ap.add_argument('--modes', default='kw,grep')
    ap.add_argument('--env', action='append', default=[])
    ap.add_argument('--label', default='')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--out', default=str(REPO / 'tests' / 'results' / '2026-11-07' / 'longmemeval-retrieval'))
    ap.add_argument('--budgets', default='6000,9000')
    ap.add_argument('--questions', help='question file (default <data>/questions.json; tuning: questions-dev100.json)')
    a = ap.parse_args()
    for kv in a.env:
        k, v = kv.split('=', 1)
        os.environ[k] = v
    modes = a.modes.split(',')
    label = a.label or '+'.join(modes)
    import cortex_search as S, cortex_lib as L, cortex_index as I
    import eval_retrieval as EV, evidence_seen as E, grep_baseline as G
    qs = json.load(open(a.questions or (Path(a.data) / 'questions.json')))[:a.limit]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, t0 = [], time.time()
    with open(out / f'{label}.rows.jsonl', 'w') as rf:
        for i, q in enumerate(qs, 1):
            project = Path(a.data) / 'projects' / q['id']
            refs = [r for r in (EV.parse_ref(x) for x in q['refs']) if r]
            res = {}
            if 'kw' in modes:
                res.update({('kw' if not a.env else 'kw[' + ','.join(a.env) + ']'): run_kw(project, q, refs, E, EV, S)['kw']})
            if 'grep' in modes:
                res.update(run_grep(project, q, refs, E, G, L, I, S, [int(b) for b in a.budgets.split(',')]))
            E._BLOCKS.clear()
            rows.append((q['category'], q['group'], res))
            rf.write(json.dumps({'id': q['id'], 'category': q['category'], 'group': q['group'], 'refs': len(refs), 'res': res}) + '\n')
            if i % 50 == 0:
                print(f'{i}/{len(qs)} ({time.time() - t0:.0f}s)', flush=True)
    summary = aggregate(rows)
    (out / f'{label}.summary.json').write_text(json.dumps({'label': label, 'env': a.env, 'n': len(qs), 'seconds': round(time.time() - t0),
                                                          'results': summary}, indent=1))
    (out / f'{label}.md').write_text(table(summary))
    print(table({m: {'ALL': s['ALL']} for m, s in summary.items()}))
    print(f'{time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
