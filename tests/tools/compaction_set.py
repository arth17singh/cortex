#!/usr/bin/env python3
"""Compaction-survival test set from real Claude Code compactions (no model calls).

usage: compaction_set.py select   --projects ~/.claude/projects --out DIR [--n 24] [--min-lost 25000] [--seed 7]
                                  [--exclude SUBSTR ...]
       compaction_set.py build    --out DIR                     (per event: summary, lost text, history, test project)

A compaction replaces the conversation so far with a summary. The test asks, right after a real compaction, about
things the summary dropped, and compares an agent that has only the summary (Claude Code today) with one that also
has CORTEX memory or the raw archive, both built only from history BEFORE the compaction (nothing from after leaks).

select: finds every compaction (a user message with isCompactSummary) in each project folder, measures the summary and
        the readable text it replaced (since the previous compaction), keeps events that replaced >= --min-lost chars,
        and draws a stratified sample (round-robin over projects, spread over each chat) -> DIR/events.json.
build:  for each event writes DIR/<eid>/
          summary.md       the summary text exactly as the model saw it after the compaction
          lost.txt         readable text of the replaced segment, [L<n> ...] blocks (what the question writer reads)
          history/         the project's transcripts as they stood at the compaction: chats that started earlier, and
                           the compacted chat cut just before its compact boundary
          project/         a CORTEX test project over history/ (archive + index; make_corpus.py)
"""
import argparse, json, random, re, shutil, subprocess, sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / 'skills' / 'cortex' / 'scripts'
sys.path.insert(0, str(SCRIPTS))


def text_of(msg):
    c = (msg.get('message') or {}).get('content')
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return ''


def events_in(path):
    """[(summary line index, boundary line index, timestamp, summary text, replaced chars, prev summary index)]"""
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    out, prev, readable = [], 0, 0
    for i, l in enumerate(lines):
        if '"isCompactSummary":true' not in l:
            continue
        try:
            o = json.loads(l)
        except ValueError:
            continue
        b = i
        for j in range(i - 1, max(prev, i - 6) - 1, -1):          # the compact_boundary marker sits just before
            if '"compact_boundary"' in lines[j]:
                b = j
                break
        lost = 0
        for ll in lines[prev:b]:
            try:
                m = json.loads(ll)
            except ValueError:
                continue
            if m.get('type') in ('user', 'assistant') and not m.get('isCompactSummary'):
                lost += len(text_of(m))
        out.append((i, b, o.get('timestamp') or '', text_of(o), lost, prev))
        prev = i
    return out


def first_ts(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        for l in f:
            m = re.search(r'"timestamp":"([^"]+)"', l)
            if m:
                return m.group(1)
    return ''


def select(a):
    rows = []
    for d in sorted(Path(a.projects).expanduser().iterdir()):
        if not d.is_dir() or any(x in d.name for x in a.exclude):
            continue
        for f in sorted(d.glob('*.jsonl')):
            for k, (si, b, ts, summ, lost, prev) in enumerate(events_in(f)):
                if lost >= a.min_lost and summ.strip():
                    rows.append({'project': d.name, 'chat': f.stem, 'transcript': str(f), 'summary_line': si,
                                 'boundary_line': b, 'prev_summary_line': prev, 'timestamp': ts, 'k': k,
                                 'summary_chars': len(summ), 'lost_chars': lost})
    by = defaultdict(list)
    for r in rows:
        by[r['project']].append(r)
    rnd = random.Random(a.seed)
    for p in by:                                    # spread picks over each chat's life: shuffle within thirds
        L = by[p]
        thirds = [L[i::3] for i in range(3)]
        for t in thirds:
            rnd.shuffle(t)
        by[p] = [x for trip in zip(*[t + [None] * (len(L)) for t in thirds]) for x in trip if x][:len(L)]
    pick, projects = [], sorted(by, key=lambda p: -len(by[p]))
    while len(pick) < a.n and any(by.values()):
        for p in projects:
            if by[p] and len(pick) < a.n:
                pick.append(by[p].pop(0))
    for i, r in enumerate(sorted(pick, key=lambda r: (r['project'], r['chat'], r['boundary_line']))):
        r['eid'] = f'C{i + 1:02d}'
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'events.json').write_text(json.dumps(sorted(pick, key=lambda r: r['eid']), indent=1))
    print(f'{len(rows)} events with >= {a.min_lost} chars replaced in {len(by)} projects; picked {len(pick)}:')
    for r in sorted(pick, key=lambda r: r['eid']):
        print(f"  {r['eid']} {r['project'][-40:]:40} {r['chat'][:8]} L{r['boundary_line']} lost {r['lost_chars']:>7} "
              f"summary {r['summary_chars']:>6}")


def build(a):
    import cortex_archive as A  # noqa: F401  (import check only; archiving runs through make_corpus)
    out = Path(a.out)
    events = json.loads((out / 'events.json').read_text())
    for e in events:
        d = out / e['eid']
        if (d / 'project' / 'memory' / '.cache' / 'index.sqlite').exists() and not a.force:
            print(e['eid'], 'exists')
            continue
        if d.exists():
            shutil.rmtree(d)
        (d / 'history').mkdir(parents=True)
        src = Path(e['transcript'])
        lines = open(src, encoding='utf-8', errors='replace').read().split('\n')
        summ = json.loads(lines[e['summary_line']])
        (d / 'summary.md').write_text(text_of(summ), encoding='utf-8')
        # the compacted chat as it stood at the boundary (whole lines, nothing after)
        (d / 'history' / src.name).write_text('\n'.join(lines[:e['boundary_line']]) + '\n', encoding='utf-8')
        cut = e['timestamp']
        for f in sorted(src.parent.glob('*.jsonl')):
            if f != src and first_ts(f) and cut and first_ts(f) < cut:
                kept = []
                for l in open(f, encoding='utf-8', errors='replace'):
                    m = re.search(r'"timestamp":"([^"]+)"', l)
                    if m and m.group(1) >= cut:
                        break
                    kept.append(l.rstrip('\n'))
                (d / 'history' / f.name).write_text('\n'.join(kept) + '\n', encoding='utf-8')
        r = subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'make_corpus.py'), str(d / 'project'),
                            str(d / 'history'), f"{e['project'].split('-')[-1]} (compaction test {e['eid']})"],
                           capture_output=True, text=True)
        arch = d / 'project' / 'memory' / 'chats' / f"{src.stem[:8]}.txt"
        lost = []
        if arch.exists():
            for blk in re.split(r'\n(?=\[L\d+ )', arch.read_text(encoding='utf-8', errors='replace')):
                m = re.match(r'\[L(\d+) ', blk)
                if m and e['prev_summary_line'] < int(m.group(1)) <= e['boundary_line']:
                    lost.append(blk)
        (d / 'lost.txt').write_text('\n'.join(lost), encoding='utf-8')
        n_hist = len(list((d / 'history').glob('*.jsonl')))
        print(f"{e['eid']}: history {n_hist} chats, lost text {sum(map(len, lost))} chars in {len(lost)} blocks; "
              f"{r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['select', 'build'])
    ap.add_argument('--projects', default='~/.claude/projects')
    ap.add_argument('--out', required=True)
    ap.add_argument('--n', type=int, default=24)
    ap.add_argument('--min-lost', type=int, default=25000)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--exclude', nargs='*', default=['cortex', 'scratchpad', 'private-var'])
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    select(a) if a.cmd == 'select' else build(a)


if __name__ == '__main__':
    main()
