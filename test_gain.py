from pathlib import Path
import unittest
from queue_gain import process, simulate, totals, trace, scenario


class TestGain(unittest.TestCase):
    def test_full_and_reuse_same_outcomes(self):
        for copies in (1, 2, 7):
            stream = trace(11, copies)
            decisions, hits = process(stream, reuse=True)
            self.assertEqual(decisions, process(stream, reuse=False)[0])
            self.assertEqual(hits, 11 * (copies - 1))
            self.assertEqual(len(set(decisions) - {None}), 11)

    def test_approval_expires_even_when_bytes_match(self):
        rows = [(1, 'A', 'A', 2), (2, 'A', 'A', 2)]
        self.assertEqual(process(rows, True), (['A', None], 0))

    def test_missing_or_changed_order(self):
        rows = [(1, 'A', 'A', 5), (2, 'A', None, 5), (3, 'A', 'B', 5)]
        self.assertEqual(process(rows, True), (['A', None, None], 0))

    def test_untrusted_clock(self):
        with self.assertRaises(ValueError):
            process([(2, 'A', 'A', 5), (1, 'A', 'A', 5)], True)

    def test_boundary_inclusive(self):
        self.assertEqual(simulate([0, 0, 0], [2, 2, 2], 4), [2, 4])
        self.assertEqual(simulate([], [], 0), [])

    def test_serial_handoff(self):
        self.assertEqual(simulate([0, 0, 0], [2, 2, 2], 12, 4), [6, 10])

    def test_uneven_arrivals(self):
        self.assertEqual(simulate([0, 1, 20], [2, 1, 3], 24, 1), [3, 4, 24])

    def test_bad_arguments(self):
        for pair in [([2, 1], [1, 1]), ([0], [True]), ([0], []), ([0], [0])]:
            with self.assertRaises(ValueError):
                simulate(*pair, 10)

    def test_four_examples(self):
        self.assertEqual([r[1:] for r in scenario()], [(20, 20), (20, 40), (10, 10), (9, 9)])

    def test_other_deltas_redraw(self):
        from figures import draw
        from unittest.mock import patch
        values = [(mode, i + 1, 120, 120 + [-30, 0, 30][i % 3])
                  for mode in ('backlog', 'sparse', 'pickup') for i in range(12)]
        with patch('figures.windows', return_value=values):
            for english in (False, True):
                art = draw(english)
                for value in (-30, 0, 30):
                    self.assertIn(f'>{value}</text>'.encode(), art)

    def test_table(self):
        from windows import windows
        for ms, expected in [(440, [{120, 150}, {30}, {30}]),
                             (500, [{90, 120}, {0}, {0}]),
                             (700, [{0}, {0, 30}, {0}])]:
            rows = list(windows(ms))
            self.assertEqual(len(rows), 36)
            self.assertEqual([{b - a for _, _, a, b in rows[i:i+12]}
                              for i in (0, 12, 24)], expected)

    def test_saved_measurements(self):
        self.assertEqual(totals(Path(__file__).with_name('pairs.csv')),
                         (4196, 3116, 360, 360, 360, 663165100, 381153700, 12))


if __name__ == '__main__':
    unittest.main()
