import unittest
from architecture_study08 import STUDY08
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import route_audit
class Study08(unittest.TestCase):
    def test_geometry_and_distinct_access(self):
        shapes=set()
        for name,design in STUDY08.items():
            with self.subTest(name=name):
                v=design();m=metrics(v);g=check_geometry(v);r=route_audit(v)
                self.assertEqual(g['connected_components_6'],1)
                self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
                self.assertGreaterEqual(len(r['goals']),6)
                self.assertTrue(all(x['reachable'] for x in r['goals']))
                self.assertNotIn(m['voxel_sha256'],shapes);shapes.add(m['voxel_sha256'])
                self.assertLessEqual(m['explicit_cells'],2_000_000)
                if name=='fantasy_bell_tower':
                    self.assertGreaterEqual(m['counts']['bell'],1);self.assertGreaterEqual(m['counts']['lightning_rod'],1)
if __name__=='__main__':unittest.main()
