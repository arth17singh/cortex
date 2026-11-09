#!/usr/bin/env python3
"""#56 why memory_grep calls add no evidence (descriptive diagnostic, local replay, no API use).

usage: grep_diag.py [--sets D-shop,D-hack,LME-dev] [--json OUT]

Pre-registered 2026-11-09 07:45 CST (ledger #56). Every recorded memory_grep call of the #49 CORTEX arms (C-cand,
G+C-cand; free and 24k) is put in the first class that applies:
  count     count mode (counts only, no text)
  new       the output shows >= 1 evidence unit not seen in an earlier tool result of the question
  verify    the output shows evidence units, all seen before
  matched   no unit in the output, but the call's pattern matches >= 1 raw evidence line within its scope (chat filter)
            -> cut:     the uncapped default output (regenerated with the arms' code) shows it: the context cap cut it
            -> dropped: memory_grep's own window budget / newest-first order left it out
  miss      the pattern matches no evidence line
Evidence units as in #53 (evidence_seen.units: lines >= 25 normalised characters of the cited blocks, first 40).
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evidence_seen as EV  # noqa: E402
import p47_report as P  # noqa: E402
from repeat_replay import LME_RUNS  # noqa: E402
from tool_density import ARCH, questions  # noqa: E402

SNAP = Path.home() / 'Developer' / 'cortex-arms-p47' / '_skill' / 'scripts'   # the #49 arms' code (LME snapshots identical)
sys.path.insert(0, str(SNAP))
import cortex_tools as T  # noqa: E402

MARK = '[output cut here: the tool-output budget for this question is used up]'
ARMDIR = {'cand': 'cortex-hybrid', 'gc-cand': 'grep-cortex'}
CLASSES = ['count', 'new', 'verify', 'matched-cut', 'matched-dropped', 'miss']


def rx_of(p):
    try:
        return re.compile(p, re.I)
    except re.error:
        return re.compile(re.escape(p), re.I)


def arm_root(s, v, cond, qid):
    name = f'{ARMDIR[v]}-iso-{v}-{cond}'
    if s == 'LME-dev':
        return Path.home() / 'Developer' / 'cortex-arms-p47-lme' / 'arms' / qid / 'lme' / name
    return Path.home() / 'Developer' / 'cortex-arms-p47' / P.CORPUS[s] / name


def calls(stream):
    """[(tool name, input, result text)] in order."""
    names, inputs, out = {}, {}, []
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
                names[b.get('id')], inputs[b.get('id')] = b.get('name', ''), b.get('input') or {}
            elif b.get('type') == 'tool_result':
                c = b.get('content')
                text = c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c or [] if isinstance(x, dict))
                out.append((names.get(b.get('tool_use_id'), ''), inputs.get(b.get('tool_use_id'), {}), text))
    return out


def evidence(archive, refs):
    """units (as EV.units) and, per unit, the chats and raw lines it comes from."""
    us = EV.units(archive, refs)
    raw = defaultdict(list)
    for r in refs:
        p = EV.parse_ref(r)
        if not p:
            continue
        chat, a, b = p
        for n, text in EV.blocks(archive, chat):
            if a <= n <= b:
                for line in text.split('\n'):
                    t = EV.norm(line)
                    if t in us:
                        raw[t].append((chat, line))
    return us, raw


def classify(inp, text, us, raw, seen, root):
    head = text.split('\n', 1)[0]
    if '(count mode)' in head:
        return 'count'
    hay = EV.norm(text)
    shown = [u for u in us if EV.seen(u, hay)]
    if any(u not in seen for u in shown):
        return 'new'
    if shown:
        return 'verify'
    pat = str(inp.get('pattern') or '').strip()
    if not pat:
        return 'miss'
    rx, chat = rx_of(pat), str(inp.get('chat') or '').strip()[:8]
    hit = [u for u in us if any((not chat or c.startswith(chat)) and rx.search(line) for c, line in raw[u])]
    if not hit:
        return 'miss'
    ctx = inp.get('context')
    try:
        regen = T.grep_archive(root, pat, max(0, min(40, int(ctx if ctx is not None else 8))), chat=inp.get('chat'),
                               count=bool(inp.get('count')))
    except Exception:                                   # noqa: BLE001 (a replay failure is reported as dropped)
        regen = ''
    return 'matched-cut' if any(EV.seen(u, EV.norm(regen)) for u in hit) else 'matched-dropped'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sets', default='D-shop,D-hack,LME-dev')
    ap.add_argument('--json')
    a = ap.parse_args()
    res, pooled = {}, defaultdict(lambda: [0, 0])
    for s in a.sets.split(','):
        Q = questions(s)
        for cond in ('free', 'cap24000'):
            for v in ('cand', 'gc-cand'):
                agg = defaultdict(lambda: [0, 0])          # class -> calls, characters
                capped = 0
                for d in P.dirs_for(s, v, cond, LME_RUNS):
                    for st in sorted(d.glob('*.stream.jsonl')) if d.is_dir() else []:
                        qid = st.name[:-len('.stream.jsonl')]
                        q = Q.get(qid)
                        if not q:
                            continue
                        arch = ARCH.get(s) or (P.REPO / 'tests/eval-data/public/longmemeval/projects' / qid)
                        try:
                            us, raw = evidence(arch, q.get('refs', []))
                        except (OSError, ValueError):
                            continue
                        if not us:
                            continue
                        seen = set()
                        for name, inp, text in calls(st):
                            if name == 'mcp__cortex__memory_grep':
                                c = classify(inp, text, us, raw, seen, arm_root(s, v, cond, qid))
                                agg[c][0] += 1
                                agg[c][1] += len(text)
                                capped += MARK in text
                            hay = EV.norm(text)
                            seen.update(u for u in us if EV.seen(u, hay))
                n = sum(x[0] for x in agg.values())
                ch = sum(x[1] for x in agg.values())
                if not n:
                    continue
                row = {'calls': n, 'chars': ch, 'capped_outputs': capped,
                       **{k: {'calls': agg[k][0], 'share_calls': round(agg[k][0] / n, 3), 'share_chars': round(agg[k][1] / ch, 3) if ch else None}
                          for k in CLASSES}}
                res[f'{s} {cond} {v}'] = row
                for k in CLASSES:
                    pooled[k][0] += agg[k][0]
                    pooled[k][1] += agg[k][1]
                print(f"{s:7} {cond:8} {v:8} calls {n:4} | " + ' | '.join(f"{k} {agg[k][0]} ({agg[k][0] / n:.0%})" for k in CLASSES) +
                      f" | capped outputs {capped}")
    n = sum(x[0] for x in pooled.values())
    ch = sum(x[1] for x in pooled.values())
    noncount = n - pooled['count'][0]
    matched = pooled['matched-cut'][0] + pooled['matched-dropped'][0]
    res['POOLED'] = {'calls': n, 'chars': ch, **{k: {'calls': pooled[k][0], 'share_calls': round(pooled[k][0] / n, 3) if n else None,
                                                      'share_chars': round(pooled[k][1] / ch, 3) if ch else None} for k in CLASSES},
                     'matched_share_of_noncount_calls': round(matched / noncount, 3) if noncount else None}
    print('POOLED calls', n, '| ' + ' | '.join(f"{k} {pooled[k][0]} ({pooled[k][0] / n:.0%} of calls, {pooled[k][1] / ch:.0%} of chars)" for k in CLASSES))
    print(f'class 4 (matched but not shown) = {matched} of {noncount} non-count calls ({matched / noncount:.1%}); '
          f'threshold for #56b: >= 15%')
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
