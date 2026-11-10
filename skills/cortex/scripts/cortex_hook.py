#!/usr/bin/env python3
"""CORTEX hooks for Claude Code (SessionStart, Stop). Registered in settings.json.

SessionStart (startup, resume, clear, compact): prints a short CORTEX line into the chat's context:
  this chat's session id and transcript, the recording mode, this chat's ledger row, and gaps in
  other (non-active) chats that need recovering.
Stop: if this chat is recording and its ledger `live` end is far behind the transcript, it returns
  a non-blocking nudge (additionalContext) asking Claude to log what's worth keeping and bump the
  ledger, silently (no reply text: the user sees the synced line). It never edits the ledger itself:
  only Claude may mark lines as covered, after it has actually logged them. Nudges are rate-limited per chat.

Both events also emit a `systemMessage` the user sees in their terminal: a one-line status at SessionStart,
and at Stop a 'synced' pulse (what changed in memory this turn, from file snapshots) plus any checkpoint nudge
(put `Logs: off` anywhere in memory/INDEX.md, or set CORTEX_QUIET=1, to silence it).

It is silent and exits 0 whenever the project has no CORTEX memory or anything goes wrong.
"""
import json, os, re, subprocess, sys, tempfile, time
from datetime import date
from pathlib import Path

NUDGE_EVERY = 150      # transcript lines between nudges
MIN_UNTRACKED = 60     # an untracked chat must be at least this long before the first nudge
HERE = Path(__file__).resolve().parent


def find_root(cwd):
    """The project root holding CORTEX memory. Prefers CLAUDE_PROJECT_DIR, so a `cd` elsewhere doesn't hide it."""
    for start in (os.environ.get('CLAUDE_PROJECT_DIR'), cwd, os.getcwd()):
        if not start:
            continue
        p = Path(start).resolve()
        for d in [p, *p.parents]:
            if (d / 'memory' / 'LEDGER.md').is_file() and (d / 'memory' / 'INDEX.md').is_file():
                return d
    return None


def count_lines(path):
    n = 0
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            n += chunk.count(b'\n')
    return n


def recording_mode(root):
    """The index's Recording value, found anywhere on its line (e.g. `Last updated: … · Recording: auto`).

    A missing line reads as 'auto (no Recording line)', which callers treat as auto and status flags.
    """
    for line in (root / 'memory' / 'INDEX.md').read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.search(r'\brecording:\s*(.+?)\s*(?:\u00b7|\||$)', line, re.I)
        if m and m.group(1):
            return m.group(1).strip()
    return 'auto (no Recording line)'


def memory_switch(root, session_id=''):
    """(switch, scope): switch is 'off' (no reading, no saving), 'read-off' (no reading, saving goes on) or None.

    Project switches live in the CLAUDE.md block (`/cortex off --project` and `/cortex pause --read --project`
    swap it for a stub); chat switches live in the chat's ledger Notes (`cortex off`, `reading off`).
    """
    head = cortex_block(root)[:60]
    if 'cortex-off' in head:
        return 'off', 'project'
    if 'paused-read' in head:
        return 'read-off', 'project'
    short = session_id[:8]
    if len(short) == 8:
        for row in (root / 'memory' / 'LEDGER.md').read_text(encoding='utf-8', errors='replace').splitlines():
            cells = [c.strip() for c in row.strip().strip('|').split('|')]
            if len(cells) >= 6 and cells[0].strip('`').startswith(short):
                notes = cells[5].lower()
                if 'cortex off' in notes:
                    return 'off', 'chat'
                if 'reading off' in notes:
                    return 'read-off', 'chat'
    return None, None


def ledger_row(root, session_id):
    """Return (state, ranges_text) for this chat, or (None, '')."""
    short = session_id[:8]
    if len(short) < 8:
        return None, ''
    for row in (root / 'memory' / 'LEDGER.md').read_text(encoding='utf-8', errors='replace').splitlines():
        cells = [c.strip() for c in row.strip().strip('|').split('|')]
        if len(cells) >= 4 and cells[0].strip('`').startswith(short):
            return cells[2].lower(), cells[3]
    return None, ''


KINDS = {'mined', 'live', 'skipped', 'paused'}  # keep in step with ledger_scan.py


def ranges(text):
    """'mined 1-1200; live 1201-2925, 2930; paused 500-' -> [(kind, a, b_or_None)], parsed like ledger_scan.py."""
    t = re.sub(r'\([^)]*\)', ' ', text.replace('`', '').replace('*', '')).replace('–', '-').replace('—', '-').lower()
    out, kind = [], None
    for part in re.split(r'[;,]', t):
        part = part.strip()
        m = re.fullmatch(r'(?:([a-z]+)\s+)?(\d+)\s*-\s*(\d*)', part) or re.fullmatch(r'(?:([a-z]+)\s+)?(\d+)()', part)
        if not m or not (m.group(1) or kind):
            continue
        kind = m.group(1) or kind
        if kind not in KINDS:
            continue
        a = int(m.group(2))
        out.append((kind, a, (int(m.group(3)) if m.group(3) else None) if '-' in part else a))
    return out


def logs_enabled(root):
    if os.environ.get('CORTEX_QUIET'):
        return False
    for line in (root / 'memory' / 'INDEX.md').read_text(encoding='utf-8', errors='replace').splitlines():
        if re.search(r'\blogs:\s*off\b', line, re.I):
            return False
    return True


MEMORY_BUDGET = 7000   # tokens: INDEX.md + preferences, a backstop for runaway lines only; the caps trigger first
WHERE_MAX_AGE = 14     # days before a dated "Where we are" bullet should move down to its L1 file
MAX_LOG_LINES = 15     # session logs with their own line in the map; older ones roll up into week/month lines
MAX_WEEK_LINES = 4     # week rollup lines; older weeks merge into month lines
MAX_MONTH_LINES = 6    # month rollup lines; older months merge into quarter lines
MAX_FOLDER_FILES = 10  # topic files listed one by one per folder; beyond this, a folder summary + _index.md
MAX_FOLDERS = 12       # folder lines in the topic map; beyond this, group related folders under area lines
MAX_PREF_LINES = 40    # one-line preferences
SELFTEST_EVERY = 5     # session logs created or changed since the last self-test before the next one is due
SELFTEST_GAP = 86400   # seconds: at most one self-test (and one reminder) a day
MAPS = ('_index.md', 'README.md')  # routing files, not topic files or session logs


def memory_stats(root):
    """Cheap filesystem facts: (memory L0 tokens, L1 topic files, L2 session logs)."""
    mem = root / 'memory'
    l0 = sum(f.stat().st_size for f in (mem / 'INDEX.md', mem / 'team' / 'user-preferences.md') if f.is_file())
    skip = {'sessions', 'log', '_templates', 'team'}
    l1 = [f for d in mem.iterdir() if d.is_dir() and d.name not in skip and not d.name.startswith('.')
          for f in d.glob('*.md') if f.name not in MAPS]
    l2 = [f for f in (mem / 'sessions').glob('*.md') if f.name not in MAPS]
    return l0 // 4, len(l1), len(l2)


def cortex_block(root):
    """The text between the CORTEX markers in the project's CLAUDE.md, or ''."""
    f = root / 'CLAUDE.md'
    if not f.is_file():
        return ''
    m = re.search(r'<!-- CORTEX:BEGIN.*?<!-- CORTEX:END -->', f.read_text(encoding='utf-8', errors='replace'), re.S)
    return m.group(0) if m else ''


def imports(text, base):
    """Paths of `@` imports in CLAUDE.md-style text, ignoring code fences and code spans (as Claude Code does)."""
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'`[^`\n]*`', ' ', text)
    for tok in re.findall(r'(?<!\S)@(\S+)', text):
        p = Path(os.path.expanduser(tok))
        yield (p if p.is_absolute() else base / p).resolve()


def l0_parts(root):
    """(rules tokens, memory tokens, rules state) for what this project loads in every chat.

    rules = the CORTEX block plus anything it imports other than the index and preferences
    (followed up to 4 hops, like Claude Code). state: 'current' (RULES.md matches the skill's copy),
    'differs', 'v4' (pre-v5 layout: no memory/RULES.md), 'broken' (an import target is missing) or 'none'.
    """
    mem = root / 'memory'
    memory_files = {(mem / 'INDEX.md').resolve(), (mem / 'team' / 'user-preferences.md').resolve()}
    memory = sum(f.stat().st_size for f in memory_files if f.is_file())
    block = cortex_block(root)
    rules, missing, seen = len(block.encode()), False, set()
    todo = [(t, 1) for t in imports(block, root)]
    while todo:
        path, hop = todo.pop()
        if path in memory_files or path in seen or hop > 4:
            continue
        seen.add(path)
        if not path.is_file():
            missing = True
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        rules += len(text.encode())
        todo += [(t, hop + 1) for t in imports(text, path.parent)]
    # a v5 project is compared with the v5 rules the skill still ships, so installing v7 doesn't flag every v5
    # project as out of date; `/cortex upgrade` (cortex_upgrade.py) moves a project to v7
    v7 = bool(block) and block.lstrip().startswith(('<!-- CORTEX:BEGIN v7', '<!-- CORTEX:BEGIN v8'))   # v8 too (fix 2026-11-10)
    rules_file = mem / 'RULES.md'
    master = HERE.parent / 'reference' / ('rules.md' if v7 or not (HERE.parent / 'reference' / 'rules-v5.md').is_file()
                                          else 'rules-v5.md')
    if not block:
        state = 'none'
    elif 'cortex-off' in block[:60]:
        state = 'off'
    elif 'paused-read' in block[:60]:
        state = 'read-off'
    elif missing:
        state = 'broken'
    elif not rules_file.is_file():
        state = 'v4'
    elif master.is_file() and rules_file.read_bytes() != master.read_bytes():
        state = 'differs'
    else:
        state = 'current'
    return rules // 4, memory // 4, state


def consolidation_reasons(root, mem_tok):
    """Why memory L0 should be consolidated now (empty list = it shouldn't). Structural caps come first."""
    mem, why = root / 'memory', []
    idx = (mem / 'INDEX.md').read_text(encoding='utf-8', errors='replace')
    m = re.search(r'^## Map: session logs.*?$(.*?)(?=^## |\Z)', idx, re.M | re.S)
    body = m.group(1) if m else ''
    logs = len(re.findall(r'^- `', body, re.M))       # one line per log
    weeks = len(re.findall(r'^- week ', body, re.M))   # rollups; quarter lines are uncapped (one per quarter)
    months = len(re.findall(r'^- month ', body, re.M))
    if logs > MAX_LOG_LINES:
        why.append(f"{logs} session logs with their own map line (cap {MAX_LOG_LINES}; roll older ones into week lines)")
    if weeks > MAX_WEEK_LINES:
        why.append(f"{weeks} week lines in the map (cap {MAX_WEEK_LINES}; merge older weeks into month lines)")
    if months > MAX_MONTH_LINES:
        why.append(f"{months} month lines in the map (cap {MAX_MONTH_LINES}; merge older months into quarter lines)")
    uncovered = uncovered_months(mem, body)
    if uncovered:
        why.append(f"older session logs from {', '.join(uncovered[:4])}{'…' if len(uncovered) > 4 else ''} "
                   f"have no week or month line in the map")
    t = re.search(r'^## Map: topic files.*?$(.*?)(?=^## |\Z)', idx, re.M | re.S)
    folder_lines = re.findall(r'^- `([^`]+)/`(.*)$', t.group(1), re.M) if t else []
    folders = len(folder_lines)
    # a bare pointer names _index.md but carries (almost) no nouns after its colon
    bare = [name for name, rest in folder_lines if '_index.md' in rest and rest.partition(':')[2].count(',') < 3]
    if bare:
        why.append(f"folder line{'s' * (len(bare) != 1)} without a noun summary: {', '.join(bare[:4])}"
                   f"{'…' if len(bare) > 4 else ''}")
    if folders > MAX_FOLDERS:
        why.append(f"{folders} folder lines in the topic map (cap {MAX_FOLDERS}; group related folders under area lines)")
    skip = {'sessions', 'log', '_templates', 'team'}
    for d in sorted(mem.iterdir()):
        if d.is_dir() and d.name not in skip and not d.name.startswith('.') and not (d / '_index.md').is_file():
            n = len([f for f in d.glob('*.md') if f.name not in MAPS])
            if n > MAX_FOLDER_FILES:
                why.append(f"{d.name}/ has {n} topic files listed one by one (cap {MAX_FOLDER_FILES}; "
                           f"give it a folder summary line and an _index.md)")
    old = stale_where(root)
    if old:
        why.append(f"{len(old)} \"Where we are\" bullet{'s' * (len(old) != 1)} older than {WHERE_MAX_AGE} days")
    prefs = mem / 'team' / 'user-preferences.md'
    if prefs.is_file():
        n = len(re.findall(r'^- ', prefs.read_text(encoding='utf-8', errors='replace'), re.M))
        if n > MAX_PREF_LINES:
            why.append(f"{n} preference lines (cap {MAX_PREF_LINES})")
    if mem_tok > MEMORY_BUDGET:
        why.append(f"memory L0 is {mem_tok:,} tokens (ceiling {MEMORY_BUDGET:,})")
    return why


def last_selftest(root):
    """(epoch of the last recorded self-test or 0, its line) from memory/log/selftest.md."""
    f = root / 'memory' / 'log' / 'selftest.md'
    if not f.is_file():
        return 0.0, ''
    for line in reversed(f.read_text(encoding='utf-8', errors='replace').splitlines()):
        m = re.match(r'^- (\d{4}-\d{2}-\d{2} \d{2}:\d{2})', line)
        if m:
            try:
                return time.mktime(time.strptime(m.group(1), '%Y-%m-%d %H:%M')), line[2:]
            except ValueError:
                pass
    return 0.0, ''


def selftest_due(root):
    """Number of session logs changed since the last self-test if one is due now, else 0.

    Off with `Selftest: off` in the index; never while recording is paused; at most once a day.
    """
    idx = (root / 'memory' / 'INDEX.md').read_text(encoding='utf-8', errors='replace')
    if re.search(r'\bselftest:\s*off\b', idx, re.I) or recording_mode(root).lower().startswith('paused'):
        return 0
    last, _ = last_selftest(root)
    if time.time() - last < SELFTEST_GAP:
        return 0
    changed = [f for f in (root / 'memory' / 'sessions').glob('*.md')
               if f.name not in MAPS and f.stat().st_mtime > last]
    return len(changed) if len(changed) >= SELFTEST_EVERY else 0


def uncovered_months(mem, log_map):
    """Months of logs listed only in sessions/README.md that no map line (log, week or month) covers."""
    readme = mem / 'sessions' / 'README.md'
    if not readme.is_file():
        return []
    listed = set(re.findall(r'(\d{4}-\d{2})-\d{2}_', readme.read_text(encoding='utf-8', errors='replace')))
    covered = set(re.findall(r'^- month (\d{4}-\d{2})', log_map, re.M))
    for y, q in re.findall(r'^- quarter (\d{4})-Q([1-4])', log_map, re.M):
        covered |= {f'{y}-{m:02d}' for m in range(3 * int(q) - 2, 3 * int(q) + 1)}
    covered |= set(re.findall(r'^- `(\d{4}-\d{2})-\d{2}_', log_map, re.M))
    for y, w in re.findall(r'^- week (\d{4})-W(\d{2})', log_map, re.M):
        for day in (1, 7):  # a week can span two months
            try:
                covered.add(date.fromisocalendar(int(y), int(w), day).strftime('%Y-%m'))
            except ValueError:
                pass
    return sorted(listed - covered)


def stale_where(root, days=WHERE_MAX_AGE):
    """Dated "Where we are" bullets older than `days`, excluding open items (those never age out)."""
    old, now = [], time.time()
    for b in where_we_are(root):
        m = re.search(r'\((\d{4}-\d{2}-\d{2})\)', b)
        if not m or b.lower().startswith('open:'):
            continue
        try:
            if now - time.mktime(time.strptime(m.group(1), '%Y-%m-%d')) > days * 86400:
                old.append(b)
        except ValueError:
            pass
    return old


STATE_DIR = Path(tempfile.gettempdir()) / 'cortex-hook'
LAYER_SKIP = ('.migrated', '_templates')


def read_state(path, default):
    """A per-chat state file, or `default` if it is missing or corrupt (a bad file must never silence the hook)."""
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def write_state(path, value):
    """Write atomically (temp file + rename), so a hook killed mid-write can't leave a corrupt file."""
    STATE_DIR.mkdir(exist_ok=True)
    tmp = path.with_suffix(f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(value))
    os.replace(tmp, path)


def snapshot(root):
    """{relative path: line count} for every memory file; the basis for the live 'synced' pulse."""
    snap = {}
    for f in (root / 'memory').rglob('*.md'):
        rel = f.relative_to(root / 'memory').as_posix()
        if not any(x in rel for x in LAYER_SKIP):
            snap[rel] = count_lines(f)
    return snap


def layer(rel):
    if rel == 'LEDGER.md':
        return 'ledger'
    if rel.rsplit('/', 1)[-1] in MAPS:
        return 'map'
    if rel.startswith('sessions/'):
        return 'L2'
    if rel.startswith('log/') or rel == 'CHANGELOG.md':
        return 'log'
    if rel == 'INDEX.md' or rel.startswith('team/'):
        return 'L0'
    return 'L1'


def short_name(rel):
    name = rel.rsplit('/', 1)[-1]
    if rel.startswith('sessions/') and len(name) > 34:
        name = name[:16] + '…' + name[-14:]
    return name if rel.startswith('sessions/') else rel


def pulse(old, new):
    """One-line summary of what changed in memory since the last snapshot, or ''."""
    parts = []
    for rel in sorted(set(old) | set(new)):
        o, n = old.get(rel), new.get(rel)
        if o == n or rel == 'LEDGER.md':
            continue
        if o is None:
            parts.append(f"{layer(rel)} {short_name(rel)} new ({n} lines)")
        elif n is None:
            parts.append(f"{layer(rel)} {short_name(rel)} removed")
        else:
            parts.append(f"{layer(rel)} {short_name(rel)} {n - o:+d}")
    if len(parts) > 4:
        parts = parts[:4] + [f"+{len(parts) - 4} more"]
    return ' · '.join(parts)


def age(seconds):
    for unit, size in (('d', 86400), ('h', 3600), ('m', 60)):
        if seconds >= size:
            return f"{int(seconds // size)}{unit} ago"
    return 'just now'


def freshest(root):
    files = [f for f in (root / 'memory').rglob('*.md')
             if f.name != 'LEDGER.md' and not any(x in f.as_posix() for x in LAYER_SKIP)]
    if not files:
        return None
    f = max(files, key=lambda x: x.stat().st_mtime)
    return age(time.time() - f.stat().st_mtime), f.relative_to(root / 'memory').as_posix()


def activity(root, days=7):
    """(sparkline, files) of memory files last touched on each of the last `days` days, oldest first.

    Each file counts once, on the day of its latest change (it measures files touched, not edits).
    """
    ticks = '▁▂▃▄▅▆▇█'
    counts = [0] * days
    today = time.mktime(time.strptime(time.strftime('%Y-%m-%d'), '%Y-%m-%d'))
    for f in (root / 'memory').rglob('*.md'):
        if f.name == 'LEDGER.md' or any(x in f.as_posix() for x in LAYER_SKIP):
            continue
        m = f.stat().st_mtime
        d = 0 if m >= today else int((today - m) // 86400) + 1
        if 0 <= d < days:
            counts[days - 1 - d] += 1
    top = max(counts) or 1
    spark = ''.join('·' if c == 0 else ticks[min(7, round(c / top * 7))] for c in counts)
    return spark, sum(counts)


def clean(text, n=56):
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)                 # [label](link) -> label
    text = re.sub(r'\s*\((?:[0-9a-f]{8} L[\d-]+|code: [^)]*)\)', '', text)  # source tags
    text = re.sub(r'[`*]', '', text).strip(' .')
    return text if len(text) <= n else text[:n - 1].rstrip() + '…'


def section(path, heading):
    """Bullet text under '## <heading>' in a markdown file; placeholders like <...> are ignored."""
    out, on = [], False
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if line.startswith('## '):
            on = heading.lower() in line.lower()
        elif on and line.lstrip().startswith(('- ', '* ')):
            t = line.lstrip()[2:].strip()
            if t and not t.startswith('<'):
                out.append(t)
    return out


def where_we_are(root):
    idx = root / 'memory' / 'INDEX.md'
    return section(idx, 'where we are') if idx.is_file() else []


def next_steps(root, sid):
    logs = [f for f in (root / 'memory' / 'sessions').glob('*.md') if f.name not in MAPS]
    logs.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    others = [f for f in logs if sid[:8] not in f.name]
    for f in (others or logs):
        steps = section(f, 'open threads')
        if steps:
            return steps, f
    return [], None


def l1_health(root, days=30):
    """(stalest (name, age_days) or None, count of 'reported, not yet verified' bullets)."""
    stale, unverified, today = None, 0, time.time()
    skip = {'sessions', 'log', '_templates', 'team'}
    for d in (root / 'memory').iterdir():
        if not d.is_dir() or d.name in skip or d.name.startswith('.'):
            continue
        for f in d.glob('*.md'):
            if f.name in MAPS:
                continue
            text = f.read_text(encoding='utf-8', errors='replace')
            unverified += len(section(f, 'not yet verified'))
            m = re.search(r'Last updated:\s*(\d{4}-\d{2}-\d{2})', '\n'.join(text.splitlines()[:8]))
            if m:
                try:
                    age_d = int((today - time.mktime(time.strptime(m.group(1), '%Y-%m-%d'))) // 86400)
                except ValueError:
                    continue
                if age_d >= days and (stale is None or age_d > stale[1]):
                    stale = (f'{d.name}/{f.name}', age_d)
    return stale, unverified


def _is_v7(root):
    try:
        import cortex_lib
        return cortex_lib.is_v7(root)
    except Exception:
        return False


def session_start(data, root):
    sid, tp = data.get('session_id', ''), data.get('transcript_path', '')
    switch, scope = memory_switch(root, sid)
    flag = ' --project' if scope == 'project' else ''
    if switch == 'off':
        out = {'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext':
               f"CORTEX is off for this {scope}: don't read, search, cite or write memory/, and don't bring in anything "
               f"known only from memory that hasn't come up in this chat, until the user runs /cortex on{flag}."}}
        if logs_enabled(root):
            out['systemMessage'] = f"\u25cc CORTEX off for this {scope}  \u00b7  not reading or saving  \u00b7  /cortex on{flag}"
        print(json.dumps(out))
        return
    mode = recording_mode(root)
    state, rtext = ledger_row(root, sid)
    scan, gaps = {}, []
    lines = [f"CORTEX: this chat is {sid[:8]} (session {sid}); transcript {tp}. Recording: {mode}."]
    lines.append(f"This chat's ledger row: {state} {rtext}." if state else "This chat has no ledger row yet.")
    try:
        out = subprocess.run([sys.executable, str(HERE / 'ledger_scan.py'), str(root), '--current', sid, '--json'],
                             capture_output=True, text=True, timeout=12)  # under the hook's own 20s
        scan = json.loads(out.stdout)
        todo = [f"{c['short']} {', '.join(f'{a}-{b}' for a, b in c['backfill'])}" for c in scan.get('chats', [])
                if c.get('backfill') and 'live' in (c.get('ranges') or '')]
        untracked = [c['short'] for c in scan.get('chats', []) if c.get('state') == 'untracked' and c.get('backfill')]
        gaps = todo
        if todo:
            lines.append('Recover these unlogged tails before other work (CORTEX rules: Start): ' + '; '.join(todo) + '.')
        if untracked:
            lines.append(f"{len(untracked)} chat(s) were never tracked; suggest /cortex all if they matter.")
        if scan.get('warnings'):
            lines.append('Ledger warnings: ' + ' | '.join(scan['warnings'][:3]))
    except Exception:
        pass
    if data.get('source') == 'compact':
        lines.append("After compaction: keep appending to this chat's existing session log (listed in its ledger row).")
    v8_note = ''
    if switch != 'read-off' and _is_v7(root):
        try:                                     # v7/v8: catch the chat archive and index up, without waiting
            subprocess.Popen([sys.executable, str(HERE / 'cortex_archive.py'), '--root', str(root), '--all', '--index'],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True, cwd=tempfile.gettempdir(), env={**os.environ, 'CORTEX_NESTED': '1'})
        except OSError:
            pass
        try:
            import cortex_tools as T
            if data.get('source') == 'compact':           # put back what this chat decided before its context shrank
                back = T.reanchor(root, sid)
                if back:
                    lines.append(back)
                    v8_note = 're-anchored this chat\'s decisions'
                state, rng = ledger_row(root, sid)
                if state != 'excluded' and tp:          # v9: the specifics this summary dropped, with line pointers
                    try:
                        import cortex_compact as K
                        import cortex_lib as L
                        pins = K.session_pins(root, tp, sid[:8], L.blocked_ranges(rng, 10 ** 9),
                                              budget=int(os.environ.get('CORTEX_PIN_BUDGET', '4000')))
                        if pins:
                            lines.append(pins)
                            v8_note = (v8_note + ' · ' if v8_note else '') + 'pinned what the summary dropped'
                    except Exception:
                        pass
            else:                                         # catch me up: what changed since the last session here
                mark = Path(tempfile.gettempdir()) / 'cortex-hook' / (re.sub(r'[^A-Za-z0-9]', '-', str(root))[-100:] + '.last')
                try:
                    since = mark.read_text().strip()
                except OSError:
                    since = ''
                mark.parent.mkdir(exist_ok=True)
                mark.write_text(date.today().isoformat())
                if since and since < date.today().isoformat():
                    b = T.brief(root, since, limit=6)
                    if b:
                        lines.append('Catch-up (memory changes since the last session in this project; mention them only '
                                     'if they matter to what the user asks):\n' + b)
                        v8_note = 'catch-up: ' + b.split('\n', 1)[0].split(':', 1)[-1].strip()[:70]
        except Exception:
            pass
    budget_note = selftest_note = ''
    if switch == 'read-off':
        lines.append(f"Memory reading is off for this {scope}: don't open, search or cite memory, write no recall line, "
                     f"and don't bring in anything known only from memory that hasn't come up in this chat (what has "
                     f"come up stays usable). Keep recording: open the session log, the map and the owning topic file "
                     f"only to write to them. "
                     f"/cortex resume --read{flag} turns reading back on.")
        budget_note = '\u25cc reading off, still saving'
    try:
        _, mem_tok, rules_state = l0_parts(root)
        if rules_state == 'broken':
            lines.append("The CORTEX block in CLAUDE.md imports a file that doesn't exist; tell the user to run /cortex upgrade.")
        elif rules_state == 'differs':
            lines.append("memory/RULES.md differs from the skill's copy; mention /cortex upgrade to the user once.")
        if rules_state in ('current', 'differs') and not switch:
            reasons = consolidation_reasons(root, mem_tok)
            if reasons:
                lines.append("Consolidate memory before other work (\"Consolidation\" in memory/PROTOCOL.md): "
                             + '; '.join(reasons) + '.')
                budget_note = f"⚠ memory needs consolidating ({reasons[0]})"
            n_changed = selftest_due(root)
            reminded = STATE_DIR / ('selftest-' + re.sub(r'[^A-Za-z0-9]', '-', str(root))[-80:] + '.json')
            if n_changed and time.time() - read_state(reminded, {}).get('at', 0) > SELFTEST_GAP:
                write_state(reminded, {'at': time.time()})
                lines.append(f"CORTEX self-test due ({n_changed} session logs changed since the last one). Start it now "
                             f"as a background agent, following {HERE.parent / 'reference' / 'selftest.md'}, then carry on "
                             f"with the user's request; grade and repair when it reports back.")
                selftest_note = f"\u25cc self-test due ({n_changed} new session logs)"
    except Exception:
        pass
    context = ' '.join(lines)
    try:  # seed the snapshot so the first Stop pulse reports only this chat's changes
        write_state(STATE_DIR / f'{sid}.snap.json', snapshot(root))
    except Exception:
        pass
    if not logs_enabled(root):
        print(context)
        return
    l0, l1, l2 = memory_stats(root)
    spark, _ = activity(root)
    fresh = freshest(root)
    parts = [f"◉ CORTEX {mode}", f"{l1} topic{'s' * (l1 != 1)}", f"{l2} chat{'s' * (l2 != 1)} remembered", f"{spark} 7d"]
    if fresh:
        parts.append(f"last write {fresh[0]}")
    if gaps:
        parts.append(f"⚠ {len(gaps)} unlogged tail{'s' * (len(gaps) != 1)}, recovering")
    if budget_note:
        parts.append(budget_note)
    if selftest_note:
        parts.append(selftest_note)
    if data.get('source') == 'compact':
        parts.append('resumed after compaction')
    if v8_note:
        parts.append(v8_note)
    msg = '  ·  '.join(parts) + '  ·  /cortex status'
    print(json.dumps({'systemMessage': msg,
                      'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': context}}))


SILENT = ("Do this silently: use only tool calls and write no reply text about it, since the user already "
          "sees a CORTEX synced line naming what changed. Then stop.")


def nudge(root, sid, tp):
    """Return the checkpoint nudge text and its short on-screen form, or (None, None)."""
    mode = recording_mode(root).lower()
    if mode.startswith('paused'):
        return None, None
    state, rtext = ledger_row(root, sid)
    rs = ranges(rtext)
    if state == 'excluded' or any(k == 'paused' and b is None for k, a, b in rs):
        return None, None
    live = [r for r in rs if r[0] in ('live', 'mined')]
    if mode.startswith('manual') and not any(k == 'live' for k, a, b in rs):
        return None, None
    n = count_lines(tp)
    covered_to = max([b or a for k, a, b in live], default=0)
    if not live and n < MIN_UNTRACKED:
        return None, None
    marker = STATE_DIR / f'{sid}.json'
    last = read_state(marker, {}).get('nudged_at', 0)
    if n - max(covered_to, last) < NUDGE_EVERY:
        return None, None
    write_state(marker, {'nudged_at': n})
    if live:
        msg = (f"CORTEX: {n - covered_to} transcript lines since this chat's last memory update "
               f"(ledger live end {covered_to}, transcript now {n}). If anything since then passes the storage test, "
               f"append it to this chat's session log (and the matching L1 file), then set the ledger live end to {n}. "
               f"If nothing does, just set the ledger live end to {n}. {SILENT}")
    else:
        msg = (f"CORTEX: this chat ({sid[:8]}) has no session log or ledger row yet, and recording is {mode}. "
               f"If anything so far passes the storage test, create the session log and the ledger row "
               f"(live 1-{n}) per the CORTEX rules (Checkpoint). If nothing does, add the row as 'skipped 1-{n}'. {SILENT}")
    short = (f"▸ CORTEX checkpoint due  ·  {n - covered_to} unlogged lines "
             f"(ledger {covered_to} → transcript {n})")
    return msg, short


def stop(data, root):
    if data.get('stop_hook_active') or memory_switch(root)[0] == 'off':
        return
    sid, tp = data.get('session_id', ''), data.get('transcript_path', '')
    if not sid:
        return
    show = logs_enabled(root)
    pulse_line = ''
    try:  # live pulse: what actually changed in memory since the last turn
        snap_file = STATE_DIR / f'{sid}.snap.json'
        new = snapshot(root)
        old = read_state(snap_file, None)
        if isinstance(old, dict):
            pulse_line = pulse(old, new)
        write_state(snap_file, new)
    except Exception:
        pass
    msg, short = (None, None)
    if tp and os.path.isfile(tp):
        msg, short = nudge(root, sid, tp)
    out = {}
    if msg:
        out['hookSpecificOutput'] = {'hookEventName': 'Stop', 'additionalContext': msg}
    shown = []
    if pulse_line:
        _, rtext = ledger_row(root, sid)
        live = [b or a for k, a, b in ranges(rtext) if k in ('live', 'mined')]
        shown.append(f"⟲ CORTEX synced  ·  {pulse_line}" + (f"  ·  ledger → {max(live)}" if live else ''))
    if short:
        shown.append(short)
    if shown and show:
        out['systemMessage'] = '\n'.join(shown)
    if out:
        print(json.dumps(out))


def main():
    if os.environ.get('CORTEX_NESTED'):   # a CORTEX script's own nested `claude -p`: never recurse
        return
    try:
        data = json.loads(sys.stdin.read() or '{}')
        root = find_root(data.get('cwd'))
        if not root:
            return
        event = data.get('hook_event_name')
        if event == 'SessionStart':
            session_start(data, root)
        elif event == 'Stop':
            stop(data, root)
        elif event == 'PreCompact':
            pre_compact(data, root)
    except Exception:
        pass


def pre_compact(data, root):
    """v9: stdout becomes instructions for the compaction summary: keep the specifics, rejections and corrections that
    summaries drop most, with transcript lines. Silent when CORTEX is off, in v5 projects, and for excluded chats."""
    if os.environ.get('CORTEX_STEER', '0') != '1':     # v9.0: opt-in; its benefit was never measured (ledger)
        return
    sid, tp = data.get('session_id', ''), data.get('transcript_path', '')
    if not tp or not _is_v7(root):
        return
    switch, _ = memory_switch(root, sid)
    if switch == 'off':
        return
    state, rng = ledger_row(root, sid)
    if state == 'excluded':
        return
    import cortex_compact as K
    import cortex_lib as L
    text = K.steer(tp, L.blocked_ranges(rng, 10 ** 9), budget=int(os.environ.get('CORTEX_STEER_BUDGET', '3500')))
    if text:
        print(text)


if __name__ == '__main__':
    main()
    sys.exit(0)
