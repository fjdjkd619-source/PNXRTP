from unittest import TestCase
from architecture_study10 import STUDY10
from compose_study10 import DESIGNS
from compose_natural_draft import check_geometry
from preview import route_audit
from architecture import metrics

class Study10Test(TestCase):
    def test_connected_distinct_detailed_routes_and_clearance(self):
        goals={'fantasy_apothecary_hall':7,'fantasy_canyon_station':10,'fantasy_crystal_choir':7}
        roots=set()
        for k,fn in DESIGNS.items():
            with self.subTest(root=k):
                original=STUDY10[k]();v=fn();m=metrics(v)
                self.assertEqual(len(v.goals),goals[k])
                self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
                g=check_geometry(v)
                self.assertEqual(g['connected_components_6'],1)
                self.assertEqual(g['exposed_below_or_horizontal_water_faces'],0)
                before={(x,y,z):m for x,y,z,m in original.entries()}
                after={(x,y,z):m for x,y,z,m in v.entries()}
                self.assertEqual({p:after[p] for p in before},before)
                self.assertTrue(all(material=='air' for p,material in after.items() if p not in before))
                self.assertNotIn(m['voxel_sha256'],roots);roots.add(m['voxel_sha256'])
                if k=='fantasy_apothecary_hall':
                    for material in ('cauldron','glass_pane','sweet_berry_bush','wheat'):
                        self.assertGreater(m['counts'][material],0)
        self.assertEqual(len(roots),3)
