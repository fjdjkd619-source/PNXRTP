import unittest
from natural_designs_study05 import NATURAL_STUDY05
from compose_natural_study05 import check_fast
from architecture import metrics

class NaturalStudy05Test(unittest.TestCase):
    def test_large_distinct_lands_and_water(self):
        results={}
        for name,fn in NATURAL_STUDY05.items():
            with self.subTest(root=name):
                v=fn();g=check_fast(v);m=metrics(v)
                self.assertEqual(g['connected_components_6'],1)
                self.assertEqual(g['largest_component'],m['occupied_nonair'])
                self.assertGreater(g['water_cells'],0)
                self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
                self.assertLessEqual(m['explicit_cells'],2_000_000)
                results[name]=m
        self.assertGreater(results['fantasy_floating_island']['occupied_nonair'],200000)
        self.assertGreater(results['fantasy_floating_island_giant']['occupied_nonair'],800000)
        self.assertNotEqual(results['fantasy_floating_island']['voxel_sha256'],results['fantasy_floating_island_giant']['voxel_sha256'])

if __name__=='__main__':unittest.main()
