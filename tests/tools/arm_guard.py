#!/usr/bin/env python3
"""Test harness only (#64 stage 2, review amendment 2026-11-10, before any answer): a PreToolUse hook, identical in
every arm, that denies a tool call reaching outside the arm folder (arm_paths.outside_paths, shared with the reading's leak backstop: a Read/Grep/
Glob path or file_path, or a shell token that looks like a path outside: /Users/..., /Volumes/..., '/', ~ or ~/...,
'..' or anything with '../'). Past protocol-#47 answers did this 3.0% of the time (89 of 2,928), 37 of them into the
arms root or a sibling arm; denying is better than dropping the answer afterwards. Silent and exit 0 otherwise.
Same output shape as context_cap_hook.py's deny (hookSpecificOutput.permissionDecision).
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

DENY = ('This environment only allows reading inside the current project folder; that path is outside it. '
        'Work with the files in this folder.')


def main():
    try:
        d = json.loads(sys.stdin.read() or '{}')
        arm = os.environ.get('CLAUDE_PROJECT_DIR') or d.get('cwd') or ''
        if not arm:
            return
        from arm_paths import outside_paths
        if outside_paths(d.get('tool_name') or '', d.get('tool_input') or {}, arm, cwd=d.get('cwd'), relative=True):
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                                     'permissionDecisionReason': DENY}}))
    except Exception:          # noqa: BLE001  (a hook must never break the session)
        pass


if __name__ == '__main__':
    main()
