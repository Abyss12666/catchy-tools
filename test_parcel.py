"""Acceptance tests for Catchy Parcel. Only synthetic data."""
import hashlib
import io
from itertools import product
import unittest
from zipfile import ZipFile

import parcel as p


class Decisions(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c = p.example()
        self.name, self.data, self.note = self.b

    def test_zip(self):
        with ZipFile(io.BytesIO(self.data)) as archive:
            self.assertEqual(archive.read('price.txt'), b'12.00\n')
        self.assertEqual(self.note, ('price.zip', 2, hashlib.sha256(self.data).hexdigest()))

    def test_current(self):
        self.assertEqual(p.decide(*self.b, self.note), 'PASS')

    def test_old_bundle(self):
        self.assertTrue(p.local_match(*self.a))
        self.assertEqual(p.decide(*self.a, self.note), 'REJECT')

    def test_new_approval_of_old_bytes(self):
        self.assertEqual(self.a[1], self.c[1])
        self.assertEqual(p.decide(*self.a, self.c[2]), 'REJECT')
        self.assertEqual(p.decide(*self.c, self.c[2]), 'PASS')

    def test_no_current_copy(self):
        self.assertEqual(p.decide(*self.b, None), 'HOLD')
        self.assertEqual(p.decide(self.name, self.data, None, self.note), 'HOLD')

    def test_shared_rollback_is_invisible(self):
        self.assertEqual(p.decide(*self.a, self.a[2]), 'PASS')

    def test_unusable_record(self):
        for bad in [(), (self.name, True, self.note[2]), ('', 1, self.note[2]),
                    (self.name, 0, self.note[2]), (self.name, 1, 'wrong')]:
            with self.subTest(bad=bad):
                self.assertEqual(p.decide(*self.b, bad), 'HOLD')
                self.assertEqual(p.decide(self.name, self.data, bad, self.note), 'HOLD')

    def test_filename_and_contents(self):
        self.assertEqual(p.decide('prices.zip', self.data, self.note, self.note), 'REJECT')
        self.assertEqual(p.decide(self.name, self.data + b'!', self.note, self.note), 'REJECT')

    def test_all_combinations(self):
        rows = p.matrix()
        self.assertEqual(len(rows), 27)
        self.assertEqual(set(r[:3] for r in rows), set(product(range(1, 4), repeat=3)))
        for x, y, z, truth, local, content, full in rows:
            approved = (x == 2) == (z == 2) and y == z
            self.assertEqual(truth, approved)
            self.assertEqual(full, approved)
        for column, errors in [(4, 10), (5, 4), (6, 0)]:
            self.assertEqual(sum(r[column] and not r[3] for r in rows), errors)
            self.assertFalse(any(not r[column] and r[3] for r in rows))

    def test_unique_inputs(self):
        rows = p.distinct(p.matrix())
        self.assertEqual(len(rows), 18)
        self.assertEqual(sum(row[3] for row in rows), 3)
        for i, expected in enumerate((6, 2, 0), 4):
            self.assertEqual(sum(row[i] and not row[3] for row in rows), expected)
            self.assertFalse(any(not row[i] and row[3] for row in rows))

    def test_same_input_conflicting_results(self):
        original = p.matrix()[0]
        with self.assertRaises(ValueError):
            p.distinct([original, (*original[:-1], not original[-1])])


if __name__ == '__main__':
    unittest.main(verbosity=2)
