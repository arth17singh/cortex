#!/usr/bin/env python3
"""#64 stage 1 (judge-free, local; pre-registered 2026-11-09, ledger #64): does the needed history reach the agent
without being asked? Runs the two automatic pushes on every task prompt and scores evidence reach.

usage: push_reach.py [--tasks tests/eval-data/unprompted/tasks.json] [--json OUT]
"""
import argparse, json, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from lme_answers import boot  # noqa: E402
from p47_report import CORPUS  # noqa: E402

ROOT = Path.home() / 'Developer' / 'cortex-arms-p62'
INJECT = ROOT / '_skill' / 'scripts' / 'cortex_inject.py'
ENV = {'CORTEX_PROFILE': 'candidate', 'CORTEX_EMBED': 'all-minilm:l6-v2', 'CORTEX_NO_STALENESS': '1'}
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'[`*_>#|]', ' ', (s or '').lower())).strip()


def push(cmd, arm, prompt, sid, extra_env):
    data = json.dumps({'prompt': prompt, 'cwd': str(arm), 'session_id': sid, 'hook_event_name': 'UserPromptSubmit'})
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(arm), **extra_env)
    env.pop('CORTEX_NESTED', None)
    r = subprocess.run(cmd, input=data, capture_output=True, text=True, cwd=str(arm), env=env, timeout=180)
    try:
        return json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout.strip() else ''
    except (ValueError, KeyError):
        return ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tasks', default=str(REPO / 'tests' / 'eval-data' / 'unprompted' / 'tasks.json'))
    ap.add_argument('--json')
    a = ap.parse_args()
    tasks = json.load(open(a.tasks))
    rows = []
    for i, t in enumerate(tasks):
        arm = ROOT / CORPUS[t['project']] / 'cortex-hybrid-iso-cfull-ls'
        out = {'forced grep': push([sys.executable, str(HERE / 'greppush_hook.py')], arm, t['prompt'], f'reach-g-{i}', {}),
               'CORTEX push': push([sys.executable, str(INJECT)], arm, t['prompt'], f'reach-c-{i}', ENV)}
        quotes = [norm(ev['quote'])[:60] for ev in t.get('evidence') or [] if ev.get('chat', '') != 'all' and norm(ev.get('quote'))]
        row = {'id': t['id'], 'project': t['project'], 'kind': t['kind'], 'category': t.get('category'),
               'inferable': bool(t.get('inferable_from_project'))}
        for arm_name, text in out.items():
            hay = norm(text)
            found = sum(1 for q in quotes if q and q in hay)
            row[arm_name] = {'chars': len(text), 'injected': bool(text), 'quotes': len(quotes), 'found': found,
                             'reach': (found / len(quotes)) if quotes else None, 'reached': found > 0}
        rows.append(row)
    res = {'rows': rows, 'summary': {}}
    rel = [r for r in rows if r['kind'] == 'relevant' and not r['inferable']]
    ctl = [r for r in rows if r['kind'] == 'control']
    print(f'#64 stage 1: {len(rel)} relevant tasks (not inferable from project files), {len(ctl)} controls')
    for arm_name in ('forced grep', 'CORTEX push'):
        reach = [r[arm_name]['reach'] for r in rel if r[arm_name]['reach'] is not None]
        reached = sum(1 for r in rel if r[arm_name]['reached'])
        chars_rel = sum(r[arm_name]['chars'] for r in rel) / len(rel)
        inj_ctl = sum(1 for r in ctl if r[arm_name]['injected'])
        chars_ctl = sum(r[arm_name]['chars'] for r in ctl) / len(ctl) if ctl else 0
        res['summary'][arm_name] = {'mean_reach': sum(reach) / len(reach), 'tasks_reached': reached, 'n': len(rel),
                                    'chars_relevant': chars_rel, 'controls_injected': inj_ctl, 'chars_controls': chars_ctl}
        print(f"  {arm_name:12} reach {sum(reach) / len(reach):.3f} | tasks with any evidence {reached}/{len(rel)} | "
              f"injected {chars_rel:,.0f} chars on relevant prompts | controls: injected on {inj_ctl}/{len(ctl)}, {chars_ctl:,.0f} chars")
    d = [r['CORTEX push']['reach'] - r['forced grep']['reach'] for r in rel if r['CORTEX push']['reach'] is not None]
    e, lo, hi = boot(d)
    reading = 'CORTEX push reaches more' if lo > 0 else ('forced grep reaches more' if hi < 0 else 'no difference')
    res['paired'] = {'diff': [e, lo, hi, len(d)], 'reading': reading}
    print(f'  paired reach CORTEX - forced grep: {e:+.3f} [{lo:+.3f}, {hi:+.3f}] n {len(d)} -> {reading}')
    for r in rel:
        print(f"    {r['id']:7} {r['project']:6} {r['category'][:22]:22} grep {r['forced grep']['found']}/{r['forced grep']['quotes']}  CORTEX {r['CORTEX push']['found']}/{r['CORTEX push']['quotes']}")
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
