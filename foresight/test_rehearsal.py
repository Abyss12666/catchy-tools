"""End-to-end tests with disposable evidence beside the test module."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent


class RehearsalTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.plan = self.root / 'private-plan.json'
        self.task = {
            'id': 'private-id', 'task': 'private-text', 'metric': 'clicks',
            'direction': 'lower', 'target': 2,
            'baseline': {'value': 4, 'evidence': 'before.txt'},
            'candidate': {'value': 2, 'evidence': 'after.txt'},
            'idea': 'pin command', 'artifact': 'demo.txt',
            'counterexample': 'read only', 'rollback': 'restore menu',
        }
        for name in ['before', 'after', 'demo']:
            (self.root / f'{name}.txt').write_text('private-' + name, encoding='utf-8')

    def cli(self, status):
        result = subprocess.run(
            [sys.executable, '-B', str(HERE / 'rehearsal.py'), str(self.plan)],
            cwd=HERE, text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertNotIn('private', result.stdout)
        self.assertNotIn(self.root.name, result.stdout)
        summary = json.loads(result.stdout)
        self.assertEqual(summary['ok'], status == 0)
        self.assertEqual(summary['adoption'], 'unknown')
        self.assertEqual(summary['human_visual'], 'unknown')
        return summary

    def check(self, *rows, status=1):
        data = {'tasks': rows, 'adoption': 'yes', 'human_visual': 'approved'}
        self.plan.write_text(json.dumps(data), encoding='utf-8-sig')
        return self.cli(status)

    def test_success_both_directions(self):
        row = dict(self.task, id='second', task='Locate', direction='higher', target=5,
                   candidate={'value': 5, 'evidence': 'demo.txt'})
        result = self.check(self.task, row, status=0)
        self.assertEqual((result['total'], result['passed'], result['improved']), (2, 2, 2))
        self.assertEqual(result['issues'], [])

    def test_invalid_plan(self):
        self.cli(2)
        for raw in ['{', '[]', '{"tasks":[]}', '{"tasks":1,"tasks":[1]}']:
            self.plan.write_text(raw, encoding='utf-8')
            self.cli(2)

    def test_missing_or_unsafe_evidence(self):
        (self.root / 'empty.txt').touch()
        for path in ['missing', 'empty.txt', '.', '../REHEARSAL.md', '//host/share',
                     str(self.root / 'after.txt'), self.plan.name]:
            with self.subTest(path=path):
                self.task['candidate']['evidence'] = path
                self.assertEqual(self.check(self.task)['improved'], 0)

    def test_copied_baseline(self):
        (self.root / 'after.txt').write_bytes((self.root / 'before.txt').read_bytes())
        self.assertEqual(self.check(self.task)['issues'][0]['code'], 'baseline_reused')
        self.assertEqual(self.check(dict(self.task, artifact='before.txt'))['passed'], 0)

    def test_duplicate_id_task_or_pair(self):
        other = dict(self.task, id='other', task='other',
                     candidate={'value': 2, 'evidence': 'demo.txt'})
        for changes in [{'id': ' PRIVATE-ID '}, {'task': '  PRIVATE-text '},
                        {'candidate': self.task['candidate']}]:
            summary = self.check(self.task, other | changes)
            self.assertEqual(summary['failed'], 1)
            self.assertEqual(summary['issues'][0]['task'], 2)

    def test_missing_creative_decision_or_deliverable(self):
        for field in ['idea', 'artifact', 'counterexample', 'rollback', 'metric']:
            with self.subTest(field=field):
                self.check(self.task | {field: ' '})
        self.check(self.task | {'artifact': 'missing.txt'})

    def test_failed_measurements(self):
        for value in [True, '2', None, 4, 7]:
            self.task['candidate']['value'] = value
            self.assertEqual(self.check(self.task)['improved'], 0)
        self.task['candidate']['value'] = 3
        result = self.check(self.task)
        self.assertEqual((result['passed'], result['improved']), (0, 1))
        self.assertEqual(result['issues'][0]['code'], 'target_missed')

    def test_evidence_value_must_match_when_bound(self):
        self.task['candidate']['key'] = 'clicks'
        file = self.root / 'after.txt'
        for raw in ['{}', '{"clicks":3}', '{"clicks":true}', 'bad-json']:
            file.write_text(raw, encoding='utf-8')
            self.assertEqual(self.check(self.task)['issues'][0]['code'], 'invalid_candidate_file')
        file.write_text('{"clicks":2}', encoding='utf-8')
        self.check(self.task, status=0)

    def test_failed_candidate_even_if_metric_improves(self):
        self.task['candidate']['passed'] = False
        self.assertEqual(self.check(self.task)['issues'][0]['code'], 'candidate_failed')

    def test_incomplete_records(self):
        summary = self.check(self.task, 2, {'id': []}, {'direction': []})
        self.assertEqual((summary['passed'], summary['failed']), (1, 3))


if __name__ == '__main__':
    unittest.main()
