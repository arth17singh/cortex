#!/usr/bin/env python3
"""#58 run-to-run variation of protocol #47 answers (descriptive, local, no API use; pre-registered 2026-11-09 11:14 CST).

usage: run_variance.py [--json OUT]

Runs of the unchanged G+C-cand configuration on the same questions: run 1 (#49), run 2 (#54 arm, gate inert), run 3
(#55 on questions where the gate never acted). Per question the sample variance of its primary score across its runs
(>= 2); sigma_w^2 = their mean. Reports the run-noise SD of a set mean and of a paired single-run difference, pooled over
the 262 questions per condition for r = 1, 2, 3 runs per arm, and the largest gap between run means per cell against
the SD that independent per-question run noise predicts (a much larger gap means run-level, correlated variation that a
per-question bootstrap cannot see). Rule (future pre-registrations only): pooled single-run difference SD >= 0.02 in
either condition -> decisive comparisons use >= 2 runs per arm.
"""
import argparse, json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402
import gate_delivery as GDL  # noqa: E402

SETS = ['D-shop', 'D-hack', 'LME-dev']
ONE = {'free': ['free'], 'cap24000': ['cap24000']}


def runs_for(s, cond):
    r1 = P.arm(P.dirs_for(s, 'gc-cand', cond, ONE))
    r2 = P.arm(P.dirs_for(s, 'gc-cand-sf', cond, {'free': ['p54'], 'cap24000': ['p54']}))
    dirs = P.dirs_for(s, 'gc-cand-sf2', cond, {'free': ['p55'], 'cap24000': ['p55']})
    r3 = P.arm(dirs)
    acted = {st.name[:-len('.stream.jsonl')] for d in dirs if d.is_dir() for st in d.glob('*.stream.jsonl') if GDL.check(st)[0]}
    r3 = {q: x for q, x in r3.items() if q not in acted}
    return {k: {q: x['v1'] for q, x in r.items() if x.get('v1') is not None} for k, r in (('run1', r1), ('run2', r2), ('run3', r3)) if r}


def var(xs):
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / (len(xs) - 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    a = ap.parse_args()
    res, rule = {}, {}
    for cond in ('free', 'cap24000'):
        pooled_v, n_pool = [], 0
        for s in SETS:
            R = runs_for(s, cond)
            qs = set().union(*[set(r) for r in R.values()])
            v = [var([r[q] for r in R.values() if q in r]) for q in qs if sum(q in r for r in R.values()) >= 2]
            sw2 = sum(v) / len(v)
            common = sorted(set.intersection(*[set(r) for r in R.values()]))
            means = {k: sum(r[q] for q in common) / len(common) for k, r in R.items()}
            gap = max(means.values()) - min(means.values())
            sd_diff = math.sqrt(2 * sw2 / len(common))
            pooled_v += v
            n_pool += len(qs)
            res[f'{cond} {s}'] = {'runs': list(R), 'questions_with_2plus_runs': len(v), 'sigma_w2': round(sw2, 4),
                                  'sd_set_mean': round(math.sqrt(sw2 / len(common)), 4), 'common_questions': len(common),
                                  'run_means': {k: round(m, 3) for k, m in means.items()}, 'largest_gap': round(gap, 3),
                                  'sd_of_gap_if_independent': round(sd_diff, 4), 'gap_in_sd': round(gap / sd_diff, 2)}
            print(f"{cond:8} {s:7} runs {','.join(R)} | q with >=2 runs {len(v):3} | sigma_w^2 {sw2:.4f} | run means "
                  + ' '.join(f'{k} {m:.3f}' for k, m in means.items()) + f" (n {len(common)}) | largest gap {gap:.3f} = {gap / sd_diff:.2f} SD")
        sw2 = sum(pooled_v) / len(pooled_v)
        sds = {r: math.sqrt(2 * sw2 / (r * 262)) for r in (1, 2, 3)}
        rule[cond] = sds[1] >= 0.02
        res[f'{cond} POOLED'] = {'sigma_w2': round(sw2, 4), 'sd_pooled_diff_by_runs': {r: round(x, 4) for r, x in sds.items()},
                                 'ci95_halfwidth_run_noise_only_1run': round(1.96 * sds[1], 3), 'rule_triggers': rule[cond]}
        print(f"{cond:8} POOLED sigma_w^2 {sw2:.4f} | run-noise SD of a pooled paired difference (n 262): "
              + ', '.join(f'{r} run{"s" if r > 1 else ""} {x:.4f}' for r, x in sds.items()) + f" | rule (>= 0.02): {rule[cond]}")
    verdict = any(rule.values())
    res['verdict'] = ('decisive comparisons use >= 2 runs per arm' if verdict else 'one run per arm stays acceptable')
    print('#58 rule ->', res['verdict'])
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
