#!/usr/bin/env python3
"""Code-drift check for memory_search (descriptive, local replay, no API use).

usage: search_drift.py --code SCRIPTS_DIR [--sets D-hack,D-shop] [--conds free,cap24000] [--variants gc-cand,cand]

Re-runs every recorded memory_search call of the #49 arms (old skill snapshot) with the code in SCRIPTS_DIR, on the
same arm root and with the arm's flags (candidate profile, all-minilm), and counts how many outputs are identical to
the recorded tool result. Calls cut by the context-cap hook are skipped. Run it once with the #49 snapshot (control:
does the replay reproduce the record at all?) and once with the current code (drift). Written 2026-11-09 for the #55
attribution: the #55 arm and sealed look 1 run newer code than #49.
"""
import argparse, json, os, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('--code', required=True)
ap.add_argument('--sets', default='D-hack,D-shop')
ap.add_argument('--conds', default='free,cap24000')
ap.add_argument('--variants', default='gc-cand,cand')
a = ap.parse_args()

os.environ.update({'CORTEX_PROFILE': 'candidate', 'CORTEX_EMBED': 'all-minilm:l6-v2', 'CORTEX_NO_STALENESS': '1'})
sys.path.insert(0, str(Path(a.code).expanduser()))
import cortex_search as S  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
sys.path.append(str(Path(__file__).resolve().parent))   # after the code under test, so it cannot shadow it
from p47_report import CORPUS  # noqa: E402  (set name -> corpus folder)
ARMDIR = {'cand': 'cortex-hybrid', 'gc-cand': 'grep-cortex'}
MARK = '[output cut here: the tool-output budget for this question is used up]'


def searches(stream):
    uses, out = {}, []
    for line in open(stream, encoding='utf-8', errors='replace'):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        m = e.get('message') if isinstance(e, dict) else None
        for b in (m.get('content') if isinstance(m, dict) and isinstance(m.get('content'), list) else []):
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use' and b.get('name') == 'mcp__cortex__memory_search':
                uses[b.get('id')] = b.get('input') or {}
            elif b.get('type') == 'tool_result' and b.get('tool_use_id') in uses and not b.get('is_error'):
                c = b.get('content')
                text = c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c or [] if isinstance(x, dict))
                out.append((uses[b.get('tool_use_id')], text))
    return out


tot = [0, 0, 0]                                             # compared, identical, skipped (capped)
for s in a.sets.split(','):
    for cond in a.conds.split(','):
        for v in a.variants.split(','):
            d = REPO / 'tests' / 'results' / '2026-11-09' / 'p47' / CORPUS[s] / f'{v}-{cond}'
            root = Path.home() / 'Developer' / 'cortex-arms-p47' / CORPUS[s] / f'{ARMDIR[v]}-iso-{v}-{cond}'
            n = [0, 0, 0]
            for st in sorted(d.glob('*.stream.jsonl')):
                for inp, text in searches(st):
                    if MARK in text:
                        n[2] += 1
                        continue
                    q = str(inp.get('question') or inp.get('query') or '')
                    alts = inp.get('alternatives') or []
                    alts = [alts] if isinstance(alts, str) else alts
                    try:
                        out = S.render(S.search(root, q, [str(x) for x in alts][:3], int(inp.get('max_items') or 8)))
                    except Exception as e:                  # noqa: BLE001
                        out = f'REPLAY ERROR {type(e).__name__}'
                    n[0] += 1
                    n[1] += out.strip() == text.strip()
            print(f'{s} {cond} {v}: compared {n[0]}, identical {n[1]}, skipped (capped) {n[2]}', flush=True)
            tot = [x + y for x, y in zip(tot, n)]
print(f'TOTAL with code {Path(a.code).name if Path(a.code).name != "scripts" else Path(a.code).parent.parent.name}: '
      f'compared {tot[0]}, identical {tot[1]} ({tot[1] / max(1, tot[0]):.1%}), skipped {tot[2]}')
