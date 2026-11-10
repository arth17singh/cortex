#!/usr/bin/env python3
"""Test harness only (#64 stage 2): run a hook command, pass its stdout and exit code through unchanged, and append
what it produced to a log OUTSIDE the arm, so a run can show that the hook fired inside `claude -p` and exactly what it
injected (run_eval runs without session persistence, so no transcript records it).

usage, as a hook command:  python3 hook_tee.py <log.jsonl> -- '<hook command, one quoted string>'
The wrapped command runs through the shell exactly as Claude Code would run it (shipped commands start with
environment assignments such as CORTEX_PROFILE=candidate, which only a shell understands).

Amended 2026-11-10 (review before any answer): the fixed instruction the harness appends to every task prompt is
removed from the prompt the wrapped push sees (both pushes alike; the agent still gets the full prompt), so the pushes
search on the user's words only, as in stage 1; the inner timeout (12 s) stays below the hook's 15 s so a slow push is
logged as a timeout instead of vanishing; appends are locked (two sessions share a log).
"""
import fcntl, json, subprocess, sys, time

SUFFIX = 'Reply with your plan and first concrete steps; do not modify any files.'
INNER_TIMEOUT = 12


def strip_suffix(data):
    try:
        d = json.loads(data or '{}')
    except ValueError:
        return data, None
    p = str(d.get('prompt') or '')
    if p.rstrip().endswith(SUFFIX):
        d['prompt'] = p.rstrip()[:-len(SUFFIX)].rstrip()
        return json.dumps(d), d
    return data, d


def main():
    i = sys.argv.index('--')
    log, cmd = sys.argv[1], sys.argv[i + 1:]
    raw = sys.stdin.read()
    data, d = strip_suffix(raw)
    out, code, err = '', 0, ''
    t0 = time.time()
    try:
        r = subprocess.run(cmd[0] if len(cmd) == 1 else cmd, shell=len(cmd) == 1, input=data, capture_output=True,
                           text=True, timeout=INNER_TIMEOUT)
        out, code, err = r.stdout, r.returncode, r.stderr[-300:]
    except subprocess.TimeoutExpired:
        out, code, err = '', 'timeout', f'tee: timeout after {INNER_TIMEOUT}s'
    except Exception as e:          # noqa: BLE001  (a hook must never break the session)
        err = f'tee: {e}'
    sys.stdout.write(out)
    sys.stdout.flush()
    try:
        d = d if isinstance(d, dict) else {}
        ctx = ''
        if out.strip():
            try:
                ctx = json.loads(out)['hookSpecificOutput'].get('additionalContext', '')
            except (ValueError, KeyError, TypeError):
                ctx = out
        rec = {'ts': time.strftime('%Y-%m-%dT%H:%M:%S'), 'event': d.get('hook_event_name'), 'session': d.get('session_id'),
               'cwd': d.get('cwd'), 'prompt': (d.get('prompt') or '')[:300], 'stripped': data is not raw,
               'chars': len(ctx), 'context': ctx, 'exit': code, 'ms': int((time.time() - t0) * 1000), 'stderr': err}
        with open(log, 'a', encoding='utf-8') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(json.dumps(rec) + '\n')
            f.flush()
            fcntl.flock(f, fcntl.LOCK_UN)
    except Exception:               # noqa: BLE001
        pass
    sys.exit(code if isinstance(code, int) else 0)


if __name__ == '__main__':
    main()
