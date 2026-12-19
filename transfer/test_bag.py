import unittest
from bag import equal_rows


class ToolTest(unittest.TestCase):
    def test_receipts(self):
        a = [{'x': True}, {'x': 2}]
        self.assertTrue(equal_rows(a, a[::-1]))
        self.assertFalse(equal_rows(a, a + [a[0]]))
        self.assertFalse(equal_rows(a, [{'x': 1}, {'x': 2}]))

    def test_menu(self):
        self.assertFalse(equal_rows([['coffee', 'a'], ['tea', 'b']],
                                    [['coffee', 'b'], ['tea', 'a']]))


if __name__ == '__main__':
    unittest.main()
