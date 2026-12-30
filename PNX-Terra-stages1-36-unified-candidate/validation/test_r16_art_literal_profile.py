import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import generate_bounds_profiles as g
import r16_art_literal_profile as a
class ArtLiteralProofTest(unittest.TestCase):
    def p(self,text):return a.profile((a.HEADER+'\n'+text+'\n').encode(),'fantasy_test',g)
    def test_exact_native_read_and_write_bound(self):
        p=self.p('for(num x=-2;x<=2;x=x+1){for(num z=-1;z<=1;z=z+1){block(x,4,z,"minecraft:stone",true);}}\nblock(0,-5,0,"minecraft:air",true);')
        self.assertEqual((p.max_writes,p.max_reads), (16,16));self.assertEqual((p.writes.y.low,p.writes.y.high),(-5,4));self.assertEqual((p.writes.x.low,p.writes.x.high),(-2,2))
    def test_literal_state_properties_are_exactly_counted(self):
        p=self.p('for(num x=-3;x<=3;x=x+1){block(x,1,-17,"minecraft:stone_brick_stairs[facing=south]",true);}')
        self.assertEqual((p.max_writes,p.max_reads), (7,7))
        self.assertEqual((p.writes.z.low,p.writes.z.high),(-17,-17))
        p=self.p('block(0,0,0,"minecraft:stone_brick_stairs[facing=east,half=top]",true);')
        self.assertEqual((p.max_writes,p.max_reads), (1,1))
        for bad in ('facing=', 'facing=south,', 'facing=$direction', 'facing=south;fail', 'facing=south][half=top'):
            with self.subTest(bad=bad), self.assertRaises(g.AnalysisError):
                self.p('block(0,0,0,"minecraft:stone_brick_stairs['+bad+']",true);')
    def test_fail_closed_nonlinear_unbound_unknown(self):
        for text in ('block(x,4,0,"minecraft:stone",true);','block(0,0,0,"minecraft:stone",false);','for(num y=0;y<=1;y=y+1){block(0,4,0,"minecraft:stone",true);}','for(num x=1;x<=0;x=x+1){block(x,4,0,"minecraft:stone",true);}','for(num x=0;x<=1;x=x+1){block(0,x,0,"minecraft:stone",true);}','block(0,0,0,"minecraft:stone",true);fail;','block(0,0,257,"minecraft:stone",true);'):
            with self.subTest(text=text),self.assertRaises(g.AnalysisError):self.p(text)
if __name__=='__main__':unittest.main()
