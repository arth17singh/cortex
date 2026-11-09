#!/usr/bin/env python3
"""#55 attribution (descriptive, post hoc, NOT a decision rule): split the #55 differences by whether the gate acted.

usage: p55_split.py [--judge v1|v2] [--json OUT]

The gate can change an answer only by denying a tool call: CORTEX_SEARCH_FIRST=1 is read by the guard's deny path and
nowhere else, and the arm's settings differ from G+C-cand's only by that flag and the guard's matcher (checked
2026-11-09 11:05). So in questions whose #55 stream holds no gate denial the model saw the same tools, instructions
and outputs as the comparator: differences there are run-to-run variation (or an unidentified difference between the
runs), not the gate. Same comparator as the pre-registered reading (mean of G+C-cand runs 1 and 2, run 1 alone where
run 2 is missing), same pooling (D-hack + LongMemEval dev), paired bootstrap 4,000, seed 0.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402
import gate_delivery as GDL  # noqa: E402
from lme_answers import boot  # noqa: E402
from p55_reading import PRIMARY, SETS, runs  # noqa: E402

ONE = {'free': ['free'], 'cap24000': ['cap24000']}


def comparator(s, cond):
    R1 = P.arm(P.dirs_for(s, 'gc-cand', cond, ONE))
    R2 = P.arm(P.dirs_for(s, 'gc-cand-sf', cond, runs('p54')))
    C = {}
    for q, r in R1.items():
        r2 = R2.get(q)
        C[q] = {k: (r[k] if not r2 or r2.get(k) is None or r[k] is None else (r[k] + r2[k]) / 2) for k in ('v1', 'v2')}
    return C


def fmt(t):
    return 'n/a' if not t else f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}] n {t[3]}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--judge', default='v1', choices=['v1', 'v2'])
    ap.add_argument('--json')
    a = ap.parse_args()
    res = {}
    for cond in ('free', 'cap24000'):
        rows = []                                            # (set, qid, gate acted, T - C)
        for s in SETS:
            dirs = P.dirs_for(s, 'gc-cand-sf2', cond, runs('p55'))
            T, C = P.arm(dirs), comparator(s, cond)
            acted = {}
            for d in dirs:
                for st in d.glob('*.stream.jsonl') if d.is_dir() else []:
                    acted[st.name[:-len('.stream.jsonl')]] = GDL.check(st)[0] > 0
            for q in T:
                if q in C and T[q][a.judge] is not None and C[q][a.judge] is not None:
                    rows.append((s, q, acted.get(q, False), T[q][a.judge] - C[q][a.judge]))
        out = {}
        for label, sets in (('pooled D-hack + LME-dev', PRIMARY), ('D-shop', ['D-shop'])):
            for part, keep in (('gate acted', True), ('gate never acted', False)):
                d = [x for s, q, g, x in rows if s in sets and g == keep]
                t = (boot(d) + (len(d),)) if d else None
                out[f'{label} | {part}'] = {'diff': t, 'sum': round(sum(d), 3), 'n': len(d)}
            tot = sum(x for s, q, g, x in rows if s in sets)
            out[f'{label} | total sum'] = round(tot, 3)
        res[cond] = out
        print(f'--- {cond} ({a.judge}): T - mean(run 1, run 2), per question; "sum" = total score points')
        for k, v in out.items():
            print(f'{k:45} ' + (f'{fmt(v["diff"])} | sum {v["sum"]:+.2f}' if isinstance(v, dict) else f'{v:+.2f}'))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
