#!/usr/bin/env python3
"""LongMemEval-S answer runs on the DEV split (#31): per-question memory-only arms built from each question's project,
one `claude -p` per question and arm, graded by grade_eval.py (Haiku x3 per-fact judge), paired-bootstrap analysis.

usage: lme_answers.py --ids smoke|all|batch:K/N|ID,ID [--budget 3] [--arms-root DIR] [--out DIR] [--workers 4]
                      [--variants grep,bundle,best] [--build-only] [--grade] [--analyze]

Arms (tests/tools/build_arms_v2.py --iso, one path to history each; --budget N = PreToolUse tool-call budget, 0 = free):
  grep    shell grep/head/sed over the session archive only
  bundle  CORTEX v9 memory tools (hybrid search), default flags
  best    same + the overnight best configuration (leftover grep strip, dedupe/refill, dense weight 2, 3,000-char strip)
Questions: the 91 non-abstention dev questions in a fixed order (sha1 of the id), so a usage stop leaves an unbiased
prefix; `smoke` = the first 3, `batch:K/N` = the K-th of N contiguous chunks. The question date is put in front of the
question ("Today is ..."), as LongMemEval's reader protocol does. The test400 split is never touched: this tool reads
questions-dev100.json only. Results: <out>/<variant>-b<budget>/ (run_eval.py layout) and analysis-*.json.
"""
import argparse, hashlib, json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval'
DEV = DATA / 'questions-dev100.json'
BEST = ['CORTEX_STRIP=fill', 'CORTEX_STRIP_DEDUPE=1', 'CORTEX_STRIP_REFILL=1', 'CORTEX_EMBED_W_HI=2', 'CORTEX_STRIP_CHARS=3000']
COMPACT = BEST + ['CORTEX_PACK_FIT=1', 'CORTEX_PACK_BUDGET=4000']   # #35: budget-fitted pack cut at 4,000
EXTRA = {'compact': COMPACT, 'lean': BEST + ['CORTEX_FOOTER=lean']}       # #36: lean footer on the best pack
SCORE = {'correct': 1.0, 'partial': 0.5}


def questions():
    qs = [q for q in json.load(open(DEV)) if q.get('refs') and q.get('group') != 'abstention' and not q['id'].endswith('_abs')]
    return sorted(qs, key=lambda q: hashlib.sha1(q['id'].encode()).hexdigest())


def label(variant, budget):
    return f'{variant}-b{budget}' if budget else f'{variant}-free'


def arm_dir(root, qid, variant, budget):
    b = f'-b{budget}' if budget else ''
    return root / qid / 'lme' / {'grep': f'grep-iso{b}', 'bundle': f'cortex-hybrid-iso{b}',
                                 'best': f'cortex-hybrid-iso{b}-best', 'compact': f'cortex-hybrid-iso{b}-compact',
                                 'lean': f'cortex-hybrid-iso{b}-lean'}[variant]


def build(qid, root, budget):
    """Both builder calls must succeed before the marker is written (a failed assertion leaves the arm folder behind)."""
    mark = root / qid / f'.built-b{budget}'
    if mark.exists():
        return qid, 0, ''
    base = [sys.executable, str(REPO / 'tests' / 'tools' / 'build_arms_v2.py'), str(root / qid), '--corpus', 'lme',
            '--project', str(DATA / 'projects' / qid), '--iso'] + (['--budget', str(budget)] if budget else [])
    r1 = subprocess.run(base + ['--only', 'grep,cortex-hybrid'], capture_output=True, text=True)
    r2 = subprocess.run(base + ['--only', 'cortex-hybrid', '--suffix=-best'] + sum((['--extra-env', kv] for kv in BEST), []),
                        capture_output=True, text=True) if r1.returncode == 0 else r1
    rc = r1.returncode or r2.returncode
    if not rc:
        mark.write_text('ok\n')
    return qid, rc, (r1.stdout + r1.stderr + (r2.stdout + r2.stderr if r2 is not r1 else ''))[-600:]


BASE_DISALLOW = 'Edit,Write,MultiEdit,NotebookEdit,WebSearch,WebFetch,Agent,Task'


def build_extra(qid, root, budget, name):
    mark = root / qid / f'.built-b{budget}-{name}'
    if mark.exists():
        return qid, 0, ''
    r = subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'build_arms_v2.py'), str(root / qid), '--corpus', 'lme',
                        '--project', str(DATA / 'projects' / qid), '--iso'] + (['--budget', str(budget)] if budget else [])
                       + ['--only', 'cortex-hybrid', f'--suffix=-{name}'] + sum((['--extra-env', kv] for kv in EXTRA[name]), []),
                       capture_output=True, text=True)
    if not r.returncode:
        mark.write_text('ok\n')
    return qid, r.returncode, (r.stdout + r.stderr)[-600:]


def run(job):
    """As round 3 (r3.sh): medium effort, 300 s; CORTEX arms lose the shell and file tools (memory tools only)."""
    qid, lab, armdir, qfile, out = job
    dis = BASE_DISALLOW + ('' if lab.startswith('grep') else ',Bash,Read,Grep,Glob')
    r = subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'run_eval.py'), '--arm', str(armdir), '--name', lab,
                        '--questions', str(qfile), '--ids', qid, '--out', str(out / lab), '--workers', '1',
                        '--effort', 'medium', '--timeout', '300', '--disallow', dis], capture_output=True, text=True)
    return qid, lab, r.returncode, (r.stdout + r.stderr)[-400:]


def outside(tok, arm):
    t = tok.strip('\'"()')
    return t.startswith('~') or t == '..' or '../' in t or (t.startswith('/') and len(t) > 1 and not t.startswith(arm))


def tool_stats(stream, arm):
    """Tool calls made, characters the tools returned, and calls whose path leaves the arm folder (possible leak)."""
    calls = chars = leaks = 0
    arm = str(arm)
    try:
        for line in open(stream, encoding='utf-8', errors='replace'):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            m = e.get('message') if isinstance(e, dict) else None       # some events carry a string message
            content = m.get('content') if isinstance(m, dict) else None
            for b in content if isinstance(content, list) else []:
                if not isinstance(b, dict):
                    continue
                if b.get('type') == 'tool_use':
                    calls += 1
                    name, inp = b.get('name', ''), b.get('input') or {}
                    if name.startswith('mcp__'):
                        continue
                    toks = (inp.get('command') or '').split() if name == 'Bash' else \
                        [str(inp[k]) for k in ('file_path', 'path') if inp.get(k)]
                    leaks += any(outside(t, arm) for t in toks)
                elif b.get('type') == 'tool_result':
                    c = b.get('content')
                    chars += len(c) if isinstance(c, str) else sum(len(x.get('text', '')) for x in c or [] if isinstance(x, dict))
    except OSError:
        pass
    return calls, chars, leaks


def boot(diffs, n=4000, seed=0):
    """Paired bootstrap over questions: mean difference and 95% percentile interval."""
    rng, k = random.Random(seed), len(diffs)
    means = sorted(sum(diffs[rng.randrange(k)] for _ in range(k)) / k for _ in range(n))
    return sum(diffs) / k, means[int(0.025 * n)], means[int(0.975 * n) - 1]


def analyze(out, variants, budget, ids, root):
    labs = {v: label(v, budget) for v in variants}
    rows = {}
    for v, lab in labs.items():
        gp = out / lab / 'grades.json'
        g = json.load(open(gp)) if gp.exists() else {}
        if isinstance(g, list):
            g = {x['id']: x for x in g}
        for qid in ids:
            rp = out / lab / f'{qid}.json'
            if qid not in g or not rp.exists():
                continue
            rec = json.load(open(rp))
            calls, chars, leak = tool_stats(out / lab / f'{qid}.stream.jsonl', arm_dir(root, qid, v, budget))
            rows.setdefault(qid, {})[v] = {'score': SCORE.get(g[qid].get('verdict'), 0.0), 'verdict': g[qid].get('verdict'),
                                           'category': g[qid].get('category'), 'calls': calls, 'tool_chars': chars,
                                           'leak_calls': leak, 'wall_ms': rec.get('wall_ms'), 'cost_usd': rec.get('cost_usd')}
    done = [q for q in ids if all(v in rows.get(q, {}) for v in variants)]
    res = {'n': len(done), 'of': len(ids), 'budget': budget, 'arms': {}, 'pairs': {}, 'by_category': {}}
    for v in variants if done else []:
        xs = [rows[q][v] for q in done]
        vs = [x['verdict'] for x in xs]
        res['arms'][v] = {'score': round(sum(x['score'] for x in xs) / len(xs), 3), 'correct': vs.count('correct'),
                          'partial': vs.count('partial'), 'wrong': vs.count('wrong'),
                          'error': sum(x not in ('correct', 'partial', 'wrong') for x in vs),
                          'questions_with_leak': sum(1 for x in xs if x['leak_calls']),
                          'calls': round(sum(x['calls'] for x in xs) / len(xs), 2),
                          'tool_chars': round(sum(x['tool_chars'] for x in xs) / len(xs)),
                          'median_s': round(sorted(x['wall_ms'] or 0 for x in xs)[len(xs) // 2] / 1000, 1),
                          'cost_usd': round(sum(x['cost_usd'] or 0 for x in xs) / len(xs), 4)}
    clean = [q for q in done if not any(rows[q][v]['leak_calls'] for v in variants)]
    for key, qset in (('pairs', done), ('pairs_without_leak_questions', clean if len(clean) < len(done) else [])):
        for a_, b_ in (('best', 'bundle'), ('best', 'grep'), ('bundle', 'grep'), ('compact', 'best'), ('compact', 'grep'), ('lean', 'best'), ('lean', 'grep')):
            if qset and a_ in variants and b_ in variants:
                d = [rows[q][a_]['score'] - rows[q][b_]['score'] for q in qset]
                est, lo, hi = boot(d)
                res.setdefault(key, {})[f'{a_} - {b_}'] = {'n': len(d), 'est': round(est, 3), 'lo': round(lo, 3),
                                                           'hi': round(hi, 3), 'changed': sum(1 for x in d if x)}
    for c in sorted({rows[q][variants[0]]['category'] for q in done}):
        qq = [q for q in done if rows[q][variants[0]]['category'] == c]
        res['by_category'][c] = {'n': len(qq), **{v: round(sum(rows[q][v]['score'] for q in qq) / len(qq), 3) for v in variants}}
    (out / f'analysis-b{budget}.json').write_text(json.dumps({'summary': res, 'rows': rows}, indent=1))
    print(json.dumps(res, indent=1))
    return res


def usage7d():
    """Rolling 7-day utilisation (0..1) from tests/tools/usage7d.py, None if unreadable."""
    r = subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'usage7d.py')], capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1]).get('seven_day')
    except (ValueError, IndexError, AttributeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default='smoke')
    ap.add_argument('--budget', type=int, default=3)
    ap.add_argument('--arms-root', default=str(Path.home() / 'Developer' / 'cortex-arms-lme'))
    ap.add_argument('--out', default=str(REPO / 'tests' / 'results' / '2026-11-08' / 'lme-answers'))
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--variants', default='grep,bundle,best')
    ap.add_argument('--build-only', action='store_true')
    ap.add_argument('--grade', action='store_true')
    ap.add_argument('--analyze', action='store_true')
    ap.add_argument('--batches', type=int, default=1, help='run the questions in N contiguous batches, usage read after each')
    ap.add_argument('--stop-usage', type=float, default=0.72, help='stop between batches when 7-day usage >= this')
    a = ap.parse_args()
    qs = questions()
    if a.ids == 'smoke':
        qs = qs[:3]
    elif a.ids.startswith('batch:'):
        k, n = map(int, a.ids[len('batch:'):].split('/'))
        size = -(-len(qs) // n)
        qs = qs[(k - 1) * size: k * size]
    elif a.ids != 'all':
        want = set(a.ids.split(','))
        qs = [q for q in qs if q['id'] in want]
    root, out = Path(a.arms_root), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    variants = a.variants.split(',')
    qfile = out / 'questions-dated.json'
    qfile.write_text(json.dumps([dict(q, question=f"(Today is {q.get('question_date', '')}.) {q['question']}")
                                 for q in json.load(open(DEV))]))
    if a.analyze:
        analyze(out, variants, a.budget, [q['id'] for q in qs], root)
        return
    root.mkdir(parents=True, exist_ok=True)
    size = -(-len(qs) // max(1, a.batches))
    chunks = [qs[i:i + size] for i in range(0, len(qs), size)]
    built = []
    for k, chunk in enumerate(chunks, 1):
        with ThreadPoolExecutor(a.workers) as ex:
            for qid, rc, tail in ex.map(lambda q: build(q['id'], root, a.budget), chunk):
                if rc:
                    print('BUILD FAILED', qid, tail.replace('\n', ' | '), flush=True)
        for name in [v for v in variants if v in EXTRA]:
            with ThreadPoolExecutor(a.workers) as ex:
                for qid, rc, tail in ex.map(lambda q: build_extra(q['id'], root, a.budget, name), chunk):
                    if rc:
                        print(f'BUILD FAILED ({name})', qid, tail.replace('\n', ' | '), flush=True)
        ok = [q for q in chunk if (root / q['id'] / f'.built-b{a.budget}').exists()
              and all((root / q['id'] / f'.built-b{a.budget}-{v}').exists() for v in variants if v in EXTRA)]
        built += ok
        if a.build_only:
            continue
        jobs = [(q['id'], label(v, a.budget), arm_dir(root, q['id'], v, a.budget), qfile, out) for q in ok for v in variants]
        with ThreadPoolExecutor(a.workers) as ex:
            for qid, lab, rc, tail in ex.map(run, jobs):
                if rc:
                    print('RUN FAILED', qid, lab, rc, tail.replace('\n', ' | '), flush=True)
        if k < len(chunks):
            u = usage7d()
            print(json.dumps({'batch': k, 'of': len(chunks), 'questions_so_far': len(built), 'usage_7d': u}), flush=True)
            if u is None or u >= a.stop_usage:
                print(f'STOP after batch {k}: 7-day usage {u} (stop rule {a.stop_usage}; unreadable also stops)', flush=True)
                break
    if a.build_only:
        print(json.dumps({'built': len(built), 'of': len(qs)}))
        return
    if a.grade:
        for v in variants:
            r = subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'grade_eval.py'), '--questions', str(qfile),
                                '--results', str(out / label(v, a.budget)), '--judges', '3'], capture_output=True, text=True)
            if r.returncode:
                print('GRADE FAILED', v, (r.stdout + r.stderr)[-400:].replace('\n', ' | '), flush=True)
    print(json.dumps({'questions': len(qs), 'built': len(built), 'variants': variants, 'budget': a.budget, 'out': str(out)}))


if __name__ == '__main__':
    main()
