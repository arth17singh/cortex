#!/usr/bin/env python3
"""Did a run's memory_search really use the mode its arm was set to? Replays every logged memory_search call of a
results dir in keyword mode and in the arm's mode, and compares the items each replay returns with the items the agent
actually got (pointers: record ids and chat line refs). A logged result that matches keyword mode but not the arm's
embedding mode means the semantic layer silently fell back during the run.

usage: replay_searches.py --results DIR --arm ARM_DIR [--arm-map 'C01=/path/arm' ...] --env CORTEX_EMBED=... [--env ...]
       --arms-root ROOT --arm-name NAME     (compaction layout: arm = ROOT/<event>/<NAME>, event = id prefix before '-')
Prints aggregates: calls, matched arm mode, matched keyword only, matched neither.
"""
import argparse, glob, json, os, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PTR = re.compile(r'\b(r-[0-9a-f]{6})\b|chat ([0-9a-f]{8}) L(\d+)')
ALIASES = {'question': ('query', 'q', 'text', 'search'), 'alternatives': ('alts', 'alt', 'variants', 'rephrasings')}


def pointers(text):
    return {m.group(1) or f'{m.group(2)}:{m.group(3)}' for m in PTR.finditer(text or '')}


def calls_in(stream):
    uses, out = {}, []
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
            if not isinstance(b, dict):
                continue
            if b.get('type') == 'tool_use' and b.get('name') == 'mcp__cortex__memory_search':
                args = dict(b.get('input') or {})
                for k, al in ALIASES.items():
                    if not args.get(k):
                        args[k] = next((args[x] for x in al if args.get(x)), None)
                uses[b['id']] = args
            elif b.get('type') == 'tool_result' and b.get('tool_use_id') in uses:
                c = b.get('content')
                text = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c if isinstance(x, dict))
                a = uses.pop(b['tool_use_id'])
                if a.get('question'):
                    out.append({'q': str(a['question']), 'alts': [str(x) for x in (a.get('alternatives') or [])][:3],
                                'n': int(a.get('max_items') or 8), 'logged': sorted(pointers(text))})
    return out


WORKER = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import cortex_search as S
jobs = json.load(open(sys.argv[2]))
res = []
for j in jobs:
    p = S.search(j['arm'], j['q'], j['alts'], j['n'])
    res.append(sorted(__import__('re').findall(r'\b(r-[0-9a-f]{6})\b|chat ([0-9a-f]{8}) L(\d+)', S.render(p))))
json.dump(res, open(sys.argv[3], 'w'))
'''


def replay(jobs, scripts, env, tmp):
    jf, of = tmp + '.jobs.json', tmp + '.out.json'
    json.dump(jobs, open(jf, 'w'))
    e = dict(os.environ)
    for k in ('CORTEX_EMBED', 'CORTEX_EMBED_ONLY', 'CORTEX_EMBED_W'):
        e.pop(k, None)
    e.update(env)
    subprocess.run([sys.executable, '-c', WORKER, scripts, jf, of], env=e, check=True)
    raw = json.load(open(of))
    return [{a or f'{b}:{c}' for a, b, c in r} for r in raw]


def jaccard(a, b):
    return len(a & b) / len(a | b) if (a or b) else 1.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', nargs='+', required=True)
    ap.add_argument('--arm')
    ap.add_argument('--arms-root')
    ap.add_argument('--arm-name')
    ap.add_argument('--scripts', required=True, help="the arm's skill scripts dir (its _skill/scripts snapshot)")
    ap.add_argument('--env', action='append', default=[])
    ap.add_argument('--tmp', default='/private/tmp/claude-501/replay')
    a = ap.parse_args()
    env = dict(kv.split('=', 1) for kv in a.env)
    jobs = []
    for d in a.results:
        for s in sorted(glob.glob(os.path.join(d, '*.stream.jsonl'))):
            qid = os.path.basename(s).split('.')[0]
            arm = a.arm or os.path.join(a.arms_root, qid.split('-')[0], a.arm_name)
            for c in calls_in(s):
                jobs.append(dict(c, arm=arm, qid=qid))
    if not jobs:
        print(json.dumps({'calls': 0}))
        return
    kw = replay(jobs, a.scripts, {}, a.tmp + '-kw')
    mode = replay(jobs, a.scripts, env, a.tmp + '-mode')
    stats = {'calls': len(jobs), 'match_arm_mode': 0, 'match_keyword_only': 0, 'match_neither': 0, 'modes_identical': 0}
    for j, k, m in zip(jobs, kw, mode):
        lg = set(j['logged'])
        jm, jk = jaccard(lg, m), jaccard(lg, k)
        if jaccard(k, m) >= 0.9:
            stats['modes_identical'] += 1
        if jm >= 0.9:
            stats['match_arm_mode'] += 1
        elif jk >= 0.9:
            stats['match_keyword_only'] += 1
        else:
            stats['match_neither'] += 1
    print(json.dumps(stats))


if __name__ == '__main__':
    main()
