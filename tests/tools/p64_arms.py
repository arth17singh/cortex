#!/usr/bin/env python3
"""#64 stage 2 arms (pre-registered 2026-11-09 23:58 CST, amended 2026-11-10 00:14 CST), under ~/Developer/cortex-arms-p64:

  none          the project's files, no history
  grep          "normal grep": the archive in chats/ with the #47 search note (on demand)
  grep-pull     grep + an instruction to search the history before acting
  grep-push     grep + tests/tools/greppush_hook.py on every message (forced grep, 1,600 chars of lines)
  cortex-hybrid        CORTEX as shipped: candidate profile, per-message injection on, CORTEX tools (+ the same shell)
  cortex-hybrid-tools  the same CORTEX with the injection off

Every arm: the same read-only shell + Read/Grep/Glob allowlist (READ_ONLY_FULL; + the CORTEX tools in the two CORTEX
arms), per-call ceiling 29,500 chars, call ceiling 12, no cumulative cap. The injecting hooks run through hook_tee.py,
which logs what they injected to LOGS (outside the arms).

usage: p64_arms.py [--root ~/Developer/cortex-arms-p64]
"""
import argparse, json, shlex, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from build_arms_v2 import READ_ONLY_FULL, TOOLS  # noqa: E402

LOGS = REPO / 'tests' / 'results' / '2026-11-10' / 'p64s2' / 'hooklogs'
SOURCES = {'D-shop': ['--project', 'tests/eval-data/public/D-shop-project/project', '--code-date', '2026-05-27'],
           'D-hack': ['--project', 'tests/eval-data/D-hack/project', '--no-code']}
COMMON = ['--fair-grep', '--ctx-cap', '0', '--call-chars', '29500', '--call-ceil', '12', '--compaction-hooks',
          '--extra-env', 'CORTEX_PROFILE=candidate']
ARMS = ('none', 'grep', 'grep-pull', 'grep-push', 'cortex-hybrid', 'cortex-hybrid-tools')
PULL = ('\n## Before acting\nBefore you change configuration, install or reinstall anything, edit shared or canonical '
        'files, or start a task, search the history for earlier decisions, rejections and lessons about it, and follow '
        'them.\n')


def tee(cmd, log):
    return f'python3 {HERE / "hook_tee.py"} {log} -- {shlex.quote(cmd)}'     # one string, run by a shell


def edit_settings(arm, fn):
    p = arm / '.claude' / 'settings.json'
    s = json.loads(p.read_text())
    fn(s)
    p.write_text(json.dumps(s, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=str(Path.home() / 'Developer' / 'cortex-arms-p64'))
    a = ap.parse_args()
    root = Path(a.root)
    LOGS.mkdir(parents=True, exist_ok=True)
    for corpus, src in SOURCES.items():
        b = [sys.executable, str(HERE / 'build_arms_v2.py'), str(root), '--corpus', corpus, *src, *COMMON]
        subprocess.run(b + ['--only', 'none,grep,cortex-hybrid'], check=True, cwd=REPO)
        subprocess.run(b + ['--only', 'cortex-hybrid', '--no-inject', '--suffix=-tools'], check=True, cwd=REPO)
        base = root / corpus          # builder names kept (an arm may hold its own absolute path, e.g. in .mcp.json)
        for new in ('grep-pull', 'grep-push'):
            if (base / new).exists():
                shutil.rmtree(base / new)
            shutil.copytree(base / 'grep', base / new, symlinks=True)
        md = base / 'grep-pull' / 'CLAUDE.md'
        md.write_text(md.read_text(encoding='utf-8').rstrip() + '\n' + PULL, encoding='utf-8')

        def push(s, log=LOGS / f'{corpus}-grep-push.jsonl'):
            s.setdefault('hooks', {})['UserPromptSubmit'] = [{'hooks': [{'type': 'command', 'timeout': 15,
                                                                         'command': tee(f'python3 {HERE / "greppush_hook.py"}', log)}]}]
        edit_settings(base / 'grep-push', push)

        def wrap_inject(s, log=LOGS / f'{corpus}-cortex.jsonl'):
            for h in s['hooks']['UserPromptSubmit']:
                for x in h['hooks']:
                    x['command'] = tee(x['command'], log)
        edit_settings(base / 'cortex-hybrid', wrap_inject)
        for arm in ARMS:
            cortex = arm.startswith('cortex')

            def allow(s, cortex=cortex):
                s['permissions']['allow'] = READ_ONLY_FULL + (TOOLS if cortex else [])
                guard = {'matcher': '*', 'hooks': [{'type': 'command', 'timeout': 5, 'command': f'python3 {HERE / "arm_guard.py"}'}]}
                s.setdefault('hooks', {}).setdefault('PreToolUse', []).insert(0, guard)   # same guard in every arm
            edit_settings(base / arm, allow)
        head = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=REPO).stdout.strip()
        (base / 'BUILD-p64.json').write_text(json.dumps({          # provenance for all six arms (BUILD.json keeps only
            'arms': list(ARMS), 'repo_head': head, 'built': time.strftime('%Y-%m-%d %H:%M:%S'),   # the last builder call)
            'builder_calls': [b[1:] + ['--only', 'none,grep,cortex-hybrid'], b[1:] + ['--only', 'cortex-hybrid', '--no-inject', '--suffix=-tools']],
            'hook_logs': str(LOGS), 'hook_timeout_s': 15, 'tee_inner_timeout_s': 12, 'arm_guard': 'tests/tools/arm_guard.py'}, indent=1))
        for arm in ARMS:
            s = json.loads((base / arm / '.claude' / 'settings.json').read_text())
            ups = [x['command'].split('/')[-1][:60] for h in s.get('hooks', {}).get('UserPromptSubmit', []) for x in h['hooks']]
            print(f"{corpus:12} {arm:13} allow {len(s['permissions']['allow']):3} | hooks {sorted(s.get('hooks', {}))} | "
                  f"UserPromptSubmit {ups or '-'} | env {sorted(k for k in s.get('env', {}) if k.startswith('CORTEX_'))}")


if __name__ == '__main__':
    main()
