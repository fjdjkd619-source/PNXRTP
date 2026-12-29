import unittest
from architecture import metrics
from flagship_hollow_star_abyss import abyss,CHESTS,SPAWNERS,TRIAL,VAULT
from preview import route_audit
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry
from compose import full_bounds
from compose_flagship_hollow_star_abyss import RELICS

class HollowStarAbyssTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v=abyss()
    def test_exact_connected_four_strata(self):
        r=metrics(self.v)
        self.assertEqual(r['dimensions'],[123,97,121])
        self.assertEqual(r['explicit_cells'],449699)
        self.assertEqual(check_geometry(self.v)['connected_components_6'],1)
        self.assertEqual(full_bounds(self.v)[1],-57)
    def test_all_supported_routes(self):
        self.assertTrue(clear_supported_paths(self.v)['applied'])
        report=route_audit(self.v)
        self.assertEqual(len(report['goals']),24)
        self.assertTrue(all(g['reachable'] for g in report['goals']))
    def test_unique_named_loot_and_guardians(self):
        self.assertEqual(len(CHESTS),7)
        self.assertEqual(set(RELICS),{n for n,_ in CHESTS.values()})
        self.assertEqual(sum(bool(x[2]) for x in RELICS.values()),5)
        self.assertEqual(sum(len(x[1]) for x in CHESTS.values()),21)
        for pos,mat in [(p,'chest') for p in CHESTS]+[(p,'mob_spawner') for p in SPAWNERS]+[(TRIAL,'trial_spawner'),(VAULT,'vault')]:
            self.assertEqual(self.v.names[self.v.at(*pos)],mat)
            x,y,z=pos
            self.assertGreater(self.v.at(x,y-1,z),1)
            self.assertLessEqual(self.v.at(x,y+1,z),1)
if __name__=='__main__':unittest.main()
