#!/usr/bin/env python3
"""LongMemEval-S answer runs on the DEV split: per-question memory-only arms built from each question's project, one
`claude -p` per question and arm, graded by grade_eval.py (Haiku x3 per-fact judge).

usage: lme_answers.py --ids smoke|all|ID,ID [--arms-root ~/Developer/cortex-arms-lme] [--out DIR] [--workers 4]
                      [--variants grep,bundle,best] [--build-only] [--grade]

Arms (tests/tools/build_arms_v2.py --iso, i.e. one path to history each):
  grep    shell grep/head/sed over the session archive only
  bundle  CORTEX v9 memory tools (memory_search hybrid, memory_open, memory_grep), default flags
  best    same + the overnight best configuration (leftover grep strip, dedupe/refill, dense weight 2, 3,000-char strip)
The question date is put in front of the question ("Today is ..."), as LongMemEval's reader protocol does. Only the
91 non-abstention questions with cited evidence are used (abstentions need a different grading rule). The test400
split is never touched by this tool: it reads questions-dev100.json only.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / 'tests' / 'eval-data' / 'public' / 'longmemeval'
DEV = DATA / 'questions-dev100.json'
BEST = ['CORTEX_STRIP=fill', 'CORTEX_STRIP_DEDUPE=1', 'CORTEX_STRIP_REFILL=1', 'CORTEX_EMBED_W_HI=2', 'CORTEX_STRIP_CHARS=3000']
ARMS = {'grep': 'grep-iso', 'bundle': 'cortex-hybrid-iso', 'best': 'cortex-hybrid-iso-best'}


def questions():
    qs = [q for q in json.load(open(DEV)) if q.get('refs') and q.get('group') != 'abstention' and not q['id'].endswith('_abs')]
    return qs


def build(qid, root):
    proj = DATA / 'projects' / qid
    base = [sys.executable, str(REPO / 'tests' / 'tools' / 'build_arms_v2.py'), str(root / qid), '--corpus', 'lme',
            '--project', str(proj), '--iso']
    r1 = subprocess.run(base + ['--only', 'grep,cortex-hybrid'], capture_output=True, text=True)
    extra = sum((['--extra-env', kv] for kv in BEST), [])
    r2 = subprocess.run(base + ['--only', 'cortex-hybrid', '--suffix=-best'] + extra, capture_output=True, text=True)
    return qid, r1.returncode, r2.returncode, (r1.stderr + r2.stderr)[-300:]


def run(job):
    qid, label, armdir, qfile, out = job
    r = subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'run_eval.py'), '--arm', str(armdir), '--name', label,
                        '--questions', str(qfile), '--ids', qid, '--out', str(out / label), '--workers', '1'],
                       capture_output=True, text=True)
    return qid, label, r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default='smoke')
    ap.add_argument('--arms-root', default=str(Path.home() / 'Developer' / 'cortex-arms-lme'))
    ap.add_argument('--out', default=str(REPO / 'tests' / 'results' / '2026-11-08' / 'lme-answers'))
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--variants', default='grep,bundle,best')
    ap.add_argument('--build-only', action='store_true')
    ap.add_argument('--grade', action='store_true')
    a = ap.parse_args()
    qs = questions()
    if a.ids == 'smoke':
        qs = qs[:3]
    elif a.ids != 'all':
        want = set(a.ids.split(','))
        qs = [q for q in qs if q['id'] in want]
    root, out = Path(a.arms_root), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    dated = []
    for q in json.load(open(DEV)):
        q = dict(q)
        q['question'] = f"(Today is {q.get('question_date', '')}.) {q['question']}"
        dated.append(q)
    qfile = out / 'questions-dated.json'
    qfile.write_text(json.dumps(dated))
    with ThreadPoolExecutor(a.workers) as ex:
        for qid, c1, c2, err in ex.map(lambda q: build(q['id'], root), [q for q in qs if not (root / q['id'] / 'lme' / ARMS['best']).exists()]):
            if c1 or c2:
                print('BUILD FAILED', qid, err, flush=True)
    if a.build_only:
        return
    jobs = [(q['id'], v, root / q['id'] / 'lme' / ARMS[v], qfile, out) for q in qs for v in a.variants.split(',')]
    with ThreadPoolExecutor(a.workers) as ex:
        for qid, label, rc in ex.map(run, jobs):
            if rc:
                print('RUN FAILED', qid, label, rc, flush=True)
    if a.grade:
        for v in a.variants.split(','):
            subprocess.run([sys.executable, str(REPO / 'tests' / 'tools' / 'grade_eval.py'), '--questions', str(qfile),
                            '--results', str(out / v), '--judges', '3'], capture_output=True)
    print(json.dumps({'questions': len(qs), 'variants': a.variants, 'out': str(out)}))


if __name__ == '__main__':
    main()
