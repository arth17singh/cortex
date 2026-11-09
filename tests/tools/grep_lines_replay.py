#!/usr/bin/env python3
"""#57 lines-view replay (descriptive, local, no API use): what C1's lines view would have shown on the recorded
memory_grep calls of the #49 CORTEX arms, against the default view, grouped by the #56 class of each call.

usage: grep_lines_replay.py [--sets D-shop,D-hack,LME-dev] [--json OUT]

Pre-registered 2026-11-09 07:49 CST (ledger #57). The default view is regenerated with the current code and checked
against the recorded output on uncapped calls. Use: a lines-view answer arm is worth pre-registering only if the lines
view keeps >= 90% of the new units of the #56 "new" calls while cutting the characters of the "miss" calls by >= 50%.
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
import cortex_tools as TNOW  # noqa: E402  current code: default view and C1's lines view
sys.path.insert(0, str(HERE))
import grep_diag as G  # noqa: E402  (its cortex_tools import resolves to the module loaded above)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sets', default='D-shop,D-hack,LME-dev')
    ap.add_argument('--json')
    a = ap.parse_args()
    agg = defaultdict(lambda: defaultdict(float))
    ident = [0, 0]
    for s in a.sets.split(','):
        Q = G.questions(s)
        for cond in ('free', 'cap24000'):
            for v in ('cand', 'gc-cand'):
                for d in G.P.dirs_for(s, v, cond, G.LME_RUNS):
                    for st in sorted(d.glob('*.stream.jsonl')) if d.is_dir() else []:
                        qid = st.name[:-len('.stream.jsonl')]
                        q = Q.get(qid)
                        if not q:
                            continue
                        arch = G.ARCH.get(s) or (G.P.REPO / 'tests/eval-data/public/longmemeval/projects' / qid)
                        try:
                            us, raw = G.evidence(arch, q.get('refs', []))
                        except (OSError, ValueError):
                            continue
                        if not us:
                            continue
                        seen, root = set(), G.arm_root(s, v, cond, qid)
                        for name, inp, text in G.calls(st):
                            if name == 'mcp__cortex__memory_grep':
                                c = G.classify(inp, text, us, raw, seen, root)
                                pat = str(inp.get('pattern') or '').strip()
                                if c != 'count' and pat:
                                    ctx = inp.get('context')
                                    ctx = max(0, min(40, int(ctx if ctx is not None else 8)))
                                    outs = {'default': TNOW.grep_archive(root, pat, ctx, chat=inp.get('chat')),
                                            'lines': TNOW.grep_archive(root, pat, ctx, chat=inp.get('chat'), lines_view=True)}
                                    if G.MARK not in text:
                                        ident[1] += 1
                                        ident[0] += outs['default'].strip() == text.strip()
                                    r = agg[c]
                                    r['calls'] += 1
                                    for tag, out in outs.items():
                                        hay = G.EV.norm(out)
                                        shown = [u for u in us if G.EV.seen(u, hay)]
                                        r[f'{tag}_chars'] += len(out)
                                        r[f'{tag}_shown'] += len(shown)
                                        r[f'{tag}_new'] += sum(1 for u in shown if u not in seen)
                            hay = G.EV.norm(text)
                            seen.update(u for u in us if G.EV.seen(u, hay))
    print(f'default view regenerated vs recorded (uncapped calls): {ident[0]} of {ident[1]} identical')
    res = {'identical_default': ident}
    for c in ('new', 'verify', 'matched-cut', 'matched-dropped', 'miss'):
        r = agg.get(c)
        if not r:
            continue
        keep = r['lines_new'] / r['default_new'] if r['default_new'] else None
        cut = 1 - r['lines_chars'] / r['default_chars'] if r['default_chars'] else None
        res[c] = {k: int(x) for k, x in r.items()} | {'new_kept': keep, 'chars_cut': cut}
        print(f"{c:16} calls {int(r['calls']):4} | chars default {int(r['default_chars']):9,} lines {int(r['lines_chars']):9,} "
              f"(cut {cut:.0%}) | new units default {int(r['default_new']):4} lines {int(r['lines_new']):4}"
              + (f' (kept {keep:.0%})' if keep is not None else '') +
              f" | units shown default {int(r['default_shown'])} lines {int(r['lines_shown'])}")
    n, m = res.get('new', {}), res.get('miss', {})
    ok = (n.get('new_kept') or 0) >= 0.90 and (m.get('chars_cut') or 0) >= 0.50
    print(f"rule: keep >= 90% of the 'new' calls' new units ({(n.get('new_kept') or 0):.0%}) and cut >= 50% of the 'miss' calls' "
          f"characters ({(m.get('chars_cut') or 0):.0%}) -> {'an answer arm is worth pre-registering' if ok else 'not worth an answer arm'}")
    res['worth_answer_arm'] = ok
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
