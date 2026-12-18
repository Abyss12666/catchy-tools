import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from demo import demonstrate
from suite_check import read,compare,unique


class Check(unittest.TestCase):
    def setUp(self):
        self.path=Path(__file__).parent/'synthetic'
        self.p=read(self.path/'approved.json')
        self.r=read(self.path/'same.json')

    def test_replay(self):
        first,second=demonstrate()
        self.assertEqual([first['passed'],second['passed']],[2,2])
        self.assertEqual([first['verdict'],second['verdict']],['match','review'])

    def test_unordered(self):
        self.r['tests'].reverse()
        self.assertEqual(compare(self.p,self.r)['verdict'],'match')

    def test_context(self):
        for key,value in [('scope','other'),('source','e'*64)]:
            self.assertEqual(compare(self.p,dict(self.r,**{key:value}))['changed'],[key])

    def test_not_passed(self):
        for status in ('fail','error','skip'):
            self.r['tests'][0][1]=status
            self.assertEqual(compare(self.p,self.r)['verdict'],'review')

    def test_invalid(self):
        for invalid in [[],['a','a'],[True],[' x'],[None]]:
            with self.assertRaises(ValueError):compare(dict(self.p,tests=invalid),self.r)
        with self.assertRaises(ValueError):unique([('id',1),('id',2)])
        with self.assertRaises(ValueError):compare(self.p,read(self.path/'duplicate.json'))

    def test_joint_loss(self):
        self.p['tests'].pop()
        self.r['tests'].pop()
        self.assertEqual(compare(self.p,self.r)['verdict'],'match')


if __name__=='__main__':unittest.main()
