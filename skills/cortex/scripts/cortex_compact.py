#!/usr/bin/env python3
"""CORTEX loss-aware compaction memory: after Claude Code compacts a chat, find the specifics the summary dropped and
put them back in front of the agent, each with a pointer to the exact transcript line.

usage: cortex_compact.py --transcript PATH [--budget 3000]        print the dropped-details block for the last compaction

Why: a compaction replaces 25-400k characters of conversation with a 12-38k summary (29 real compactions measured).
Summaries keep the plot but drop specifics: exact values, paths, commands, identifiers, error texts, quoted names.
At the moment the post-compaction session starts, both the full pre-compaction conversation and the summary exist, so
what the summary dropped can be computed exactly instead of guessed. Deterministic, no model calls (~0.1 s).

How:
1. specifics(): candidate specifics in a text (numbers with units or versions, paths and file names, identifiers in
   code case, backticked spans, quoted names, URLs/hosts, error codes, hashes).
2. dropped(): specifics in the conversation since the previous compaction that the summary does not contain, each
   with its first and last line, how often it came up, whether the user said it, and the sentence around it.
3. rank: recency (last mention), repetition, user-authored, nearby decision/correction words, kind.
4. render(): "Details the compaction summary dropped", newest first, within a character budget.
The SessionStart hook (source "compact") appends this block to the re-anchor, so the agent sees what it lost.
"""
import argparse, json, re, sys
from pathlib import Path

KINDS = [
    ('path', re.compile(r'(?<![\w/.-])(?:~?/|\./|\.\./)?(?:[\w.@-]+/)+[\w.@-]+\.[A-Za-z0-9]{1,6}\b|\b[\w-]+\.(?:py|ts|tsx|js|jsx|'
                        r'json|md|yaml|yml|toml|sh|sql|css|html|go|rs|java|kt|swift|rb|php|txt|csv|env|cfg|ini)\b')),
    ('backtick', re.compile(r'`([^`\n]{2,80})`')),
    ('number', re.compile(r'(?<![\w.])(?:v?\d+(?:\.\d+){1,3}|\d+(?:[.,]\d+)?\s?(?:ms|s|sec|min|h|hrs?|days?|kb|mb|gb|tb|%|px|'
                          r'rem|tokens?|chars?|x|k|m)\b|\d{3,}|[₹$€£]\s?\d[\d,.]*)')),
    ('ident', re.compile(r'\b(?:[a-z]+(?:_[a-z0-9]+){1,}|[a-z]+(?:[A-Z][a-z0-9]+){1,}|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+){1,}|'
                         r'[a-z0-9]+(?:-[a-z0-9]+){2,})\b')),
    ('quoted', re.compile(r'"([^"\n]{3,60})"|“([^”\n]{3,60})”')),
    ('url', re.compile(r'https?://[^\s)>\]"]+|\b(?:[a-z0-9-]+\.)+(?:com|org|io|dev|app|net|ai|co)\b')),
    ('error', re.compile(r'\b(?:HTTP\s?)?[45]\d\d\b(?=\s|$)|\bE[A-Z]{3,}\b|\b[A-Z][a-zA-Z]+(?:Error|Exception)\b')),
    ('hash', re.compile(r'\b[0-9a-f]{7,40}\b')),
]
CUE = re.compile(r'\b(?:decid|reject|instead|don\'?t|do not|must|never|always|chose|switch|revert|fix|broke|fail|error|'
                 r'wrong|actually|correct|prefer|keep|drop|remove|rename|final|exact)\w*', re.I)
STOP = {'e.g', 'i.e', 'etc', 'http', 'https', 'true', 'false', 'null', 'none', 'todo'}
TAG = re.compile(r'^\[L(\d+) (\S+(?: \d\d:\d\d)?) ([A-Z]+)')


def norm(s):
    return re.sub(r'\s+', ' ', s.strip().strip('`"“”').lower())


def specifics(text):
    out = []
    for kind, rx in KINDS:
        for m in rx.finditer(text):
            v = next((g for g in m.groups() if g), None) if m.groups() else m.group(0)
            v = (v or m.group(0)).strip()
            n = norm(v)
            if len(n) < 3 or n in STOP or n.isdigit() and len(n) < 3:
                continue
            out.append((kind, v, n, m.start()))
    return out


def sentence(text, pos, width=220):
    a = max(text.rfind('. ', 0, pos), text.rfind('\n', 0, pos), pos - width // 2)
    b = min(x for x in (text.find('. ', pos), text.find('\n', pos), pos + width // 2) if x >= 0) if pos < len(text) else pos
    return re.sub(r'\s+', ' ', text[max(0, a):b + 1]).strip()


def dropped(blocks, summary):
    """blocks: [(line, role, text)] of the conversation since the previous compaction; summary: its summary text.
    -> ranked items {value, kind, first, last, count, user, cue, context}"""
    s_norm = norm(summary)
    items = {}
    for k, (line, role, text) in enumerate(blocks):
        for kind, v, n, pos in specifics(text):
            if n in s_norm:
                continue
            it = items.setdefault(n, {'value': v, 'kind': kind, 'first': line, 'last': line, 'count': 0, 'user': False,
                                      'cue': False, 'context': '', 'pos': k})
            it['count'] += 1
            it['last'], it['pos'] = line, k
            ctx = sentence(text, pos)
            if role == 'USER':
                it['user'] = True
            if CUE.search(ctx):
                it['cue'] = True
            if len(ctx) > len(it['context']) or role == 'USER':
                it['context'] = ctx
    n = max(1, len(blocks))
    weight = {'path': 1.3, 'backtick': 1.2, 'number': 1.1, 'error': 1.2, 'quoted': 1.0, 'ident': 1.0, 'url': .9, 'hash': .6}
    for it in items.values():
        rec = (it['pos'] + 1) / n
        it['score'] = weight.get(it['kind'], 1.0) * (1 + .5 * min(it['count'], 6) / 6) * (.5 + rec) * \
            (1.35 if it['user'] else 1.0) * (1.25 if it['cue'] else 1.0)
    return sorted(items.values(), key=lambda x: -x['score'])


def render(items, chat=None, budget=3000):
    head = 'Details the compaction summary dropped (exact values from before the compaction, most relevant first; ' \
           'open the pointer for the full turn):'
    out, used = [head], len(head)
    for it in items:
        ptr = f'chat {chat} L{it["last"]}' if chat else f'L{it["last"]}'
        ctx = it['context'][:200]
        line = f'- `{it["value"][:80]}` · {ptr}: "{ctx}"'
        if used + len(line) > budget:
            break
        out.append(line)
        used += len(line) + 1
    return '\n'.join(out) if len(out) > 1 else ''


def from_transcript(path, upto=None):
    """(blocks since the previous compaction, last summary text) at the last compaction in a Claude Code transcript
    (or the compaction whose summary is on line `upto`)."""
    lines = Path(path).read_text(encoding='utf-8', errors='replace').split('\n')
    sums = [i for i, l in enumerate(lines) if '"isCompactSummary":true' in l]
    if upto is not None:
        sums = [i for i in sums if i <= upto]
    if not sums:
        return [], ''
    si = sums[-1]
    prev = sums[-2] if len(sums) > 1 else -1
    summ = _text(json.loads(lines[si]))
    blocks = []
    for i in range(prev + 1, si):
        try:
            o = json.loads(lines[i])
        except ValueError:
            continue
        if o.get('type') in ('user', 'assistant') and not o.get('isCompactSummary'):
            t = _text(o)
            if t.strip():
                blocks.append((i + 1, 'USER' if o['type'] == 'user' else 'ASSISTANT', t))
    return blocks, summ


def _text(o):
    c = (o.get('message') or {}).get('content')
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
    return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--transcript', required=True)
    ap.add_argument('--budget', type=int, default=3000)
    a = ap.parse_args()
    blocks, summ = from_transcript(a.transcript)
    print(render(dropped(blocks, summ), Path(a.transcript).stem[:8], a.budget))


if __name__ == '__main__':
    main()
