#!/usr/bin/env python3
"""#59 why grep still wins some questions (descriptive, local, no API use; pre-registered 2026-11-09, ledger #59).

usage: grep_wins.py [--json OUT]

Per #49 answer (G, C-cand, G+C-cand; free and 24k; primary judge): evidence seen = share of the question's cited
evidence units found in the answer's tool results (evidence_seen.py). Where G and a CORTEX arm X differ in score, the
loser's miss is classed: retrieval (loser's evidence seen < .5 and >= .25 below the winner's), reading (loser saw
>= the winner's evidence seen - .1), other. Use: >= 60% of pooled G wins over C-cand retrieval -> target recall;
>= 60% reading -> target presentation; else both.
"""
import argparse, json, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence_seen as EV  # noqa: E402
import p47_report as P  # noqa: E402
from repeat_replay import LME_RUNS  # noqa: E402
from tool_density import ARCH, questions  # noqa: E402

SETS = ['D-shop', 'D-hack', 'LME-dev']
ARMS = {'G': 'grep', 'C': 'cand', 'G+C': 'gc-cand'}


def klass(loser_ev, winner_ev):
    if loser_ev < 0.5 and winner_ev - loser_ev >= 0.25:
        return 'retrieval'
    if loser_ev >= winner_ev - 0.1:
        return 'reading'
    return 'other'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    a = ap.parse_args()
    data, excluded = {}, Counter()                 # (set, cond, arm) -> {qid: (score, evidence seen)}
    for s in SETS:
        Q = questions(s)
        units = {}
        for cond in ('free', 'cap24000'):
            for lab, v in ARMS.items():
                dirs = P.dirs_for(s, v, cond, LME_RUNS)
                sc = P.arm(dirs)
                rows = {}
                for q, x in sc.items():
                    if q not in units:
                        arch = ARCH.get(s) or (P.REPO / 'tests/eval-data/public/longmemeval/projects' / q)
                        try:
                            units[q] = EV.units(arch, (Q.get(q) or {}).get('refs', []))
                        except (OSError, ValueError):
                            units[q] = []
                    us = units[q]
                    st = next((d / f'{q}.stream.jsonl' for d in dirs if (d / f'{q}.stream.jsonl').exists()), None)
                    if not us or st is None:
                        excluded[(s, cond, lab)] += 1
                        continue
                    hay = EV.tool_text(st)
                    rows[q] = (x['v1'], sum(1 for u in us if EV.seen(u, hay)) / len(us))
                data[(s, cond, lab)] = rows
    res, pooled = {}, defaultdict(Counter)
    for X in ('C', 'G+C'):
        for cond in ('free', 'cap24000'):
            for s in SETS:
                G, A = data[(s, cond, 'G')], data[(s, cond, X)]
                qs = sorted(set(G) & set(A))
                gw, xw = Counter(), Counter()
                cats = defaultdict(Counter)
                for q in qs:
                    (gs, ge), (xs, xe) = G[q], A[q]
                    if gs > xs:
                        k = klass(xe, ge)
                        gw[k] += 1
                        pooled[f'G wins over {X}'][k] += 1
                        if s == 'LME-dev':
                            cats[(questions(s).get(q) or {}).get('category') or (questions(s).get(q) or {}).get('question_type') or 'other'][k] += 1
                    elif xs > gs:
                        k = klass(ge, xe)
                        xw[k] += 1
                        pooled[f'{X} wins over G'][k] += 1
                mean_ev = lambda D: sum(D[q][1] for q in qs) / len(qs)
                res[f'{X} {cond} {s}'] = {'n': len(qs), 'G_wins': dict(gw), 'X_wins': dict(xw),
                                          'evidence_seen_G': round(mean_ev(G), 3), 'evidence_seen_X': round(mean_ev(A), 3),
                                          **({'G_wins_by_LME_category': {c: dict(v) for c, v in cats.items()}} if cats else {})}
                print(f"{X:3} {cond:8} {s:7} n {len(qs):3} | evidence seen G {mean_ev(G):.3f} {X} {mean_ev(A):.3f} | "
                      f"G wins {sum(gw.values()):2} {dict(gw)} | {X} wins {sum(xw.values()):2} {dict(xw)}"
                      + (f" | G-win LME categories {dict((c, sum(v.values())) for c, v in cats.items())}" if cats else ''))
    print('excluded (no evidence units or no stream):', dict(excluded) or 0)
    for k, c in pooled.items():
        n = sum(c.values())
        print(f'POOLED {k}: {n} questions | ' + ' | '.join(f'{x} {c[x]} ({c[x] / n:.0%})' for x in ('retrieval', 'reading', 'other')))
    c = pooled['G wins over C']
    n = sum(c.values())
    share = {x: c[x] / n for x in ('retrieval', 'reading')} if n else {}
    use = ('target recall (search and grep)' if share.get('retrieval', 0) >= 0.6 else
           'target presentation (what the agent does with evidence it has)' if share.get('reading', 0) >= 0.6 else
           'both, weighted by the shares')
    print(f'#59 use rule (G wins over C-cand, pooled): retrieval {share.get("retrieval", 0):.0%}, reading {share.get("reading", 0):.0%} -> {use}')
    # post hoc, descriptive (added after the rule was applied): how many single-run differences are run noise?
    # G+C-cand has a second run (the #54 arm, gate inert); a G win that persists against both G+C runs is less
    # likely to be noise. Baseline: questions whose score differs between the two G+C runs (same configuration).
    print('--- post hoc: persistence of G wins over G+C-cand across its two runs; noise baseline')
    persist = defaultdict(Counter)
    for cond in ('free', 'cap24000'):
        for s in SETS:
            G, A = data[(s, cond, 'G')], data[(s, cond, 'G+C')]
            R2 = P.arm(P.dirs_for(s, 'gc-cand-sf', cond, {'free': ['p54'], 'cap24000': ['p54']}))
            both = [q for q in A if q in R2 and R2[q].get('v1') is not None]
            flips = sum(1 for q in both if A[q][0] != R2[q]['v1'])
            gx = sum(1 for q in both if q in G and G[q][0] != A[q][0])
            print(f'{cond:8} {s:7} questions with both G+C runs {len(both):3} | G+C run 1 vs run 2 differ on {flips:2} | G vs G+C run 1 differ on {gx:2}')
            for q in both:
                if q in G and G[q][0] > A[q][0]:
                    k = klass(A[q][1], G[q][1])
                    persist[k]['G wins (run 1)'] += 1
                    persist[k]['persists in run 2'] += G[q][0] > R2[q]['v1']
            res[f'noise {cond} {s}'] = {'both_runs': len(both), 'gc_run1_vs_run2_differ': flips, 'g_vs_gc_run1_differ': gx}
    for k in ('retrieval', 'reading', 'other'):
        c = persist[k]
        if c['G wins (run 1)']:
            print(f"post hoc {k:9}: G wins over G+C run 1 {c['G wins (run 1)']:2}, still a G win against run 2 {c['persists in run 2']:2} "
                  f"({c['persists in run 2'] / c['G wins (run 1)']:.0%})")
    res['persistence_post_hoc'] = {k: dict(v) for k, v in persist.items()}
    res['pooled'] = {k: dict(v) for k, v in pooled.items()}
    res['use'] = use
    res['excluded'] = {' '.join(k): v for k, v in excluded.items()}
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
