import hashlib,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from r16_guarded_flagship_profile import PINS,LOOT_PINS,ART_VARIANT_PINS,analyze,ProofError

class GuardedFlagshipProfileTest(unittest.TestCase):
    def test_exact_only_and_all_branch_loop_counting(self):
        script=b'''for(num x=-2;x<=2;x=x+1){ if(getBlock(x,0,0)=="minecraft:air"){for(num d=1;d<=4;d=d+1){block(x,0-d,0,"minecraft:stone",true);}}else{block(x,1,0,"minecraft:stone",true);}}'''
        with patch.dict(PINS,{'fantasy_fixture':hashlib.sha256(script).hexdigest()}):
            b,c=analyze(script,'fantasy_fixture')
            self.assertEqual(c,{'block':25,'getBlock':5})
            self.assertEqual(b['block'],[(-2,2),(-4,1),(0,0)])
            self.assertIsNone(analyze(script+b' ','fantasy_fixture'))
            self.assertIsNone(analyze(script,'fantasy_other'))
    def test_pinned_marker_only_variant_reuses_exact_lexical_geometry(self):
        old=b'if(getBlock(0,-1,0)=="minecraft:stone"){block(0,0,0,"minecraft:chest{Items:[]}",true);}'
        new=old.replace(b'Items:[]',b'PNXTerraLoot:{Table:\'test:v1\',Entries:[]}')
        with patch.dict(PINS,{'fantasy_fixture':hashlib.sha256(old).hexdigest()}),patch.dict(LOOT_PINS,{'fantasy_fixture':hashlib.sha256(new).hexdigest()}):
            self.assertEqual(analyze(old,'fantasy_fixture'),analyze(new,'fantasy_fixture'))
            self.assertIsNone(analyze(new+b'// modified','fantasy_fixture'))
            self.assertIsNone(analyze(new,'fantasy_other'))
    def test_explicit_art_variant_requires_its_own_geometry_proof(self):
        old=b'if(getBlock(0,-1,0)=="minecraft:stone"){block(0,0,0,"minecraft:stone",true);}'
        new=b'for(num x=0;x<=3;x=x+1){if(getBlock(x,-1,0)=="minecraft:stone"){block(x,0,0,"minecraft:stone",true);}}'
        with patch.dict(PINS,{'fantasy_fixture':hashlib.sha256(old).hexdigest()}),patch.dict(ART_VARIANT_PINS,{'fantasy_fixture':hashlib.sha256(new).hexdigest()}):
            self.assertEqual(analyze(old,'fantasy_fixture')[1]['block'],1)
            self.assertEqual(analyze(new,'fantasy_fixture')[1]['block'],4)
            self.assertIsNone(analyze(new+b' ','fantasy_fixture'))
            self.assertIsNone(analyze(new,'fantasy_other'))
    def test_mutated_iteration_and_unknown_coordinate_fail_closed(self):
        for script in (b'for(num x=0;x<=3;x=x+1){x=x+2;block(x,1,0,"minecraft:stone",true);}',b'block(foo,0,0,"minecraft:stone",true);'):
            with patch.dict(PINS,{'fantasy_fixture':hashlib.sha256(script).hexdigest()}):
                with self.assertRaises(ProofError):analyze(script,'fantasy_fixture')
if __name__=='__main__':unittest.main()
