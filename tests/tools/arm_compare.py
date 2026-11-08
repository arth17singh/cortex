#!/usr/bin/env python3
"""Paired answer-score comparison of two arms on the same questions (several runs per arm averaged per question).

usage: arm_compare.py --a DIR[,DIR...] --b DIR[,DIR...] [--grades grades.json] [--names A,B] [--json OUT]

Score per answer (grade_eval.py): correct 1, partial .5, wrong/error 0. Per question, an arm's score is the mean over
its runs; only questions graded in every run of both arms are compared. Paired bootstrap over questions (4,000
resamples, seed 0) for A - B, overall and per category; tool calls, characters returned by tools and wall time per
answer are reported alongside (from the run_eval.py transcripts).
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lme_answers import SCORE, boot, tool_stats  # noqa: E402


def grades(d, name):
    p = Path(d) / name
    g = json.load(open(p)) if p.exists() else {}
    return {x['id']: x for x in g} if isinstance(g, list) else g


def arm(dirs, name):
    runs = [(Path(d), grades(d, name)) for d in dirs]
    out = {}
    for qid in set.intersection(*[set(g) for _, g in runs]) if runs else set():
        recs = []
        for d, g in runs:
            calls, chars, _ = tool_stats(d / f'{qid}.stream.jsonl', '')
            rp = d / f'{qid}.json'
            wall = json.load(open(rp)).get('wall_ms') if rp.exists() else None
            recs.append((SCORE.get(g[qid].get('verdict'), 0.0), calls, chars, wall or 0))
        n = len(recs)
        out[qid] = {'score': sum(r[0] for r in recs) / n, 'calls': sum(r[1] for r in recs) / n,
                    'chars': sum(r[2] for r in recs) / n, 'wall_s': sum(r[3] for r in recs) / n / 1000,
                    'category': runs[0][1][qid].get('category')}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--a', required=True)
    ap.add_argument('--b', required=True)
    ap.add_argument('--grades', default='grades.json')
    ap.add_argument('--names', default='A,B')
    ap.add_argument('--json')
    a = ap.parse_args()
    na, nb = a.names.split(',')
    A, B = arm(a.a.split(','), a.grades), arm(a.b.split(','), a.grades)
    qs = sorted(set(A) & set(B))
    if not qs:
        sys.exit('no question graded in every run of both arms')
    est, lo, hi = boot([A[q]['score'] - B[q]['score'] for q in qs])
    res = {'n': len(qs), 'grades': a.grades, na: {}, nb: {}, f'{na} - {nb}': {'est': round(est, 3), 'lo': round(lo, 3),
           'hi': round(hi, 3), 'changed': sum(1 for q in qs if A[q]['score'] != B[q]['score'])}, 'by_category': {}}
    for n_, X in ((na, A), (nb, B)):
        res[n_] = {k: round(sum(X[q][k] for q in qs) / len(qs), 3 if k == 'score' else 1) for k in ('score', 'calls', 'chars', 'wall_s')}
    for c in sorted({A[q]['category'] for q in qs}, key=str):
        cq = [q for q in qs if A[q]['category'] == c]
        e, l, h = boot([A[q]['score'] - B[q]['score'] for q in cq])
        res['by_category'][str(c)] = {'n': len(cq), na: round(sum(A[q]['score'] for q in cq) / len(cq), 3),
                                      nb: round(sum(B[q]['score'] for q in cq) / len(cq), 3),
                                      'diff': [round(e, 3), round(l, 3), round(h, 3)]}
    print(json.dumps(res, indent=1))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
