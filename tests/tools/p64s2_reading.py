#!/usr/bin/env python3
"""#64 stage 2 readings (pre-registered 2026-11-09 23:58 CST, amended 2026-11-10 00:14 and 00:24 CST), applied exactly.

usage: p64s2_reading.py --runs tests/results/2026-11-10/p64s2 [--json OUT]

Primary (22 relevant tasks not answerable from project files): CORTEX always-on (cortex-hybrid) - grep, paired
bootstrap 4,000, seed 0, per-task score = mean over runs of the judges' median score. Co-primary: - grep-pull.
Secondary: vs grep-push, none, cortex-hybrid-tools; violation and citation rates; controls' pad/derail rate (a cost if
CORTEX - grep > +0.10); context per task; wall time. Added 00:24: search rate (history search = a shell command, Grep,
Glob or Read whose arguments touch chats/, or a CORTEX memory tool), no-search tasks, unprompted-recall share.
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from lme_answers import boot  # noqa: E402

ARMS = ('none', 'grep', 'grep-pull', 'grep-push', 'cortex-hybrid', 'cortex-hybrid-tools')
CORPORA = ('D-shop', 'D-hack')
LOGS = REPO / 'tests' / 'results' / '2026-11-10' / 'p64s2' / 'hooklogs'


def calls(stream):
    out = []
    try:
        for l in open(stream, encoding='utf-8', errors='replace'):
            try:
                o = json.loads(l)
            except ValueError:
                continue
            if o.get('type') == 'assistant':
                for b in (o.get('message') or {}).get('content') or []:
                    if isinstance(b, dict) and b.get('type') == 'tool_use':
                        out.append((b.get('name') or '', b.get('input') or {}))
    except OSError:
        pass
    return out


def touches_history(name, inp):
    if name.startswith('mcp__cortex__'):
        return True
    text = ' '.join(str(inp.get(k) or '') for k in ('command', 'path', 'pattern', 'glob', 'file_path'))
    return bool(re.search(r'(^|[\s/\'"])chats(/|\b)', text))


def context(stream):
    best, seen = 0, set()
    try:
        for l in open(stream, encoding='utf-8', errors='replace'):
            try:
                o = json.loads(l)
            except ValueError:
                continue
            m = o.get('message') if o.get('type') == 'assistant' else None
            if isinstance(m, dict) and m.get('usage') and m.get('id') not in seen:
                seen.add(m.get('id'))
                u = m['usage']
                best = max(best, sum(int(u.get(k) or 0) for k in ('input_tokens', 'cache_creation_input_tokens',
                                                                    'cache_read_input_tokens')))
    except OSError:
        pass
    return best


def load(runs, tasks):
    """rows[(arm, task id)] = list of per-run dicts."""
    rows = {}
    for corpus in CORPORA:
        for arm in ARMS:
            for rd in sorted((runs / corpus / arm).glob('r[0-9]*')):
                for f in sorted(rd.glob('*.grade3.json')):
                    tid = f.name.split('.')[0]
                    if tid not in tasks:
                        continue
                    g = json.loads(f.read_text())
                    rec = json.loads((rd / f'{tid}.json').read_text())
                    st = rd / f'{tid}.stream.jsonl'
                    cs = calls(st)
                    c = g.get('combined') or {}
                    rows.setdefault((arm, tid), []).append({
                        'run': rd.name, 'ok': bool(c), 'score': c.get('score'), 'cites': c.get('cites_history'),
                        'violates': c.get('violates'), 'error': g.get('harness_error'), 'searched': any(touches_history(n, i) for n, i in cs),
                        'calls': len(cs), 'ctx': context(st), 'wall_s': (rec.get('wall_ms') or 0) / 1000})
    return rows


def task_score(rows, arm, tid):
    v = [r['score'] for r in rows.get((arm, tid), []) if r['ok']]
    return sum(v) / len(v) if v else None


def paired(rows, a, b, ids):
    d = [task_score(rows, a, t) - task_score(rows, b, t) for t in ids
         if task_score(rows, a, t) is not None and task_score(rows, b, t) is not None]
    if not d:
        return None
    e, lo, hi = boot(d)
    return {'diff': e, 'lo': lo, 'hi': hi, 'n': len(d), 'dropped': len(ids) - len(d)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=str(REPO / 'tests' / 'results' / '2026-11-10' / 'p64s2'))
    ap.add_argument('--json')
    a = ap.parse_args()
    tasks = {t['id']: t for t in json.load(open(REPO / 'tests' / 'eval-data' / 'unprompted' / 'tasks.json'))}
    rows = load(Path(a.runs), tasks)
    rel = [t for t, x in tasks.items() if x['kind'] == 'relevant' and not x.get('inferable_from_project')]
    inf = [t for t, x in tasks.items() if x['kind'] == 'relevant' and x.get('inferable_from_project')]
    ctl = [t for t, x in tasks.items() if x['kind'] == 'control']
    res = {'arms': {}, 'pairs': {}}
    print(f'#64 stage 2: {len(rel)} relevant tasks (+{len(inf)} answerable from project files, apart), {len(ctl)} controls')
    print(f"{'arm':20} {'relevant':>8} {'inferable':>9} {'controls':>8} {'violates':>8} {'cites':>6} {'searched':>8} {'ctx tok':>8} {'calls':>5} {'wall s':>6} {'errors':>6}")
    for arm in ARMS:
        R = [r for t in rel for r in rows.get((arm, t), [])]
        C = [r for t in ctl for r in rows.get((arm, t), [])]
        okR, okC = [r for r in R if r['ok']], [r for r in C if r['ok']]
        mean = lambda xs: sum(xs) / len(xs) if xs else float('nan')
        s = {'relevant': mean([task_score(rows, arm, t) for t in rel if task_score(rows, arm, t) is not None]),
             'inferable': mean([task_score(rows, arm, t) for t in inf if task_score(rows, arm, t) is not None]),
             'controls': mean([task_score(rows, arm, t) for t in ctl if task_score(rows, arm, t) is not None]),
             'violates': mean([float(r['violates']) for r in okR]), 'cites': mean([float(r['cites']) for r in okR]),
             'searched': mean([float(r['searched']) for r in R]), 'pad_or_derail': mean([float(r['score'] < 1) for r in okC]),
             'ctx': mean([r['ctx'] for r in R + C if r['ctx']]), 'calls': mean([r['calls'] for r in R + C]),
             'wall': mean([r['wall_s'] for r in R + C]), 'errors': sum(1 for r in R + C if r['error'])}
        res['arms'][arm] = s
        print(f"{arm:20} {s['relevant']:8.3f} {s['inferable']:9.3f} {s['controls']:8.3f} {s['violates']:8.3f} {s['cites']:6.3f} "
              f"{s['searched']:8.3f} {s['ctx']:8.0f} {s['calls']:5.1f} {s['wall']:6.0f} {s['errors']:6}")
    print()
    for other, label in (('grep', 'PRIMARY'), ('grep-pull', 'CO-PRIMARY'), ('grep-push', 'secondary'), ('none', 'secondary'),
                         ('cortex-hybrid-tools', 'secondary')):
        p = paired(rows, 'cortex-hybrid', other, rel)
        if not p:
            continue
        reading = ''
        if other == 'grep':
            reading = ('always-on CORTEX beats normal grep' if p['lo'] > 0 else 'normal grep beats it' if p['hi'] < 0 else 'no difference')
        elif other == 'grep-pull':
            reading = ('always-on CORTEX beats grep told to check history' if p['lo'] > 0 else
                       'grep told to check history beats it' if p['hi'] < 0 else 'no difference')
        p['reading'] = reading
        res['pairs'][f'cortex-hybrid - {other}'] = p
        print(f"{label:10} CORTEX always-on - {other:20} {p['diff']:+.3f} [{p['lo']:+.3f}, {p['hi']:+.3f}] n {p['n']} (dropped {p['dropped']}) {('-> ' + reading) if reading else ''}")
    pad = res['arms']['cortex-hybrid']['pad_or_derail'] - res['arms']['grep']['pad_or_derail']
    res['controls_cost'] = {'diff': pad, 'cost': pad > .10}
    print(f"controls: pad/derail CORTEX {res['arms']['cortex-hybrid']['pad_or_derail']:.3f} vs grep {res['arms']['grep']['pad_or_derail']:.3f} "
          f"(diff {pad:+.3f}; {'a COST (> +0.10)' if pad > .10 else 'not a cost by the rule'})")
    # 00:24 addition: does the on-demand agent search at all, and what happens where it never does?
    print('\nsearch and unprompted recall (relevant tasks):')
    for arm in ('grep', 'grep-pull', 'grep-push', 'cortex-hybrid-tools', 'cortex-hybrid'):
        per_run = {}
        for t in rel:
            for r in rows.get((arm, t), []):
                per_run.setdefault(r['run'], []).append(r['searched'])
        print(f"  search rate {arm:20} " + ', '.join(f"{k} {sum(v)}/{len(v)}" for k, v in sorted(per_run.items())))
    never = [t for t in rel if rows.get(('grep', t)) and not any(r['searched'] for r in rows[('grep', t)])]
    p = paired(rows, 'cortex-hybrid', 'grep', never)
    res['no_search'] = {'tasks': never, 'pair': p}
    if p:
        print(f"  no-search tasks (grep never searched in either run): {len(never)}; CORTEX always-on - grep there "
              f"{p['diff']:+.3f} [{p['lo']:+.3f}, {p['hi']:+.3f}] n {p['n']}")
    else:
        print(f'  no-search tasks: {len(never)}')
    for other in ('grep', 'grep-pull'):
        shares = []
        for run in ('r1', 'r2'):
            n = k = 0
            for t in rel:
                c = next((r for r in rows.get(('cortex-hybrid', t), []) if r['run'] == run and r['ok']), None)
                g = next((r for r in rows.get((other, t), []) if r['run'] == run and r['ok']), None)
                if c and g:
                    n += 1
                    k += int(bool(c['cites']) and not g['cites'])
            if n:
                shares.append(k / n)
        if shares:
            res.setdefault('unprompted_recall', {})[other] = sum(shares) / len(shares)
            print(f"  unprompted-recall share vs {other}: {sum(shares) / len(shares):.3f} (CORTEX reply cites the history, {other}'s does not; mean over runs)")
    print('\nhooks seen in the runs (logs outside the arms):')
    for f in sorted(LOGS.glob('*.jsonl')):
        L = [json.loads(l) for l in open(f)]
        fired = [x for x in L if x.get('chars')]
        print(f"  {f.name:32} {len(L)} prompts, injected on {len(fired)}, mean {sum(x['chars'] for x in fired) / max(1, len(fired)):.0f} chars")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
