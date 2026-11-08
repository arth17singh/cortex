#!/usr/bin/env python3
"""Rolling 7-day Claude usage, read from the API's own rate-limit event (not estimated, not the 5-hour window).

usage: usage7d.py [--max-age 900] [--probe] [--log tests/eval-data/round2/logs/usage.log]

`claude -p --output-format stream-json --verbose` emits a `rate_limit_event` whose
rate_limit_info.unifiedWindows.seven_day.utilization is the account's rolling 7-day utilization (0..1). This script
takes the newest such event from the eval streams under tests/results/ if one was written within --max-age seconds;
otherwise (or with --probe) it makes one tiny Haiku call to get a fresh event. Prints JSON:
{"seven_day": 0.32, "resets_at": "...", "source": "...", "age_s": 12}; exit 3 if utilization >= --stop (default 0.80),
exit 2 if no reliable reading could be made.
"""
import argparse, glob, json, os, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def from_stream(path):
    last = None
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            for line in fh:
                if '"rate_limit_event"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                w = ((d.get('rate_limit_info') or {}).get('unifiedWindows') or {}).get('seven_day')
                if w and isinstance(w.get('utilization'), (int, float)):
                    last = w
    except OSError:
        return None
    return last


def newest_stream(max_age):
    now = time.time()
    files = glob.glob(str(REPO / 'tests' / 'results' / '**' / '*.stream.jsonl'), recursive=True)
    files = sorted((f for f in files if now - os.path.getmtime(f) <= max_age), key=os.path.getmtime, reverse=True)
    for f in files[:20]:
        w = from_stream(f)
        if w:
            return w, f, int(now - os.path.getmtime(f))
    return None, None, None


def probe():
    env = dict(os.environ)
    env.pop('CLAUDE_PROJECT_DIR', None)
    env['CORTEX_NESTED'] = '1'
    cmd = ['claude', '-p', '--model', 'haiku', '--output-format', 'stream-json', '--verbose', '--setting-sources',
           'project', '--no-session-persistence', '--tools=', '--', 'Reply with the single word OK.']
    try:
        p = subprocess.run(cmd, cwd=tempfile.gettempdir(), env=env, stdin=subprocess.DEVNULL, capture_output=True,
                           timeout=120)
    except (subprocess.TimeoutExpired, OSError):
        return None
    w = None
    for line in p.stdout.decode('utf-8', 'replace').splitlines():
        if '"rate_limit_event"' in line:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            x = ((d.get('rate_limit_info') or {}).get('unifiedWindows') or {}).get('seven_day')
            if x and isinstance(x.get('utilization'), (int, float)):
                w = x
    return w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--max-age', type=int, default=900)
    ap.add_argument('--probe', action='store_true')
    ap.add_argument('--stop', type=float, default=0.80)
    ap.add_argument('--log', default=str(REPO / 'tests' / 'eval-data' / 'round2' / 'logs' / 'usage.log'))
    a = ap.parse_args()
    w, src, age = (None, None, None) if a.probe else newest_stream(a.max_age)
    if not w:
        w, src, age = probe(), 'probe (haiku, 1 call)', 0
    if not w:
        print(json.dumps({'seven_day': None, 'source': 'unavailable'}))
        sys.exit(2)
    out = {'seven_day': w['utilization'], 'status': w.get('status'),
           'resets_at': datetime.fromtimestamp(w.get('resetsAt', 0), timezone.utc).isoformat() if w.get('resetsAt') else None,
           'source': os.path.relpath(src, REPO) if src and os.path.exists(str(src)) else src, 'age_s': age,
           'checked_at': datetime.now(timezone.utc).isoformat(timespec='seconds')}
    print(json.dumps(out))
    try:
        with open(a.log, 'a') as fh:
            fh.write(json.dumps(out) + '\n')
    except OSError:
        pass
    sys.exit(3 if w['utilization'] >= a.stop else 0)


if __name__ == '__main__':
    main()
