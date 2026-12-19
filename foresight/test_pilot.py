"""All data here are invented. Only temporary databases are opened."""
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

APP = Path(__file__).with_name('pilot.py')
START = '2025-01-08T12:00:00Z'
END = '2025-01-10T12:00:00Z'
AFTER = '2025-01-10T12:00:01Z'
FUTURE = '2099-01-10T12:00:00Z'


class PilotTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=APP.parent)
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / 'demo #3.db'

    def cli(self, *args, fail=False):
        p = subprocess.run([sys.executable, '-B', str(APP), '--db', str(self.db), *args],
                           text=True, capture_output=True, timeout=10)
        self.assertNotIn('PRIVATE', p.stdout + p.stderr)
        self.assertNotIn('Traceback', p.stderr)
        self.assertEqual(p.returncode, 2 if fail else 0, p.stderr)
        if fail:
            self.assertTrue(p.stderr)
        else:
            return json.loads(p.stdout)

    def register(self, key='x', start=START, due=END, *extra, fail=False):
        imported = ['--imported-at', start] if start else []
        self.cli('register', '--id', key, '--scope', 'PRIVATE cover', '--evidence', 'PRIVATE note',
                 '--prediction', 'PRIVATE reviewer requests red', '--due-at', due,
                 *imported, *extra, fail=fail)

    def resolve(self, key='x', when=END, *extra, fail=False):
        self.cli('resolve', '--id', key, '--observed-at', when, '--source', 'PRIVATE reply',
                 *extra, fail=fail)

    def test_live_window_and_separate_imports(self):
        self.register('live', None, FUTURE)
        self.register('archive')
        self.resolve('archive', START, '--verdict', 'miss')
        with closing(sqlite3.connect(self.db.as_uri() + '?mode=ro', uri=True)) as db:
            start = db.execute("SELECT registered_at FROM forecast WHERE id='live'").fetchone()[0]
        self.resolve('live', start, '--verdict', 'hit', '--creative', 'yes')
        result = self.cli('status')
        self.assertEqual(result['prospective']['hit'], ['live'])
        self.assertEqual(result['prospective']['summary']['hit_rate'], 1)
        self.assertEqual(result['imported']['summary']['hit_rate'], 0)
        self.assertEqual(result['prospective']['no_feedback'], [])

    def test_missing_and_foreign_database(self):
        self.cli('status', fail=True)
        self.resolve(fail=True)
        self.assertFalse(self.db.exists())
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('CREATE TABLE other(key TEXT)')
        before = self.db.read_bytes()
        self.register(fail=True)
        self.cli('status', fail=True)
        self.assertEqual(before, self.db.read_bytes())

    def test_pending_and_expired_unscored_and_read_only(self):
        self.register('new', None, FUTURE)
        self.register()
        before = self.db.read_bytes()
        result = self.cli('status')
        self.assertEqual(before, self.db.read_bytes())
        self.assertEqual(result['prospective']['pending'], ['new'])
        old = result['imported']
        self.assertEqual(old['expired'], ['x'])
        self.assertEqual(old['no_feedback'], ['x'])
        self.assertEqual(old['summary']['scored'], 0)
        self.assertIsNone(old['summary']['hit_rate'])

    def test_reject_invalid_dates_blank_ref_and_multiple_predictions(self):
        self.register('x', None, END, fail=True)
        self.register('x', END, END, fail=True)
        self.register('x', FUTURE, '2100-01-01T00:00:00Z', fail=True)
        self.register('x', None, FUTURE[:-1], fail=True)
        self.register('x', START, END, '--prediction', 'another', fail=True)
        self.cli('register', '--id', 'p', '--scope', 'icon', '--evidence', ' ',
                 '--prediction', 'red', '--due-at', FUTURE, fail=True)

    def test_duplicate_unknown_id_and_overwrite(self):
        self.register()
        self.register('x', None, FUTURE, fail=True)
        self.resolve('unknown', fail=True)
        self.resolve('x', END, '--verdict', 'hit')
        self.resolve('x', END, '--verdict', 'miss', fail=True)
        self.assertEqual(self.cli('status')['imported']['hit'], ['x'])

    def test_early_future_missing_source_and_late(self):
        self.register('early', START, FUTURE)
        self.resolve('early', END, '--verdict', 'hit')
        self.assertEqual(self.cli('status')['imported']['hit'], ['early'])
        self.register()
        self.resolve('x', '2025-01-08T11:59:59Z', fail=True)
        self.resolve('x', FUTURE, fail=True)
        self.cli('resolve', '--id', 'x', '--observed-at', END, fail=True)
        self.resolve('x', AFTER, '--verdict', 'hit', fail=True)
        self.resolve('x', AFTER, '--creative', 'yes')
        old = self.cli('status')['imported']
        self.assertEqual(old['unknown'], ['x'])
        self.assertEqual(old['summary']['creative']['yes'], 1)
        self.assertEqual(old['summary']['scored'], 1)

    def test_independent_outcomes_and_denominators(self):
        for key in 'abc':
            self.register(key)
        self.resolve('a', END, '--explore-minutes', '-1', fail=True)
        self.resolve('a', '2025-01-10T20:00:00+08:00', '--verdict', 'hit', '--creative', 'no')
        self.resolve('b', END, '--verdict', 'miss', '--first-draft', 'yes', '--explore-minutes', '0')
        self.resolve('c', END, '--rework', 'yes', '--explore-minutes', 'unknown')
        result = self.cli('status')['imported']
        self.assertEqual(result['miss'], ['b'])
        summary = result['summary']
        self.assertEqual(summary['hit_rate'], 0.5)
        self.assertEqual(summary['first_draft']['yes'], 1)
        self.assertEqual(summary['creative']['no'], 1)
        self.assertEqual(summary['rework']['unknown'], 2)
        self.assertEqual(summary['explore_minutes']['known'], 1)


if __name__ == '__main__':
    unittest.main()
