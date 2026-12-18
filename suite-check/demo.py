"""Run two in-memory synthetic unittest suites. Print what the exit code misses."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from suite_check import compare


class Catalog(unittest.TestCase):
    def test_item(self):
        self.assertEqual(2+3, 5)

    def test_total(self):
        self.assertEqual(sum([4,6]), 10)

    def test_label(self):
        self.assertEqual('a'.upper(), 'A')


class Observed(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.successes = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successes.append([test.id(), 'pass'])


def demonstrate():
    signature = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    names = ['test_item','test_total']
    plan = dict(scope='catalog', source=signature, tests=[Catalog(n).id() for n in names])
    for choice in (names, ['test_item','test_label']):
        result = Observed()
        unittest.TestSuite(Catalog(n) for n in choice).run(result)
        if not result.wasSuccessful() or len(result.successes) != result.testsRun:
            raise RuntimeError('incomplete example')
        actual = dict(scope='catalog', source=signature, tests=result.successes)
        yield {'passed':result.testsRun, **compare(plan, actual)}


if __name__ == '__main__':
    for run in demonstrate():
        print(json.dumps(run))
