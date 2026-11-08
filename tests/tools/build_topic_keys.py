#!/usr/bin/env python3
"""Chat-topic keys (idea ledger #28): each archive passage gets its chat's opening user turn (first 400 chars) as a key;
a placebo gives each chat's passages a random other chat's topic (seed 1). Deterministic, no model calls.
usage: build_topic_keys.py   (dev archives: D-shop, D-hack, D-bb family, and every LongMemEval dev100 project)
"""
import json, random, re, sqlite3, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts')); sys.path.insert(0, str(REPO / 'tests' / 'tools'))
import cortex_keys as KEYS  # noqa: E402
import ablate as A  # noqa: E402


def opening(chat_file):
    for block in re.split(r'\n(?=\[L\d+ )', chat_file.read_text(encoding='utf-8', errors='replace')):
        if re.match(r'\[L\d+ \S+(?: \d\d:\d\d)? USER\]', block):
            return ' '.join(re.sub(r'^\[L\d+[^\]]*\]', '', block).split())[:400]
    return ''


def build(root):
    root = Path(root)
    conn = sqlite3.connect(f'file:{root / "memory" / ".cache" / "index.sqlite"}?mode=ro', uri=True)
    docs = conn.execute("SELECT did, chat FROM docs WHERE kind = 'chat'").fetchall()
    conn.close()
    topics = {}
    for f in (root / 'memory' / 'chats').glob('*.txt'):
        topics[f.stem] = opening(f)
    chats = sorted(c for c in topics if topics[c])
    rnd = random.Random(1)
    swap = dict(zip(chats, rnd.sample(chats, len(chats))))
    pairs = [(topics.get(c, ''), d) for d, c in docs if topics.get(c)]
    placebo = [(topics[swap[c]], d) for d, c in docs if c in swap]
    return KEYS.build(root, 'topic', pairs, reset=True), KEYS.build(root, 'topic-placebo', placebo, reset=True)


if __name__ == '__main__':
    roots = list(dict.fromkeys(r for _, r, _, _ in A.dev_sets() if r is not None))
    roots += [REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval' / 'projects' / q['id']
              for q in json.load(open(REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval' / 'questions-dev100.json'))]
    tot = [0, 0]
    for r in roots:
        a, b = build(r)
        tot[0] += a; tot[1] += b
    print(json.dumps({'projects': len(roots), 'keys': tot[0], 'placebo': tot[1]}))
