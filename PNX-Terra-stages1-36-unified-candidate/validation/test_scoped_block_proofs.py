#!/usr/bin/env python3
"""Independent concrete corners and fail-closed cases for optional private pack geometry proof."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import generate_bounds_profiles as g
from scoped_block_proof import analyze
class Scoped(unittest.TestCase):
 def check(self,s):return analyze(s,'proof_test',g)
 def test_scoped(self):
  p=self.check('for(num tier=0;tier<3;tier=tier+1){num r=12-tier*3;for(num x=-r;x<=r;x=x+1){block(x,tier*4,-r,"minecraft:stone",true);}}')
  self.assertGreaterEqual(p.max_writes,25+19+13);self.assertEqual((p.writes.x.low,p.writes.x.high,p.writes.y.high,p.writes.z.low),(-12,12,12,-12));self.assertEqual(p.max_reads,p.max_writes)
 def test_conditional_reassignment_conservative(self):
  s='for(num i=-2;i<=2;i=i+1){num r=2;if(i>0){r=4*i;}else{r=0-i;}for(num x=-r;x<=r;x=x+1){block(x,0,i,"minecraft:stone",true);}}'
  p=self.check(s);self.assertLessEqual(p.writes.x.low,-8);self.assertGreaterEqual(p.writes.x.high,8)
 def test_rotation_and_fractional_loop(self):
  p=self.check('for(num k=1.5;k>=-1.5;k=k-1){num x=round(cos(k)*5);block(x,1,k,"minecraft:stone",false);}')
  self.assertGreaterEqual(p.max_writes,4);self.assertLessEqual(p.writes.x.low,-5);self.assertGreaterEqual(p.writes.x.high,5)
 def test_exact_rotation_predicate_is_conservative(self):
  p=self.check('if(rotationDegrees()==0){block(-8,1,0,"minecraft:oak_log[axis=x]");}if(rotationDegrees()==90){block(7,3,2,"minecraft:oak_log[axis=z]");}')
  self.assertEqual((p.writes.x.low,p.writes.x.high,p.writes.y.high,p.writes.z.high),(-8,7,3,2))
  self.assertEqual(p.max_writes,2);self.assertEqual(p.max_reads,2)
  for expr in ('rotationDegrees()==45','rotationDegrees(1)==90','rotationDegrees()==90&&getBlock(1,2,3)=="minecraft:air"','rotationDegrees()==90+1'):
   with self.subTest(expr=expr),self.assertRaises(g.AnalysisError):self.check('if('+expr+'){block(0,0,0,"minecraft:stone");}')
  with self.assertRaises(g.AnalysisError):self.check('block(rotationDegrees(),0,0,"minecraft:stone");')
 def test_sequential_reuse(self):
  p=self.check('for(num i=0;i<2;i=i+1){num r=2;block(r,i,0,"minecraft:stone",true);}for(num i=8;i<10;i=i+1){num r=8;block(r,i,0,"minecraft:dirt",false);}')
  self.assertEqual((p.writes.x.low,p.writes.x.high,p.writes.y.high),(2,8,10));self.assertGreaterEqual(p.max_writes,4)
 def test_pinned_precedence_and_round(self):
  for expr,x in [('10-2*3+4',0),('10-2*3-4',8),('10-(2*3)+4',8),('10-(2*3+4)',0),('(10-2)*3+4',28),('round(0.49999999999999994)',0)]:
   with self.subTest(expr=expr):
    p=self.check('block('+expr+',0,0,"minecraft:stone",true);')
    self.assertLessEqual(p.writes.x.low,x);self.assertGreaterEqual(p.writes.x.high,x)
    if expr[:5]!='round':self.assertEqual((p.writes.x.low,p.writes.x.high),(x,x))
 def test_typed_arity_budget_guards(self):
  for expr in ('1+true','true','min(3,2,1)','min(3)','sqrt(-1)','1000000*1000000/1000000','x()','(true&&false)'):
   with self.subTest(expr=expr),self.assertRaises(g.AnalysisError):self.check('block('+expr+',0,0,"minecraft:stone",true);')
  with self.assertRaises(g.AnalysisError):self.check('for(num i=0;i<8000000;i=i+1){}'*3+'block(0,0,0,"minecraft:stone",true);')
 def test_rejections(self):
  denied=['num r=1;for(num i=0;i<3;i=i+1){r=r+1;block(r,0,0,"minecraft:a",true);}', 'for(num i=0;i<3;i=i-1){block(i,0,0,"minecraft:a",false);}', 'for(num i=0;i<3;i=i+1){i=9;block(i,0,0,"minecraft:a",true);}', 'if(getBlock(99,0,0)=="minecraft:air"){block(0,0,0,"minecraft:a",true);}', 'block(0,0,0,sideEffect(),true);','structure(0,0,0,"tree");','for(num i=0;i<2000001;i=i+1){block(0,0,0,"minecraft:a",true);}', 'while(true){block(0,0,0,"minecraft:a",true);}', 'num z=0;block(1/z,0,0,"minecraft:a",true);','num z=2;{num z=1;}block(z,0,0,"minecraft:a",true);','num x=unknown();block(x,0,0,"minecraft:a",true);','block(0,0,0,"minecraft:a",true);rogue(getBlock(700,0,0));','num y=-4;for(num i=0;i<10;i=i+1){for(num n=0;n<3;n=n+1){y=88;}}block(y,0,0,"minecraft:a",true);']
  for s in denied:
   with self.subTest(s=s),self.assertRaises(g.AnalysisError):self.check(s)
if __name__=='__main__':unittest.main()
