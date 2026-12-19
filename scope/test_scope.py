import unittest
from cases import streams
from choose import select, winner, scores
class TestSelection(unittest.TestCase):
 def test_budget(self):
  book={'default':[0,0,0,0], 'old':[0,0,1,0], 'new':[0,1,0,0]}
  seen=[]
  def ask(i):
   self.assertNotIn(i,seen);self.assertLess(len(seen),2);seen.append(i);return [0,0,1,0][i]
  self.assertEqual(select(book,ask),('old',[(1,0),(2,1)]));self.assertEqual(seen,[1,2])
 def test_tie(self):
  self.assertEqual(winner({'base':[1,0],'new':[1,0]},[(1,1)]),'new')
 def test_unchanged_total(self):
  self.assertEqual(scores([1,0,1,0],[1,1,0,0],[0,0,0,0]),(2,1,1))
 def test_disjoint(self):
  for _,p,t in streams.values():self.assertEqual(len(set(p+t)),36)
if __name__=='__main__':unittest.main()
