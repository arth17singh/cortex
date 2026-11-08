#!/usr/bin/env python3
"""What do real Claude Code compaction summaries drop? Aggregate-only, no model calls, stdlib only.

usage: python3 -I compaction_loss.py tests/eval-data/compaction

Reads, for each event dir C*/ built by tests/tools/compaction_set.py:
  lost.txt    readable text of the replaced segment, [L<n> <date> <time> <ROLE> ...] blocks
  summary.md  the compaction summary exactly as the model saw it
Never reads the question files (questions*.json) and prints aggregates only (no corpus text).

"Specifics" = numbers (decimals, versions, >=3 digits, numbers with units; bare years excluded), paths, filenames,
identifiers (snake/camel/Pascal case, >=6 chars), CLI flags, hex hashes (7-40), URLs. An item is "kept" if it occurs
verbatim in the summary (case-insensitive; numbers with boundaries). Lexical presence under-counts paraphrased
retention and ignores what Claude Code re-injects besides the summary (CLAUDE.md, up to 5 re-read files, skills).
"""
import glob, os, re, statistics as st, sys
from collections import Counter, defaultdict

HDR = re.compile(r'^\[L(\d+) (\S+ \S+) ([^\]]+?)\]', re.M)
URL = re.compile(r'https?://[^\s)\]>"\'`]+')
RX = {
    'path': re.compile(r'(?<![\w@:])(?:~|\.{1,2})?/?(?:[\w.@-]+/)+[\w.@-]+'),
    'file': re.compile(r'\b[\w-]+\.(?:py|js|mjs|ts|tsx|jsx|md|json|jsonl|ya?ml|toml|sh|dart|go|rs|java|kt|swift|c|cc|cpp|h|hpp'
                       r'|html|css|scss|sql|txt|csv|lock|gradle|xml|ini|cfg|ipynb|pdf|png|svg)\b'),
    'hash': re.compile(r'\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b'),
    'flag': re.compile(r'(?<![\w-])--[a-zA-Z][\w-]+'),
    'ident': re.compile(r'\b(?:[a-z][a-z0-9]*(?:_[a-z0-9]+)+|[a-z]+(?:[A-Z][a-z0-9]+)+|[A-Z][a-z0-9]+(?:[A-Z][a-z0-9]+)+)\b'),
    'number': re.compile(r'(?<![\w.])(?:\d+\.\d+(?:\.\d+)*|\d{3,}|\d+(?:%|x|ms|s|k|K|M|MB|GB|KB|px))(?![\w.])'),
}
CUE = re.compile(r"\b(no|not|don'?t|do not|instead|rather than|wrong|actually|stop|never|reject\w*|revert\w*|undo|"
                 r"shouldn'?t|isn'?t|incorrect|mistake)\b", re.I)
DECIDE = re.compile(r"\b(decid\w*|decision|going with|we'll use|reject\w*|instead of|chose|switch(ed)? to|won't|ruled out)\b", re.I)
STOP = set("about above after again against because been before being below between could doing during each further having "
           "here into itself just more most other ought ourselves over same should some such than that their theirs them "
           "themselves then there these they this those through under until very were what when where which while whom "
           "would your yours yourself yourselves also like make want need please thanks thank okay going will shall still "
           "only even much many well really think know see file files code using used use".split())


def words(t):
    return [w for w in re.findall(r"[a-z][a-z'-]{4,}", t.lower()) if w not in STOP]


def kept(kind, s, summ, summl):
    if kind == 'number':
        return re.search(r'(?<![\w.])' + re.escape(s) + r'(?![\w])', summ) is not None
    return s.lower() in summl


def specifics(lost):
    """{(kind, item): [char offsets]} with header text blanked out."""
    body = HDR.sub(lambda m: ' ' * len(m.group(0)), lost)
    items = {}
    for m in URL.finditer(body):
        items.setdefault(('url', m.group(0).rstrip('.,;:')), []).append(m.start())
    body = URL.sub(lambda m: ' ' * len(m.group(0)), body)
    for kind, rx in RX.items():
        for m in rx.finditer(body):
            s = m.group(0).rstrip('.,;:')
            if kind == 'path' and not ('.' in s.rsplit('/', 1)[-1] or s.startswith(('/', '~', './', '../')) or s.count('/') >= 2):
                continue
            if kind == 'number' and re.fullmatch(r'(19|20)\d\d', s):
                continue
            if kind == 'ident' and len(s) < 6:
                continue
            items.setdefault((kind, s), []).append(m.start())
    return items


def main(base):
    pct = lambda a: f"{100 * a[1] / a[0]:.1f}% kept of {a[0]}" if a[0] else 'n/a'
    q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))]
    tot, per_ev = defaultdict(lambda: [0, 0]), defaultdict(list)
    first_q, last_q, freq_b, role_b = (defaultdict(lambda: [0, 0]) for _ in range(4))
    lenient, verb, roles = [0, 0], [0, 0], Counter()
    ucov, acov, tmpl = {'cue': [], 'nocue': []}, [], 0
    pin_n, pin_c = defaultdict(list), defaultdict(list)
    dirs = sorted(glob.glob(os.path.join(base, 'C*')))
    for d in dirs:
        lost = open(os.path.join(d, 'lost.txt'), errors='replace').read()
        summ = open(os.path.join(d, 'summary.md'), errors='replace').read()
        summl, L = summ.lower(), max(1, len(lost))
        tmpl += ('primary request and intent' in summl and 'all user messages' in summl)
        hs = list(HDR.finditer(lost))
        blocks = [(m.end(), hs[i + 1].start() if i + 1 < len(hs) else len(lost), m.group(3).split()[0]) for i, m in enumerate(hs)]
        roles.update(b[2] for b in blocks)
        starts = [b[0] for b in blocks]

        def role_at(pos):
            lo, hi, r = 0, len(starts) - 1, '?'
            while lo <= hi:
                mid = (lo + hi) // 2
                if starts[mid] <= pos:
                    r, lo = blocks[mid][2], mid + 1
                else:
                    hi = mid - 1
            return r

        ev, dropped = defaultdict(lambda: [0, 0]), []
        for (kind, s), poss in specifics(lost).items():
            p = kept(kind, s, summ, summl)
            for acc in (tot[kind], ev[kind], tot['ALL'], ev['ALL']):
                acc[0] += 1
                acc[1] += p
            for acc, pos in ((first_q, poss[0]), (last_q, poss[-1])):
                b = min(4, int(5 * pos / L))
                acc[b][0] += 1
                acc[b][1] += p
            n = len(poss)
            fb = '1' if n == 1 else ('2-3' if n <= 3 else '4+')
            freq_b[fb][0] += 1
            freq_b[fb][1] += p
            r = role_at(poss[0])
            role_b[r][0] += 1
            role_b[r][1] += p
            if kind == 'path':
                lenient[0] += 1
                lenient[1] += (p or s.rsplit('/', 1)[-1].lower() in summl)
            if not p:
                dropped.append((s, n, r))
        for k, (n, k1) in ev.items():
            if n:
                per_ev[k].append(k1 / n)
        for name, lst in (('all', dropped), ('salient: >=2 mentions or user-originated', [x for x in dropped if x[1] >= 2 or x[2] == 'USER']),
                          ('prose: user/assistant-originated and >=2 mentions', [x for x in dropped if x[2] in ('USER', 'ASSISTANT') and x[1] >= 2])):
            pin_n[name].append(len(lst))
            pin_c[name].append(sum(len(x[0]) + 12 for x in lst))       # +12 chars ~ a " (Lnnnn)" pointer and separator
        fr = Counter(words(HDR.sub(' ', lost)))
        summ_ws = ' '.join(summl.split())
        for a, b, role in blocks:
            t = lost[a:b]
            if role == 'USER' and 40 <= len(t) <= 1500:
                dw = {w for w in words(t) if fr[w] <= 3}
                if len(dw) >= 3:
                    cov = sum(1 for w in dw if re.search(r'\b' + re.escape(w) + r'\b', summl)) / len(dw)
                    ucov['cue' if CUE.search(t) else 'nocue'].append(cov)
                verb[0] += 1
                verb[1] += (' '.join(t.split())[:60].lower() in summ_ws)
            if role.startswith('ASSIST'):
                for sent in re.split(r'(?<=[.!?])\s+', t):
                    if DECIDE.search(sent):
                        dw = {w for w in words(sent) if fr[w] <= 3}
                        if len(dw) >= 2:
                            acov.append(sum(1 for w in dw if re.search(r'\b' + re.escape(w) + r'\b', summl)) / len(dw))
    print(f"events {len(dirs)}; block roles {dict(roles.most_common(8))}")
    print(f"summaries with Claude Code's template sections ('Primary Request and Intent' + 'All user messages'): {tmpl}")
    for k in ['ALL', 'number', 'path', 'file', 'ident', 'flag', 'hash', 'url']:
        pe = per_ev.get(k, [])
        if pe:
            print(f"{k:7s} {pct(tot[k])}; per-event median {100 * st.median(pe):.1f}% ({len(pe)} events)")
    print('path, lenient (full path or its basename):', pct(lenient))
    print('by quintile of FIRST mention (0 = oldest):', {b: pct(first_q[b]) for b in range(5)})
    print('by quintile of LAST mention (0 = oldest):', {b: pct(last_q[b]) for b in range(5)})
    print('by mention count:', {f: pct(freq_b[f]) for f in ['1', '2-3', '4+']})
    print('by role of first mention:', {r: pct(v) for r, v in sorted(role_b.items(), key=lambda x: -x[1][0])[:6]})
    for k, v in ucov.items():
        if v:
            print(f"user msgs ({k}) n={len(v)}: median distinctive-word coverage {100 * st.median(v):.0f}%, "
                  f"share <25% covered {100 * sum(1 for x in v if x < .25) / len(v):.0f}%")
    print('user msgs whose first 60 chars appear verbatim in the summary:', pct(verb))
    if acov:
        print(f"assistant decision/rejection sentences n={len(acov)}: median distinctive-word coverage "
              f"{100 * st.median(acov):.0f}%, share <25% covered {100 * sum(1 for x in acov if x < .25) / len(acov):.0f}%")
    for k in pin_n:
        print(f"dropped specifics per event [{k}]: median {st.median(pin_n[k]):.0f}, p90 {q(pin_n[k], .9)}; "
              f"pin-list chars median {st.median(pin_c[k]):.0f}, p90 {q(pin_c[k], .9)}")


if __name__ == '__main__':
    main(sys.argv[1])
