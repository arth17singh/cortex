#!/usr/bin/env python3
"""Answer-level effects of the 3-call-budget arms (#37, #38, #38b) on D-shop and D-hack, both judges (dev data only).

usage: answer_effects.py [--json OUT]

Per question the score is the mean over that arm's runs (round 3 has two runs per arm); effects are contrasts of arm
scores (e.g. the #38 interaction best - kw-strip - hyb-nostrip + kw-now), with a paired bootstrap 95% CI over
questions (lme_answers.boot: 4,000 resamples, seed 0). Only questions graded in every arm of a contrast are used; an
arm whose grading is incomplete (fewer than 95% of the others' questions) is left out of that judge's table.
Readings follow the #38 pre-registration: "harmful" only if the upper bound < 0, "helpful" only if the lower bound > 0.
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from lme_answers import SCORE, boot  # noqa: E402

CORPORA = {'D-shop': 'D-shop', 'D-hack': 'D-hack'}
CONTRASTS = {
    '#37 best - grep(r3)': [(1, 'best'), (-1, 'grep-r3')],
    '#37 best - kw(r3)': [(1, 'best'), (-1, 'kw-r3')],
    '#38 code (kw-now - kw(r3))': [(1, 'kw-now'), (-1, 'kw-r3')],
    '#38 strip (kw-strip - kw-now)': [(1, 'kw-strip'), (-1, 'kw-now')],
    '#38 dense (hyb-nostrip - kw-now)': [(1, 'hyb-nostrip'), (-1, 'kw-now')],
    '#38 interaction': [(1, 'best'), (-1, 'kw-strip'), (-1, 'hyb-nostrip'), (1, 'kw-now')],
    'strip inside hybrid (best - hyb-nostrip)': [(1, 'best'), (-1, 'hyb-nostrip')],
    'kw-now - grep(r3)': [(1, 'kw-now'), (-1, 'grep-r3')],
    '#38b best-nogrep - best': [(1, 'best-nogrep'), (-1, 'best')],
    'best-nogrep - grep(r3)': [(1, 'best-nogrep'), (-1, 'grep-r3')],
}


def arms(corpus):
    r3, r4, r5 = (REPO / 'tests' / 'results' / d / corpus for d in ('2026-11-07/r3', '2026-11-08/r4', '2026-11-08/r5'))
    return {'kw-r3': [r3 / 'cortex-kw-iso-b3-r1', r3 / 'cortex-kw-iso-b3-r2'],
            'grep-r3': [r3 / 'grep-iso-b3-r1', r3 / 'grep-iso-b3-r2'],
            'best': [r4 / 'cortex-hybrid-iso-b3-best-r1'], 'kw-now': [r5 / 'cortex-kw-iso-b3-now-r1'],
            'kw-strip': [r5 / 'cortex-kw-iso-b3-strip-r1'], 'hyb-nostrip': [r5 / 'cortex-hybrid-iso-b3-nostrip-r1'],
            'best-nogrep': [r5 / 'cortex-hybrid-iso-b3-best-nogrep-r1']}


def scores(dirs, gname):
    per, cats = defaultdict(list), {}
    for d in dirs:
        p = d / gname
        if not p.exists():
            return None, {}
        g = json.load(open(p))
        g = {x['id']: x for x in g} if isinstance(g, list) else g
        for q, x in g.items():
            per[q].append(SCORE.get(x.get('verdict'), 0.0))
            cats[q] = x.get('category')
    return {q: sum(v) / len(v) for q, v in per.items()}, cats


def effects():
    out = {}
    for label, corpus in CORPORA.items():
        for gname, judge in (('grades.json', 'v1'), ('grades-v2.json', 'v2')):
            S, cats = {}, {}
            for k, ds in arms(corpus).items():
                s, c = scores(ds, gname)
                if s:
                    S[k] = s
                    cats.update(c)
            if not S:
                continue
            full = max(len(v) for v in S.values())
            incomplete = sorted(k for k, v in S.items() if len(v) < 0.95 * full)
            for k in incomplete:
                S.pop(k)
            qs = sorted(set.intersection(*(set(v) for v in S.values())))
            means = {k: round(sum(S[k][q] for q in qs) / len(qs), 3) for k in S}
            eff = {}
            for name, terms in CONTRASTS.items():
                if not all(a in S for _, a in terms):
                    eff[name] = None
                    continue
                d = [sum(sg * S[a][q] for sg, a in terms) for q in qs]
                e, lo, hi = boot(d)
                bycat = defaultdict(list)
                for q in qs:
                    bycat[cats.get(q)].append(q)
                cat = {}
                for c, cq in bycat.items():
                    if len(cq) >= 8:
                        ce, clo, chi = boot([sum(sg * S[a][q] for sg, a in terms) for q in cq])
                        cat[c] = [round(ce, 3), round(clo, 3), round(chi, 3), len(cq)]
                eff[name] = {'est': [round(e, 3), round(lo, 3), round(hi, 3)],
                             'reading': 'harmful' if hi < 0 else ('helpful' if lo > 0 else 'not resolved'), 'categories': cat}
            out[f'{label} {judge}'] = {'n': len(qs), 'means': means, 'incomplete_arms': incomplete, 'effects': eff}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json')
    a = ap.parse_args()
    res = effects()
    for k, r in res.items():
        print(f"\n## {k} (n={r['n']}; left out, grading incomplete: {r['incomplete_arms'] or 'none'})")
        print('  means:', r['means'])
        for name, e in r['effects'].items():
            if e:
                m, lo, hi = e['est']
                print(f'  {name}: {m:+.3f} [{lo:+.3f}, {hi:+.3f}] {e["reading"]}')
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
