import unittest
from compose_natural_draft import check_geometry
from natural_designs import elder_tree, floating_island_small
from architecture import metrics

class NaturalDraftTest(unittest.TestCase):
    def test_elder_connected_full_scale(self):
        v=elder_tree();r=metrics(v);g=check_geometry(v)
        self.assertGreaterEqual(r['dimensions'][1],70)
        self.assertGreaterEqual(r['occupied_nonair'],40000)
        self.assertEqual(g['connected_components_6'],1)
        self.assertEqual(g['largest_component'],r['occupied_nonair'])
        self.assertGreater(r['counts']['oak_log'],1000)
        self.assertGreater(r['counts']['oak_leaves'],1000)
        self.assertLessEqual(min(245,319-r['bounds_nonair'][4])+r['bounds_nonair'][4],319)
    def test_island_connected_and_watertight(self):
        v=floating_island_small();r=metrics(v);g=check_geometry(v)
        self.assertGreaterEqual(r['occupied_nonair'],100000)
        self.assertEqual(g['connected_components_6'],1)
        self.assertEqual(g['largest_component'],r['occupied_nonair'])
        self.assertGreater(g['water_cells'],0)
        self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
        self.assertLessEqual(245+r['bounds_nonair'][4],319)
        self.assertGreaterEqual(152+r['bounds_nonair'][1],-64)

if __name__=='__main__':unittest.main()
