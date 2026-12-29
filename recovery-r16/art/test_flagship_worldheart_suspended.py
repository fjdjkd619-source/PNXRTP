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
        self.assertEqual(len(original),179086)
        self.assertEqual(len({(x,z) for (x,y,z),m in actual.items() if m!='air' and y<=1}),991)
        m=metrics(v);self.assertEqual(m['voxel_sha256'],'9ebdcb451d6885f4bd9fde528e1b75e74a707e12e5f26db71f5d190e63b2cd4a')
        self.assertEqual(m['dimensions'],[109,127,119]);self.assertEqual(m['explicit_cells'],191754)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(check_geometry(v)['water_cells'],13);self.assertEqual(check_geometry(v)['exposed_below_or_horizontal_water_faces'],0)
        self.assertEqual(len(v.goals),29);self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        for x,y,z in CHESTS:self.assertEqual(v.names[v.at(x,y,z)],'chest')
        for x,y,z in SPAWNERS:self.assertEqual(v.names[v.at(x,y,z)],'mob_spawner')
if __name__=='__main__':unittest.main()
