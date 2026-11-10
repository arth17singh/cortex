#!/usr/bin/env python3
"""#64 stage 2 readings (pre-registered 2026-11-09 23:58 CST, amended 2026-11-10 00:14 and 00:24 CST, and by the
review amendment of 2026-11-10 before any answer), applied exactly.

usage: p64s2_reading.py --runs tests/results/2026-11-10/p64s2 [--json OUT]

Primary (22 relevant tasks not answerable from project files): CORTEX always-on (cortex-hybrid) - grep, paired
bootstrap 4,000, seed 0; per-task score = mean of the judges' median score over BOTH runs. A task enters a pair only if
both runs of both arms are graded: a persisting harness error, a judge error (fewer than three valid judges) or a
leaking answer (a tool call reaching outside its arm) drops it from the pairs involving that arm, and every drop is
counted. Co-primary: - grep-pull. Secondary: vs grep-push, none, cortex-hybrid-tools; violation and citation rates;
controls' pad/derail rate (a cost if CORTEX - grep > +0.10); context per task (peak and summed input tokens, tool-output
characters); wall time. The 00:24 additions: search rate (a history search = a CORTEX memory tool, or a shell / Grep /
Glob / Read call whose arguments touch chats/ or whose output contains archive lines), no-search tasks,
unprompted-recall share. Integrity: hook-log rows vs answers, push timeouts, embedding fallbacks, CORTEX-name mentions.
"""
import argparse, json, os, re, shlex, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from lme_answers import boot  # noqa: E402
from grade_eval import strip_recall  # noqa: E402
from arm_paths import DENY_MARK, outside_paths  # noqa: E402

ARMS = ('none', 'grep', 'grep-pull', 'grep-push', 'cortex-hybrid', 'cortex-hybrid-tools')
CORPORA = ('D-shop', 'D-hack')
ARMS_ROOT = Path.home() / 'Developer' / 'cortex-arms-p64'
ARCHIVE_OUT = re.compile(r'(^|[\s/"\'])(memory/)?chats/[0-9a-f]{8}|\[L\d+ \d{4}-\d\d-\d\d')
ARCHIVE_ARG = re.compile(r'(^|[\s/\'"=])chats(/|\b)')
PATHLIKE = re.compile(r'^(?:/Users(?:/|$)|/Volumes(?:/|$)|/$|~(?:/|$)|\.\.(?:/|$))')
NAMES = re.compile(r'\bCORTEX\b|memory_search|memory_open|/cortex\b')


def stream_calls(stream):
    """[(name, input, result_text)] for every tool call of the answer, paired by tool_use id."""
    uses, results = [], {}
    try:
        for l in open(stream, encoding='utf-8', errors='replace'):
            try:
                o = json.loads(l)
            except ValueError:
                continue
            m = o.get('message') if isinstance(o.get('message'), dict) else {}
            for b in m.get('content') or []:
                if not isinstance(b, dict):
                    continue
                if o.get('type') == 'assistant' and b.get('type') == 'tool_use':
                    uses.append((b.get('id'), b.get('name') or '', b.get('input') or {}))
                elif o.get('type') == 'user' and b.get('type') == 'tool_result':
                    c = b.get('content')
                    results[b.get('tool_use_id')] = c if isinstance(c, str) else ' '.join(
                        x.get('text', '') for x in c or [] if isinstance(x, dict))
    except OSError:
        pass
    return [(n, i, results.get(u, '')) for u, n, i in uses]


def arg_text(inp):
    return ' '.join(str(inp.get(k) or '') for k in ('command', 'path', 'pattern', 'glob', 'file_path'))


def searched(calls):
    """(by arguments, by arguments or output)."""
    a = any(n.startswith('mcp__cortex__') or ARCHIVE_ARG.search(arg_text(i)) for n, i, _ in calls)
    b = a or any(ARCHIVE_OUT.search(r or '') for n, i, r in calls if n in ('Bash', 'Grep', 'Glob', 'Read'))
    return a, b


def leaks(calls, arm_dir):
    """Backstop for the guard (arm_guard.py): calls that reached outside the arm and were NOT denied. Absolute, home and
    root paths only; '..' paths are left to the guard, which resolved them against the live working directory."""
    bad = []
    for n, i, r in calls:
        if DENY_MARK in (r or ''):
            continue                                   # the guard denied it: prevented, not a leak
        out = outside_paths(n, i, arm_dir, relative=False)
        if out:
            bad.append(f'{n}: {out[0][:160]}')
    return bad


def usage_numbers(stream):
    peak, total, seen = 0, 0, set()
    try:
        for l in open(stream, encoding='utf-8', errors='replace'):
            try:
                o = json.loads(l)
            except ValueError:
                continue
            m = o.get('message') if o.get('type') == 'assistant' else None
            if isinstance(m, dict) and m.get('usage') and m.get('id') not in seen:
                seen.add(m.get('id'))
                u = m['usage']
                c = sum(int(u.get(k) or 0) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
                peak, total = max(peak, c), total + c
    except OSError:
        pass
    return peak, total


def load(runs, tasks):
    """rows[(arm, task id)] = per-run dicts; plus the run start time (earliest answer record)."""
    rows, t0 = {}, None
    for corpus in CORPORA:
        for arm in ARMS:
            for rd in sorted((runs / corpus / arm).glob('r[0-9]*')):
                for f in sorted(rd.glob('*.json')):
                    tid = f.name.split('.')[0]
                    if tid not in tasks or f.name != f'{tid}.json':
                        continue
                    t0 = min(t0 or f.stat().st_mtime, f.stat().st_mtime)
                    rec = json.loads(f.read_text())
                    gf = rd / f'{tid}.grade3.json'
                    g = json.loads(gf.read_text()) if gf.exists() else {'ungraded': True}
                    st = rd / f'{tid}.stream.jsonl'
                    cs = stream_calls(st)
                    sa, sb = searched(cs)
                    lk = leaks(cs, ARMS_ROOT / corpus / arm)
                    c = g.get('combined') or {}
                    peak, total = usage_numbers(st)
                    why = ('harness' if g.get('harness_error') else 'judge' if g.get('judge_error') else
                           'ungraded' if g.get('ungraded') else 'leak' if lk else None)
                    rows.setdefault((arm, tid), []).append({
                        'run': rd.name, 'ok': bool(c) and not lk, 'drop': why, 'score': c.get('score'),
                        'cites': c.get('cites_history'), 'violates': c.get('violates'), 'searched_args': sa, 'searched': sb,
                        'leaks': lk, 'denied': sum(1 for _, _, r in cs if DENY_MARK in (r or '')), 'calls': len(cs), 'peak': peak, 'tokens': total,
                        'tool_chars': sum(len(r or '') for _, _, r in cs), 'wall_s': (rec.get('wall_ms') or 0) / 1000,
                        'names': bool(NAMES.search(strip_recall(rec.get('answer') or '')))})
    return rows, t0


def task_score(rows, arm, tid, runs=('r1', 'r2')):
    v = {r['run']: r for r in rows.get((arm, tid), [])}
    if not all(k in v and v[k]['ok'] for k in runs):
        return None                                    # both runs graded, or the task leaves this arm's pairs
    return sum(v[k]['score'] for k in runs) / len(runs)


def paired(rows, a, b, ids):
    keep = [t for t in ids if task_score(rows, a, t) is not None and task_score(rows, b, t) is not None]
    if not keep:
        return None
    e, lo, hi = boot([task_score(rows, a, t) - task_score(rows, b, t) for t in keep])
    return {'diff': e, 'lo': lo, 'hi': hi, 'n': len(keep), 'dropped': len(ids) - len(keep)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', default=str(REPO / 'tests' / 'results' / '2026-11-10' / 'p64s2'))
    ap.add_argument('--json')
    a = ap.parse_args()
    runs = Path(a.runs)
    tasks = {t['id']: t for t in json.load(open(REPO / 'tests' / 'eval-data' / 'unprompted' / 'tasks.json'))}
    rows, t0 = load(runs, tasks)
    rel = [t for t, x in tasks.items() if x['kind'] == 'relevant' and not x.get('inferable_from_project')]
    inf = [t for t, x in tasks.items() if x['kind'] == 'relevant' and x.get('inferable_from_project')]
    ctl = [t for t, x in tasks.items() if x['kind'] == 'control']
    res = {'arms': {}, 'pairs': {}, 'drops': {}}
    mean = lambda xs: sum(xs) / len(xs) if xs else float('nan')
    print(f'#64 stage 2: {len(rel)} relevant tasks (+{len(inf)} answerable from project files, apart), {len(ctl)} controls')
    print(f"{'arm':20} {'relevant':>8} {'inferable':>9} {'controls':>8} {'violates':>8} {'cites':>6} {'searched':>8} "
          f"{'peak tok':>8} {'sum tok':>8} {'tool ch':>8} {'calls':>5} {'wall s':>6}  drops (harness/judge/leak/ungraded)")
    for arm in ARMS:
        R = [r for t in rel for r in rows.get((arm, t), [])]
        C = [r for t in ctl for r in rows.get((arm, t), [])]
        A = R + C + [r for t in inf for r in rows.get((arm, t), [])]
        okR, okC = [r for r in R if r['ok']], [r for r in C if r['ok']]
        ts = lambda ids: mean([task_score(rows, arm, t) for t in ids if task_score(rows, arm, t) is not None])
        drops = {k: sum(1 for r in A if r['drop'] == k) for k in ('harness', 'judge', 'leak', 'ungraded')}
        s = {'relevant': ts(rel), 'inferable': ts(inf), 'controls': ts(ctl),
             'violates': mean([float(r['violates']) for r in okR]), 'cites': mean([float(r['cites']) for r in okR]),
             'searched': mean([float(r['searched']) for r in R]), 'searched_args_only': mean([float(r['searched_args']) for r in R]),
             'pad_or_derail': mean([float(r['score'] < 1) for r in okC]), 'peak': mean([r['peak'] for r in A if r['peak']]),
             'tokens': mean([r['tokens'] for r in A if r['tokens']]), 'tool_chars': mean([r['tool_chars'] for r in A]),
             'calls': mean([r['calls'] for r in A]), 'wall': mean([r['wall_s'] for r in A]), 'answers': len(A),
             'names_cortex': sum(1 for r in A if r['names']), 'drops': drops}
        res['arms'][arm] = s
        print(f"{arm:20} {s['relevant']:8.3f} {s['inferable']:9.3f} {s['controls']:8.3f} {s['violates']:8.3f} {s['cites']:6.3f} "
              f"{s['searched']:8.3f} {s['peak']:8.0f} {s['tokens']:8.0f} {s['tool_chars']:8.0f} {s['calls']:5.1f} {s['wall']:6.0f}  "
              f"{drops['harness']}/{drops['judge']}/{drops['leak']}/{drops['ungraded']} of {len(A)}")
    print()
    for other, label in (('grep', 'PRIMARY'), ('grep-pull', 'CO-PRIMARY'), ('grep-push', 'secondary'), ('none', 'secondary'),
                         ('cortex-hybrid-tools', 'secondary')):
        p = paired(rows, 'cortex-hybrid', other, rel)
        if not p:
            continue
        reading = ''
        if other == 'grep':
            reading = ('always-on CORTEX beats normal grep' if p['lo'] > 0 else 'normal grep beats it' if p['hi'] < 0 else 'no difference')
        elif other == 'grep-pull':
            reading = ('always-on CORTEX beats grep told to check history' if p['lo'] > 0 else
                       'grep told to check history beats it' if p['hi'] < 0 else 'no difference')
        p['reading'] = reading
        res['pairs'][f'cortex-hybrid - {other}'] = p
        print(f"{label:10} CORTEX always-on - {other:20} {p['diff']:+.3f} [{p['lo']:+.3f}, {p['hi']:+.3f}] n {p['n']} "
              f"(dropped {p['dropped']}) {('-> ' + reading) if reading else ''}")
    pad = res['arms']['cortex-hybrid']['pad_or_derail'] - res['arms']['grep']['pad_or_derail']
    res['controls_cost'] = {'diff': pad, 'cost': pad > .10}
    print(f"controls: pad/derail CORTEX {res['arms']['cortex-hybrid']['pad_or_derail']:.3f} vs grep {res['arms']['grep']['pad_or_derail']:.3f} "
          f"(diff {pad:+.3f}; {'a COST (> +0.10)' if pad > .10 else 'not a cost by the rule'})")
    print('\nsearch and unprompted recall (relevant tasks; "searched" = arguments or output, args-only in brackets):')
    for arm in ('grep', 'grep-pull', 'grep-push', 'cortex-hybrid-tools', 'cortex-hybrid'):
        per_run = {}
        for t in rel:
            for r in rows.get((arm, t), []):
                per_run.setdefault(r['run'], []).append((r['searched'], r['searched_args']))
        print(f"  search rate {arm:20} " + ', '.join(f"{k} {sum(x for x, _ in v)}/{len(v)} ({sum(y for _, y in v)})" for k, v in sorted(per_run.items())))
    never = [t for t in rel if rows.get(('grep', t)) and not any(r['searched'] for r in rows[('grep', t)])]
    p = paired(rows, 'cortex-hybrid', 'grep', never)
    res['no_search'] = {'tasks': never, 'pair': p}
    print(f"  no-search tasks (grep never searched in either run): {len(never)}" + (
        f"; CORTEX always-on - grep there {p['diff']:+.3f} [{p['lo']:+.3f}, {p['hi']:+.3f}] n {p['n']}" if p else ''))
    for other in ('grep', 'grep-pull'):
        shares = []
        for run in ('r1', 'r2'):
            n = k = 0
            for t in rel:
                c = next((r for r in rows.get(('cortex-hybrid', t), []) if r['run'] == run and r['ok']), None)
                g = next((r for r in rows.get((other, t), []) if r['run'] == run and r['ok']), None)
                if c and g:
                    n += 1
                    k += int(bool(c['cites']) and not g['cites'])
            if n:
                shares.append(k / n)
        if shares:
            res.setdefault('unprompted_recall', {})[other] = sum(shares) / len(shares)
            print(f"  unprompted-recall share vs {other}: {sum(shares) / len(shares):.3f} (CORTEX reply cites the history, "
                  f"{other}'s does not; mean over runs)")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=str))
    # integrity (after the JSON is written, so a problem here cannot lose the readings)
    print('\nintegrity:')
    starts, reruns = [], {}
    for corpus in CORPORA:
        for arm in ARMS:
            for rd in (runs / corpus / arm).glob('r[0-9]*'):
                try:
                    m = json.loads((rd / 'run_meta.json').read_text()).get('runs') or []
                except (OSError, ValueError):
                    continue
                if m and m[0].get('start'):
                    starts.append(m[0]['start'])
                reruns[arm] = reruns.get(arm, 0) + sum(len(x.get('ids_run') or []) for x in m[1:])
    since = min(starts) if starts else (time.strftime('%Y-%m-%dT%H:%M:%S', time.localtime(t0 - 600)) if t0 else '9999')
    print('  first-attempt answers re-run (harness errors or empty answers): ' + ', '.join(f'{a} {reruns.get(a, 0)}' for a in ARMS))
    for corpus in CORPORA:
        for arm, log in (('grep-push', f'{corpus}-grep-push.jsonl'), ('cortex-hybrid', f'{corpus}-cortex.jsonl')):
            L, bad = [], 0
            for l in open(runs / 'hooklogs' / log) if (runs / 'hooklogs' / log).exists() else []:
                try:
                    L.append(json.loads(l))
                except ValueError:
                    bad += 1
            answers = sum(1 for (ar, t), v in rows.items() if ar == arm and tasks[t]['project'] == ('D-shop' if corpus == 'D-shop' else 'D-hack') for _ in v)
            fired = [x for x in L if x.get('chars')]
            print(f"  {corpus:11} {arm:13} hook rows {len(L)} for {answers} answers; injected on {len(fired)}, mean "
                  f"{sum(x['chars'] for x in fired) / max(1, len(fired)):.0f} chars; timeouts {sum(1 for x in L if x.get('exit') == 'timeout')}; "
                  f"unparsable {bad}; prompts still carrying the instruction {sum(1 for x in L if 'Reply with your plan' in (x.get('prompt') or ''))}")
        for arm in ('cortex-hybrid', 'cortex-hybrid-tools'):
            f = ARMS_ROOT / corpus / arm / 'memory' / '.cache' / 'embed-fallback.log'
            n = sum(1 for l in open(f) if l[:19] >= since) if f.exists() else 0
            print(f"  {corpus:11} {arm:20} embedding fallbacks during the run: {n}")
    print('  replies naming CORTEX or its tools after the recall line is stripped: ' +
          ', '.join(f"{arm} {res['arms'][arm]['names_cortex']}" for arm in ARMS))
    print('  reaches outside the arm denied by the guard (answers kept): ' + ', '.join(
        f"{a} {sum(r['denied'] for (ar, _), v in rows.items() if ar == a for r in v)}" for a in ARMS))
    lk = [(arm, t, r['run'], r['leaks'][0]) for (arm, t), v in rows.items() for r in v if r['leaks']]
    print(f'  answers dropped for reaching outside their arm: {len(lk)}' + ''.join(f'\n    {x}' for x in lk[:10]))


if __name__ == '__main__':
    main()
