#!/usr/bin/env python3
"""Dev metric for loss-aware compaction memory, judge-free: "needed-and-lost recall".

usage: compaction_needed.py [--projects tests/eval-data/compaction-dev/snapshot (frozen; or ~/.claude/projects)] [--exclude-events tests/eval-data/compaction/events.json]
                            [--after 120] [--budget 3000] [--variant ranked|recency|random]

For every real compaction NOT in the test set: needed = specifics (cortex_compact.specifics) that occur in the first
--after transcript lines after the compaction AND in the conversation since the previous compaction, but NOT in the
summary — details the work needed afterwards that the summary dropped. Score = share of needed specifics present in
the dropped-details block at --budget characters. Baselines: recency-only and random order of the same candidates.
"""
import argparse, glob, json, os, random, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
sys.path.insert(0, str(REPO / 'tests' / 'tools'))
import cortex_compact as K  # noqa: E402
import compaction_set as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projects', default='~/.claude/projects')
    ap.add_argument('--exclude-events', default=str(REPO / 'tests' / 'eval-data' / 'compaction' / 'events.json'))
    ap.add_argument('--after', type=int, default=120)
    ap.add_argument('--budget', type=int, default=3000)
    ap.add_argument('--variant', default='ranked')
    ap.add_argument('--gold', help='judge labels (compaction_judge.py labels.jsonl): needed = reused details BOTH judges call lost')
    a = ap.parse_args()
    used = {(e['chat'][:8], e['summary_line']) for e in json.load(open(a.exclude_events))}
    gold = None
    if a.gold:
        lost = lambda l: l in ('topic', 'absent')
        gold = {}
        for l in open(a.gold):
            r = json.loads(l)
            if r.get('haiku') in (None, 'error') or r.get('sonnet') in (None, 'error') or lost(r['haiku']) != lost(r['sonnet']):
                continue
            if lost(r['haiku']):
                gold.setdefault(r['event'], set()).add(r['n'])
    rows = []
    for d in sorted(glob.glob(os.path.expanduser(a.projects) + '/*/')):
        if any(x in os.path.basename(d.rstrip('/')) for x in ('cortex', 'scratchpad', 'private-var')):
            continue
        for f in glob.glob(d + '*.jsonl'):
            evs = C.events_in(f)
            if not evs:
                continue
            lines = open(f, encoding='utf-8', errors='replace').read().split('\n')
            for si, b, ts, summ, lost, prev in evs:
                if (os.path.basename(f)[:8], si) in used or not summ.strip():
                    continue
                blocks, s = K.from_transcript(f, upto=si)
                post = []
                for l in lines[si + 1: si + 1 + a.after]:
                    try:
                        o = json.loads(l)
                    except ValueError:
                        continue
                    if o.get('type') in ('user', 'assistant') and not o.get('isCompactSummary'):
                        post.append(K._text(o))
                post_n = {n for _, _, n, _ in K.specifics('\n'.join(post))}
                items = K.dropped(blocks, s)
                cand = {it['value'] and K.norm(it['value']) for it in items}
                needed = gold.get(f'{os.path.basename(f)[:8]}:{si}', set()) if gold is not None else post_n & cand
                if not needed:
                    continue
                if a.variant == 'recency':
                    items.sort(key=lambda x: -x['pos'])
                elif a.variant == 'random':
                    random.Random(si).shuffle(items)
                block = K.render(items, os.path.basename(f)[:8], a.budget)
                shown = {K.norm(it['value']) for it in items if f'`{it["value"][:80]}`' in block}
                rows.append((len(needed), len(needed & shown), len(items), len(block)))
    if not rows:
        print(json.dumps({'events': 0}))
        return
    rec = sum(h for _, h, _, _ in rows) / sum(n for n, _, _, _ in rows)
    per_event = sum(h / n for n, h, _, _ in rows) / len(rows)
    print(json.dumps({'variant': a.variant, 'budget': a.budget, 'events': len(rows),
                      'needed_total': sum(n for n, _, _, _ in rows), 'recall_pooled': round(rec, 3),
                      'recall_per_event': round(per_event, 3),
                      'candidates_mean': int(sum(c for _, _, c, _ in rows) / len(rows)),
                      'block_chars_mean': int(sum(x for *_, x in rows) / len(rows))}))


if __name__ == '__main__':
    main()
