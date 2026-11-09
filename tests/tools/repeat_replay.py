#!/usr/bin/env python3
"""#52 cross-call repetition replay (descriptive): how much tool output repeats lines the agent already received earlier
in the same question.

usage: repeat_replay.py [--sets D-shop,D-hack,LME-dev] [--json OUT]

Definitions (pre-registered 2026-11-09 02:47 CST): per question, tool results in order; text split into lines,
whitespace-normalised, lines shorter than 20 characters ignored; a line is repeated if the same normalised line appeared
in an earlier tool result of the same question. Characters counted as len(line) + 1 (the newline). Reported per arm and
condition: share of tool-output characters that repeat (pooled), mean repeated characters per question, share of
questions with >= 2,000 repeated characters, and the same restricted to CORTEX tool results (mcp__cortex__*).
"""
import argparse, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p47_report as P  # noqa: E402

ARMS = ['grep', 'cand', 'gc-cand', 'cand2', 'gc-cand2']
LME_RUNS = {'free': ['free', 'free-b'], 'cap24000': ['cap24000', 'cap24000-b']}
WS = re.compile(r'\s+')


def results(stream):
    """[(tool name, text)] in order for one question."""
    names, out = {}, []
    for line in open(stream, encoding='utf-8', errors='replace'):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        m = e.get('message') if isinstance(e, dict) else None
        content = m.get('content') if isinstance(m, dict) else None
        for b in content if isinstance(content, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use':
                names[b.get('id')] = b.get('name', '')
            elif b.get('type') == 'tool_result':
                c = b.get('content')
                text = c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c or [] if isinstance(x, dict))
                out.append((names.get(b.get('tool_use_id'), ''), text))
    return out


def question(stream):
    seen, tot, rep, ctot, crep = set(), 0, 0, 0, 0
    for name, text in results(stream):
        cortex = name.startswith('mcp__cortex__')
        new = []
        for raw in text.split('\n'):
            n = len(raw) + 1
            tot += n
            ctot += n if cortex else 0
            key = WS.sub(' ', raw).strip()
            if len(key) < 20:
                continue
            if key in seen:
                rep += n
                crep += n if cortex else 0
            else:
                new.append(key)
        seen.update(new)                     # lines repeated within one result are not counted against that result
    return tot, rep, ctot, crep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sets', default='D-shop')
    ap.add_argument('--json')
    a = ap.parse_args()
    res = {}
    for s in a.sets.split(','):
        for cond in ('free', 'cap24000'):
            for v in ARMS:
                qs = []
                for d in P.dirs_for(s, v, cond, LME_RUNS):
                    qs += [question(st) for st in sorted(d.glob('*.stream.jsonl'))] if d.is_dir() else []
                if not qs:
                    continue
                T, R = sum(q[0] for q in qs), sum(q[1] for q in qs)
                CT, CR = sum(q[2] for q in qs), sum(q[3] for q in qs)
                r = {'n': len(qs), 'share': round(R / T, 4) if T else None, 'rep_per_q': round(R / len(qs)),
                     'q_ge_2000': round(sum(q[1] >= 2000 for q in qs) / len(qs), 3),
                     'cortex_share': round(CR / CT, 4) if CT else None, 'cortex_rep_per_q': round(CR / len(qs)),
                     'chars_per_q': round(T / len(qs))}
                res[f'{s} {cond} {v}'] = r
                print(f"{s:7} {cond:8} {v:9} n={r['n']:3} chars/q {r['chars_per_q']:7,} repeated {r['share'] or 0:6.1%} "
                      f"({r['rep_per_q']:6,}/q, >=2k in {r['q_ge_2000']:.0%}) | CORTEX results repeated "
                      f"{'-' if r['cortex_share'] is None else format(r['cortex_share'], '.1%')} ({r['cortex_rep_per_q']:,}/q)")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
