#!/usr/bin/env python3
"""#55 reading, exactly as pre-registered (ledger 2026-11-09 06:46, comparator clarification 07:18).

usage: p55_reading.py [--arm gc-cand-sf2 --run p55] [--judge v1|v2] [--json OUT]

1. Delivery check first (tests/tools/gate_delivery.py, arm-level over the six answer folders): gate denials present and at
   most 2% of questions with an allowed archive read before the first memory_search; otherwise the run is VOID and no
   score is read.
2. Comparator: G+C-cand, per question the mean of run 1 (#49) and run 2 (the #54 arm, gate inert); run 1 alone where
   run 2 has no graded answer (D-shop free).
3. Primary reading, D-hack + LongMemEval dev pooled, per condition (paired bootstrap 4,000, seed 0): "gate helps" if a
   condition's pooled lower bound > 0 and no condition's pooled upper bound < 0; "gate hurts" if a condition's pooled
   upper bound < 0; otherwise not resolved. D-shop is reported separately. Secondaries: run 1 alone as comparator;
   the arm vs G (#49); tool characters and tokens processed vs the comparator.
"""
import argparse, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402
from lme_answers import boot  # noqa: E402

SETS = ['D-shop', 'D-hack', 'LME-dev']
PRIMARY = ['D-hack', 'LME-dev']


def runs(name):
    return {'free': [name], 'cap24000': [name]}


def folders(arm, run):
    out = []
    for cond in ('free', 'cap24000'):
        for s in SETS:
            out += P.dirs_for(s, arm, cond, runs(run))
    return out


def fmt(t):
    return 'n/a' if not t else f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}] n {t[3]}'


def paired(T, C, key):
    qs = [q for q in T if q in C and T[q].get(key) is not None and C[q].get(key) is not None]
    d = [T[q][key] - C[q][key] for q in qs]
    if not d:
        return None
    e, lo, hi = boot(d)
    return (e, lo, hi, len(d))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arm', default='gc-cand-sf2')
    ap.add_argument('--run', default='p55', help='LongMemEval dev run name of the arm')
    ap.add_argument('--judge', default='v1', choices=['v1', 'v2'])
    ap.add_argument('--json')
    a = ap.parse_args()
    dirs = [d for d in folders(a.arm, a.run) if d.is_dir()]
    chk = subprocess.run([sys.executable, str(HERE / 'gate_delivery.py'), *map(str, dirs)], capture_output=True, text=True).stdout
    verdict = chk.strip().splitlines()[-1] if chk.strip() else 'ARM: no folders'
    print(verdict)
    res = {'delivery': verdict}
    if 'NOT DELIVERED' in verdict or 'no folders' in verdict:
        print('VOID: the treatment was not delivered; no score is read.')
        res['reading'] = 'void'
    else:
        out, tots = {}, {}
        for cond in ('free', 'cap24000'):
            pooled, pooled1, per = [], [], {}
            for s in SETS:
                T = P.arm(P.dirs_for(s, a.arm, cond, runs(a.run)))
                R1 = P.arm(P.dirs_for(s, 'gc-cand', cond, {'free': ['free'], 'cap24000': ['cap24000']}))
                R2 = P.arm(P.dirs_for(s, 'gc-cand-sf', cond, runs('p54')))
                C = {}
                for q, r in R1.items():                       # mean of runs 1 and 2; run 1 alone where run 2 is missing
                    r2 = R2.get(q)
                    C[q] = {k: (r[k] if not r2 or r2.get(k) is None or r[k] is None else (r[k] + r2[k]) / 2)
                            for k in ('v1', 'v2', 'chars', 'processed')}
                t, t1 = paired(T, C, a.judge), paired(T, R1, a.judge)
                per[s] = {'vs_mean': t, 'vs_run1': t1, 'chars': paired(T, C, 'chars'), 'processed': paired(T, C, 'processed'),
                          'vs_grep': paired(T, P.arm(P.dirs_for(s, 'grep', cond, {'free': ['free'], 'cap24000': ['cap24000']})), a.judge),
                          'n_t': len(T), 'run2_missing': sum(1 for q in R1 if q not in R2)}
                if s in PRIMARY:
                    pooled += [T[q][a.judge] - C[q][a.judge] for q in T if q in C and T[q][a.judge] is not None and C[q][a.judge] is not None]
                    pooled1 += [T[q][a.judge] - R1[q][a.judge] for q in T if q in R1 and T[q][a.judge] is not None and R1[q][a.judge] is not None]
                print(f"{cond:8} {s:7} n {len(T):3} | vs mean(run1, run2) {fmt(per[s]['vs_mean'])} | vs run 1 {fmt(per[s]['vs_run1'])} | "
                      f"vs G {fmt(per[s]['vs_grep'])} | run 2 missing {per[s]['run2_missing']}")
            tot = boot(pooled) + (len(pooled),) if pooled else None
            tot1 = boot(pooled1) + (len(pooled1),) if pooled1 else None
            tots[cond] = tot
            out[cond] = {'per_set': per, 'pooled_vs_mean': tot, 'pooled_vs_run1': tot1}
            print(f"{cond:8} POOLED D-hack + LME-dev: vs mean {fmt(tot)} | vs run 1 {fmt(tot1)}")
        hurts = any(t and t[2] < 0 for t in tots.values())
        helps = not hurts and any(t and t[1] > 0 for t in tots.values())
        reading = 'gate hurts' if hurts else ('gate helps' if helps else 'not resolved')
        print(f'#55 primary reading ({a.judge}): {reading}')
        res.update(conds=out, reading=reading, judge=a.judge)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
