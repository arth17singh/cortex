#!/usr/bin/env python3
"""#60 reading, exactly as pre-registered (ledger 2026-11-09 12:52 CST; arms amended before any run, 15:10 CST):
default promotion of the candidate profile, CORTEX alone (no shell or file tools).

usage: p60_reading.py [--judge v1|v2] [--json OUT] [--selftest]

C-default (variant kw: keyword-only CORTEX as shipped) vs C-cand (variant cand), CORTEX alone, protocol #47, two
new runs per arm (p60a, p60b), D-shop, D-hack, LongMemEval dev, free and 24k. Per question and arm: the mean of its
runs. Before any score: a treatment check on every arm folder's settings (kw: no CORTEX_EMBED, no profile; cand:
CORTEX_PROFILE=candidate), no shell or file tool call in any answer, and completeness (>= 97% graded per arm-run-condition).
Rule (primary judge, paired bootstrap 4,000, seed 0, pooled over the three sets per condition): promote if
 (a) cand - default >= 0 on the pooled point estimate in both conditions;
 (b) no set and no category with >= 8 questions has an upper bound < 0 in either condition (D-shop and D-hack pooled by
     category name; LongMemEval categories on their own);
 (c) not (pooled lower bound <= 0 in both conditions and pooled tool-character lower bound > 0 in either).
--selftest exercises the code on #49 data with stand-ins (grep as "default", C-cand run 1 as "cand"): not a reading.
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402
from lme_answers import boot  # noqa: E402
from tool_density import questions  # noqa: E402

SETS = ['D-shop', 'D-hack', 'LME-dev']
EXPECTED = {'D-shop': 90, 'D-hack': 81, 'LME-dev': 91}
RUNS = ['p60a', 'p60b']
VARIANTS = {'default': 'kw', 'cand': 'cand'}
NATIVE = ('Bash', 'Read', 'Grep', 'Glob')                  # must never appear: the arms are CORTEX alone
KEYS = ('v1', 'v2', 'chars', 'processed', 'calls')


def folder(run, s, v, cond):
    if s in P.CORPUS:
        return P.REPO / 'tests' / 'results' / '2026-11-10' / 'p60' / run / P.CORPUS[s] / f'{v}-{cond}'
    return P.REPO / 'tests' / 'results' / 'p47-lme' / 'runs' / run / f'{v}-{cond}'


def arm_dirs(run, s, v, cond):
    """The built arm folders of one run (for the treatment check)."""
    if s in P.CORPUS:
        return [Path.home() / 'Developer' / f'cortex-arms-{run}' / P.CORPUS[s] / f'cortex-hybrid-iso-{v}-{cond}']
    root = Path.home() / 'Developer' / f'cortex-arms-{run}-lme' / 'arms'
    return sorted(root.glob(f'*/lme/cortex-hybrid-iso-{v}-{cond}')) if root.is_dir() else []


def treatment_ok(run, s, v, cond):
    bad, n = [], 0
    for d in arm_dirs(run, s, v, cond):
        n += 1
        try:
            env = json.load(open(d / '.claude' / 'settings.json')).get('env', {})
        except (OSError, ValueError):
            bad.append(d.name)
            continue
        if v == 'kw' and ('CORTEX_EMBED' in env or 'CORTEX_PROFILE' in env):
            bad.append(d.name)
        if v == 'cand' and env.get('CORTEX_PROFILE') != 'candidate':
            bad.append(d.name)
    return n > 0 and not bad, n, bad


def native_calls(d):
    """Shell/file tool calls in an answer folder's streams (must be 0: the arms are CORTEX alone)."""
    n = 0
    for st in d.glob('*.stream.jsonl') if d.is_dir() else []:
        for line in open(st, encoding='utf-8', errors='replace'):
            if '"tool_use"' in line:
                n += sum(line.count(f'"name":"{x}"') + line.count(f'"name": "{x}"') for x in NATIVE)
    return n


def mean_runs(rows):
    """{qid: {key: mean over the runs that have it}} from a list of per-run {qid: record}."""
    out = {}
    for q in set().union(*[set(r) for r in rows]) if rows else ():
        rec = {}
        for k in KEYS:
            xs = [r[q][k] for r in rows if q in r and r[q].get(k) is not None]
            rec[k] = sum(xs) / len(xs) if xs else None
        out[q] = rec
    return out


def load(selftest):
    """{(set, cond, arm): {qid: record}} with per-question run means."""
    D = {}
    for s in SETS:
        for cond in ('free', 'cap24000'):
            for arm, v in VARIANTS.items():
                if selftest:
                    one = {'free': ['free'], 'cap24000': ['cap24000']}
                    rows = [P.arm(P.dirs_for(s, 'grep' if arm == 'default' else 'cand', cond, one))]
                else:
                    rows = [P.arm([folder(r, s, v, cond)]) for r in RUNS]
                D[(s, cond, arm)] = mean_runs([r for r in rows if r])
                D[(s, cond, arm, 'runs')] = [len(r) for r in rows]
    return D


def diff(D, cond, sets, key, cats=None):
    d = []
    for s in sets:
        A, B = D[(s, cond, 'cand')], D[(s, cond, 'default')]
        for q in A:
            if q in B and A[q].get(key) is not None and B[q].get(key) is not None and (cats is None or cats.get((s, q))):
                d.append(A[q][key] - B[q][key])
    return (boot(d) + (len(d),)) if d else None


def fmt(t, n=3):
    return 'n/a' if not t else (f'{t[0]:+.{n}f} [{t[1]:+.{n}f}, {t[2]:+.{n}f}] n {t[3]}' if n else f'{t[0]:+,.0f} [{t[1]:+,.0f}, {t[2]:+,.0f}] n {t[3]}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--judge', default='v1', choices=['v1', 'v2'])
    ap.add_argument('--json')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    res = {'judge': a.judge, 'selftest': a.selftest}
    if not a.selftest:                                   # checks before any score is read
        problems = []
        for run in RUNS:
            for s in SETS:
                for cond in ('free', 'cap24000'):
                    for v in VARIANTS.values():
                        ok, n, bad = treatment_ok(run, s, v, cond)
                        if not ok:
                            problems.append(f'treatment {run} {s} {v} {cond}: {n} arm folders, wrong settings in {bad[:3]}')
                        g = P.grades(folder(run, s, v, cond), 'grades.json')
                        nat = native_calls(folder(run, s, v, cond))
                        if nat:
                            problems.append(f'shell/file tools used {run} {s} {v} {cond}: {nat} calls')
                        if len(g) < 0.97 * EXPECTED[s]:
                            problems.append(f'incomplete {run} {s} {v} {cond}: {len(g)} of {EXPECTED[s]} graded')
        res['checks'] = problems
        if problems:
            print('CHECKS FAILED, no score is read:\n  ' + '\n  '.join(problems))
            if a.json:
                Path(a.json).write_text(json.dumps(res, indent=1))
            return
        print('checks passed: treatment delivered in every arm folder, every arm-run-condition >= 97% graded')
    D = load(a.selftest)
    cat = {}
    for s in SETS:
        for q, rec in questions(s).items():
            c = rec.get('category') or rec.get('question_type') or 'other'
            cat[(s, q)] = ('D: ' + c) if s in P.CORPUS else ('LME: ' + c)
    out, below = {}, []
    for cond in ('free', 'cap24000'):
        pooled = diff(D, cond, SETS, a.judge)
        chars = diff(D, cond, SETS, 'chars')
        proc = diff(D, cond, SETS, 'processed')
        per = {s: diff(D, cond, [s], a.judge) for s in SETS}
        cats = {}
        for c in sorted(set(cat.values())):
            members = {k: True for k, x in cat.items() if x == c}
            t = diff(D, cond, SETS, a.judge, members)
            if t and t[3] >= 8:
                cats[c] = t
        below += [f'{cond} set {s}' for s, t in per.items() if t and t[2] < 0]
        below += [f'{cond} category {c}' for c, t in cats.items() if t[2] < 0]
        out[cond] = {'pooled': pooled, 'chars': chars, 'processed': proc, 'per_set': per, 'categories': cats,
                     'runs_per_arm': {f'{s} {arm}': D[(s, cond, arm, 'runs')] for s in SETS for arm in VARIANTS}}
        print(f'--- {cond} ({a.judge}) cand - default, pooled: {fmt(pooled)} | tool chars {fmt(chars, 0)} | processed {fmt(proc, 0)}')
        for s, t in per.items():
            print(f'    set {s:8} {fmt(t)}')
        for c, t in cats.items():
            print(f'    {c:34} {fmt(t)}')
    ra = all(out[c]['pooled'] and out[c]['pooled'][0] >= 0 for c in out)
    rb = not below
    no_gain = all(out[c]['pooled'] and out[c]['pooled'][1] <= 0 for c in out)
    more_ctx = any(out[c]['chars'] and out[c]['chars'][1] > 0 for c in out)
    rc = not (no_gain and more_ctx)
    verdict = 'PROMOTE' if (ra and rb and rc) else 'KEEP OPT-IN'
    print(f'(a) point estimate >= 0 in both conditions: {ra} | (b) no set/category upper bound < 0: {rb} {below} | '
          f'(c) not (no gain and more context): {rc}')
    print(f'#60 {"SELFTEST (stand-ins, not a reading)" if a.selftest else "reading"} ({a.judge}): {verdict}')
    res.update(conditions=out, a=ra, b=rb, below=below, c=rc, verdict=verdict)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
