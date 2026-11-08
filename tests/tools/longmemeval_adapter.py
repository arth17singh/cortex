#!/usr/bin/env python3
"""LongMemEval-S -> CORTEX test projects (stdlib only; no model calls, no transcripts, cortex_archive is NOT used).

usage: python3 -I longmemeval_adapter.py [--raw FILE] [--out DIR] [--limit N] [--workers 8] [--no-index]

Per question: <out>/projects/<question_id>/ with CLAUDE.md, memory/INDEX.md, memory/LEDGER.md,
memory/chats/<id8>.txt (one archive file per haystack session; NOT shared between projects: every haystack\nre-dates its sessions, so identical sessions differ in their date tags) and the
search index (cortex_index.update). Archive block: `[L<n> <YYYY-MM-DD HH:MM> USER|ASSISTANT] <text>` with n = turn
number 1..N in the session, blocks separated by a blank line. Also writes <out>/questions.json (our schema; refs are
the has_answer turns as "<chat8>:L<n>-L<n>"). The raw file is untrusted data: it is only parsed as JSON.
"""
import argparse, hashlib, json, os, re, shutil, sys, time
from multiprocessing import Pool
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
DEF_OUT = REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval'
HEADER = ('# CORTEX chat archive · chat {chat} · redacted readable text; each block starts [L<n> date ROLE], '
          'n = line in the original transcript · script-owned, do not edit\n\n')


def iso_date(s):
    m = re.match(r'(\d{4})/(\d\d)/(\d\d)\s+\(\w+\)\s+(\d\d:\d\d)', s)
    return f'{m.group(1)}-{m.group(2)}-{m.group(3)} {m.group(4)}' if m else s


def session_text(chat, date, turns):
    blocks = []
    for n, t in enumerate(turns, 1):
        role = 'USER' if t.get('role') == 'user' else 'ASSISTANT'
        body = (t.get('content') or '').rstrip()
        blocks.append(f'[L{n} {date} {role}] {body}\n')
    return HEADER.format(chat=chat) + '\n'.join(blocks) + '\n'


def assign_ids(session_ids):
    ids, used = {}, {}
    for sid in sorted(session_ids):
        h = hashlib.sha1(sid.encode()).hexdigest()
        k = 0
        while h[k:k + 8] in used:             # collision: slide the window (deterministic)
            k += 1
        ids[sid] = h[k:k + 8]
        used[ids[sid]] = sid
    return ids


def write_project(out, qid, items, title):
    """items: [(chat8, n_turns, text)]. Writes the project skeleton and the archive files (fresh)."""
    p = out / 'projects' / qid
    if (p / '.built').exists():
        return p, False
    if p.exists():
        shutil.rmtree(p)
    (p / 'memory' / 'chats').mkdir(parents=True)
    (p / 'CLAUDE.md').write_text(f'# {title}\n\n<!-- CORTEX:BEGIN v5 -->\n<!-- CORTEX:END -->\n', encoding='utf-8')
    (p / 'memory' / 'INDEX.md').write_text(
        '# Project memory: index\nLast updated: 2026-11-07 · Recording: auto · TZ: UTC\n\n## Where we are\n'
        '- No curated notes for this project: memory is the chat archive.\n', encoding='utf-8')
    # no .gitignore in memory/chats/: Claude Code's grep honours it and would hide the archive (fixed 2026-11-08)
    table = ['| `%s` | - | mined | mined 1-%d | - | test corpus |' % (c, n) for c, n, _ in items]
    (p / 'memory' / 'LEDGER.md').write_text(
        '# CORTEX ledger: what has been tracked\n\n| Chat | Dates (local) | State | Ranges | Session logs | Notes |\n'
        '|---|---|---|---|---|---|\n' + '\n'.join(table) + '\n', encoding='utf-8')
    for c, _, txt in items:
        (p / 'memory' / 'chats' / f'{c}.txt').write_text(txt, encoding='utf-8')
    return p, True


def index_project(p):
    p = Path(p)
    if not (p / '.built').exists():
        import cortex_index
        cortex_index.update(p)
        (p / '.built').write_text('ok')
    return p.name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw', default=str(DEF_OUT / 'raw' / 'longmemeval_s_cleaned.json'))
    ap.add_argument('--out', default=str(DEF_OUT))
    ap.add_argument('--limit', type=int)
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--no-index', action='store_true')
    a = ap.parse_args()
    out = Path(a.out)
    data = json.load(open(a.raw, encoding='utf-8'))
    if a.limit:
        data = data[:a.limit]
    ids = assign_ids({s for q in data for s in q['haystack_session_ids']})
    seen, todo, questions, nturns, dup_skipped = {}, [], [], 0, set()
    dup_skipped = 0
    for q in data:
        items = []
        done_here = set()
        for sid, date, turns in zip(q['haystack_session_ids'], q['haystack_dates'], q['haystack_sessions']):
            if sid in done_here:                 # 13 haystacks list an identical session twice: keep the first
                dup_skipped += 1
                continue
            done_here.add(sid)
            c = ids[sid]
            txt = session_text(c, iso_date(date), turns)
            seen.setdefault(c, sid)
            nturns += len(turns)
            items.append((c, len(turns), txt))
        refs, got = [], set()
        for sid, turns in zip(q['haystack_session_ids'], q['haystack_sessions']):
            if sid not in got:
                got.add(sid)
                refs += [f'{ids[sid]}:L{n}-L{n}' for n, t in enumerate(turns, 1) if t.get('has_answer')]
        qid = q['question_id']
        questions.append({'id': qid, 'corpus': 'longmemeval-s', 'category': q['question_type'],
                          'group': 'abstention' if qid.endswith('_abs') else 'semantic', 'question': q['question'],
                          'question_date': q['question_date'], 'expected': q['answer'],
                          'expected_facts': [q['answer']], 'refs': refs,
                          'answer_session_ids': [ids.get(s, s) for s in q['answer_session_ids']]})
        p, fresh = write_project(out, qid, items, f'LongMemEval-S {qid}')
        if fresh:
            todo.append(p)
    (out / 'questions.json').write_text(json.dumps(questions, indent=1, ensure_ascii=False), encoding='utf-8')
    (out / 'session_ids.json').write_text(json.dumps(ids), encoding='utf-8')
    print(f'{len(questions)} questions, {len(seen)} unique sessions, {nturns} session occurrences (turns), {dup_skipped} duplicate haystack entries skipped', flush=True)
    t0 = time.time()
    if a.no_index:
        todo = []
    with Pool(a.workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(index_project, todo), 1):
            if i % 25 == 0:
                print(f'{i}/{len(todo)} projects indexed ({time.time() - t0:.0f}s)', flush=True)
    print(f'done in {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
