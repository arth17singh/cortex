#!/usr/bin/env python3
"""Post-install check for a CORTEX skill folder (v9.0 freeze, 2026-11-10). Local, no model calls.

usage: install_check.py [SKILL_DIR]     (default ~/.claude/skills/cortex)

Checks: every script compiles; the skill says v9.0; the per-message memory pack stays silent by default (CORTEX_PUSH
unset) in a real temporary CORTEX project; the session-start hook runs without error; the memory-tool server answers
initialize and lists its tools.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

TOOLS = {'memory_search', 'memory_open', 'memory_grep', 'memory_timeline', 'memory_brief', 'memory_record'}


def project(d):
    root = Path(d)
    (root / 'memory').mkdir()
    for f in ('INDEX.md', 'LEDGER.md'):
        (root / 'memory' / f).write_text('# x\n', encoding='utf-8')
    (root / 'CLAUDE.md').write_text('# P\n<!-- CORTEX:BEGIN v8 -->\nCORTEX memory.\n<!-- CORTEX:END -->\n', encoding='utf-8')
    return root


def main():
    skill = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / '.claude' / 'skills' / 'cortex').expanduser().resolve()
    s = skill / 'scripts'
    env = {k: v for k, v in os.environ.items() if k not in ('CORTEX_PUSH', 'CORTEX_STEER', 'CORTEX_NESTED', 'CLAUDE_PROJECT_DIR')}
    ok = True

    def check(name, cond, detail=''):
        nonlocal ok
        ok &= bool(cond)
        print(f"{'PASS' if cond else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")

    bad = []
    for f in sorted(s.glob('*.py')):
        try:
            compile(f.read_text(encoding='utf-8'), str(f), 'exec')      # syntax only; writes no .pyc
        except SyntaxError as e:
            bad.append(f'{f.name}: line {e.lineno}: {e.msg}')
    check('scripts compile', not bad, '; '.join(bad))
    check('skill says v9.1', 'CORTEX (v9.1)' in (skill / 'SKILL.md').read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory() as d:
        root = project(d)
        msg = json.dumps({'prompt': 'please reinstall the template packages from the repo', 'cwd': str(root),
                          'session_id': 'installchk01', 'hook_event_name': 'UserPromptSubmit'})
        r = subprocess.run([sys.executable, str(s / 'cortex_inject.py')], input=msg, capture_output=True, text=True,
                           cwd=str(root), env=env, timeout=60)
        check('memory pack silent by default (CORTEX_PUSH unset)', r.returncode == 0 and 'CORTEX memory relevant' not in r.stdout,
              f'exit {r.returncode}, {len(r.stdout)} chars out')
        r = subprocess.run([sys.executable, str(s / 'cortex_push.py'), 'status', '--session', 'installchk01', '--root', str(root)],
                           capture_output=True, text=True, cwd=str(root), env=env, timeout=60)
        check('/cortex push status works (off by default)', r.returncode == 0 and 'OFF now' in r.stdout, r.stdout.strip()[:120])
        ss = json.dumps({'hook_event_name': 'SessionStart', 'source': 'startup', 'cwd': str(root), 'session_id': 'installchk01'})
        r = subprocess.run([sys.executable, str(s / 'cortex_hook.py')], input=ss, capture_output=True, text=True,
                           cwd=str(root), env=env, timeout=60)
        check('session-start hook runs', r.returncode == 0 and 'Traceback' not in r.stderr, (r.stderr or '')[-160:].strip())
        reqs = [{'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                 'params': {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'install_check', 'version': '1'}}},
                {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
                {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'}]
        r = subprocess.run([sys.executable, str(s / 'cortex_mcp.py')], input='\n'.join(json.dumps(x) for x in reqs) + '\n',
                           capture_output=True, text=True, cwd=str(root), env=dict(env, CLAUDE_PROJECT_DIR=str(root)), timeout=60)
        names = set()
        for line in r.stdout.splitlines():
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get('id') == 2:
                names = {t.get('name') for t in (o.get('result') or {}).get('tools', [])}
        check('memory-tool server lists its tools', TOOLS <= names, f'missing: {sorted(TOOLS - names)}' if not TOOLS <= names else '')
    print('ALL CHECKS PASSED' if ok else 'SOME CHECKS FAILED')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
