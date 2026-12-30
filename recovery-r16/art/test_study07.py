import unittest
from architecture_study07 import moon_pavilion
from architecture import metrics
from compose_natural_draft import check_geometry
from preview import route_audit
class Study07(unittest.TestCase):
    def test_geometry_and_moon_court(self):
        v=moon_pavilion();m=metrics(v);g=check_geometry(v);r=route_audit(v)
        self.assertEqual(g['connected_components_6'],1)
        self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
        self.assertGreater(g['water_cells'],0)
        self.assertEqual(len(r['goals']),9)
        self.assertTrue(all(x['reachable'] for x in r['goals']))
        self.assertLessEqual(m['explicit_cells'],2_000_000)
if __name__=='__main__':unittest.main()
