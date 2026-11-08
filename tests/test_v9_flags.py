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


if __name__ == '__main__':
    unittest.main(verbosity=1)
