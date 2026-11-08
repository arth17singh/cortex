#!/usr/bin/env python3
"""PreToolUse hook for eval arms: a hard budget of N tool calls per session (--max-turns is not a call budget,
parallel calls share a turn). Budget from CORTEX_TOOL_BUDGET; counts kept in $CLAUDE_PROJECT_DIR/.budget/<session>.
After N calls every further call is denied with a message telling the agent to answer from what it has."""
import fcntl, json, os, sys
from pathlib import Path


def main():
    n = int(os.environ.get('CORTEX_TOOL_BUDGET') or 0)
    if n <= 0:
        return
    try:
        ev = json.load(sys.stdin)
    except ValueError:
        return
    d = Path(os.environ.get('CLAUDE_PROJECT_DIR') or ev.get('cwd') or '.') / '.budget'
    d.mkdir(exist_ok=True)
    f = d / (str(ev.get('session_id') or 'none').replace('/', '_') + '.n')
    with open(f, 'a+') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        used = int(fh.read().strip() or 0)
        if used >= n:
            print(json.dumps({'hookSpecificOutput': {
                'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                'permissionDecisionReason': f'Tool budget of {n} calls is used up. Answer now from what you have found; '
                                            'say what you could not confirm.'}}))
            return
        fh.seek(0)
        fh.truncate()
        fh.write(str(used + 1))


if __name__ == '__main__':
    main()
