#!/usr/bin/env python3
"""Evidence seen: how much of the cited evidence TEXT actually reached the agent, and how answer scores depend on it.

usage: evidence_seen.py --questions Q.json --archive PROJECT --results DIR [DIR ...] [--grades grades.json name]
       evidence_seen.py --questions Q.json --archive PROJECT --search-env K=V ... --budget 8000   (offline mode)

A question's evidence = the archive blocks its refs cite ("<chat8>:L<a>-<b>" -> blocks [L<n> ...] with a <= n <= b).
Each block is cut into text units (lines of >= 25 normalised characters, tag stripped). A unit counts as seen when one
of its 30-character slices occurs in what the agent saw: every tool result of the answer's transcript (answer mode),
or the rendered CORTEX search output for the question text alone (offline mode, the judge-free proxy for tuning).
Evidence seen per answer = seen units / units (first 40 units). Records (paraphrases) never count as seen evidence;
only the source text does. The per-prompt injection block is not in the transcript and is not counted.
Prints per arm: mean evidence seen; the share of answers in buckets none / some (< .5) / half+ (>= .5); and the mean
answer score in each bucket (answer mode).
"""
import argparse, glob, json, os, re, sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
V = {'correct': 1.0, 'partial': 0.5, 'wrong': 0.0}


def norm(t):
    return re.sub(r'\s+', ' ', re.sub(r'[`*_>#|]', ' ', (t or '').lower())).strip()


def parse_ref(r):
    if isinstance(r, dict):
        nums = [int(x) for x in re.findall(r'\d+', r.get('lines', ''))]
        return (r.get('chat', '')[:8], min(nums), max(nums)) if nums else None
    m = re.match(r'([0-9a-f]{8}):L?(\d+)(?:\s*-\s*L?(\d+))?', r or '')
    return (m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))) if m else None


_BLOCKS = {}


def blocks(archive, chat):
    if chat not in _BLOCKS:
        f = Path(archive) / 'memory' / 'chats' / f'{chat}.txt'
        out = []
        if f.exists():
            for b in re.split(r'\n(?=\[L\d+ )', f.read_text(encoding='utf-8', errors='replace')):
                m = re.match(r'\[L(\d+) [^\]]*\]\s?', b)
                if m:
                    out.append((int(m.group(1)), b[m.end():]))
        _BLOCKS[chat] = out
    return _BLOCKS[chat]


def units(archive, refs, cap=40):
    us = []
    for r in refs:
        p = parse_ref(r)
        if not p:
            continue
        chat, a, b = p
        for n, text in blocks(archive, chat):
            if a <= n <= b:
                for line in text.split('\n'):
                    t = norm(line)
                    if len(t) >= 25:
                        us.append(t)
    return list(dict.fromkeys(us))[:cap]


def seen(u, hay):
    k = len(u)
    slices = [u[i:i + 30] for i in (0, max(0, k // 2 - 15), max(0, k - 30))]
    return any(s in hay for s in slices)


def tool_text(stream):
    out = []
    for line in open(stream, encoding='utf-8', errors='replace'):
        try:
            o = json.loads(line)
        except ValueError:
            continue
        msg = o.get('message') if isinstance(o, dict) else None
        content = msg.get('content') if isinstance(msg, dict) else None
        if not isinstance(content, list):
            continue
        for b in content:
            if isinstance(b, dict) and b.get('type') == 'tool_result':
                c = b.get('content')
                out.append(c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c if isinstance(x, dict)))
    return norm('\n'.join(out))


def bucket(x):
    return 'none' if x == 0 else 'some' if x < 0.5 else 'half+'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--questions', required=True)
    ap.add_argument('--archive', required=True, help='a project dir whose memory/chats/ holds the cited chats')
    ap.add_argument('--results', nargs='*', default=[])
    ap.add_argument('--grades', default='grades.json')
    ap.add_argument('--search-env', action='append', default=[], help='offline mode: env for cortex_search')
    ap.add_argument('--scripts', default=str(REPO / 'skills' / 'cortex' / 'scripts'))
    ap.add_argument('--root', help='offline mode: project to search (default: --archive)')
    a = ap.parse_args()
    qs = {q['id']: q for q in json.load(open(a.questions)) if q.get('refs')}
    if not a.results:                                   # offline: the judge-free proxy over the rendered pack
        for kv in a.search_env:
            k, v = kv.split('=', 1)
            os.environ[k] = v
        sys.path.insert(0, a.scripts)
        import cortex_search as S
        root = a.root or a.archive
        vals, chars = [], []
        for qid, q in qs.items():
            us = units(a.archive, q['refs'])
            if not us:
                continue
            out = S.render(S.search(root, q['question']))
            chars.append(len(out))
            hay = norm(out)
            vals.append(sum(seen(u, hay) for u in us) / len(us))
        b = defaultdict(int)
        for x in vals:
            b[bucket(x)] += 1
        print(json.dumps({'mode': 'offline', 'env': a.search_env, 'n': len(vals),
                          'evidence_seen_mean': round(sum(vals) / len(vals), 3),
                          'buckets': {k: round(b[k] / len(vals), 3) for k in ('none', 'some', 'half+')},
                          'chars_shown_mean': int(sum(chars) / len(chars))}))
        return
    for d in a.results:
        gp = Path(d) / a.grades
        grades = json.loads(gp.read_text()) if gp.exists() else {}
        rows = []
        for s in sorted(glob.glob(os.path.join(d, '*.stream.jsonl'))):
            qid = os.path.basename(s).split('.')[0]
            if qid not in qs or qid not in grades or grades[qid].get('verdict') not in V:
                continue
            us = units(a.archive, qs[qid]['refs'])
            if not us:
                continue
            hay = tool_text(s)
            rows.append((sum(seen(u, hay) for u in us) / len(us), V[grades[qid]['verdict']]))
        if not rows:
            print(json.dumps({'results': d, 'n': 0}))
            continue
        bk = defaultdict(list)
        for x, sc in rows:
            bk[bucket(x)].append(sc)
        print(json.dumps({'results': d, 'n': len(rows), 'evidence_seen_mean': round(sum(x for x, _ in rows) / len(rows), 3),
                          'share': {k: round(len(bk[k]) / len(rows), 3) for k in ('none', 'some', 'half+')},
                          'score_in_bucket': {k: (round(sum(v) / len(v), 3) if v else None) for k, v in
                                              ((k, bk[k]) for k in ('none', 'some', 'half+'))},
                          'score': round(sum(sc for _, sc in rows) / len(rows), 3)}))


if __name__ == '__main__':
    main()
