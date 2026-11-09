#!/usr/bin/env python3
"""#55 delivery check of the search-first gate, computed on the recorded streams before any score is read.

usage: gate_delivery.py DIR [DIR ...]   (answer folders holding <qid>.stream.jsonl; give all folders of one arm
       for the arm-level verdict on the last line)

Pre-registered 2026-11-09 06:46 CST (ledger #55): the run is void unless (1) its streams contain gate denials and (2) in
at most 2% of questions an archive read (Bash/Read/Grep/Glob on the chat archive, recognised by the guard's own
touches_archive) in an assistant message strictly before the message holding the first memory_search call was allowed.
Calls in the same message as the first memory_search are not counted (the hooks of parallel calls run in any order).
A question with no memory_search call counts its archive reads as "before".
"""
import json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
import cortex_guard as GD  # noqa: E402

GATE = 'search memory before reading the chat archive'
SEARCH = 'mcp__cortex__memory_search'


def rel(path):
    i = str(path).find('memory/')
    return str(path)[i:] if i >= 0 else None


def check(stream):
    """(gate denials, allowed archive reads before the first search) for one question."""
    msgs, results = [], {}
    for line in open(stream, encoding='utf-8', errors='replace'):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        m = e.get('message') if isinstance(e, dict) else None
        content = m.get('content') if isinstance(m, dict) else None
        if not isinstance(content, list):
            continue
        uses = [b for b in content if isinstance(b, dict) and b.get('type') == 'tool_use']
        if uses:
            msgs.append(uses)
        for b in content:
            if isinstance(b, dict) and b.get('type') == 'tool_result':
                c = b.get('content')
                text = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c or [] if isinstance(x, dict))
                results[b.get('tool_use_id')] = (bool(b.get('is_error')), text)
    first = next((i for i, uses in enumerate(msgs) if any(u.get('name') == SEARCH for u in uses)), len(msgs))
    denials = sum(1 for err, text in results.values() if err and GATE in text)
    allowed = 0
    for uses in msgs[:first]:
        for u in uses:
            tool, inp = u.get('name', ''), u.get('input') or {}
            p0 = inp.get('file_path') or inp.get('path') or ''
            if tool in ('Bash', 'Read', 'Grep', 'Glob') and GD.touches_archive(tool, inp, rel(p0) if p0 else None):
                err, text = results.get(u.get('id'), (False, ''))
                allowed += not (err and GATE in text)
    return denials, allowed


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    tot = [0, 0, 0]                                   # answers, questions with a denial, questions allowed before search
    for d in map(Path, sys.argv[1:]):
        streams = sorted(d.glob('*.stream.jsonl'))
        rows = [check(st) for st in streams]
        n = len(rows)
        tot[0] += n
        tot[1] += sum(1 for a, _ in rows if a)
        tot[2] += sum(1 for _, b in rows if b)
        q_den = sum(1 for a, _ in rows if a)
        fail = [st.name[:-len('.stream.jsonl')] for st, (_, b) in zip(streams, rows) if b]
        share = len(fail) / n if n else 0.0
        ok = bool(q_den) and share <= 0.02
        print(f'{d}: answers {n}, questions with a gate denial {q_den}, gate denials {sum(a for a, _ in rows)}, '
              f'questions with an allowed archive read before the first search {len(fail)} ({share:.1%}) {fail[:8]} '
              f'-> {"delivered" if ok else ("FAILS: no gate denial (so far)" if not q_den else "FAILS: > 2% allowed before the first search")}')
    # the pre-registered check is arm-level ("the arm's streams"): denials anywhere in the arm, <= 2% allowed overall
    share = tot[2] / tot[0] if tot[0] else 0.0
    print(f'ARM (all folders given): answers {tot[0]}, questions with a gate denial {tot[1]}, allowed archive reads before the '
          f'first search {tot[2]} ({share:.1%}) -> {"DELIVERED" if tot[1] and share <= 0.02 else "NOT DELIVERED"}')


if __name__ == '__main__':
    main()
