#!/usr/bin/env python3
"""Unit tests for the v9 experiment modules added on 2026-11-08 (no network, no models).

usage: python3 tests/test_v9_flags.py
"""
import os, sys, tempfile, unittest
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'skills' / 'cortex' / 'scripts'))
import cortex_decomp as D  # noqa: E402
import cortex_rerank as T  # noqa: E402
import cortex_keys as KY  # noqa: E402
import cortex_compact as K  # noqa: E402


class Decompose(unittest.TestCase):
    def test_between(self):
        self.assertEqual(D.decompose('How many days passed between the day I attended the gardening workshop and the day I planted the tomato saplings?'),
                         ['attended the gardening workshop', 'planted the tomato saplings'])

    def test_since_when(self):
        out = D.decompose('How many days had passed since I started taking ukulele lessons when I decided to take my guitar in?')
        self.assertEqual(out[0], 'started taking ukulele lessons')
        self.assertEqual(len(out), 2)

    def test_single_event_is_empty(self):
        self.assertEqual(D.decompose('What is the name of the playlist I created on Spotify?'), [])


class Rerank(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(T.parse_date('19 May 2026'), date(2026, 5, 19))
        self.assertEqual(T.parse_date('May 2026'), date(2026, 5, 31))
        self.assertEqual(T.parse_date('2023/05/30'), date(2023, 5, 30))

    def test_intent(self):
        self.assertEqual(T.intent('As of 19 May 2026, how did X work?'), ('asof', date(2026, 5, 19)))
        self.assertEqual(T.intent('What label does it use at this point?')[0], 'latest')
        self.assertEqual(T.intent('How did we choose the region?'), (None, None))

    def test_latest_moves_newer_up_without_dropping(self):
        docs = {'a': {'kind': 'chat', 'text': '[L1 2026-01-01 USER] old'}, 'b': {'kind': 'chat', 'text': '[L9 2026-03-01 USER] new'}}
        out = T.rerank(['a', 'b', 'c'], docs, 'latest', None)
        self.assertEqual(out[0], 'b')
        self.assertEqual(sorted(out), ['a', 'b', 'c'])

    def test_asof_penalises_after_cutoff(self):
        docs = {'a': {'kind': 'chat', 'text': '[L1 2026-01-01 USER] before'}, 'b': {'kind': 'chat', 'text': '[L9 2026-06-01 USER] after'}}
        self.assertEqual(T.rerank(['b', 'a'], docs, 'asof', date(2026, 5, 19))[0], 'a')


class Keys(unittest.TestCase):
    def test_roundtrip_and_append_only(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'memory' / '.cache').mkdir(parents=True)
            self.assertEqual(KY.build(d, 'qa', [('why did we pick postgres', 'chat:x:1:0')]), 1)
            self.assertEqual(KY.build(d, 'qa', [('which region hosts the api', 'chat:x:5:0')]), 2)
            self.assertEqual(KY.query(d, 'qa', 'postgres choice'), ['chat:x:1:0'])
            self.assertEqual(KY.query(d, 'missing', 'anything'), [])


class PinMatcher(unittest.TestCase):
    def test_whole_token(self):
        S = K.summary_index('Set port 3000 in tailwind.config.ts; examDateChanged; see L300; timeout 120s; src/app/config.ts')
        self.assertFalse(K.kept_v2('number', '300', S))
        self.assertTrue(K.kept_v2('number', '3000', S))
        self.assertTrue(K.kept_v2('number', '120', S))
        self.assertFalse(K.kept_v2('ident', 'examdate', S))
        self.assertTrue(K.kept_v2('path', 'config.ts', S))        # as src/app/config.ts

    def test_flag_default_is_substring(self):
        os.environ.pop('CORTEX_PIN_MATCH', None)
        blocks = [(1, 'USER', 'we set the port to 300 and use tailwind.config.ts')]
        dropped = {it['value'] for it in K.dropped(blocks, 'port 3000 configured in tailwind.config.ts')}
        self.assertNotIn('300', dropped)                           # v1 (substring) counts 300 as kept: known false keep


class StripFill(unittest.TestCase):
    def test_fill_respects_budget(self):
        import cortex_search as S
        p = {'abstain': False, 'query': 'q', 'match': 'partial', 'linked_subjects': [], 'missing_terms': [], 'hints': [],
             'current': [], 'history_chains': [], 'rejected': [], 'counts': {'sources': 0, 'lines': 0, 'layers': []},
             'evidence': [{'pointer': 'chat aaaaaaaa L1', 'snippet': 'x' * 7000, 'full': True}],
             'strip': [{'chat': 'bbbbbbbb', 'line': n, 'text': 'y' * 200} for n in range(20)], 'strip_mode': 'fill'}
        os.environ['CORTEX_PACK_BUDGET'] = '8000'
        out = S.render(p)
        self.assertLessEqual(len(out), 8000 + 50)
        p['evidence'][0]['snippet'] = 'x' * 100
        self.assertIn('lines with the most question words', S.render(p))


class StripModes(unittest.TestCase):
    def _pack(self, mode, n_full_chars=100):
        return {'abstain': False, 'query': 'q', 'match': 'strong', 'linked_subjects': [], 'missing_terms': [], 'hints': [],
                'current': [], 'history_chains': [], 'rejected': [], 'counts': {'sources': 0, 'lines': 0, 'layers': []},
                'evidence': [{'pointer': 'chat aaaaaaaa L1', 'snippet': 'x' * n_full_chars, 'full': True},
                             {'pointer': 'chat aaaaaaaa L9', 'snippet': 'lower window text', 'full': False}],
                'strip': [{'chat': 'bbbbbbbb', 'line': n, 'text': f'line {n} ' + 'y' * 50} for n in range(5)], 'strip_mode': mode}

    def test_switch_puts_lines_first_on_strong_match(self):
        import cortex_search as S
        out = S.render(self._pack('switch'))
        self.assertLess(out.find('lines with the most question words'), out.find('chat aaaaaaaa L1'))

    def test_dedupe_skips_lines_already_shown(self):
        import cortex_search as S
        p = self._pack('fill')
        p['evidence'][1]['snippet'] = 'line 2 ' + 'y' * 50          # the pack already shows strip line 2
        os.environ['CORTEX_STRIP_DEDUPE'] = '1'
        try:
            out = S.render(p)
        finally:
            os.environ.pop('CORTEX_STRIP_DEDUPE', None)
        self.assertNotIn('bbbbbbbb L2:', out)
        self.assertIn('bbbbbbbb L1:', out)

    def test_events_interleave(self):
        import cortex_search as S
        calls = []
        orig = S.line_strip
        S.line_strip = lambda root, R, ts, whole, budget=1800: (calls.append(ts) or [{'chat': 'c' * 8, 'line': i, 'text': f'{ts[0]} {i}'} for i in range(3)])
        try:
            out = S.line_strip_events(None, None, [['alpha'], ['beta']], [], 10000)
        finally:
            S.line_strip = orig
        self.assertEqual([x['text'] for x in out[:4]], ['alpha 0', 'beta 0', 'alpha 1', 'beta 1'])


class GrepVisibility(unittest.TestCase):
    def test_hidden_archive_fails_visible_passes(self):
        sys.path.insert(0, str(REPO / 'tests' / 'tools'))
        import build_arms_v2 as B
        cc = os.environ.get('CLAUDE_CODE_EXECPATH') or str(Path.home() / '.local' / 'bin' / 'claude')
        if not os.access(cc, os.X_OK):
            self.skipTest('Claude Code binary not found')
        with tempfile.TemporaryDirectory() as d:
            chats = Path(d) / 'memory' / 'chats'
            chats.mkdir(parents=True)
            (chats / 'aaaaaaaa.txt').write_text('# header\n\n[L1 2026-01-01 10:00 USER] hello world\n')
            (chats / 'bbbbbbbb.txt').write_text('# header\n\n[L3 2026-01-02 10:00 ASSISTANT] another line\n')
            B.assert_grep_sees_archive(d, 'memory/chats')             # all visible: passes
            (chats / '.gitignore').write_text('*\n!.gitignore\n')
            with self.assertRaises(SystemExit):
                B.assert_grep_sees_archive(d, 'memory/chats')         # hidden by an ignore file: fails


class Fixes20261108(unittest.TestCase):
    """#41a output ceiling, #42a strip tag, #46 chunk order (2026-11-08 diagnosis)."""
    def setUp(self):
        import cortex_search as S
        self.S = S
        for k in ('CORTEX_STRIP_TAG', 'CORTEX_CHUNK_FIX'):
            os.environ.pop(k, None)

    def test_chunk_fix_default_on(self):
        import sqlite3
        class R: conn = sqlite3.connect(':memory:')
        R.conn.execute('CREATE TABLE docs (did, la, lb, text, src, kind)')
        R.conn.executemany('INSERT INTO docs VALUES (?,?,?,?,?,?)', [(f'c:5:{k}', 5, 9, f't{k}', 's', 'chat') for k in (10, 2, 1)])
        self.assertEqual([r[0] for r in self.S._chat_docs(R, 's', {})], ['c:5:1', 'c:5:2', 'c:5:10'])  # unset: on
        os.environ['CORTEX_CHUNK_FIX'] = '0'
        self.assertNotEqual([r[0] for r in self.S._chat_docs(R, 's', {})], ['c:5:1', 'c:5:2', 'c:5:10'])  # =0: old order
        os.environ.pop('CORTEX_CHUNK_FIX')

    def test_ceiling_keeps_small_and_cuts_large(self):
        small = 'a\n' * 100
        self.assertEqual(self.S.ceil_out(small, 1000), small)
        big = ('x' * 99 + '\n') * 100                      # 10,000 chars
        out = self.S.ceil_out(big, 1000)
        self.assertLessEqual(len(out), 1000)                    # marker included: stays under the ceiling
        self.assertIn('more characters not shown', out)

    def test_strip_tag_modes(self):
        raw = '[L7 2023-10-30 07:19 USER] I started the year with 250 followers'
        self.assertEqual(self.S._strip_text(raw, 20), raw[:20])                     # default: unchanged head cut
        os.environ['CORTEX_STRIP_TAG'] = 'compact'
        self.assertEqual(self.S._strip_text(raw, 20), '(2023-10-30 USER) I started the year w')
        os.environ['CORTEX_STRIP_TAG'] = 'none'
        self.assertEqual(self.S._strip_text(raw, 20), 'I started the year w')
        os.environ['CORTEX_STRIP_TAG'] = 'compact'
        self.assertEqual(self.S._strip_text('[L103 2026-05-22 17:29 TOOL Bash] git push', 99), '(2026-05-22 TOOL) git push')
        os.environ.pop('CORTEX_STRIP_TAG')

    def test_chunk_suffix_is_numeric(self):
        self.assertEqual(sorted(['c:54:10', 'c:54:8', 'c:54:9'], key=self.S._chunk_k), ['c:54:8', 'c:54:9', 'c:54:10'])
        self.assertEqual(self.S._chunk_k('odd'), 0)


class Profiles(unittest.TestCase):
    """CORTEX_PROFILE fills in a named combination; explicitly set flags win; no profile = no change."""
    def test_profile_fills_but_never_overrides(self):
        import cortex_lib as L
        keys = set(L.PROFILES['candidate'])
        saved = {k: os.environ.pop(k) for k in list(os.environ) if k in keys}
        try:
            self.assertEqual(L.apply_profile('no-such-profile'), [])
            os.environ['CORTEX_STRIP_CHARS'] = '1234'
            done = L.apply_profile('candidate')
            self.assertNotIn('CORTEX_STRIP_CHARS', done)
            self.assertEqual(os.environ['CORTEX_STRIP_CHARS'], '1234')
            self.assertEqual(os.environ['CORTEX_EMBED_ALTS'], 'concat')
            self.assertTrue(set(L.PROFILES['best-referee']).issubset(keys))
        finally:
            for k in keys:
                os.environ.pop(k, None)
            os.environ.update(saved)


class ConvexFusion(unittest.TestCase):
    """C9: the exact lexical winner stays on top unless dense evidence is strong on both channels."""
    def test_lexical_winner_kept(self):
        import cortex_search as S
        lex = [{'a': 10.0, 'b': 5.0, 'c': 1.0}]
        dense = {'x': 0.9, 'y': 0.8, 'b': 0.85, 'c': 0.3}
        out = S.convex_fuse(lex, dense, 0.5)
        self.assertEqual(out[0], 'b')          # strong on both channels
        self.assertLess(out.index('a'), out.index('y'))   # lexical rank-1 absent from dense still beats dense-only y
        self.assertEqual(S.minmax({'k': 3.0}), {'k': 1.0})



class GradeStripRecall(unittest.TestCase):
    def test_strip_recall_line(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent / 'tools'))
        import grade_eval as G
        a = 'You met Tom first.\n\n◈◈ recalled · chats · 2 sources · ~6 lines · 2023-05-28 · Tom met months ago'
        self.assertEqual(G.strip_recall(a), 'You met Tom first.')
        b = 'Answer.\n\n_◈ recalled · L1 · 6w · gist_\n◈ superseded record: x\nTail line kept'
        self.assertEqual(G.strip_recall(b), 'Answer.\n\nTail line kept')
        self.assertEqual(G.strip_recall('No footer here.'), 'No footer here.')
        self.assertEqual(G.strip_recall(None), '')


class SearchFirstGate(unittest.TestCase):
    """#54: the opt-in gate recognises archive reads and earlier memory_search calls."""
    def test_touches_archive_and_searched(self):
        import cortex_guard as GD
        self.assertTrue(GD.touches_archive('Bash', {'command': "grep -rniE 'a|b' memory/chats/ | cut -c1-300"}, None))
        self.assertTrue(GD.touches_archive('Bash', {'command': 'cd chats; grep -n x d4054f40.txt'}, None))
        self.assertTrue(GD.touches_archive('Grep', {'pattern': 'x', 'path': 'memory/chats'}, None))
        self.assertTrue(GD.touches_archive('Read', {'file_path': '/p/memory/chats/ab.txt'}, 'memory/chats/ab.txt'))
        self.assertFalse(GD.touches_archive('Bash', {'command': 'ls src/'}, None))
        self.assertFalse(GD.touches_archive('Read', {'file_path': '/p/src/main.py'}, None))
        with tempfile.TemporaryDirectory() as d:
            GD.GATE_DIR = Path(d) / 'gate'
            tr = Path(d) / 't.jsonl'
            tr.write_text('{"type":"user","message":{"content":"q"}}\n')
            self.assertFalse(GD.searched({'session_id': 's1', 'transcript_path': str(tr)}))
            with open(tr, 'a') as f:
                f.write('{"type":"assistant","message":{"content":[{"type":"tool_use","name":"mcp__cortex__memory_search"}]}}\n')
            self.assertTrue(GD.searched({'session_id': 's1', 'transcript_path': str(tr)}))
            # the harness case (claude -p --no-session-persistence): the transcript path does not exist
            gone = {'session_id': 's2', 'transcript_path': str(Path(d) / 'missing.jsonl')}
            self.assertFalse(GD.searched(gone))
            GD.pre({'tool_name': 'mcp__cortex__memory_search', 'tool_input': {'question': 'q'}, **gone}, Path(d), 'on')
            self.assertTrue(GD.searched(gone))      # the guard's own marker, written when memory_search was called
            self.assertTrue(GD.searched({}))        # neither a session id nor a transcript: never block

class Release90(unittest.TestCase):
    """v9.0 freeze (2026-11-10): the per-message push and the compaction steer are opt-in; never resend within a
    session; a v8-format project is 'current', not told to upgrade."""

    def test_push_is_opt_in(self):
        """Without CORTEX_PUSH=1 the hook never searches (no memory pack); with it, it does."""
        import io, json as J, types
        import cortex_inject as I
        calls = []
        fake = types.ModuleType('cortex_search')
        fake.search = lambda root, q, *a, **k: calls.append(q) or {'abstain': True, 'strength': 0, 'linked_subjects': [],
                                                                  'rejected': [], 'current': [], 'history_chains': [], 'evidence': []}
        old_mod, old_in = sys.modules.get('cortex_search'), sys.stdin
        old_env = {k: os.environ.pop(k, None) for k in ('CORTEX_PUSH', 'CLAUDE_PROJECT_DIR', 'CORTEX_NESTED')}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'memory').mkdir()
            for f in ('INDEX.md', 'LEDGER.md'):
                (root / 'memory' / f).write_text('# x\n', encoding='utf-8')
            (root / 'CLAUDE.md').write_text('# P\n<!-- CORTEX:BEGIN v8 -->\nCORTEX memory.\n<!-- CORTEX:END -->\n', encoding='utf-8')
            msg = J.dumps({'prompt': 'please reinstall the template packages from the repo', 'cwd': str(root), 'session_id': ''})
            try:
                sys.modules['cortex_search'] = fake
                sys.stdin = io.StringIO(msg)
                I.main()
                self.assertEqual(calls, [], 'no search without CORTEX_PUSH=1')
                os.environ['CORTEX_PUSH'] = '1'
                sys.stdin = io.StringIO(msg)
                I.main()
                self.assertEqual(len(calls), 1)
            finally:
                sys.stdin = old_in
                if old_mod is not None:
                    sys.modules['cortex_search'] = old_mod
                else:
                    sys.modules.pop('cortex_search', None)
                os.environ.pop('CORTEX_PUSH', None)
                for k, v in old_env.items():
                    if v is not None:
                        os.environ[k] = v

    def test_never_resend(self):
        import uuid
        import cortex_inject as I
        sid = 'test' + uuid.uuid4().hex[:4]
        a, b = ['- decision 2026-01-01: "A"', '- REJECTED 2026-01-02: "B"'], ['- REJECTED 2026-01-02: "B"', '- fact: "C"']
        try:
            self.assertEqual(I.unsent(a, sid), a)
            self.assertEqual(I.unsent(b, sid), ['- fact: "C"'])
            self.assertEqual(I.unsent(a + b, sid), [])
            self.assertEqual(I.unsent(a, ''), a)             # no session id: nothing is filtered
        finally:
            (Path(tempfile.gettempdir()) / 'cortex-hook' / f'{sid[:8]}.pushed').unlink(missing_ok=True)

    def test_steer_is_opt_in(self):
        import io, contextlib
        import cortex_hook as H
        old = os.environ.pop('CORTEX_STEER', None)
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                H.pre_compact({'session_id': 'x', 'transcript_path': '/nonexistent.jsonl'}, Path(tempfile.gettempdir()))
            self.assertEqual(buf.getvalue(), '')
        finally:
            if old is not None:
                os.environ['CORTEX_STEER'] = old

    def test_v8_block_is_current(self):
        import cortex_hook as H
        rules = (REPO / 'skills' / 'cortex' / 'reference' / 'rules.md').read_text(encoding='utf-8')
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'memory').mkdir()
            (root / 'memory' / 'RULES.md').write_text(rules, encoding='utf-8')
            (root / 'CLAUDE.md').write_text('# P\n<!-- CORTEX:BEGIN v8 -->\nCORTEX memory.\n<!-- CORTEX:END -->\n', encoding='utf-8')
            self.assertEqual(H.l0_parts(root)[2], 'current')


class PushSwitch91(unittest.TestCase):
    """v9.1: /cortex push on|off|status|clear; this chat > project > CORTEX_PUSH > default (off)."""

    def _project(self, d):
        root = Path(d)
        (root / 'memory').mkdir()
        for f in ('INDEX.md', 'LEDGER.md'):
            (root / 'memory' / f).write_text('# x\n', encoding='utf-8')
        (root / 'CLAUDE.md').write_text('# P\n<!-- CORTEX:BEGIN v8 -->\nCORTEX memory.\n<!-- CORTEX:END -->\n', encoding='utf-8')
        return root

    def test_precedence(self):
        import uuid
        import cortex_push as P
        sid = 'pt' + uuid.uuid4().hex[:6]
        old = os.environ.pop('CORTEX_PUSH', None)
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            try:
                self.assertEqual(P.effective(root, sid), (False, 'default'))
                os.environ['CORTEX_PUSH'] = '1'
                self.assertEqual(P.effective(root, sid), (True, 'CORTEX_PUSH setting'))
                (root / 'memory' / '.push').write_text('off\n')
                self.assertEqual(P.effective(root, sid), (False, 'project (memory/.push)'))
                P._chat_file(sid).parent.mkdir(parents=True, exist_ok=True)
                P._chat_file(sid).write_text('on\n')
                self.assertEqual(P.effective(root, sid), (True, 'this chat'))
                P._chat_file(sid).unlink()
                self.assertEqual(P.effective(root, sid)[1], 'project (memory/.push)')
            finally:
                P._chat_file(sid).unlink(missing_ok=True)
                os.environ.pop('CORTEX_PUSH', None)
                if old is not None:
                    os.environ['CORTEX_PUSH'] = old

    def test_command(self):
        import subprocess, uuid
        script = REPO / 'skills' / 'cortex' / 'scripts' / 'cortex_push.py'
        sid = 'pc' + uuid.uuid4().hex[:6]
        env = {k: v for k, v in os.environ.items() if k != 'CORTEX_PUSH'}
        run = lambda *a: subprocess.run([sys.executable, str(script), *a, '--session', sid, '--root', d],
                                        capture_output=True, text=True, env=env).stdout
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            try:
                self.assertIn('OFF now (decided by: default)', run('status'))
                self.assertIn('ON now (decided by: this chat)', run('on'))
                run('clear')                                     # drop the chat switch: the project decides next
                self.assertIn('OFF now (decided by: project', run('off', '--project'))
                self.assertEqual((root / 'memory' / '.push').read_text().strip(), 'off')
                run('clear', '--project')
                self.assertIn('OFF now (decided by: default)', run('status'))
            finally:
                import cortex_push as P
                P._chat_file(sid).unlink(missing_ok=True)

    def test_if_unset_never_overrides(self):
        """v9.2: /cortex all switches the project on with --if-unset; an explicit project 'off' stays off."""
        import subprocess
        script = REPO / 'skills' / 'cortex' / 'scripts' / 'cortex_push.py'
        env = {k: v for k, v in os.environ.items() if k != 'CORTEX_PUSH'}
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            run = lambda *a: subprocess.run([sys.executable, str(script), *a, '--root', d], capture_output=True, text=True, env=env).stdout
            self.assertIn('ON now (decided by: project', run('on', '--project', '--if-unset'))
            self.assertEqual((root / 'memory' / '.push').read_text().strip(), 'on')
            run('off', '--project')
            self.assertIn('already set (off); left as is', run('on', '--project', '--if-unset'))
            self.assertEqual((root / 'memory' / '.push').read_text().strip(), 'off')

    def test_cortex_off_silences_push(self):
        """/cortex off (the cortex-off stub) silences the push even when its switch is on; nothing is searched."""
        import io, json as J, types
        import cortex_inject as I
        calls = []
        fake = types.ModuleType('cortex_search')
        fake.search = lambda root, q, *a, **k: calls.append(q) or {'abstain': True, 'strength': 0, 'linked_subjects': [],
                                                                  'rejected': [], 'current': [], 'history_chains': [], 'evidence': []}
        old_mod, old_in = sys.modules.get('cortex_search'), sys.stdin
        old_env = {k: os.environ.pop(k, None) for k in ('CORTEX_PUSH', 'CLAUDE_PROJECT_DIR', 'CORTEX_NESTED')}
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            (root / 'memory' / '.push').write_text('on\n')
            (root / 'CLAUDE.md').write_text('# P\n<!-- CORTEX:BEGIN v8 cortex-off -->\nCORTEX is off.\n<!-- CORTEX:END -->\n', encoding='utf-8')
            msg = J.dumps({'prompt': 'please reinstall the template packages from the repo', 'cwd': str(root), 'session_id': ''})
            try:
                sys.modules['cortex_search'] = fake
                sys.stdin = io.StringIO(msg)
                out = io.StringIO()
                import contextlib
                with contextlib.redirect_stdout(out):
                    I.main()
                self.assertEqual(calls, [], 'CORTEX off: no search')
                self.assertEqual(out.getvalue(), '', 'CORTEX off: nothing injected')
            finally:
                sys.stdin = old_in
                if old_mod is not None:
                    sys.modules['cortex_search'] = old_mod
                else:
                    sys.modules.pop('cortex_search', None)
                for k, v in old_env.items():
                    if v is not None:
                        os.environ[k] = v

    def test_chat_switch_turns_the_hook_on(self):
        import io, json as J, types, uuid
        import cortex_inject as I
        import cortex_push as P
        calls = []
        fake = types.ModuleType('cortex_search')
        fake.search = lambda root, q, *a, **k: calls.append(q) or {'abstain': True, 'strength': 0, 'linked_subjects': [],
                                                                  'rejected': [], 'current': [], 'history_chains': [], 'evidence': []}
        sid = 'ph' + uuid.uuid4().hex[:6] + '-0000'
        old_mod, old_in = sys.modules.get('cortex_search'), sys.stdin
        old_env = {k: os.environ.pop(k, None) for k in ('CORTEX_PUSH', 'CLAUDE_PROJECT_DIR', 'CORTEX_NESTED')}
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            msg = J.dumps({'prompt': 'please reinstall the template packages from the repo', 'cwd': str(root), 'session_id': sid})
            try:
                sys.modules['cortex_search'] = fake
                P._chat_file(sid).parent.mkdir(parents=True, exist_ok=True)
                P._chat_file(sid).write_text('on\n')
                sys.stdin = io.StringIO(msg)
                I.main()
                self.assertEqual(len(calls), 1, 'the chat switch alone turns the push on')
            finally:
                sys.stdin = old_in
                P._chat_file(sid).unlink(missing_ok=True)
                if old_mod is not None:
                    sys.modules['cortex_search'] = old_mod
                else:
                    sys.modules.pop('cortex_search', None)
                for k, v in old_env.items():
                    if v is not None:
                        os.environ[k] = v


if __name__ == '__main__':
    unittest.main(verbosity=1)
