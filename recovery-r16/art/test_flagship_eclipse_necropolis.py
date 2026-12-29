import unittest
from flagship_eclipse_necropolis import eclipse_necropolis,CHESTS,SPAWNERS
from architecture import metrics
from preview import route_audit
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry

class EclipseNecropolisTest(unittest.TestCase):
    def test_exact_connected_geometry_and_accessible_rewards(self):
        v=eclipse_necropolis()
        report=clear_supported_paths(v)
        self.assertTrue(report['applied']); self.assertEqual(report['walkable_routes'],17)
        m=metrics(v)
        self.assertEqual(m['dimensions'],[150,114,152])
        self.assertEqual(m['explicit_cells'],97408);self.assertEqual(m['occupied_nonair'],91471)
        self.assertEqual(m['voxel_sha256'],'e8f2ee46f5a791fc8b945ae4618033e166c957a84285c842b5ec48874d36394f')
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(check_geometry(v)['water_cells'],0)
        self.assertEqual(len(CHESTS),6);self.assertEqual(len(SPAWNERS),2)
        self.assertFalse(set(CHESTS)&set(SPAWNERS))
        self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        for (x,y,z),(name,loot) in CHESTS.items():
            self.assertEqual(v.names[v.at(x,y,z)],'chest')
            self.assertGreater(v.at(x,y-1,z),1);self.assertLessEqual(v.at(x,y+1,z),1)
            self.assertIn((name+' approach',x,y,z-1),v.goals)
            self.assertEqual(len({slot for slot,_,_ in loot}),3)
        for x,y,z in SPAWNERS:self.assertEqual(v.names[v.at(x,y,z)],'mob_spawner')
        second=eclipse_necropolis();self.assertTrue(clear_supported_paths(second)['applied'])
        self.assertEqual(metrics(second)['voxel_sha256'],m['voxel_sha256'])
if __name__=='__main__':unittest.main()
