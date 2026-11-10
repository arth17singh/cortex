"""Shared by the #64 stage 2 guard (arm_guard.py, PreToolUse) and the reading's leak backstop (p64s2_reading.leaks):
which paths in a tool call lie outside the arm folder. Only path arguments count: a Read/Grep/Glob `path` or
`file_path`, and shell tokens that look like paths outside (/Users/..., /Volumes/..., '/', ~ or ~/..., '..' or anything
with '../'); search patterns and memory tools are never paths. Relative tokens resolve against the session's current
directory when it is known (an agent that cd'ed into chats/ may read ../CLAUDE.md)."""
import os, re, shlex

PATHLIKE = re.compile(r'^(?:/Users(?:/|$)|/Volumes(?:/|$)|/$|~(?:/|$)|\.\.(?:/|$))')
DENY_MARK = 'only allows reading inside the current project folder'


def outside_paths(tool_name, tool_input, arm, cwd=None, relative=True):
    if (tool_name or '').startswith('mcp__') or not isinstance(tool_input, dict):
        return []
    own = os.path.normpath(str(arm))
    base = os.path.normpath(str(cwd)) if cwd else own
    if not (base == own or base.startswith(own + os.sep)):
        base = own

    def inside(c):
        q = os.path.normpath(os.path.join(base, os.path.expanduser(c)))
        return q == own or q.startswith(own + os.sep)

    cands = [str(tool_input.get(k) or '').strip() for k in ('path', 'file_path') if str(tool_input.get(k) or '').strip()]
    cmd = str(tool_input.get('command') or '')
    if cmd:
        try:
            toks = shlex.split(cmd, posix=True)
        except ValueError:
            toks = cmd.split()
        for tok in toks:
            tok = tok.split('=', 1)[1] if tok.startswith('-') and '=' in tok else tok
            tok = tok.strip().rstrip(';|&)').lstrip('(')        # shell punctuation glued to a path
            if PATHLIKE.match(tok) or '../' in tok:
                cands.append(tok)
    if not relative:
        cands = [c for c in cands if not (c == '..' or c.startswith('../') or ('../' in c and not c.startswith(('/', '~'))))]
    return [c for c in cands if not inside(c)]
