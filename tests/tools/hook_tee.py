#!/usr/bin/env python3
"""Test harness only (#64 stage 2): run a hook command, pass its stdout and exit code through unchanged, and append
what it produced to a log OUTSIDE the arm, so a run can show that the hook fired inside `claude -p` and exactly what it
injected (run_eval runs without session persistence, so no transcript records it).

usage, as a hook command:  python3 hook_tee.py <log.jsonl> -- '<hook command, one quoted string>'
The wrapped command runs through the shell exactly as Claude Code would run it (shipped commands start with
environment assignments such as CORTEX_PROFILE=candidate, which only a shell understands).
"""
import json, subprocess, sys, time


def main():
    i = sys.argv.index('--')
    log, cmd = sys.argv[1], sys.argv[i + 1:]
    data = sys.stdin.read()
    out, code, err = '', 0, ''
    t0 = time.time()
    try:
        r = subprocess.run(cmd[0] if len(cmd) == 1 else cmd, shell=len(cmd) == 1, input=data, capture_output=True,
                           text=True, timeout=25)
        out, code, err = r.stdout, r.returncode, r.stderr[-300:]
    except Exception as e:          # noqa: BLE001  (a hook must never break the session)
        err = f'tee: {e}'
    sys.stdout.write(out)
    sys.stdout.flush()
    try:
        d = json.loads(data or '{}')
        ctx = ''
        if out.strip():
            try:
                ctx = json.loads(out)['hookSpecificOutput'].get('additionalContext', '')
            except (ValueError, KeyError, TypeError):
                ctx = out
        rec = {'ts': time.strftime('%Y-%m-%dT%H:%M:%S'), 'event': d.get('hook_event_name'), 'session': d.get('session_id'),
               'cwd': d.get('cwd'), 'prompt': (d.get('prompt') or '')[:300], 'chars': len(ctx), 'context': ctx,
               'exit': code, 'ms': int((time.time() - t0) * 1000), 'stderr': err}
        with open(log, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec) + '\n')
    except Exception:               # noqa: BLE001
        pass
    sys.exit(code)


if __name__ == '__main__':
    main()
