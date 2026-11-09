#!/usr/bin/env python3
"""Context-budget hook for eval arms (protocol #47): one script registered for PreToolUse and PostToolUse with no
matcher, so Bash, Grep, Read, Glob and MCP calls are treated identically in every arm.

  CORTEX_CTX_CAP     cumulative characters of tool output per session (0 = no cap: count only)
  CORTEX_CALL_CHARS  per-call ceiling applied to every tool alike (0 = none); equalises the hosts' own limits
  CORTEX_CALL_CEIL   loose safety ceiling on attempted calls (0 = none)

PostToolUse measures the text the tool returned (every string in tool_response), cuts it to the per-call ceiling
and to what is left of the cap, and returns it in the tool's own shape (hookSpecificOutput.updatedToolOutput), with
the same fixed marker in every arm. PreToolUse denies further calls once the cap or the call ceiling is spent, with
the same fixed message in every arm. State per session in $CLAUDE_PROJECT_DIR/.budget/<session>.ctx (locked); each
call's measured and delivered sizes are logged there for the run report."""
import copy, fcntl, json, os, sys
from pathlib import Path

MARK = '\n[output cut here: the tool-output budget for this question is used up]'
DENY = 'The tool-output budget for this question is used up. Answer now from what you have found; say what you could not confirm.'


def leaves(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from leaves(v)
    elif isinstance(x, list):
        for v in x:
            yield from leaves(v)


def cut(x, room):
    """Shape-preserving cut: string leaves are kept in order until `room` characters are used. Returns (new, used)."""
    if isinstance(x, str):
        return (x, len(x)) if len(x) <= room else (x[:max(0, room)], max(0, room))
    if isinstance(x, dict):
        out, used = {}, 0
        for k, v in x.items():
            out[k], u = cut(v, room - used)
            used += u
        return out, used
    if isinstance(x, list):
        out, used = [], 0
        for v in x:
            nv, u = cut(v, room - used)
            out.append(nv)
            used += u
        return out, used
    return x, 0


def mark(x):
    """Append the marker to the last non-empty string leaf (the text the model reads last)."""
    if isinstance(x, dict):
        keys = [k for k in x if isinstance(x[k], (str, dict, list))]
        for k in reversed(keys):
            if any(s for s in leaves(x[k])):
                if isinstance(x[k], str):
                    x[k] += MARK
                else:
                    mark(x[k])
                return x
    elif isinstance(x, list):
        for i in range(len(x) - 1, -1, -1):
            if any(s for s in leaves(x[i])):
                if isinstance(x[i], str):
                    x[i] += MARK
                else:
                    mark(x[i])
                return x
    return x


def main():
    cap = int(os.environ.get('CORTEX_CTX_CAP') or 0)
    per = int(os.environ.get('CORTEX_CALL_CHARS') or 0)
    ceil = int(os.environ.get('CORTEX_CALL_CEIL') or 0)
    try:
        ev = json.load(sys.stdin)
    except ValueError:
        return
    d = Path(os.environ.get('CLAUDE_PROJECT_DIR') or ev.get('cwd') or '.') / '.budget'
    d.mkdir(exist_ok=True)
    f = d / (str(ev.get('session_id') or 'none').replace('/', '_') + '.ctx')
    with open(f, 'a+') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0)
        try:
            st = json.loads(fh.read() or '{}')
        except ValueError:
            st = {}
        st.setdefault('used', 0)
        st.setdefault('calls', 0)
        st.setdefault('log', [])
        out = None
        if ev.get('hook_event_name') == 'PreToolUse':
            if (cap and st['used'] >= cap) or (ceil and st['calls'] >= ceil):
                st['log'].append({'tool': ev.get('tool_name'), 'denied': True})
                out = {'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                              'permissionDecisionReason': DENY}}
            else:
                st['calls'] += 1
        elif ev.get('hook_event_name') == 'PostToolUse':
            resp = ev.get('tool_response')
            size = sum(len(s) for s in leaves(resp))
            room = size
            if per:
                room = min(room, per)
            if cap:
                room = min(room, max(0, cap - st['used']))
            if room < size:
                new, used = cut(copy.deepcopy(resp), room)
                new = mark(new)
                out = {'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'updatedToolOutput': new}}
                if str(ev.get('tool_name', '')).startswith('mcp__'):
                    out['hookSpecificOutput']['updatedMCPToolOutput'] = new
            else:
                used = size
            st['used'] += used
            st['log'].append({'tool': ev.get('tool_name'), 'size': size, 'delivered': used})
        fh.seek(0)
        fh.truncate()
        fh.write(json.dumps(st))
    if out:
        print(json.dumps(out))


if __name__ == '__main__':
    main()
