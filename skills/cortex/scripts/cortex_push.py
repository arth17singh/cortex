#!/usr/bin/env python3
"""CORTEX v9.1: switch the per-message memory push on or off on demand (`/cortex push on|off|status|clear`).

The push (cortex_inject.py, UserPromptSubmit) adds the most relevant memory items to each message before Claude
answers. It is off by default since v9.0 (research/EXPERIMENTS.md #62, #65, #67, #64 stage 2). This switch decides,
with the first match winning:
  1. this chat's switch     <tmp>/cortex-hook/<chat8>.push   (`/cortex push on|off`; lasts for the chat)
  2. the project's switch   memory/.push                     (`/cortex push on|off --project`)
  3. the CORTEX_PUSH environment variable ('1' on, '0' off)  (e.g. the `env` block of .claude/settings.json)
  4. the default (off)
Cross-chat news and pending items are not affected: they always arrive when there is something new.

usage: cortex_push.py on|off|status|clear [--project] [--if-unset] [--session SID] [--root DIR]
v9.2: `/cortex all` (a full backfill) switches the push on for the project with --if-unset, so an explicit
`/cortex push off --project` is never overridden.
"""
import argparse, os, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

DEFAULT = '0'
STATE = Path(tempfile.gettempdir()) / 'cortex-hook'


def _chat_file(session_id):
    sid = (session_id or '')[:8]
    return STATE / f'{sid}.push' if sid else None


def _read(f):
    try:
        v = f.read_text(encoding='utf-8').strip().lower() if f and f.is_file() else ''
    except OSError:
        v = ''
    return v if v in ('on', 'off') else ''


def effective(root, session_id=''):
    """(push on?, where the decision came from)."""
    v = _read(_chat_file(session_id))
    if v:
        return v == 'on', 'this chat'
    v = _read(Path(root) / 'memory' / '.push') if root else ''
    if v:
        return v == 'on', 'project (memory/.push)'
    env = os.environ.get('CORTEX_PUSH')
    if env in ('0', '1'):
        return env == '1', 'CORTEX_PUSH setting'
    return DEFAULT == '1', 'default'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['on', 'off', 'status', 'clear'])
    ap.add_argument('--project', action='store_true', help='switch the whole project instead of this chat')
    ap.add_argument('--if-unset', action='store_true', help='only set the switch if none is set yet (/cortex all uses this)')
    ap.add_argument('--session', default=os.environ.get('CLAUDE_SESSION_ID', ''))
    ap.add_argument('--root', default='.')
    a = ap.parse_args()
    import cortex_lib as L
    root = L.find_root(a.root, explicit=True) or Path(a.root).resolve()
    target = (Path(root) / 'memory' / '.push') if a.project else _chat_file(a.session)
    if a.action in ('on', 'off', 'clear'):
        if target is None:
            print('No chat id given: use --project, or pass --session <id>.')
            sys.exit(2)
        if a.action == 'clear':
            target.unlink(missing_ok=True)
        elif a.if_unset and _read(target):
            on, source = effective(root, a.session)
            print(f"The {'project' if a.project else 'chat'} switch is already set ({_read(target)}); left as is. "
                  f"The memory push is {'ON' if on else 'OFF'} now (decided by: {source}).")
            return
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(a.action + '\n', encoding='utf-8')
    on, source = effective(root, a.session)
    scope = 'project' if a.project else 'this chat'
    did = {'on': f'Push switched ON for {scope}.', 'off': f'Push switched OFF for {scope}.',
           'clear': f'Switch for {scope} cleared.', 'status': ''}[a.action]
    print(f"{did + ' ' if did else ''}The memory push is {'ON' if on else 'OFF'} now (decided by: {source}). "
          f"Cross-chat news and pending items arrive either way.")


if __name__ == '__main__':
    main()
