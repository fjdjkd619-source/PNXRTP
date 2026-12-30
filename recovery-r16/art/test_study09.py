from unittest import TestCase
from architecture_study09 import STUDY09
from compose_study09 import DESIGNS
from compose_natural_draft import check_geometry
from preview import route_audit
from architecture import metrics
class Study09Test(TestCase):
 def test_original_connected_no_leaks_routes_and_clearance(self):
  expected={'fantasy_glacial_spire_sanctuary':(45269,63835,6),'fantasy_orchid_cloister':(44608,50328,7),'fantasy_stepped_ziggurat':(222087,240046,8),'fantasy_rune_library':(60217,103058,5),'fantasy_village':(41668,64748,9)}
  hashes=set()
  for k,fn in DESIGNS.items():
   with self.subTest(root=k):
    v=fn();m=metrics(v);self.assertEqual((m['occupied_nonair'],m['explicit_cells'],len(v.goals)),expected[k])
    self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
    self.assertEqual(check_geometry(v)['connected_components_6'],1)
    original={(x,y,z):m for x,y,z,m in STUDY09[k]().entries()};after={(x,y,z):m for x,y,z,m in v.entries()}
    self.assertEqual({p:after[p] for p in original},original);self.assertTrue(all(m=='air' for p,m in after.items() if p not in original))
    hashes.add(m['voxel_sha256'])
  self.assertEqual(len(hashes),5)
