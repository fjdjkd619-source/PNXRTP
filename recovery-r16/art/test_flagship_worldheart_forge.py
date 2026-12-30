import unittest
from flagship_worldheart_forge import worldheart_forge, CHESTS, SPAWNERS
from architecture import metrics
from preview import route_audit
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry

class WorldheartForgeTest(unittest.TestCase):
    def test_exact_refined_geometry_and_actual_holder_access(self):
        v=worldheart_forge()
        report=clear_supported_paths(v)
        self.assertTrue(report['applied']); self.assertEqual(report['walkable_routes'],27)
        m=metrics(v)
        self.assertEqual(m['dimensions'],[109,112,119])
        self.assertEqual(m['explicit_cells'],179086)
        self.assertEqual(m['occupied_nonair'],139759)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(check_geometry(v)['water_cells'],13
        );self.assertEqual(check_geometry(v)['exposed_below_or_horizontal_water_faces'],0)
        self.assertEqual(len(CHESTS),6);self.assertEqual(len(SPAWNERS),2)
        self.assertFalse(set(CHESTS)&set(SPAWNERS))
        self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        for (x,y,z),(name,loot) in CHESTS.items():
            self.assertEqual(v.names[v.at(x,y,z)],'chest')
            self.assertGreater(v.at(x,y-1,z),1);self.assertLessEqual(v.at(x,y+1,z),1)
            self.assertIn((name+' approach',x,y,z-1),v.goals)
            self.assertEqual(len({slot for slot,_,_ in loot}),3)
        for x,y,z in SPAWNERS:self.assertEqual(v.names[v.at(x,y,z)],'mob_spawner')
        second=worldheart_forge();clear_supported_paths(second)
        self.assertEqual(metrics(second)['voxel_sha256'],m['voxel_sha256'])
if __name__=='__main__':unittest.main()
