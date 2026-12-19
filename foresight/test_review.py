import unittest
from review import compare

class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.guesses = [{'sample':'home-a','basic':None,'walk':'name'},
                        {'sample':'home-b','basic':'name','walk':'name'},
                        {'sample':'editor','basic':'save','walk':'open'}]
        self.notes = [{'sample':'home-a','asked':['layout'],'rejected':[]},
                      {'sample':'home-b','asked':['name','size'],'rejected':[]},
                      {'sample':'editor','asked':[],'rejected':['open']}]

    def test_same_issue_different_version(self):
        s = compare(self.guesses, self.notes[::-1])
        self.assertEqual(s['walk'], {'matched':1,'contradicted':1,'unconfirmed':1,'abstained':0,'missed_requests':2})
        self.assertEqual(s['basic']['abstained'], 1)
        self.assertEqual(s['basic']['missed_requests'], 2)

    def test_missing_feedback_is_not_success(self):
        s = compare(self.guesses, self.notes[:1])
        self.assertEqual(s['pending'], ['home-b','editor'])
        self.assertEqual(s['walk']['matched'], 0)
        self.assertEqual(s['walk']['missed_requests'], 1)
        self.assertEqual(compare(self.guesses, [])['reviewed'], 0)

    def test_bad_records(self):
        for broken in [self.notes*2, [dict(self.notes[0],sample='other')],
                       [dict(self.notes[0],asked=['same','same'])],
                       [dict(self.notes[0],rejected=['layout'])],
                       [dict(self.notes[0],asked='layout')],
                       [dict(self.notes[0],asked=[])], [None]]:
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                compare(self.guesses, broken)
        for broken in [[], self.guesses*2, [dict(self.guesses[0],basic='')],
                       [dict(self.guesses[0],walk=['a','b'])], [{}]]:
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                compare(broken, self.notes)

if __name__ == '__main__':
    unittest.main()
