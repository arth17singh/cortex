#!/usr/bin/env python3
"""#61 false "not recorded" answers (descriptive, local, no API use; pre-registered 2026-11-09, ledger #61).

usage: notfound.py [--json OUT]

Not-found answer = the first 400 characters of the final answer match NF. Per #49 arm (G, C-cand, G+C-cand) and
condition: share and mean score on answerable questions (all categories but abstention), share on abstention questions.
Use: worth an answer test if a CORTEX arm's pooled answerable not-found share is >= 1.5x G's and >= 5%, with mean
score <= 0.3.
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402
from repeat_replay import LME_RUNS  # noqa: E402
from tool_density import questions  # noqa: E402
from trajectories import steps  # noqa: E402

NF = re.compile(r"(?:not|isn'?t|is not|wasn'?t|was not) recorded|doesn'?t record|does not record|couldn'?t find|could not find|"
                r"can'?t find|cannot find|didn'?t find|no record of|couldn'?t confirm|can'?t confirm|cannot confirm|"
                r"not in the (?:archive|history|memory|chats)", re.I)
SETS = ['D-shop', 'D-hack', 'LME-dev']
ARMS = {'G': 'grep', 'C': 'cand', 'G+C': 'gc-cand'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    a = ap.parse_args()
    agg = defaultdict(lambda: [0, 0, 0.0, 0, 0])      # (arm) -> answerable n, nf n, nf score sum, abstention n, abstention nf
    res = {}
    for s in SETS:
        Q = questions(s)
        for cond in ('free', 'cap24000'):
            for lab, v in ARMS.items():
                dirs = P.dirs_for(s, v, cond, LME_RUNS)
                sc = P.arm(dirs)
                r = [0, 0, 0.0, 0, 0]
                for q, x in sc.items():
                    st = next((d / f'{q}.stream.jsonl' for d in dirs if (d / f'{q}.stream.jsonl').exists()), None)
                    if st is None:
                        continue
                    final = steps(st)[1][:400]
                    nf = bool(NF.search(final))
                    cat = (Q.get(q) or {}).get('category') or (Q.get(q) or {}).get('question_type') or ''
                    if cat == 'abstention' or q.endswith('_abs'):
                        r[3] += 1
                        r[4] += nf
                    else:
                        r[0] += 1
                        r[1] += nf
                        r[2] += x['v1'] if nf else 0.0
                res[f'{lab} {cond} {s}'] = {'answerable': r[0], 'not_found': r[1], 'nf_mean_score': round(r[2] / r[1], 3) if r[1] else None,
                                            'abstention': r[3], 'abstention_not_found': r[4]}
                print(f"{lab:3} {cond:8} {s:7} answerable {r[0]:3}: not-found {r[1]:2} ({r[1] / max(1, r[0]):.0%}), mean score "
                      f"{(r[2] / r[1]) if r[1] else float('nan'):.2f} | abstention {r[3]:2}: not-found {r[4]:2}")
                agg[lab] = [x + y for x, y in zip(agg[lab], r)]
    for lab, r in agg.items():
        print(f"POOLED {lab:3}: answerable {r[0]}, not-found {r[1]} ({r[1] / r[0]:.1%}), mean score {(r[2] / r[1]) if r[1] else float('nan'):.2f} "
              f"| abstention {r[3]}: not-found {r[4]} ({r[4] / max(1, r[3]):.0%})")
    g = agg['G'][1] / agg['G'][0]
    worth = []
    for lab in ('C', 'G+C'):
        r = agg[lab]
        share, ms = r[1] / r[0], (r[2] / r[1]) if r[1] else 1.0
        if share >= 1.5 * g and share >= 0.05 and ms <= 0.3:
            worth.append(lab)
    verdict = f"worth an answer test ({', '.join(worth)})" if worth else 'not now'
    print(f'#61 use rule: G share {g:.1%} -> {verdict}')
    res['pooled'] = {k: v for k, v in agg.items()}
    res['verdict'] = verdict
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
