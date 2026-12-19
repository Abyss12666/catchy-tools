import csv
import json
import unittest
from collections import Counter
from reproduce import ROOT, score, compare, read


class Study(unittest.TestCase):
    def test_strict(self):
        self.assertEqual(score(lambda _: True, 'x'), 'TYPE')
        self.assertEqual(score(lambda _: 1 / 0, ''), 'ERROR')
        self.assertEqual(score(len, 'a'), 1)

    def test_compare_by_id(self):
        self.assertEqual(compare({'a': True, 'b': False}, {'b': True, 'a': False}), (1, 1))
        with self.assertRaises(ValueError):
            compare({'a': True}, {'b': True})

    def test_denominators(self):
        data = read('rows.json')
        self.assertEqual(Counter(k.split(':')[0] for k, _, _ in data),
                         dict(rich=24, ansi=23, runewidth=50, string=366, rust=187))
        self.assertEqual(len({t for _, t, _ in data}), len(data))
        self.assertEqual(sum(a != b for _, _, a, b in read('duplicates.json')), 5)

    def test_results(self):
        goals = {k: y for k, _, y in read('rows.json')}
        with (ROOT / 'results.csv').open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 24 + (23+50+366)*3 + 187*10)
        self.assertEqual(len({(r['submission'], r['source_line']) for r in rows}), len(rows))
        for r in rows:
            self.assertEqual(int(r['expected']), goals[r['source_line']])
            self.assertEqual(r['expected'] == r['returned'], r['match'] == '1')
        summary = read('summary.json')
        for i, entry in enumerate(summary['rounds'], 1):
            for mode in ('new', 'hold'):
                for name, hits in zip((['seed'] if i == 1 else [a+str(i) for a in 'abc']), entry[mode], strict=True):
                    sub = [r for r in rows if r['submission'] == name and r['phase'] == mode]
                    self.assertEqual(len(sub), 187 if mode == 'hold' else entry['n'])
                    self.assertEqual(sum(int(r['match']) for r in sub), hits)


if __name__ == '__main__':
    unittest.main()
