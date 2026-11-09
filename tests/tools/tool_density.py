#!/usr/bin/env python3
"""#53 evidence per character by tool (descriptive): which tool outputs carry the question's cited evidence per
character read, and how much context goes to calls that add no new evidence.

usage: tool_density.py [--sets D-shop,D-hack,LME-dev] [--json OUT]

Definitions (pre-registered 2026-11-09 02:54 CST): per tool result of a recorded #49/#50 answer, the tool type, its
characters, and the question's evidence units (evidence_seen.units: lines >= 25 normalised characters of the cited
blocks, first 40) seen in that result that no earlier result of the question showed ("new units"). Questions without
evidence units are left out. Per arm, condition and tool type: calls, mean characters, new units per call, new units
per 10,000 characters, share of calls adding no new unit, share of characters in those calls.
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import evidence_seen as EV  # noqa: E402
import p47_report as P  # noqa: E402
from repeat_replay import results, ARMS, LME_RUNS  # noqa: E402

QFILE = {'D-shop': REPO / 'tests/eval-data/semantic/D-shop.json', 'D-hack': REPO / 'tests/eval-data/semantic/D-hack.json',
         'LME-dev': REPO / 'tests/eval-data/public/longmemeval/questions-dev100.json'}
ARCH = {'D-shop': REPO / 'tests/eval-data/public/D-shop-project/project',
        'D-hack': REPO / 'tests/eval-data/D-hack/project'}
TOOL = {'mcp__cortex__memory_search': 'memory_search', 'mcp__cortex__memory_grep': 'memory_grep',
        'mcp__cortex__memory_open': 'memory_open', 'mcp__cortex__memory_timeline': 'memory_timeline'}


def questions(s):
    Q = json.load(open(QFILE[s]))
    Q = Q if isinstance(Q, list) else Q['questions']
    return {q['id']: q for q in Q}


def per_question(stream, us):
    seen, rows = set(), []
    for name, text in results(stream):
        hay = EV.norm(text)
        new = [u for u in us if u not in seen and EV.seen(u, hay)]
        seen.update(new)
        rows.append((TOOL.get(name, name if not name.startswith('mcp__') else 'other-mcp'), len(text), len(new)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sets', default='D-shop')
    ap.add_argument('--json')
    a = ap.parse_args()
    res = {}
    for s in a.sets.split(','):
        Q = questions(s)
        ucache = {}
        for cond in ('free', 'cap24000'):
            for v in ARMS:
                agg = defaultdict(lambda: [0, 0, 0, 0, 0])      # calls, chars, new units, zero-new calls, zero-new chars
                nq = 0
                for d in P.dirs_for(s, v, cond, LME_RUNS):
                    for st in sorted(d.glob('*.stream.jsonl')) if d.is_dir() else []:
                        qid = st.name[:-len('.stream.jsonl')]
                        q = Q.get(qid)
                        if not q:
                            continue
                        if qid not in ucache:
                            arch = ARCH.get(s) or (REPO / 'tests/eval-data/public/longmemeval/projects' / qid)
                            try:
                                ucache[qid] = EV.units(arch, q.get('refs', []))
                            except (OSError, ValueError):
                                ucache[qid] = []
                        us = ucache[qid]
                        if not us:
                            continue
                        nq += 1
                        for tool, chars, new in per_question(st, us):
                            r = agg[tool]
                            r[0] += 1
                            r[1] += chars
                            r[2] += new
                            r[3] += new == 0
                            r[4] += chars if new == 0 else 0
                if not agg:
                    continue
                tot = [sum(r[i] for r in agg.values()) for i in range(5)]
                for tool, r in sorted(agg.items(), key=lambda x: -x[1][1]) + [('ALL', tot)]:
                    row = {'questions': nq, 'calls': r[0], 'chars_per_call': round(r[1] / r[0]) if r[0] else None,
                           'new_per_call': round(r[2] / r[0], 3) if r[0] else None,
                           'new_per_10k': round(r[2] / r[1] * 1e4, 3) if r[1] else None,
                           'zero_calls': round(r[3] / r[0], 3) if r[0] else None, 'zero_chars': round(r[4] / r[1], 3) if r[1] else None}
                    res[f'{s} {cond} {v} {tool}'] = row
                    print(f"{s:7} {cond:8} {v:9} {tool:16} q={nq:3} calls {r[0]:4} chars/call {row['chars_per_call'] or 0:6,} "
                          f"new/call {row['new_per_call'] or 0:5.2f} new/10k {row['new_per_10k'] or 0:5.2f} "
                          f"zero-new calls {row['zero_calls'] or 0:5.1%} chars {row['zero_chars'] or 0:5.1%}")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
