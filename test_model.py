import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'engine'))
from model import validate,load,project,inverse,SIDES,sector_hit
from pathlib import Path
import unittest
class Checks(unittest.TestCase):
 def setUp(self):
  self.p=load(Path(__file__).parent/'examples/qingchuan.json');self.a,self.b=self.p['rooms']
 def errors(self):return [i for i in validate(self.p)['issues'] if i['severity']=='error']
 def test_clean(self):
  self.assertEqual(self.errors(),[]);self.assertEqual(len(validate(self.p)['views']),8)
 def test_orientation(self):
  for w in SIDES:
   for xy in [(0,0),(135,228),(5100,4200)]:self.assertEqual(inverse(self.a,w,*project(self.a,w,*xy)),xy)
 def test_pair(self):
  self.b['openings'][0]['u'][1]+=50;self.assertEqual([i['item'] for i in self.errors() if i['code']=='PAIR_MISMATCH'],['passA','passB'])
 def test_swing(self):
  self.a['items'][5]['box']=[890,240,1310,620];self.assertTrue(any(i['code']=='SWING_HIT' and i['detail']=='entry' and i['item']=='fern' for i in self.errors()));self.assertFalse(sector_hit((800,800,980,980),0,1,900))
 def test_corridor(self):
  self.b['items'][4]['box']=[2100,1440,2700,1840];self.assertEqual(self.errors()[0]['detail'],'path')
 def test_through_wall(self):
  self.b['items'][0]['box'][3]+=1
  with self.assertRaisesRegex(ValueError,'bed: through wall'):validate(self.p)
 def test_height(self):
  self.a['items'][2]['z'][0]=700;self.assertEqual(self.errors()[0]['code'],'SOLID_OVERLAP')
if __name__=='__main__':unittest.main()
