import unittest
from architecture_study06 import STUDY06
from compose_natural_draft import check_geometry
from preview import route_audit
from architecture import metrics

class Study06(unittest.TestCase):
    def test_geometry_and_distinct_routes(self):
        shapes=set()
        for root,fn in STUDY06.items():
            with self.subTest(root=root):
                v=fn();m=metrics(v);g=check_geometry(v);r=route_audit(v)
                self.assertEqual(g['connected_components_6'],1)
                self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
                self.assertTrue(all(x['reachable'] for x in r['goals']))
                self.assertGreaterEqual(len(r['goals']),6)
                self.assertNotIn(m['voxel_sha256'],shapes);shapes.add(m['voxel_sha256'])
                self.assertLessEqual(m['explicit_cells'],2_000_000)
if __name__=='__main__':unittest.main()
