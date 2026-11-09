#!/usr/bin/env python3
"""#62 reading, as pre-registered (ledger 2026-11-09 16:58 CST): long-session context growth.

usage: p62_reading.py [--judge v1|v2] [--json OUT]

Arms g (plain grep), c (CORTEX alone, tools only), cfull (CORTEX as shipped: + injection + compaction hooks); D-shop and
D-hack, sessions a and b of 20 questions each, the same question at the same position in every arm.
Growth of question k = context at the start of question k+1 minus at the start of question k (tokens), skipped across a
compaction boundary (compactions are reported separately). Paired by (set, session, position), bootstrap 4,000, seed 0:
"CORTEX adds less context per question than grep" if the paired difference has an upper bound < 0, "more" if its lower
bound > 0, otherwise no difference. Context after 20 questions, compactions, accuracy (overall, positions 1-10 vs 11-20):
descriptive with intervals.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lme_answers import SCORE, boot  # noqa: E402

R = HERE.parents[1] / 'tests' / 'results' / '2026-11-09' / 'p62'
SETS = {'D-shop': 'D-shop', 'D-hack': 'D-hack'}
ARMS = ['g', 'c', 'cfull']
LABEL = {'g': 'plain grep', 'c': 'CORTEX tools only', 'cfull': 'CORTEX as shipped'}


def session(s, arm, sess, judge):
    d = R / SETS[s] / arm / sess
    g = {}
    gp = d / ('grades.json' if judge == 'v1' else 'grades-v2.json')
    if gp.exists():
        x = json.load(open(gp))
        g = {r['id']: r for r in x} if isinstance(x, list) else x
    rows = {}
    for p in d.glob('*.json') if d.is_dir() else []:
        if p.name.startswith(('grades', 'session_meta', 'summary', 'run_meta')):
            continue
        r = json.load(open(p))
        if 'position' in r:
            r['score'] = SCORE.get((g.get(r['id']) or {}).get('verdict'), 0.0) if r['id'] in g else None
            rows[r['position']] = r
    return rows


def fmt(t, n=0):
    if not t:
        return 'n/a'
    return f'{t[0]:+,.{n}f} [{t[1]:+,.{n}f}, {t[2]:+,.{n}f}] n {t[3]}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--judge', default='v1', choices=['v1', 'v2'])
    ap.add_argument('--json')
    a = ap.parse_args()
    data = {(s, arm, sess): session(s, arm, sess, a.judge) for s in SETS for arm in ARMS for sess in ('a', 'b')}
    growth = {}                                               # (s, arm, sess, k) -> tokens added by question k
    for (s, arm, sess), rows in data.items():
        for k in range(1, 20):
            r0, r1 = rows.get(k), rows.get(k + 1)
            if (r0 and r1 and r0.get('context_start') and r1.get('context_start')
                    and r0.get('compactions_total') == r1.get('compactions_total')):
                growth[(s, arm, sess, k)] = r1['context_start'] - r0['context_start']
    res = {'judge': a.judge, 'arms': {}, 'paired_growth': {}}
    print(f'#62 long sessions ({a.judge}); growth = tokens a question adds to the main context')
    for arm in ARMS:
        gs = [v for (s, ar, ss, k), v in growth.items() if ar == arm]
        ends = {f'{s} {ss}': (data[(s, arm, ss)].get(max(data[(s, arm, ss)] or [0]), {}) or {}).get('context_end')
                for s in SETS for ss in ('a', 'b')}
        comp = {f'{s} {ss}': max([r.get('compactions_total') or 0 for r in data[(s, arm, ss)].values()] or [0]) for s in SETS for ss in ('a', 'b')}
        sc = [r['score'] for (s, ar, ss), rows in data.items() if ar == arm for r in rows.values() if r.get('score') is not None]
        early = [r['score'] for (s, ar, ss), rows in data.items() if ar == arm for p, r in rows.items() if p <= 10 and r.get('score') is not None]
        late = [r['score'] for (s, ar, ss), rows in data.items() if ar == arm for p, r in rows.items() if p > 10 and r.get('score') is not None]
        tool = [r.get('tool_chars') or 0 for (s, ar, ss), rows in data.items() if ar == arm for r in rows.values()]
        errs = sum(1 for (s, ar, ss), rows in data.items() if ar == arm for r in rows.values() if r.get('error'))
        mean = lambda xs: sum(xs) / len(xs) if xs else float('nan')
        res['arms'][arm] = {'growth_mean': mean(gs), 'n_growth': len(gs), 'context_end_last': ends, 'compactions': comp,
                            'accuracy': mean(sc), 'n_scored': len(sc), 'early': mean(early), 'late': mean(late),
                            'early_ci': (boot(early) if early else None), 'late_ci': (boot(late) if late else None),
                            'tool_chars_mean': mean(tool), 'errors': errs}
        print(f"{LABEL[arm]:18} growth/question {mean(gs):8,.0f} tok (n {len(gs)}) | context at end {ends} | compactions {comp} | "
              f"accuracy {mean(sc):.3f} (n {len(sc)}; early {mean(early):.3f}, late {mean(late):.3f}) | tool chars/q {mean(tool):,.0f} | errors {errs}")
    for arm in ('cfull', 'c'):
        d = [growth[(s, arm, ss, k)] - growth[(s, 'g', ss, k)] for (s, ar, ss, k) in growth if ar == arm and (s, 'g', ss, k) in growth]
        t = (boot(d) + (len(d),)) if d else None
        reading = ('n/a' if not t else 'CORTEX adds LESS context per question than grep' if t[2] < 0 else
                   'CORTEX adds MORE context per question than grep' if t[1] > 0 else 'no difference')
        res['paired_growth'][arm] = {'diff': t, 'reading': reading}
        print(f'paired growth {LABEL[arm]} - plain grep: {fmt(t)} tokens per question -> {reading}')
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
