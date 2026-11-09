#!/usr/bin/env python3
"""#54 (a) first-tool split (descriptive): in the grep + CORTEX arms, do questions whose first tool call is not
memory_search score below CORTEX alone on the same questions?

usage: first_tool.py [--sets D-hack] [--judge v1|v2] [--json OUT]

Pre-registered 2026-11-09 02:59 CST (ledger #54): per question of a G+C arm (gc-cand, gc-cand2; conditions free and
cap24000), the first tool_use in the recorded stream; "search-first" if it is mcp__cortex__memory_search, otherwise
"other-first" (the first tool's name is listed). The G+C score on those questions is compared with the C-only arm of the
same profile and condition (cand for gc-cand, cand2 for gc-cand2) on the same questions. "Replicates" if, pooled over
the four G+C arm-condition cells of D-hack, other-first questions score >= 0.15 below C-only (primary judge). The paired
bootstrap interval (4,000 resamples, seed 0; units are question-cell pairs) is reported as information only.
"""
import argparse, json, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402
from lme_answers import boot  # noqa: E402
from repeat_replay import LME_RUNS  # noqa: E402

PAIRS = [('gc-cand', 'cand'), ('gc-cand2', 'cand2')]
SEARCH = 'mcp__cortex__memory_search'


def first_tool(stream):
    try:
        for line in open(stream, encoding='utf-8', errors='replace'):
            if '"tool_use"' not in line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            m = e.get('message') if isinstance(e, dict) else None
            for b in (m.get('content') if isinstance(m, dict) else None) or []:
                if isinstance(b, dict) and b.get('type') == 'tool_use':
                    return b.get('name', '')
    except OSError:
        pass
    return None


def firsts(dirs):
    out = {}
    for d in dirs:
        for st in sorted(d.glob('*.stream.jsonl')) if d.is_dir() else []:
            out[st.name[:-len('.stream.jsonl')]] = first_tool(st)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sets', default='D-hack')
    ap.add_argument('--judge', default='v1', choices=['v1', 'v2'])
    ap.add_argument('--json')
    a = ap.parse_args()
    res = {}
    for s in a.sets.split(','):
        pooled = {'search-first': [], 'other-first': []}       # (G+C score, C-only score) per question-cell
        for cond in ('free', 'cap24000'):
            for gc, c in PAIRS:
                G = P.arm(P.dirs_for(s, gc, cond, LME_RUNS))
                C = P.arm(P.dirs_for(s, c, cond, LME_RUNS))
                F = firsts(P.dirs_for(s, gc, cond, LME_RUNS))
                qs = [q for q in G if q in C and G[q][a.judge] is not None and C[q][a.judge] is not None]
                if not qs:
                    continue
                cell = {}
                for cls in ('search-first', 'other-first'):
                    sel = [q for q in qs if (F.get(q) == SEARCH) == (cls == 'search-first')]
                    pairs = [(G[q][a.judge], C[q][a.judge]) for q in sel]
                    pooled[cls] += pairs
                    cell[cls] = {'n': len(sel), 'gc': round(sum(p[0] for p in pairs) / len(sel), 3) if sel else None,
                                 'c': round(sum(p[1] for p in pairs) / len(sel), 3) if sel else None,
                                 'tools': dict(Counter(F.get(q) or 'none' for q in sel)) if cls == 'other-first' else None}
                res[f'{s} {cond} {gc}'] = cell
                o, f = cell['other-first'], cell['search-first']
                print(f"{s:7} {cond:8} {gc:9} search-first n={f['n']:3} G+C {f['gc']} C {f['c']} | other-first n={o['n']:3} "
                      f"G+C {o['gc']} C {o['c']} first tools {o['tools']}")
        for cls, pairs in pooled.items():
            if not pairs:
                continue
            d = [g - c for g, c in pairs]
            e, lo, hi = boot(d)
            gm, cm = sum(p[0] for p in pairs) / len(pairs), sum(p[1] for p in pairs) / len(pairs)
            row = {'n': len(pairs), 'gc': round(gm, 3), 'c': round(cm, 3), 'diff': round(e, 3), 'ci': [round(lo, 3), round(hi, 3)]}
            if cls == 'other-first':
                row['replicates'] = e <= -0.15
            res[f'{s} pooled {cls}'] = row
            print(f"{s:7} POOLED   {cls:12} n={len(pairs):3} G+C {gm:.3f} C {cm:.3f} diff {e:+.3f} [{lo:+.3f}, {hi:+.3f}]"
                  + (f"  -> {'REPLICATES' if e <= -0.15 else 'does not replicate'} (rule: diff <= -0.15)" if cls == 'other-first' else ''))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
