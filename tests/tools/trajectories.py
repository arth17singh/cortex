#!/usr/bin/env python3
"""Compact answer trajectories for reading failures (dev sets only; output may hold private project text: write it
outside the repo and never commit it).

usage: trajectories.py --persistent-g-wins [--out FILE]     (the #59 list: G wins over G+C-cand in both of its runs)

Per question: the question, the reference answer, and per arm (G, G+C-cand run 1, G+C-cand run 2) the primary verdict,
evidence seen, every tool call (name, the key input, output size, evidence units first seen in that output) and the
final answer.
"""
import argparse, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence_seen as EV  # noqa: E402
import p47_report as P  # noqa: E402
from repeat_replay import LME_RUNS  # noqa: E402
from tool_density import ARCH, questions  # noqa: E402
from grep_wins import SETS, klass  # noqa: E402

ARMS = [('G', 'grep', LME_RUNS), ('G+C run 1', 'gc-cand', LME_RUNS), ('G+C run 2', 'gc-cand-sf', {'free': ['p54'], 'cap24000': ['p54']})]
KEY = ('pattern', 'question', 'command', 'pointer', 'file_path', 'path', 'query')


def steps(stream):
    uses, out, final = {}, [], ''
    for line in open(stream, encoding='utf-8', errors='replace'):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get('type') == 'result':
            final = str(e.get('result') or '')
        m = e.get('message') if isinstance(e, dict) else None
        for b in (m.get('content') if isinstance(m, dict) and isinstance(m.get('content'), list) else []):
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use':
                uses[b.get('id')] = (b.get('name', ''), b.get('input') or {})
            elif b.get('type') == 'tool_result':
                c = b.get('content')
                text = c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c or [] if isinstance(x, dict))
                out.append((*uses.get(b.get('tool_use_id'), ('?', {})), text, bool(b.get('is_error'))))
    return out, final


def show(s, cond, q, Q, units, w):
    w(f"\n=== {s} {cond} {q} | category {Q.get('category') or Q.get('question_type') or '-'}")
    w(f"Q: {str(Q.get('question'))[:400]}")
    w(f"REF: {str(Q.get('answer') or Q.get('gold') or Q.get('expected') or Q.get('facts'))[:400]}")
    for lab, v, runs in ARMS:
        dirs = P.dirs_for(s, v, cond, runs)
        st = next((d / f'{q}.stream.jsonl' for d in dirs if (d / f'{q}.stream.jsonl').exists()), None)
        g = P.arm(dirs).get(q, {})
        if st is None:
            w(f'  [{lab}] no stream')
            continue
        calls, final = steps(st)
        seen, lines = set(), []
        for name, inp, text, err in calls:
            hay = EV.norm(text)
            new = [u for u in units if u not in seen and EV.seen(u, hay)]
            seen.update(new)
            k = next((str(inp[x]) for x in KEY if inp.get(x)), json.dumps(inp)[:80])
            lines.append(f"    {name.replace('mcp__cortex__', '')}({k[:110]!r}{', alts' if inp.get('alternatives') else ''}) -> {len(text):,} ch"
                         + (f', +{len(new)} evidence' if new else '') + (' ERROR' if err else ''))
        w(f"  [{lab}] score {g.get('v1')} | evidence seen {len(seen)}/{len(units)} | calls {len(calls)}")
        for x in lines:
            w(x)
        w(f"    ANSWER: {final[:350]!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--persistent-g-wins', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    fh = open(a.out, 'w') if a.out else sys.stdout
    w = lambda x: fh.write(x + '\n')
    n = 0
    for cond in ('free', 'cap24000'):
        for s in SETS:
            Qs = questions(s)
            G = P.arm(P.dirs_for(s, 'grep', cond, LME_RUNS))
            A = P.arm(P.dirs_for(s, 'gc-cand', cond, LME_RUNS))
            R2 = P.arm(P.dirs_for(s, 'gc-cand-sf', cond, {'free': ['p54'], 'cap24000': ['p54']}))
            for q in sorted(G):
                if q in A and q in R2 and R2[q].get('v1') is not None and G[q]['v1'] > A[q]['v1'] and G[q]['v1'] > R2[q]['v1']:
                    arch = ARCH.get(s) or (P.REPO / 'tests/eval-data/public/longmemeval/projects' / q)
                    try:
                        units = EV.units(arch, Qs[q].get('refs', []))
                    except (OSError, ValueError, KeyError):
                        units = []
                    if not units:
                        continue
                    show(s, cond, q, Qs[q], units, w)
                    n += 1
    w(f'\n{n} questions')


if __name__ == '__main__':
    main()
