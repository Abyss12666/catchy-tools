"""Tests for the goal-matched breakdown, including adverse and empty cases."""
import itertools
import unittest

from foresight import HERE, load
from matched import compare_formats


class MatchedTest(unittest.TestCase):
    def test_published_rows(self):
        inputs = [load(HERE / (name + '.json'))
                  for name in ('cases', 'truth', 'wish', 'context')]
        report = compare_formats(*inputs)
        self.assertEqual([report[k] for k in ('total', 'matched', 'wish', 'context')],
                         [24, 18, 4, 17])
        self.assertEqual(report['neither'], ['c09'])
        self.assertEqual(len(report['context_only']), 13)
        self.assertEqual(report['wish_only'], [])
        for rows in inputs:
            rows.reverse()
            self.assertEqual(report, compare_formats(*inputs))
        inputs[1].pop()
        with self.assertRaises(ValueError):
            compare_formats(*inputs)

    def test_all_goal_and_format_combinations(self):
        cases = [dict(id='a', wish='request', context='setting')]
        truth = [dict(id='a', goal='diagnose', next='chart', followup='show me')]

        def response(goal, fmt):
            return [dict(id='a', goal='diagnose' if goal else 'explain',
                         next='chart' if fmt else 'trace', idea='idea')]

        for g, h, a, b in itertools.product((False, True), repeat=4):
            r = compare_formats(cases, truth, response(g, a), response(h, b))
            self.assertEqual(r['matched'], int(g and h))
            self.assertEqual(r['wish'], int(g and h and a))
            self.assertEqual(r['context'], int(g and h and b))
            for key, flag in [('both', a and b), ('neither', not (a or b)),
                              ('wish_only', a and not b), ('context_only', b and not a)]:
                self.assertEqual(r[key], ['a'] if g and h and flag else [])


if __name__ == '__main__':
    unittest.main()
