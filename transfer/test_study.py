from pathlib import Path
from unittest import TestCase, main
import a, b
from replay import cases, score
from probe import signed_zero
from track import report


class Study(TestCase):
    def test_pair(self):
        self.assertEqual(len({row[0] for row in cases()}), 16)
        self.assertEqual(sum(row[3] for row in cases()), 4)
        for arm in (a, b):
            self.assertEqual(score(arm.accepted)['correct'], 16)
        self.assertEqual(signed_zero(), {'a': True, 'b': False})

    def test_pending_is_not_adoption(self):
        record = dict(id='x', arm='draft', evidence='local')
        self.assertEqual(report([record])['draft']['pending'], 1)
        self.assertIsNone(report([record])['draft']['first_pass_rate'])
        with self.assertRaises(ValueError):
            report([record, record])
        with self.assertRaises(ValueError):
            report([dict(record, result='accepted')])
        with self.assertRaises(ValueError):
            report([dict(record, result='rework', feedback='f', revisions=False)])
        with self.assertRaises(ValueError):
            report([dict(record, result='accepted', feedback='f', revisions=1)])
        later = dict(record, id='y', result='rework', feedback='f', revisions=2)
        yes = dict(record, id='z', result='accepted', feedback='g', revisions=0)
        data = report([record, later, yes])['draft']
        self.assertEqual((data['first_pass_rate'], data['revisions'], data['pending']), (0.5, 2, 1))


if __name__ == '__main__':
    main()
