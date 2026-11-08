#!/usr/bin/env python3
"""Freeze the transcripts behind the compaction DEV metric, so every variant and every judge label sees identical text.

usage: compaction_snapshot.py [--projects ~/.claude/projects] [--out tests/eval-data/compaction-dev/snapshot]
                              [--exclude-events tests/eval-data/compaction/events.json]

Copies every transcript that holds at least one real compaction NOT in the compaction test set (the test events stay
untouched) to <out>/<project dir>/<file>.jsonl and writes <out>/manifest.json (file, size, dev event lines, sha256).
Live transcripts keep growing while other sessions run; the snapshot is the frozen dev corpus. Output is git-ignored
(private chats).
"""
import argparse, glob, hashlib, json, os, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'tests' / 'tools'))
import compaction_set as C  # noqa: E402

SKIP = ('cortex', 'scratchpad', 'private-var')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projects', default='~/.claude/projects')
    ap.add_argument('--out', default=str(REPO / 'tests' / 'eval-data' / 'compaction-dev' / 'snapshot'))
    ap.add_argument('--exclude-events', default=str(REPO / 'tests' / 'eval-data' / 'compaction' / 'events.json'))
    a = ap.parse_args()
    used = {(e['chat'][:8], e['summary_line']) for e in json.load(open(a.exclude_events))}
    out = Path(a.out)
    if out.exists():
        sys.exit(f'{out} exists: a snapshot is frozen once; move it aside to make a new one')
    files, total = [], 0
    for d in sorted(glob.glob(os.path.expanduser(a.projects) + '/*/')):
        name = os.path.basename(d.rstrip('/'))
        if any(x in name for x in SKIP):
            continue
        for f in sorted(glob.glob(d + '*.jsonl')):
            evs = [e for e in C.events_in(f) if (os.path.basename(f)[:8], e[0]) not in used and e[3].strip()]
            if not evs:
                continue
            dst = out / name / os.path.basename(f)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            h = hashlib.sha256(dst.read_bytes()).hexdigest()
            size = dst.stat().st_size
            total += size
            files.append({'project': name, 'file': os.path.basename(f), 'bytes': size, 'sha256': h,
                          'dev_event_lines': [e[0] for e in evs]})
    (out / 'manifest.json').write_text(json.dumps({'files': files, 'bytes': total,
                                                   'dev_events': sum(len(x['dev_event_lines']) for x in files)},
                                                  indent=1))
    print(json.dumps({'files': len(files), 'dev_events': sum(len(x['dev_event_lines']) for x in files),
                      'mb': round(total / 1e6, 1)}))


if __name__ == '__main__':
    main()
