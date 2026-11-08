#!/usr/bin/env python3
"""Build query-association keys for idea ledger #22 (offline, label feedback), plus a placebo.

usage: build_qa_keys.py [--name qa] [--placebo placebo]

For each development project whose questions share one archive (D-shop, D-hack, and the D-bb family: semantic,
literal and graph sets on one project), questions are split deterministically by sha1(id): even = LEARN, odd = EVAL.
For every LEARN question with cited evidence, its text plus the alternatives its agent wrote in round 2 becomes a key
for each archive passage covering a cited line (the feedback a memory would get when an answer used that passage).
The placebo attaches the same key texts to random passages of the same project (seed 1), to separate "a matching
question was answered here before" from "the index got more text". EVAL questions are never used for keys; the
referee scores them with ABLATE_SPLIT=eval. LongMemEval is excluded (one project per question: nothing to reuse).
"""
import argparse, hashlib, json, random, sqlite3, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
sys.path.insert(0, str(REPO / 'tests' / 'tools'))
import cortex_keys as KEYS  # noqa: E402
import ablate as A  # noqa: E402
from eval_retrieval import parse_ref  # noqa: E402


def learn(qid):
    return int(hashlib.sha1(qid.encode()).hexdigest(), 16) % 2 == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', default='qa')
    ap.add_argument('--placebo', default='placebo')
    a = ap.parse_args()
    by_root = {}
    for name, root, qfile, alt_dirs in A.dev_sets():
        if root is None or not qfile.exists():
            continue
        alts = A.logged_alts(alt_dirs)
        for q in json.load(open(qfile)):
            if q.get('refs') and learn(q['id']):
                by_root.setdefault(str(root), []).append((q, alts.get(q['id'], []), name))
    report = {}
    for root, qs in by_root.items():
        conn = sqlite3.connect(Path(root) / 'memory' / '.cache' / 'index.sqlite')
        chat_docs = [d for (d,) in conn.execute("SELECT did FROM docs WHERE kind = 'chat'")]
        pairs = []
        for q, alts, _ in qs:
            text = ' '.join([q['question'], *alts])
            for r in q['refs']:
                p = parse_ref(r)
                if not p:
                    continue
                chat, lo, hi = p
                for (d,) in conn.execute("SELECT did FROM docs WHERE kind = 'chat' AND src = ? AND la <= ? AND lb >= ?",
                                         (f'memory/chats/{chat}.txt', hi, lo)):
                    pairs.append((text, d))
        conn.close()
        rnd = random.Random(1)
        placebo = [(t, rnd.choice(chat_docs)) for t, _ in pairs]
        n1 = KEYS.build(root, a.name, pairs, reset=True)
        n2 = KEYS.build(root, a.placebo, placebo, reset=True)
        report[Path(root).parent.name + '/' + Path(root).name] = {'learn_questions': len(qs), 'keys': n1, 'placebo_keys': n2}
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
