#!/usr/bin/env python3
"""#63 compaction: CORTEX repair pins vs a forced grep on the next prompt (judge-free, local, no API use;
pre-registered 2026-11-09 18:57 CST, ledger #63).

usage: compaction_greppush.py [--projects tests/eval-data/compaction-dev/snapshot]
                              [--gold tests/results/compaction-dev/judge/labels.jsonl] [--after 400] [--budget 4000] [--json OUT]

Per dev compaction with two-judge gold (needed = details both judges call lost from the summary and that the work
reused afterwards), the same character budget for every arm:
  pins          CORTEX's dropped-details block (cortex_compact.dropped + render, default ranking)
  grep-prompt   the next real user message's 6 rarest words that occur in the pre-compaction conversation, matched
                case-insensitively; matching raw lines ranked by distinct words matched, then newest first, 300 chars each
  grep-summary  the same with the summary's 6 rarest words (an agent re-reading around what the summary mentions)
  grep-both     prompt + summary words
  random        pins' candidates in random order (reference)
Score: share of needed details whose normalised value occurs in the block (one scorer for every arm).
"""
import argparse, glob, json, os, random, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
sys.path.insert(0, str(REPO / 'tests' / 'tools'))
import cortex_compact as K  # noqa: E402
import compaction_set as C  # noqa: E402
from lme_answers import boot  # noqa: E402

STOP = set(('the a an and or but if then else for to of in on at by with from into over under about after before again '
            'further once here there when where why how all any both each few more most other some such no nor not only '
            'own same so than too very can will just don should now this that these those is are was were be been being '
            'have has had having do does did doing would could might must shall may i me my we our you your he she it its '
            'they them their what which who whom please let lets ok okay yes continue go ahead also make sure want need use '
            'using used like get got thanks thank done next then sure good great fine right').split())
WORD = re.compile(r"[A-Za-z0-9_./-]{4,}")


def words(text):
    out = []
    for w in WORD.findall(text or ''):
        w = w.lower().strip('./-')
        if len(w) >= 4 and w not in STOP:
            out.append(w)
    return list(dict.fromkeys(out))


def grep_block(blocks, query_text, budget, k=6):
    """Raw pre-compaction lines matching the query's k rarest present words, ranked like a tidy grep pipeline."""
    L = [(line, i, l) for line, role, text in blocks for i, l in enumerate((text or '').split('\n')) if l.strip()]
    low = [l.lower() for _, _, l in L]
    cand = words(query_text)
    df = {w: sum(1 for x in low if w in x) for w in cand}
    chosen = sorted([w for w in cand if df[w] > 0], key=lambda w: (df[w], w))[:k]
    if not chosen:
        return '', chosen
    scored = [(sum(1 for w in chosen if w in x), line, i, l) for (line, i, l), x in zip(L, low)]
    scored = [t for t in scored if t[0]]
    scored.sort(key=lambda t: (-t[0], -t[1], -t[2]))
    out, used = [], 0
    for s, line, i, l in scored:
        piece = f'L{line}: {l.strip()[:300]}'
        if used + len(piece) + 1 > budget:
            continue
        out.append(piece)
        used += len(piece) + 1
    return '\n'.join(out), chosen


def next_prompt(lines, si, after):
    for l in lines[si + 1: si + 1 + after]:
        try:
            o = json.loads(l)
        except ValueError:
            continue
        if o.get('type') != 'user' or o.get('isCompactSummary') or o.get('isMeta'):
            continue
        t = K._text(o).strip()
        if not t or t.startswith('<command-') or 'local-command' in t or t.startswith('Caveat:'):
            continue
        return t
    return ''


def score(block, needed):
    b = K.norm(block)
    return sum(1 for n in needed if n and n in b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--projects', default=str(REPO / 'tests' / 'eval-data' / 'compaction-dev' / 'snapshot'))
    ap.add_argument('--gold', default=str(REPO / 'tests' / 'results' / 'compaction-dev' / 'judge' / 'labels.jsonl'))
    ap.add_argument('--exclude-events', default=str(REPO / 'tests' / 'eval-data' / 'compaction' / 'events.json'))
    ap.add_argument('--after', type=int, default=400)
    ap.add_argument('--budget', type=int, default=4000)
    ap.add_argument('--json')
    a = ap.parse_args()
    try:
        used = {(e['chat'][:8], e['summary_line']) for e in json.load(open(a.exclude_events))}
    except (OSError, ValueError):
        used = set()
    lost = lambda l: l in ('topic', 'absent')
    gold = {}
    for l in open(a.gold):
        r = json.loads(l)
        if r.get('haiku') in (None, 'error') or r.get('sonnet') in (None, 'error') or lost(r['haiku']) != lost(r['sonnet']):
            continue
        if lost(r['haiku']):
            gold.setdefault(r['event'], set()).add(r['n'])
    ARMS = ['pins', 'grep-prompt', 'grep-summary', 'grep-both', 'random']
    rows = []
    for d in sorted(glob.glob(os.path.expanduser(a.projects) + '/*/')):
        if any(x in os.path.basename(d.rstrip('/')) for x in ('cortex', 'scratchpad', 'private-var')):
            continue
        for f in glob.glob(d + '*.jsonl'):
            evs = C.events_in(f)
            if not evs:
                continue
            lines = open(f, encoding='utf-8', errors='replace').read().split('\n')
            for si, b, ts, summ, lostx, prev in evs:
                chat8 = os.path.basename(f)[:8]
                if (chat8, si) in used or not summ.strip():
                    continue
                needed = gold.get(f'{chat8}:{si}', set())
                if not needed:
                    continue
                blocks, s = K.from_transcript(f, upto=si)
                items = K.dropped(blocks, s)
                prompt = next_prompt(lines, si, a.after)
                gp, wp = grep_block(blocks, prompt, a.budget)
                gs, ws = grep_block(blocks, s, a.budget)
                gb, wb = grep_block(blocks, prompt + '\n' + ' '.join(ws), a.budget)
                rnd = list(items)
                random.Random(si).shuffle(rnd)
                out = {'pins': K.render(items, chat8, a.budget), 'grep-prompt': gp, 'grep-summary': gs, 'grep-both': gb,
                       'random': K.render(rnd, chat8, a.budget)}
                rows.append({'event': f'{chat8}:{si}', 'needed': len(needed), 'prompt_words': wp, 'prompt_chars': len(prompt),
                             **{arm: score(out[arm], needed) for arm in ARMS},
                             **{f'{arm}_chars': len(out[arm]) for arm in ARMS}})
    if not rows:
        print('no events'); return
    tot = sum(r['needed'] for r in rows)
    res = {'events': len(rows), 'needed_total': tot, 'pooled': {}, 'paired': {}, 'no_prompt_keyword': sum(1 for r in rows if not r['prompt_words'])}
    print(f"#63: {len(rows)} dev compactions with gold, {tot} needed-and-lost details; budget {a.budget}; "
          f"next prompt had no usable keyword in {res['no_prompt_keyword']} events")
    for arm in ARMS:
        hit = sum(r[arm] for r in rows)
        per = sum(r[arm] / r['needed'] for r in rows) / len(rows)
        chars = sum(r[f'{arm}_chars'] for r in rows) / len(rows)
        res['pooled'][arm] = {'hits': hit, 'recall': round(hit / tot, 3), 'per_event': round(per, 3), 'chars_mean': int(chars)}
        print(f"  {arm:13} recall {hit:3}/{tot} = {hit / tot:.3f} (per event {per:.3f}) | block {chars:,.0f} chars")
    for other in ('grep-prompt', 'grep-summary', 'grep-both', 'random'):
        d = [r['pins'] / r['needed'] - r[other] / r['needed'] for r in rows]
        e, lo, hi = boot(d)
        reading = ('pins recover MORE' if lo > 0 else f'{other} recovers MORE' if hi < 0 else 'no difference')
        res['paired'][other] = {'diff': [round(e, 3), round(lo, 3), round(hi, 3)], 'reading': reading}
        print(f"  pins - {other:13} per-event recall {e:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {reading}")
    res['rows'] = rows
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
