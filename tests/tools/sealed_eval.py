#!/usr/bin/env python3
"""Sealed evaluator for the protected LongMemEval split (protocol of 2026-11-08, research/EXPERIMENTS.md).

usage: sealed_eval.py --set lme-test300|lme-final100|lme-dev-smoke --name RUN --variants grep,bundle[,...]
                      [--budget 0] [--workers 4] [--stop-usage 0.75] [--final] [--allow-extra-look]
                      [--p47 [--budgets 0,24000] [--strip-recall]]

Only this process reads the protected questions and answers. It builds the per-question arms, runs one `claude -p`
per question and arm (tests/tools/lme_answers.py machinery), grades them (grade_eval.py, Haiku x3 per-fact judge) and
prints TOTALS ONLY: per-arm mean score and verdict counts, characters and tokens read, calls, time and cost, means
per question type, and paired differences with 95% bootstrap intervals. Questions, answers, transcripts, grades and
logs stay under ~/Developer/cortex-sealed/ (outside the repo's results tree) and must never be opened by the
developing agent. test400 is split blind by sha1(question id): the first 300 (sha1 order) are test300 for capped,
pre-registered looks; the last 100 are final100, refused without --final. Every look is appended to
~/Developer/cortex-sealed/looks.json; a 6th look on test300 is refused without --allow-extra-look.
`lme-dev-smoke` sends the first 3 dev questions through the identical pipeline (not sealed) to test it.
"""
import argparse, hashlib, json, subprocess, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lme_answers as LA  # noqa: E402

SEALED = Path.home() / 'Developer' / 'cortex-sealed'
TEST = LA.DATA / 'questions-test400.json'
MAX_LOOKS = 5
EXTRA_PROFILES = {'candidate': ['CORTEX_PROFILE=candidate']}     # profile arms (cortex_lib.PROFILES)
# protocol #47 arms (--p47): name -> (builder arm, extra env, native shell/file tools kept)
P47 = {'kw': ('cortex-hybrid', ['--embed-model=none'], False),      # #60 (amended): CORTEX alone, keyword-only (the shipped default)
       'gc-kw': ('grep-cortex', ['--embed-model=none'], True),     # #60 as first registered: grep + keyword-only CORTEX
       'grep': ('grep', [], True), 'gc': ('grep-cortex', [], True), 'gc-cand': ('grep-cortex', ['CORTEX_PROFILE=candidate'], True),
       'bundle': ('cortex-hybrid', [], False), 'cand': ('cortex-hybrid', ['CORTEX_PROFILE=candidate'], False),
       # cand2 = candidate + the free context components C3 (duplicate folding), C4 (bounded open), C8 (lean surface)
       'cand2': ('cortex-hybrid', ['CORTEX_PROFILE=candidate', 'CORTEX_GREP_DEDUPE=1', 'CORTEX_OPEN_CHARS=12000', 'CORTEX_TOOLS=lean'], False),
       'gc-cand2': ('grep-cortex', ['CORTEX_PROFILE=candidate', 'CORTEX_GREP_DEDUPE=1', 'CORTEX_OPEN_CHARS=12000', 'CORTEX_TOOLS=lean'], True),
       # #54 search-first gate: #49's G+C-cand + CORTEX_SEARCH_FIRST=1
       'gc-cand-sf': ('grep-cortex', ['CORTEX_PROFILE=candidate', 'CORTEX_SEARCH_FIRST=1'], True),
       # #55: the same arm on the fixed gate (d64fa70); a new name keeps its results apart from the void #54 arm
       'gc-cand-sf2': ('grep-cortex', ['CORTEX_PROFILE=candidate', 'CORTEX_SEARCH_FIRST=1'], True)}
LEAN_VARIANTS = ('cand2', 'gc-cand2')
P47_FLAGS = ['--fair-grep', '--call-chars', '29500', '--call-ceil', '12', '--no-inject']


def arm_dir(root, qid, variant, budget):
    b = f'-b{budget}' if budget else ''
    name = {'grep': f'grep-iso{b}', 'bundle': f'cortex-hybrid-iso{b}'}.get(variant, f'cortex-hybrid-iso{b}-{variant}')
    return root / qid / 'lme' / name


def cond(cap):
    return 'free' if not cap else f'cap{cap}'


def p47_dir(root, qid, v, cap):
    arm = P47[v][0]
    return root / qid / 'lme' / f'{arm}-iso-{v}-{cond(cap)}'


def p47_build(qid, root, v, cap):
    mark = root / qid / f'.built-{v}-{cond(cap)}'
    if mark.exists():
        return qid, 0, ''
    arm, extra, _ = P47[v]
    r = subprocess.run([sys.executable, str(HERE / 'build_arms_v2.py'), str(root / qid), '--corpus', 'lme',
                        '--project', str(LA.DATA / 'projects' / qid), '--iso', '--only', arm, '--ctx-cap', str(cap),
                        *P47_FLAGS, f'--suffix=-{v}-{cond(cap)}'] + sum(([kv] if kv.startswith('--') else ['--extra-env', kv] for kv in extra), [])
                       + (['--lean-rules'] if v in LEAN_VARIANTS else []),
                       capture_output=True, text=True)
    if not r.returncode:
        mark.write_text('ok\n')
    return qid, r.returncode, (r.stdout + r.stderr)[-600:]


def p47_run(job):
    qid, lab, armdir, qfile, out, native = job
    dis = LA.BASE_DISALLOW + ('' if native else ',Bash,Read,Grep,Glob')
    r = subprocess.run([sys.executable, str(HERE / 'run_eval.py'), '--arm', str(armdir), '--name', lab, '--questions', str(qfile),
                        '--ids', qid, '--out', str(out / lab), '--workers', '1', '--effort', 'medium', '--timeout', '300',
                        '--disallow', dis], capture_output=True, text=True)
    return qid, lab, r.returncode, (r.stdout + r.stderr)[-400:]


def eligible(qs):
    """Same filter as the dev answer runs (#31): questions with evidence refs, abstention excluded."""
    return [q for q in qs if q.get('refs') and q.get('group') != 'abstention' and not str(q['id']).endswith('_abs')]


def split(name):
    if name == 'lme-dev-smoke':
        return LA.questions()[:3], LA.DEV
    if name == 'lme-dev':
        return LA.questions(), LA.DEV
    qs = sorted(eligible(json.load(open(TEST))), key=lambda q: hashlib.sha1(q['id'].encode()).hexdigest())
    return (qs[:300] if name == 'lme-test300' else qs[300:400]), TEST


def stream_tokens(stream):
    """(first-turn context, peak context, tokens processed over all turns, cost) from a run_eval stream."""
    use, cost = {}, None
    try:
        for line in open(stream, encoding='utf-8', errors='replace'):
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if m.get('type') == 'assistant' and isinstance(m.get('message'), dict) and m['message'].get('usage'):
                use[m['message'].get('id')] = m['message']['usage']
            elif m.get('type') == 'result':
                cost = m.get('total_cost_usd')
    except OSError:
        pass
    ctx = [u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0) + u.get('cache_read_input_tokens', 0)
           for u in use.values()]
    return (min(ctx), max(ctx), sum(ctx), cost) if ctx else (None, None, None, cost)


def per_question(out, lab, armroot, qids, variant, budget, p47=False, grades='grades.json'):
    gp = out / lab / grades
    g = json.load(open(gp)) if gp.exists() else {}
    g = {x['id']: x for x in g} if isinstance(g, list) else g
    rows = {}
    for q in qids:
        if q not in g:
            continue
        ad = p47_dir(armroot, q, variant, budget) if p47 else arm_dir(armroot, q, variant, budget)
        calls, chars, leaks = LA.tool_stats(out / lab / f'{q}.stream.jsonl', ad)
        first, peak, proc, cost = stream_tokens(out / lab / f'{q}.stream.jsonl')
        rp = out / lab / f'{q}.json'
        wall = (json.load(open(rp)).get('wall_ms') or 0) / 1000 if rp.exists() else None
        rows[q] = {'score': LA.SCORE.get(g[q].get('verdict'), 0.0), 'verdict': g[q].get('verdict'), 'calls': calls,
                   'chars': chars, 'leaks': leaks, 'first': first, 'peak': peak, 'processed': proc, 'cost': cost, 'wall': wall}
    return rows


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def totals(out, armroot, qs, variants, budget, p47=False, grades='grades.json'):
    qtype = {q['id']: q.get('category') or q.get('question_type') or 'other' for q in qs}
    lab = (lambda v: f'{v}-{cond(budget)}') if p47 else (lambda v: LA.label(v, budget))
    R = {v: per_question(out, lab(v), armroot, [q['id'] for q in qs], v, budget, p47, grades) for v in variants}
    res = {'n_questions': len(qs), 'arms': {}, 'pairs': {}, 'by_type': {}}
    for v, rows in R.items():
        vals = list(rows.values())
        res['arms'][v] = {'n_graded': len(vals), 'score': mean([r['score'] for r in vals]),
                          'verdicts': {k: sum(1 for r in vals if r['verdict'] == k) for k in ('correct', 'partial', 'wrong', 'error')},
                          **{k: mean([r[k] for r in vals]) for k in ('calls', 'chars', 'first', 'peak', 'processed', 'cost', 'wall')},
                          'leak_flags': sum(1 for r in vals if r['leaks'])}
    for i, a in enumerate(variants):
        for b in variants[i + 1:]:
            both = sorted(set(R[a]) & set(R[b]))
            if not both:
                continue
            p = {'n': len(both), 'changed': sum(1 for q in both if R[a][q]['score'] != R[b][q]['score'])}
            for k in ('score', 'chars', 'peak', 'processed'):
                d = [R[a][q][k] - R[b][q][k] for q in both if R[a][q][k] is not None and R[b][q][k] is not None]
                if d:
                    e, lo, hi = LA.boot(d)
                    p[k] = [round(e, 4), round(lo, 4), round(hi, 4)]
            res['pairs'][f'{a} - {b}'] = p
    for t in sorted(set(qtype.values())):
        ids = [q for q in qtype if qtype[q] == t]
        res['by_type'][t] = {'n': len(ids), **{v: mean([R[v][q]['score'] for q in ids if q in R[v]]) for v in variants}}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--set', required=True, choices=('lme-test300', 'lme-final100', 'lme-dev-smoke', 'lme-dev'))
    ap.add_argument('--p47', action='store_true', help='protocol #47 arms (fair grep, grep+CORTEX, CORTEX); --budget = cap in chars')
    ap.add_argument('--name', required=True)
    ap.add_argument('--variants', default='grep,bundle')
    ap.add_argument('--budget', type=int, default=0, help='tool-call budget (0 = free search)')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--stop-usage', type=float, default=0.75)
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--allow-extra-look', action='store_true')
    ap.add_argument('--budgets', help='--p47 only: several caps in one look, e.g. 0,24000 (one invocation = one look)')
    ap.add_argument('--arms-root', help='lme-dev only: arms folder outside the repo (default ~/Developer/cortex-arms-p47-lme/arms)')
    ap.add_argument('--strip-recall', action='store_true', help='grade without the CORTEX recall line (CORTEX_JUDGE_STRIP_RECALL=1)')
    ap.add_argument('--report-grades', choices=('grades.json', 'grades-v2.json'),
                    help='report only: totals of a FINISHED run (same arguments) from these grades; runs and grades nothing, registers no look')
    a = ap.parse_args()
    if a.set == 'lme-final100' and not a.final:
        sys.exit('final100 is reserved for the final claim: pass --final only for that run')
    sealed = a.set not in ('lme-dev-smoke', 'lme-dev')
    base = SEALED if sealed else LA.REPO / 'tests' / 'results' / ('p47-lme' if a.set == 'lme-dev' else 'sealed-smoke')
    looks_f = SEALED / 'looks.json'
    SEALED.mkdir(parents=True, exist_ok=True)
    looks = json.load(open(looks_f)) if looks_f.exists() else []
    if a.set == 'lme-test300' and sum(1 for x in looks if x['set'] == 'lme-test300') >= MAX_LOOKS and not a.allow_extra_look \
            and not a.report_grades:
        sys.exit(f'{MAX_LOOKS} looks on test300 already used; a further look needs --allow-extra-look and a ledger entry')
    variants = a.variants.split(',')
    unknown = [v for v in variants if v not in P47] if a.p47 else \
        [v for v in variants if v not in ('grep', 'bundle', 'best') and v not in LA.EXTRA and v not in EXTRA_PROFILES]
    if unknown:
        sys.exit(f'unknown variants: {unknown}')
    LA.EXTRA.update(EXTRA_PROFILES)
    qs, src = split(a.set)
    out = base / 'runs' / a.name
    armroot = SEALED / 'arms' if sealed else Path.home() / 'Developer' / ('cortex-arms-p47-lme' if a.set == 'lme-dev' else 'cortex-sealed-smoke') / 'arms'   # arms live outside the repo
    if a.arms_root and not sealed:
        armroot = Path(a.arms_root).expanduser()
    if a.report_grades:                                                        # report only: a finished run, totals only
        return report_only(a, qs, variants, out, armroot)
    out.mkdir(parents=True, exist_ok=True)
    armroot.mkdir(parents=True, exist_ok=True)
    qfile = out / 'questions-dated.json'
    qfile.write_text(json.dumps([dict(q, question=f"(Today is {q.get('question_date', '')}.) {q['question']}") for q in qs]))
    log = open(out / 'run.log', 'a')
    commit = subprocess.run(['git', '-C', str(LA.REPO), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    look = {'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'set': a.set, 'name': a.name, 'variants': variants,
            'budget': a.budget, 'commit': commit, 'n': len(qs)}
    if a.budgets:
        look['budgets'] = [int(x) for x in a.budgets.split(',')]
    if a.strip_recall:
        look['strip_recall'] = True
    if sealed:
        looks.append(look)
        looks_f.write_text(json.dumps(looks, indent=1))
    fails = defaultdict(int)
    if a.p47:
        return run_p47(a, qs, variants, out, armroot, qfile, log, look, fails)
    with ThreadPoolExecutor(a.workers) as ex:                                   # arms (shared builder from #31)
        for qid, rc, tail in ex.map(lambda q: LA.build(q['id'], armroot, a.budget), qs):
            if rc:
                fails['build'] += 1
                log.write(f'BUILD FAILED {qid} {tail}\n')
    for v in [v for v in variants if v in LA.EXTRA]:
        with ThreadPoolExecutor(a.workers) as ex:
            for qid, rc, tail in ex.map(lambda q: LA.build_extra(q['id'], armroot, a.budget, v), qs):
                if rc:
                    fails[f'build-{v}'] += 1
                    log.write(f'BUILD FAILED ({v}) {qid} {tail}\n')
    ok = [q for q in qs if (armroot / q['id'] / f'.built-b{a.budget}').exists()
          and all((armroot / q['id'] / f'.built-b{a.budget}-{v}').exists() for v in variants if v in LA.EXTRA)]
    batches = [ok[i:i + 50] for i in range(0, len(ok), 50)]
    stopped = None
    for k, chunk in enumerate(batches, 1):
        jobs = [(q['id'], LA.label(v, a.budget), arm_dir(armroot, q['id'], v, a.budget), qfile, out) for q in chunk for v in variants]
        with ThreadPoolExecutor(a.workers) as ex:
            for qid, lab, rc, tail in ex.map(LA.run, jobs):
                if rc:
                    fails['run'] += 1
                    log.write(f'RUN FAILED {qid} {lab} {rc} {tail}\n')
        u = LA.usage7d()
        if u is None or u >= a.stop_usage:
            stopped = f'after batch {k} of {len(batches)}: 7-day usage {u}'
            break
    for v in variants:
        if not (out / LA.label(v, a.budget)).is_dir():
            fails[f'no-answers-{v}'] += 1
            continue
        r = subprocess.run([sys.executable, str(HERE / 'grade_eval.py'), '--questions', str(qfile),
                            '--results', str(out / LA.label(v, a.budget)), '--judges', '3'], capture_output=True, text=True)
        log.write(r.stdout[-2000:] + r.stderr[-2000:])
        if r.returncode:
            fails[f'grade-{v}'] += 1
    res = {'look': look, 'failures': dict(fails), 'stopped': stopped, 'built': len(ok),
           **totals(out, armroot, ok, variants, a.budget)}
    (out / 'summary.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))                                           # totals only, nothing per question


def report_only(a, qs, variants, out, armroot):
    """Totals of a finished run from the chosen grades file: no question is run or graded and no look is registered."""
    sp = out / 'summary.json'
    if not sp.exists():
        sys.exit(f'no finished run named {a.name} (its summary is written when the run ends): nothing reported')
    prev = json.load(open(sp))
    res = {'report_of': prev.get('look'), 'grades': a.report_grades, 'failures': prev.get('failures'), 'stopped': prev.get('stopped')}
    if a.p47:
        budgets = [int(x) for x in a.budgets.split(',')] if a.budgets else [a.budget]
        ok = [q for q in qs if all((armroot / q['id'] / f'.built-{v}-{cond(b)}').exists() for v in variants for b in budgets)]
        res['built'] = len(ok)
        if a.budgets:
            res['conditions'] = {cond(b): totals(out, armroot, ok, variants, b, p47=True, grades=a.report_grades) for b in budgets}
        else:
            res.update(totals(out, armroot, ok, variants, a.budget, p47=True, grades=a.report_grades))
    else:
        ok = [q for q in qs if (armroot / q['id'] / f'.built-b{a.budget}').exists()]
        res['built'] = len(ok)
        res.update(totals(out, armroot, ok, variants, a.budget, grades=a.report_grades))
    print(json.dumps(res, indent=1))                                           # totals only, nothing per question


def run_p47(a, qs, variants, out, armroot, qfile, log, look, fails):
    budgets = [int(x) for x in a.budgets.split(',')] if a.budgets else [a.budget]
    for b in budgets:
        for v in variants:
            with ThreadPoolExecutor(a.workers) as ex:
                for qid, rc, tail in ex.map(lambda q: p47_build(q['id'], armroot, v, b), qs):
                    if rc:
                        fails[f'build-{v}-{cond(b)}'] += 1
                        log.write(f'BUILD FAILED ({v} {cond(b)}) {qid} {tail}\n')
    ok = [q for q in qs if all((armroot / q['id'] / f'.built-{v}-{cond(b)}').exists() for v in variants for b in budgets)]
    stopped = None
    batches = [ok[i:i + 30] for i in range(0, len(ok), 30)]
    for k, chunk in enumerate(batches, 1):        # arms (and conditions) interleaved per question so machine load hits them alike
        jobs = [(q['id'], f'{v}-{cond(b)}', p47_dir(armroot, q['id'], v, b), qfile, out, P47[v][2])
                for q in chunk for b in budgets for v in variants]
        with ThreadPoolExecutor(a.workers) as ex:
            for qid, lab, rc, tail in ex.map(p47_run, jobs):
                if rc:
                    fails['run'] += 1
                    log.write(f'RUN FAILED {qid} {lab} {rc} {tail}\n')
        u = LA.usage7d()
        if u is None or u >= a.stop_usage:
            stopped = f'after batch {k} of {len(batches)}: 7-day usage {u}'
            break
    strip = {'CORTEX_JUDGE_STRIP_RECALL': '1'} if a.strip_recall else {}
    for b in budgets:
        for v in variants:
            d = out / f'{v}-{cond(b)}'
            if not d.is_dir():
                fails[f'no-answers-{v}-{cond(b)}'] += 1
                continue
            for tag, env in (('', {}), ('-v2', {'CORTEX_JUDGE_V2': '1'})):
                r = subprocess.run([sys.executable, str(HERE / 'grade_eval.py'), '--questions', str(qfile), '--results', str(d),
                                    '--judges', '3'], capture_output=True, text=True, env={**__import__('os').environ, **env, **strip})
                log.write(r.stdout[-2000:] + r.stderr[-2000:])
                if r.returncode:
                    fails[f'grade{tag}-{v}-{cond(b)}'] += 1
    if not a.budgets:                               # single condition: the original output, unchanged
        res = {'look': look, 'failures': dict(fails), 'stopped': stopped, 'built': len(ok),
               **totals(out, armroot, ok, variants, a.budget, p47=True)}
    else:
        res = {'look': look, 'failures': dict(fails), 'stopped': stopped, 'built': len(ok),
               'conditions': {cond(b): totals(out, armroot, ok, variants, b, p47=True) for b in budgets}}
    (out / 'summary.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))

if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:                    # never echo question content: the exception type only
        sys.exit(f'sealed_eval failed: {type(e).__name__} (details withheld; reproduce with --set lme-dev-smoke)')
