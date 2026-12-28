import unittest
from architecture_study05 import STUDY05
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import route_audit

class Study05Test(unittest.TestCase):
    def test_self_contained_distinct_builds_and_paths(self):
        hashes=set()
        for id,fn in STUDY05.items():
            with self.subTest(id=id):
                v=fn();r=metrics(v);g=check_geometry(v);routes=route_audit(v)
                self.assertEqual(g['connected_components_6'],1)
                self.assertEqual(g['largest_component'],r['occupied_nonair'])
                self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
                self.assertGreaterEqual(r['occupied_nonair'],40000)
                self.assertGreaterEqual(len(routes['goals']),7)
                self.assertTrue(all(x['reachable'] for x in routes['goals']))
                self.assertNotIn(r['voxel_sha256'],hashes)
                hashes.add(r['voxel_sha256'])
        self.assertEqual(len(hashes),5)

if __name__=='__main__':unittest.main()
