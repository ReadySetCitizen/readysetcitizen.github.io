"""Run from the repository root with unittest discovery."""
import json
import unittest
from collections import Counter
from itertools import product

from tools.combined_replay import DEFAULT, ceiling, decide, summarize


class ReplayTests(unittest.TestCase):
    def test_review_never_awards_secondary_credit(self):
        for a, b in product('AMXE', repeat=2):
            auto, possible, delay = decide([a, 'X', 1], [b, 'X', 2], 'review')
            self.assertEqual(auto, a == 'A')
            self.assertEqual(delay, 0 if auto else 2)
            self.assertEqual(possible, not auto and (a == 'M' or b in 'AM'))

    def test_empty_only_and_retry(self):
        for first in 'AMX':
            self.assertEqual(decide([first,'X',1], ['A','X',2], 'empty')[2], 0)
        self.assertEqual(decide(['E','E',1], ['M','X',2], 'empty'), (False, True, 2))
        self.assertEqual(decide(['E','E',1], ['A','X',2], 'empty'), (True, False, 2))
        with self.assertRaises(ValueError):
            decide(['X','X',1], ['A','X',2], 'typo')

    def test_controls_route_independently(self):
        rows = [dict(batch=b, base=['A','X',10], alt=['A','A',20])
                for b in ['digits','near']]
        self.assertEqual(ceiling(rows, ['base', 'alt']),
                         dict(possible_total=1, vulnerable_controls=2))
        result = summarize(rows, 'alt', 'automatic')
        self.assertEqual((result['n'], result['calls'], result['false_accept']), (1, 0, 2))
        result = summarize(rows, 'alt', 'review')
        self.assertEqual((result['manual_risk'], result['false_accept']), (2, 0))

    def test_fixture(self):
        data = json.loads(DEFAULT.read_text())
        rows = data['rows']
        self.assertEqual(Counter(r['batch'] for r in rows),
                         dict(digits=16, cn=32, lib=42, extra=10, near=33, synthetic=24))
        self.assertEqual(len({(r['batch'], r['index']) for r in rows}), len(rows))
        human = [r for r in rows if r['batch'] != 'synthetic']
        for engine in data['engines']:
            for r in rows:
                positive, negative, ms = r[engine]
                self.assertIn(positive, list('AMXE'))
                self.assertIn(negative, list('AMXE'))
                self.assertGreater(ms, 0)
            result = summarize(human, engine, 'review')
            self.assertEqual((result['credited'], result['false_accept']), (57, 0))
            self.assertEqual((result['calls'], result['controls']), (43, 133))
