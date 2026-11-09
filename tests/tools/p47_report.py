#!/usr/bin/env python3
"""Protocol #47 report: paired comparisons of answer arms per set and pooled over sets (dev data only).

usage: p47_report.py --pairs gc-cand:grep,cand:grep [--conds free,cap24000] [--sets D-shop,D-hack,LME-dev]
                     [--lme-runs free=free,cap24000=cap24000] [--json OUT]

Arms: D-shop / D-hack in tests/results/2026-11-09/p47/<corpus>/<variant>-<cond>/ (p47.sh, p47b.sh); LME-dev in
tests/results/p47-lme/runs/<run>/<variant>-<cond>/ (sealed_eval.py --set lme-dev --p47; --lme-runs maps a condition
to the run names holding it, e.g. free=free,free-b). Per answer: score under the primary judge (grades.json) and the
v2 judge (grades-v2.json), characters returned by tools, first-turn / peak / processed tokens, calls, calls denied
by the budget hook, cost. Only questions answered and graded in both arms of a pair are compared; the paired
bootstrap (4,000 resamples, seed 0) runs per set and pooled over the sets (questions as units).
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from lme_answers import SCORE, boot, tool_stats  # noqa: E402
from sealed_eval import stream_tokens  # noqa: E402

CORPUS = {'D-shop': 'D-shop', 'D-hack': 'D-hack'}
DENY = 'tool-output budget for this question is used up'


def grades(d, name):
    p = d / name
    if not p.exists():
        return {}
    g = json.load(open(p))
    return {x['id']: x for x in g} if isinstance(g, list) else g


def denials(stream):
    n = 0
    try:
        for line in open(stream, encoding='utf-8', errors='replace'):
            if '"type":"result"' in line:
                m = json.loads(line)
                n += sum(1 for x in m.get('permission_denials') or [] if DENY in json.dumps(x)) or 0
                if not m.get('permission_denials') and DENY in line:
                    n += 1
    except (OSError, ValueError):
        pass
    return n


def arm(dirs):
    out = {}
    for d in dirs:
        if not d.is_dir():
            continue
        g1, g2 = grades(d, 'grades.json'), grades(d, 'grades-v2.json')
        for q, g in g1.items():
            st = d / f'{q}.stream.jsonl'
            calls, chars, _ = tool_stats(st, d)
            first, peak, proc, cost = stream_tokens(st)
            out[q] = {'v1': SCORE.get(g.get('verdict'), 0.0), 'v2': SCORE.get(g2[q].get('verdict'), 0.0) if q in g2 else None,
                      'chars': chars, 'calls': calls, 'first': first, 'peak': peak, 'processed': proc, 'cost': cost,
                      'denied': denials(st), 'category': g.get('category')}
    return out


def dirs_for(s, variant, cond, lme_runs):
    if s in CORPUS:
        return [REPO / 'tests' / 'results' / '2026-11-09' / 'p47' / CORPUS[s] / f'{variant}-{cond}']
    return [REPO / 'tests' / 'results' / 'p47-lme' / 'runs' / r / f'{variant}-{cond}' for r in lme_runs.get(cond, [cond])]


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def cmp(A, B, qs, key):
    d = [A[q][key] - B[q][key] for q in qs if A[q].get(key) is not None and B[q].get(key) is not None]
    if not d:
        return None
    e, lo, hi = boot(d)
    return [round(e, 4), round(lo, 4), round(hi, 4), len(d)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pairs', required=True)
    ap.add_argument('--conds', default='free,cap24000')
    ap.add_argument('--sets', default='D-shop,D-hack,LME-dev')
    ap.add_argument('--lme-runs', default='free=free+free-b,cap24000=cap24000+cap24000-b')
    ap.add_argument('--json')
    a = ap.parse_args()
    lme_runs = {k: v.split('+') for k, v in (x.split('=') for x in a.lme_runs.split(','))}
    sets = a.sets.split(',')
    res, lines = {}, []
    for cond in a.conds.split(','):
        for pair in a.pairs.split(','):
            x, y = pair.split(':')
            per, pooled_qs, AX, BY = {}, [], {}, {}
            for s in sets:
                A, B = arm(dirs_for(s, x, cond, lme_runs)), arm(dirs_for(s, y, cond, lme_runs))
                qs = sorted(set(A) & set(B))
                if not qs:
                    continue
                for q in qs:
                    AX[(s, q)], BY[(s, q)] = A[q], B[q]
                pooled_qs += [(s, q) for q in qs]
                per[s] = {'n': len(qs), x: {k: mean([A[q][k] for q in qs]) for k in ('v1', 'v2', 'chars', 'calls', 'first', 'peak', 'processed', 'cost', 'denied')},
                          y: {k: mean([B[q][k] for q in qs]) for k in ('v1', 'v2', 'chars', 'calls', 'first', 'peak', 'processed', 'cost', 'denied')},
                          'diff': {k: cmp(A, B, qs, k) for k in ('v1', 'v2', 'chars', 'processed', 'peak')}}
            pooled = {'n': len(pooled_qs), 'diff': {k: cmp(AX, BY, pooled_qs, k) for k in ('v1', 'v2', 'chars', 'processed', 'peak')}} if pooled_qs else None
            res[f'{cond} {x} - {y}'] = {'per_set': per, 'pooled': pooled}
            lines.append(f'\n### {cond}: {x} - {y}')
            for s, r in per.items():
                lines.append(f"- {s} (n={r['n']}): score {r[x]['v1']} vs {r[y]['v1']}, diff {r['diff']['v1']} (v2 {r['diff']['v2']}); "
                             f"chars {r[x]['chars']} vs {r[y]['chars']} {r['diff']['chars']}; processed tokens {r['diff']['processed']}; "
                             f"calls {r[x]['calls']} vs {r[y]['calls']}; denied {r[x]['denied']} vs {r[y]['denied']}; cost {r[x]['cost']} vs {r[y]['cost']}")
            if pooled:
                lines.append(f"- POOLED (n={pooled['n']}): score {pooled['diff']['v1']} (v2 {pooled['diff']['v2']}); chars {pooled['diff']['chars']}; "
                             f"processed {pooled['diff']['processed']}; peak {pooled['diff']['peak']}")
    print('\n'.join(lines))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
