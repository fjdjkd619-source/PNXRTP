import unittest
from architecture_study08 import STUDY08
from terrain_clearance import clear_supported_paths
class TerrainClearanceTest(unittest.TestCase):
    def test_exact_five_architectures_nondestructive_paths(self):
        expected={'fantasy_coastal_beacon':212,'fantasy_frost_throne':0,'fantasy_glasswind_wayhouse':473,'fantasy_gatehouse':258,'fantasy_bell_tower':56}
        for name,f in STUDY08.items():
            with self.subTest(name=name):
                v=f(); before={(x,y,z):m for x,y,z,m in v.entries()}
                audit=clear_supported_paths(v);self.assertTrue(audit['applied']);self.assertEqual(audit['added'],expected[name])
                after={(x,y,z):m for x,y,z,m in v.entries()}
                self.assertEqual({p:after[p] for p in before},before)
                self.assertEqual(set(after.values())-set(before.values()),{'air'}-set(before.values()))
                self.assertTrue(all(after[p]=='air' for p in after.keys()-before.keys()))
if __name__=='__main__':unittest.main()
