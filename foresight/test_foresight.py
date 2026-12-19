import unittest
from pathlib import Path
from foresight import score, carry, load, compare, feedback_test

HERE = Path(__file__).resolve().parent


class Scoring(unittest.TestCase):
    def setUp(self):
        self.cases = [dict(id=i, wish='Help', context=i) for i in 'xy']
        self.truth = [dict(id=i, goal='explain', next=n, followup='Show me')
                      for i, n in zip('xy', ['demo', 'trace'])]
        self.pred = [dict(id=i, goal='explain', next='demo', idea='Storyboard') for i in 'yx']

    def test_equal_input_ceiling_and_permutation(self):
        result = score(self.cases, self.truth, self.pred)
        self.assertEqual(result['hits'], dict(goal=2, next=1, both=1))
        self.assertEqual(result['wish_ceiling'], result['hits'])
        self.assertEqual(result['misses']['next'], ['y'])

    def test_both_requires_same_row(self):
        self.pred[1]['goal'] = 'diagnose'
        self.assertEqual(score(self.cases, self.truth, self.pred)['hits']['both'], 0)

    def test_equal_totals_can_hide_swaps(self):
        b = [dict(row, next='trace') for row in self.pred]
        change = compare(self.cases, self.truth, self.pred, b)['flips']['next']
        self.assertEqual(change, {'gain': ['y'], 'loss': ['x']})

    def test_wish_only_must_be_a_function(self):
        with self.assertRaises(ValueError):
            compare(self.cases, self.truth, [self.pred[0], dict(self.pred[1], next='trace')], self.pred)

    def test_invalid_inputs(self):
        for bad in ([], self.pred[:1], self.pred * 2, self.pred + [dict(self.pred[0], id='z')],
                    [self.pred[0], dict(self.pred[1], next='gif')], [self.pred[0], None],
                    [self.pred[0], dict(self.pred[1], idea='  ')],
                    [self.pred[0], dict(self.pred[1], followup='leak')]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                score(self.cases, self.truth, bad)

    def test_custom_and_frozen(self):
        c, t, a, b = [load(HERE / (s + '.json')) for s in ('cases', 'truth', 'wish', 'context')]
        self.assertEqual(len(c), 24)
        self.assertEqual(compare(c, t, a, b), load(HERE / 'results.json'))
        self.assertTrue(all(len({x['next'] for x in a if x['id'] in {
            y['id'] for y in c if y['wish'] == case['wish']}}) == 1 for case in c))


class Blind(unittest.TestCase):
    def test_roundtrip_and_no_future_fields(self):
        from blind import prepare, expand
        cases = load(HERE / 'cases.json')
        for arm in ('wish', 'context'):
            inputs, mapping = prepare(cases, arm)
            self.assertEqual(len(inputs), 18 if arm == 'wish' else 24)
            self.assertTrue(all(set(row) == ({'id', 'wish'} if arm == 'wish' else
                                             {'id', 'wish', 'context'}) for row in inputs))
            expected = load(HERE / (arm + '.json'))
            by_id = {row['id']: row for row in expected}
            masked = [dict(by_id[ids[0]], id=uid) for uid, ids in mapping.items()]
            self.assertEqual(expand(cases, arm, masked[::-1]), expected)
            with self.assertRaises(ValueError):
                expand(cases, arm, masked[:-1])

    def test_separate_walkthrough(self):
        import blind
        example = dict(id='c09', choice='neither', order=['b', 'a'])
        vote = dict(id='c08', choice='a', order=['a', 'b'])
        result = blind.split_votes([example, vote])
        self.assertEqual(result['example'], {'neither': 1, 'wish': 0, 'context': 0})
        self.assertEqual(result['other'], blind.tally([vote]))
        self.assertEqual(sum(blind.split_votes([example])['other'].values()), 0)
        self.assertEqual(sum(blind.split_votes([vote])['example'].values()), 0)
        with self.assertRaises(ValueError):
            blind.split_votes([example, example])

    def test_vote_integrity(self):
        from blind import tally
        row = dict(id='c01', choice='a', order=['b', 'a'])
        self.assertEqual(tally([row]), {'wish': 1, 'context': 0, 'neither': 0})
        for malformed in [[row, row], [dict(row, id='other')], [dict(row, order=['a','a'])],
                          [dict(row, choice='yes')], [], [None]]:
            with self.assertRaises(ValueError):
                tally(malformed)


class Transfer(unittest.TestCase):
    def test_no_answer_no_learning(self):
        self.assertIsNone(carry([('docs', 'chart', None)], 'docs'))

    def test_two_confirmations_within_scope(self):
        accepted = [('docs', 'chart', True)]
        self.assertIsNone(carry(accepted, 'docs'))
        self.assertEqual(carry(accepted * 2, 'docs'), 'chart')
        self.assertIsNone(carry(accepted * 2, 'ui'))
        self.assertIsNone(carry(accepted * 2 + [('docs', 'demo', True)], 'docs'))
        self.assertIsNone(carry(accepted * 2 + [('docs', 'chart', False)], 'docs'))
        self.assertEqual(carry(accepted * 2 + [('docs', 'demo', None)], 'docs'), 'chart')
        with self.assertRaises(ValueError):
            carry([('docs', 'chart', 1)], 'docs')

    def test_negative_transfer_and_tradeoff(self):
        stats = feedback_test()
        self.assertEqual(stats['same_area']['right'], 6)
        self.assertGreater(stats['recent']['wrong'], stats['scoped']['wrong'])
        self.assertGreater(stats['scoped']['missed'], stats['recent']['missed'])


if __name__ == '__main__':
    unittest.main()
