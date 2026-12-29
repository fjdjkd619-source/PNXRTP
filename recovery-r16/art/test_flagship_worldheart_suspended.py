import unittest
from flagship_worldheart_suspended import suspended_worldheart,worldheart_forge,LIFT,CHESTS,SPAWNERS
from architecture import metrics
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry
from preview import route_audit

class SuspendedForgeTest(unittest.TestCase):
    def test_exact_lift_and_compact_foundation(self):
        old=worldheart_forge();self.assertTrue(clear_supported_paths(old)['applied'])
        v=suspended_worldheart();self.assertTrue(clear_supported_paths(v)['applied'])
        original={(x,y+LIFT,z):m for x,y,z,m in old.entries()}
        actual={(x,y,z):m for x,y,z,m in v.entries()}
        changed={p for p in original if original[p]!=actual.get(p)}
        self.assertEqual(changed,{(x,11,-8) for x in (-1,0,1,2)}|{(x,12,-8) for x in (0,1,2,3)})
        self.assertEqual(len(original),166985)
        self.assertEqual(len({(x,z) for (x,y,z),m in actual.items() if m!='air' and y<=1}),977)
        m=metrics(v);self.assertEqual(m['voxel_sha256'],'02b54a80f96e969d1b404d7702d50f1d16cafb2846541c218bbd888a7d14a56a')
        self.assertEqual(m['dimensions'],[109,127,119]);self.assertEqual(m['explicit_cells'],179569)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(len(v.goals),23);self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        for x,y,z in CHESTS:self.assertEqual(v.names[v.at(x,y,z)],'chest')
        for x,y,z in SPAWNERS:self.assertEqual(v.names[v.at(x,y,z)],'mob_spawner')
if __name__=='__main__':unittest.main()
