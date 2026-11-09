#!/usr/bin/env python3
"""Build OVERNIGHT_WORK.html and OVERNIGHT_CONCLUSIONS.html (archived in reports/2026-11-08/) from the night's raw artifacts.

usage: build_overnight_reports.py [--out DIR]

Every number on both pages is read from a result file at build time (ablation summaries, judge summary, pin scores,
LongMemEval dev100 summaries, usage log, git log, PROGRESS.md); a missing artifact renders as INCOMPLETE, never as a
number. Interpretive text lives in tests/tools/overnight_narrative.py (written after the results were read). Both
pages are standalone (inline CSS and SVG, no network).
"""
import argparse, glob, html, json, os, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'tests' / 'tools'))
import report_kit as K  # noqa: E402

E = html.escape
AB = REPO / 'tests' / 'results' / 'ablation'
SETS = ['ALL', 'LME-dev100', 'D-shop', 'D-hack', 'D-bb', 'D-bb-lit', 'D-bb-graph']
SET_NOTE = {'ALL': 'pooled', 'LME-dev100': 'LongMemEval-S dev split (lexical, synthetic)',
            'D-shop': 'public project, low-overlap questions', 'D-hack': 'private project, low-overlap questions',
            'D-bb': 'private project, low-overlap', 'D-bb-lit': 'same project, literal questions',
            'D-bb-graph': 'same project, relational questions'}


def load(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None


def runs():
    return {name: load(AB / name / 'summary.json') for name in
            ('strip-kw', 'kw2', 'keys-kw', 'switch-kw', 'd2q-kw', 'boost-kw', 'pfill-kw', 'dedupe-kw', 'refill-kw', 'fusion', 'fusion2', 'best', 'strip3000', 'top600', 'topic', 'events', 'cover', 'hybrid', 'hybrid-primary', 'hybrid-v9base')}


def pins():
    out = {}
    try:
        for line in open(REPO / 'tests' / 'results' / 'compaction-dev' / 'pins-gold.txt'):
            name, _, js = line.strip().partition(' ')
            if js.startswith('{'):
                out[name] = json.loads(js)
    except OSError:
        pass
    return out


def lme4():
    out = {}
    for f in glob.glob(str(REPO / 'tests' / 'results' / '2026-11-08' / 'longmemeval-dev100' / '*.summary.json')):
        d = load(f)
        if d:
            out[d['label']] = d
    return out


def usage():
    rows = []
    try:
        for line in open(REPO / 'tests' / 'eval-data' / 'round2' / 'logs' / 'usage.log'):
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    except OSError:
        pass
    return [r for r in rows if (r.get('checked_at') or '') >= '2026-11-08']


def gitlog():
    p = subprocess.run(['git', '-C', str(REPO), 'log', '--since=2026-11-08 00:00', '--reverse',
                        '--pretty=format:%h|%ad|%s', '--date=format:%H:%M'], capture_output=True, text=True)
    return [l.split('|', 2) for l in p.stdout.splitlines() if l.count('|') >= 2]


def timeline():
    out = []
    for line in open(REPO / 'tests' / 'PROGRESS.md', encoding='utf-8'):
        m = re.match(r'- 2026-11-08 (\d\d:\d\d) · (.*)', line.strip())
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def ci(row, key='d_seen'):
    t = (row or {}).get(key)
    return None if not t or t[0] is None else tuple(t)


def cell(row, key, fmt='{:.3f}'):
    return 'INCOMPLETE' if not row or row.get(key) is None else fmt.format(row[key])


def results_table(run, base, configs):
    if not run:
        return '<p class="callout warn"><b>INCOMPLETE</b> — this run had not finished when the report was built.</p>'
    rows = []
    for c in configs:
        if c not in run:
            continue
        for s in SETS:
            r = run[c].get(s)
            if not r:
                continue
            rows.append([f'<code>{E(c)}</code>', E(s), str(r['n']), cell(r, 'seen'),
                         '—' if c == base else K.fmt_ci(ci(r)), cell(r, 'strict'),
                         '—' if c == base else K.fmt_ci(ci(r, 'd_strict')), cell(r, 'any'), f"{r['chars']:,}", f"{r['ms']:,}"])
    return K.table(['Config', 'Set', 'n', 'Evidence seen', 'Δ vs base [95% CI]', 'Strict', 'Δ strict [95% CI]',
                    'Any evidence', 'Chars', 'ms'], rows, num_cols=(2, 3, 4, 5, 6, 7, 8, 9))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(REPO / 'reports' / '2026-11-08'))   # archived 2026-11-09; the root holds the newest reports
    a = ap.parse_args()
    import overnight_narrative as N
    data = {'runs': runs(), 'pins': pins(), 'lme4': lme4(), 'usage': usage(), 'git': gitlog(), 'timeline': timeline(),
            'judge': load(REPO / 'tests' / 'results' / 'compaction-dev' / 'judge' / 'summary.json')}
    for name, builder in (('OVERNIGHT_WORK.html', N.work_page), ('OVERNIGHT_CONCLUSIONS.html', N.conclusions_page)):
        html_text = builder(data, K, sys.modules[__name__])
        for priv, pub in (('D-shop-project', 'D-shop'), ('D-shop', 'D-shop'), ('D-hack', 'D-hack'),
                          ('D-bb', 'D-bb')):           # safety net: private project names never leave the repo
            html_text = html_text.replace(priv, pub)
        Path(a.out, name).write_text(html_text, encoding='utf-8')
        print('wrote', Path(a.out, name))


if __name__ == '__main__':
    main()
