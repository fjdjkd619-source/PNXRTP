import unittest
from architecture import AIR,metrics
from flagship_stormglass_observatory import observatory,CHESTS,SPAWNERS
from compose_stormglass_trial_variant import TRIAL,VAULT,OLD,rotate_facing
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry
from preview import route_audit

class StormglassObservatoryTest(unittest.TestCase):
    def test_exact_native_scope_and_trial_routes(self):
        v=observatory();report=clear_supported_paths(v)
        self.assertTrue(report['applied']);self.assertEqual(report['walkable_routes'],17)
        m=metrics(v);self.assertEqual(m['dimensions'],[123,131,134])
        self.assertEqual(m['explicit_cells'],248830);self.assertEqual(m['occupied_nonair'],175021)
        self.assertEqual(m['voxel_sha256'],'afcf8e4e605504fe9e26656462668c03aa788c5fc32989b756f5136084c6c329')
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(len(CHESTS),6);self.assertEqual(len(SPAWNERS),2)
        for p,(name,loot) in CHESTS.items():
            x,y,z=p;self.assertEqual(v.names[v.at(*p)],'chest')
            self.assertGreater(v.at(x,y-1,z),1);self.assertLessEqual(v.at(x,y+1,z),1)
            self.assertEqual(len({slot for slot,_,_ in loot}),3)
        v.set(*OLD,AIR);v.set(*TRIAL,'trial_spawner');v.set(*VAULT,'vault')
        m=metrics(v);self.assertEqual(m['explicit_cells'],248830)
        self.assertEqual(m['voxel_sha256'],'e09bad29555d9a84cd8dfdc925deb1fb97e0702b8d6d267832858db77f0c2ae3')
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
    def test_explicit_facing_branches_preserve_payload(self):
        line='block(1,2,3,"minecraft:vault[facing=north]{CustomName:\'Test\'}",true);'
        s=rotate_facing(line)
        self.assertEqual(s.count("CustomName:'Test'"),4)
        for deg,face in ((0,'north'),(90,'west'),(180,'south'),(270,'east')):
            self.assertIn(f'if(rotationDegrees()=={deg}){{'+line.replace('facing=north','facing='+face)+'}',s)
if __name__=='__main__':unittest.main()
