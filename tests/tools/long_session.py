#!/usr/bin/env python3
"""#62 long-session driver: one Claude Code session answers N questions in a row, so the main context grows the way it
does in a real working session (the per-question harness, run_eval.py, starts a fresh session for every question).

usage: long_session.py --arm DIR --questions Q.json --ids ID1,ID2,... --out DIR [--model sonnet] [--effort medium]
                       [--disallow LIST] [--turn-timeout 480]

The questions go in one by one through `claude -p --input-format stream-json`; the next one is sent only after the
previous turn's `result` event. Session persistence stays on (hooks that read the transcript, such as the compaction
repair, need it). Per question it writes <qid>.json in run_eval's record format (so grade_eval.py grades it as usual)
plus: position, context_start (tokens the model saw on the turn's first call: input + cache creation + cache read),
context_end (last call), tool_chars (tool output characters of the turn), calls, compactions_total (compaction
boundaries seen so far in the session). The raw event stream is saved as session.stream.jsonl.
"""
import argparse, datetime, json, os, queue, signal, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_eval as RE  # noqa: E402  (same environment, settings and record format as the per-question runner)


def reader(stream, q, log):
    for raw in iter(stream.readline, b''):
        log.write(raw)
        log.flush()
        try:
            q.put(json.loads(raw))
        except ValueError:
            continue
    q.put(None)                                            # end of stream


def ctx(usage):
    return sum(int(usage.get(k) or 0) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--arm', required=True)
    ap.add_argument('--questions', required=True)
    ap.add_argument('--ids', required=True, help='comma-separated, in the order they are asked')
    ap.add_argument('--out', required=True)
    ap.add_argument('--model', default='sonnet')
    ap.add_argument('--effort', default='medium')
    ap.add_argument('--disallow', default=RE.__dict__.get('DEFAULT_DISALLOW', 'Edit,Write,MultiEdit,NotebookEdit,WebSearch,WebFetch,Agent,Task'))
    ap.add_argument('--turn-timeout', type=int, default=480)
    ap.add_argument('--permission-mode', help='e.g. dontAsk (refuse non-allowed tools at once)')
    a = ap.parse_args()
    arm, out = Path(a.arm).resolve(), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    qmap = {q['id']: q for q in json.loads(Path(a.questions).read_text(encoding='utf-8'))}
    ids = [x for x in a.ids.split(',') if x]
    allow, extra_env = RE.arm_settings(arm)
    mcp = str(arm / '.mcp.json') if (arm / '.mcp.json').exists() else None
    cmd = (['claude', '-p', '--model', a.model] + (['--effort', a.effort] if a.effort else [])
           + ['--setting-sources', 'project', '--strict-mcp-config'] + (['--mcp-config', mcp] if mcp else [])
           + (['--permission-mode', a.permission_mode] if a.permission_mode else [])
           + ['--disallowedTools=' + a.disallow] + (['--allowedTools', *allow] if allow else [])
           + ['--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose'])
    log = open(out / 'session.stream.jsonl', 'ab')
    proc = subprocess.Popen(cmd, cwd=str(arm), env=RE.child_env(extra_env), stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    events = queue.Queue()
    threading.Thread(target=reader, args=(proc.stdout, events, log), daemon=True).start()
    compactions, alive = 0, True
    meta = {'arm': str(arm), 'ids': ids, 'cmd': cmd[:-1], 'started': datetime.datetime.now().isoformat(timespec='seconds')}
    for pos, qid in enumerate(ids, 1):
        q = qmap[qid]
        rec = {'id': qid, 'category': q.get('category'), 'question': q['question'], 'answer': None, 'error': None,
               'position': pos, 'context_start': None, 'context_end': None, 'tool_chars': 0, 'calls': 0,
               'compactions_total': compactions, 'wall_ms': None, 'duration_ms': None, 'cost_usd': None, 'num_turns': None}
        if not alive:
            rec['error'] = 'session ended before this question'
            RE.atomic_json(out / f'{qid}.json', rec)
            continue
        t0 = time.time()
        msg = {'type': 'user', 'message': {'role': 'user', 'content': [{'type': 'text', 'text': q['question']}]}}
        try:
            proc.stdin.write((json.dumps(msg) + '\n').encode())
            proc.stdin.flush()
        except (BrokenPipeError, OSError) as e:
            rec['error'] = f'stdin closed: {e}'
            alive = False
            RE.atomic_json(out / f'{qid}.json', rec)
            continue
        seen, tools, first, last, result = set(), set(), None, None, None
        while True:
            left = a.turn_timeout - (time.time() - t0)
            try:
                e = events.get(timeout=max(1, left))
            except queue.Empty:
                rec['error'] = f'turn timeout after {a.turn_timeout}s'
                alive = False
                break
            if e is None:
                rec['error'] = rec['error'] or 'session process ended'
                alive = False
                break
            t = e.get('type')
            if t == 'system' and 'compact' in str(e.get('subtype') or ''):
                compactions += 1
            m = e.get('message') if isinstance(e.get('message'), dict) else None
            if t == 'assistant' and m:
                if m.get('usage') and m.get('id') not in seen:  # one model call can arrive as several events
                    seen.add(m.get('id'))
                    c = ctx(m['usage'])
                    first = c if first is None else first
                    last = c
                for b in m.get('content') or []:                 # count each tool call once, by its own id
                    if isinstance(b, dict) and b.get('type') == 'tool_use' and b.get('id') not in tools:
                        tools.add(b.get('id'))
                rec['calls'] = len(tools)
            if t == 'user' and m:
                for b in m.get('content') or []:
                    if isinstance(b, dict) and b.get('type') == 'tool_result':
                        c = b.get('content')
                        rec['tool_chars'] += len(c) if isinstance(c, str) else sum(len(x.get('text', '')) for x in c or [] if isinstance(x, dict))
            if t == 'result':
                result = e
                break
        rec['wall_ms'] = int((time.time() - t0) * 1000)
        rec['duration_ms'] = result.get('duration_ms') if result else None   # grade_eval.summarize expects this key
        rec['context_start'], rec['context_end'], rec['compactions_total'] = first, last, compactions
        if result:
            rec.update(answer=result.get('result'), cost_usd=result.get('total_cost_usd'), num_turns=result.get('num_turns'))
            if result.get('is_error') or result.get('subtype') != 'success':
                rec['error'] = 'result %s: %s' % (result.get('subtype'), str(result.get('result'))[:300])
        RE.atomic_json(out / f'{qid}.json', rec)
        RE.log('%s pos %d ctx %s -> %s tool %d %s %.0fs' % (qid, pos, first, last, rec['tool_chars'],
                                                            'ERROR ' + rec['error'] if rec['error'] else 'ok', rec['wall_ms'] / 1000))
    try:
        proc.stdin.close()
        proc.wait(timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
    meta['ended'] = datetime.datetime.now().isoformat(timespec='seconds')
    meta['compactions'] = compactions
    RE.atomic_json(out / 'session_meta.json', meta)


if __name__ == '__main__':
    main()
