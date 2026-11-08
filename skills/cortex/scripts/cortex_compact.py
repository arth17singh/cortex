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
# same masking as the chat archive (extract_transcript.py), plus credentials inside connection strings: pins come from
# the raw transcript, so nothing secret may reach the pin text or its cache file
SECRET = re.compile(r'AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w+'
                    r'|xox[abpr]-[\w-]+|AIza[0-9A-Za-z_-]{35}|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]*'
                    r'|(?i:(?:secret|passw(?:or)?d|token|api[_-]?key|access[_-]?key)\w*\s*[=:]\s*)\S+'
                    r'|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
CONN = re.compile(r'(://[^:/\s@]+:)[^@\s]+@')
SKIP_MSG = ('<system-reminder>', '<task-notification>', 'Base directory for this skill', '<local-command')
NOISE = ('/private/tmp/', '/tmp/', 'tool-results', '.claude/projects', 'shell-snapshots', '[redacted]')


def red(s):
    return SECRET.sub('[redacted]', CONN.sub(r'\1[redacted]@', s or ''))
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
            if len(n) < 3 or n in STOP or n.isdigit() and len(n) < 3 or any(x in v for x in NOISE):
                continue
            out.append((kind, v, n, m.start()))
    return out


def sentence(text, pos, width=220):
    a = max(text.rfind('. ', 0, pos), text.rfind('\n', 0, pos), pos - width // 2)
    b = min(x for x in (text.find('. ', pos), text.find('\n', pos), pos + width // 2) if x >= 0) if pos < len(text) else pos
    return re.sub(r'\s+', ' ', text[max(0, a):b + 1]).strip()


# v2 "kept by the summary" test (idea ledger #14; flag CORTEX_PIN_MATCH=v2, default v1 = raw substring). A detail
# counts as kept only as a whole token: "300" inside "3000", "config.ts" inside "tailwind.config.ts", "examdate"
# inside "examdatechanged" or "L300" are not the same detail. Boundaries depend on the kind: a path may sit after a
# directory slash; a number may carry a unit after it but no digit, separator or letter before it.
_BOUND = {
    'path': (r'(?<![\w.@-])', r'(?![\w@-]|\.\w)'),
    'number': (r'(?<![\w.,$₹€£])', r'(?!\d|[.,]\d)'),
    'hash': (r'(?<![0-9a-f])', r'(?![0-9a-f])'),
}
_DEFAULT_BOUND = (r'(?<![\w])', r'(?![\w])')


def summary_index(summary):
    return {'s': norm(summary)}


def kept_v2(kind, n, S):
    lb, rb = _BOUND.get(kind, _DEFAULT_BOUND)
    return re.search(lb + re.escape(n) + rb, S['s']) is not None


def dropped(blocks, summary):
    """blocks: [(line, role, text)] of the conversation since the previous compaction; summary: its summary text.
    -> ranked items {value, kind, first, last, count, user, cue, context}"""
    import os
    s_norm = norm(summary)
    v2 = os.environ.get('CORTEX_PIN_MATCH', 'v1') == 'v2'
    S = summary_index(summary) if v2 else None
    items = {}
    for k, (line, role, text) in enumerate(blocks):
        for kind, v, n, pos in specifics(text):
            if (kept_v2(kind, n, S) if v2 else n in s_norm):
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
    import os
    wu, wc, wr, wn = (float(os.environ.get(k, d)) for k, d in (('CORTEX_PIN_USER', '1.35'), ('CORTEX_PIN_CUE', '1.25'),
                                                               ('CORTEX_PIN_RECENCY', '1.0'), ('CORTEX_PIN_REPEAT', '0.5')))
    for it in items.values():
        rec = (it['pos'] + 1) / n
        it['score'] = weight.get(it['kind'], 1.0) * (1 + wn * min(it['count'], 6) / 6) * (.5 + wr * rec) * \
            (wu if it['user'] else 1.0) * (wc if it['cue'] else 1.0)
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
    summ = red(_text(json.loads(lines[si])))
    blocks = []
    for i in range(prev + 1, si):
        try:
            o = json.loads(lines[i])
        except ValueError:
            continue
        if o.get('type') in ('user', 'assistant') and not o.get('isCompactSummary'):
            t = _text(o)
            if t.strip() and not any(m in t[:400] for m in SKIP_MSG):
                blocks.append((i + 1, 'USER' if o['type'] == 'user' else 'ASSISTANT', red(t)))
    return blocks, summ


def session_pins(root, transcript_path, chat, blocked=(), budget=4000, cache_dir=None):
    """The block the SessionStart hook (source "compact") injects: specifics the latest summary dropped, plus earlier
    compactions' pins that this summary still lacks (a detail lost at compaction 1 is not in summary 2 either: only
    ~21% of specifics carried by a summary survive the next one). Ledger skipped/paused ranges are never read."""
    blocks, summ = from_transcript(transcript_path)
    if not summ:
        return ''
    blocks = [b for b in blocks if not any(a <= b[0] <= z for a, z in blocked)]
    items = dropped(blocks, summ)
    cdir = Path(cache_dir) if cache_dir else Path(root) / 'memory' / '.cache' / 'pins'
    cf = cdir / f'{chat}.json'
    try:
        prev = json.loads(cf.read_text(encoding='utf-8')) if cf.exists() else []
    except (OSError, ValueError):
        prev = []
    s_norm, have = norm(summ), {norm(i['value']) for i in items}
    for p in prev:
        n = norm(p.get('value', ''))
        if n and n not in s_norm and n not in have:
            p['score'] = float(p.get('score', 1.0)) * .8          # older losses fade slowly unless they recur
            items.append(p)
            have.add(n)
    items.sort(key=lambda x: -float(x.get('score', 0)))
    try:
        cdir.mkdir(parents=True, exist_ok=True)
        keep = [{k: it.get(k) for k in ('value', 'kind', 'last', 'count', 'user', 'cue', 'context', 'score', 'pos')}
                for it in items[:200]]
        cf.write_text(json.dumps(keep, ensure_ascii=False), encoding='utf-8')
    except OSError:
        pass
    return render(items, chat, budget)


def blocks_since_last_compaction(path):
    """[(line, role, text)] after the latest compaction summary (or from the start): what a compaction about to happen
    will replace. Redacted and filtered like from_transcript()."""
    lines = Path(path).read_text(encoding='utf-8', errors='replace').split('\n')
    sums = [i for i, l in enumerate(lines) if '"isCompactSummary":true' in l]
    start = sums[-1] + 1 if sums else 0
    out = []
    for i in range(start, len(lines)):
        try:
            o = json.loads(lines[i])
        except ValueError:
            continue
        if o.get('type') in ('user', 'assistant') and not o.get('isCompactSummary'):
            t = _text(o)
            if t.strip() and not any(m in t[:400] for m in SKIP_MSG):
                out.append((i + 1, 'USER' if o['type'] == 'user' else 'ASSISTANT', red(t)))
    return out


def steer(transcript_path, blocked=(), budget=3500, max_items=40):
    """PreCompact stdout = instructions for the compaction summary (Claude Code hooks reference). Ask the summariser to
    keep, verbatim and with their transcript line, the specifics later turns are most likely to need, plus rejected
    options with reasons and the user's corrections, which summaries keep least (measured: 13% of user-said specifics,
    12% of the words of decision/rejection sentences)."""
    blocks = [b for b in blocks_since_last_compaction(transcript_path) if not any(a <= b[0] <= z for a, z in blocked)]
    if not blocks:
        return ''
    items = dropped(blocks, '')[:max_items]
    head = ('CORTEX project memory asks this summary to keep, word for word and each with its transcript line as '
            '"(L<n>)": every option the user rejected and why; every correction or preference the user stated; '
            'exact file paths, commands, numbers, versions, error texts and names still relevant to the work; and these '
            'specifics, most important first:')
    out, used = [head], len(head)
    for it in items:
        line = f'- `{it["value"][:80]}` (L{it["last"]})'
        if used + len(line) > budget:
            break
        out.append(line)
        used += len(line) + 1
    return '\n'.join(out)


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
