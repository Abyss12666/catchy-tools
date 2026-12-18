"""Synthetic examples. No external dependencies."""

import itertools
import sys
import unittest
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from witness import inspect_rows


def meets(rows, bp):
    a, b = (median(col) for col in zip(*rows))
    return a > b and b * 10000 <= a * (10000 - bp)


class WitnessTest(unittest.TestCase):
    def test_known(self):
        for a, b, bp, ok in [
            (0, 0, 0, False),
            (5, 4, 2000, True),
            (5, 4, 2001, False),
            (7, 0, 10000, True),
            (10**60, 1, 10000, False),
        ]:
            out = inspect_rows([(a, b)], bp)
            self.assertEqual(
                (out["prove"], out["refute"]), (0, None) if ok else (None, 0)
            )
            self.assertEqual(out["status"], "proved" if ok else "refuted")

    def test_budget(self):
        out = inspect_rows([None] * 4, 1)
        self.assertEqual((out["prove"], out["refute"]), (3, 3))
        out = inspect_rows([(8, 5), (8, 5), None, None], 5000)
        self.assertEqual((out["prove"], out["refute"]), (2, 1))
        self.assertEqual(out["status"], "open")
        self.assertTrue(meets([(8, 5)] * 2 + [out["for_fill"]] * 2, 5000))
        self.assertFalse(meets([(8, 5)] * 2 + [out["against_fill"]] * 2, 5000))

    def test_unbounded(self):
        # Choosing the same finite cap for observed and unseen rows is unsound.
        self.assertEqual(inspect_rows([None, None], 9999)["refute"], 2)
        self.assertEqual(inspect_rows([None, None], 10000)["refute"], 1)
        self.assertEqual(inspect_rows([(2, 1), None], 10000)["status"], "refuted")
        self.assertEqual(inspect_rows([(0, 0), None], 9999)["prove"], 1)

    def test_bad_input(self):
        for rows in [[], [(1,)], [(False, 2)], [(1, -1)], [(2, 1.0)], ["ab"], None]:
            with self.assertRaises(ValueError):
                inspect_rows(rows, 10)
        for bp in [False, 10001, -1, "0"]:
            with self.assertRaises(ValueError):
                inspect_rows([None], bp)

    def test_small_complete_worlds(self):
        alphabet = (None, (0, 0), (1, 2), (2, 0), (3, 2))
        for n in range(1, 5):
            for rows in itertools.product(alphabet, repeat=n):
                visible = [p for p in rows if p is not None]
                m = n - len(visible)
                for bp in (0, 5000, 9999, 10000):
                    got = inspect_rows(rows, bp)
                    for direction, key in ((True, "prove"), (False, "refute")):
                        expected = None
                        for k in range(m + 1):
                            # Independently test two outputs per recovered record.
                            trials = itertools.product(
                                [(0, 10**6), (10**6, 0)], repeat=k
                            )
                            if any(
                                all(
                                    meets(visible + list(trial) + list(rest), bp)
                                    == direction
                                    for rest in itertools.product(
                                        [(0, 10**12), (10**12, 0)], repeat=m - k
                                    )
                                )
                                for trial in trials
                            ):
                                expected = k
                                break
                        self.assertEqual(got[key], expected, (rows, bp, key))


if __name__ == "__main__":
    unittest.main()
