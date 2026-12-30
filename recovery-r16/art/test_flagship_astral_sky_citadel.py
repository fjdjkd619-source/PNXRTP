import importlib.util,unittest
from pathlib import Path
from architecture import metrics
from flagship_astral_sky_citadel import sky_citadel,CHESTS,SPAWNERS,TRIAL,VAULT,ROOT
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from compose_astral_sky_pier_guard import group_plan,approach,floor,ENTRY,ENGINEERED_ENDS
from preview import route_audit
class AstralSkyTest(unittest.TestCase):
    def test_exact_native_authored_shape_and_routes(self):
        v=sky_citadel();self.assertTrue(clear_supported_paths(v)['applied']);m=metrics(v)
        self.assertEqual(m['dimensions'],[195,172,125]);self.assertEqual(m['explicit_cells'],313329);self.assertEqual(m['occupied_nonair'],282007)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        goals=route_audit(v)['goals'];self.assertEqual(len(goals),21);self.assertTrue(all(g['reachable'] for g in goals))
        self.assertEqual(len(set(CHESTS)|set(SPAWNERS)|{TRIAL,VAULT}),11)
        for p in CHESTS:self.assertEqual(v.names[v.at(*p)],'chest')
        for p in SPAWNERS:self.assertEqual(v.names[v.at(*p)],'mob_spawner')
        self.assertEqual(v.names[v.at(*TRIAL)],'trial_spawner');self.assertEqual(v.names[v.at(*VAULT)],'vault')
        self.assertEqual(sum(m['counts'].get(k,0) for k in ('azalea_leaves','flowering_azalea_leaves')),560)
        cells={(x,y,z):m for x,y,z,m in v.entries()};bottoms={}
        for (x,y,z),m in cells.items():
            if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
        groups=group_plan(cells,bottoms);self.assertEqual(len(bottoms),321);self.assertEqual(len(groups),8)
        self.assertEqual(sum(len(opts) for y,s,opts in groups),43)
        self.assertEqual(max(d for y,s,opts in groups for x,z,w,d in opts),12)
        for end in ENGINEERED_ENDS:
            rows=[floor(end,z) for z in range(ENTRY,ENTRY+12)];self.assertEqual((rows[0],rows[-1]),(0,end));self.assertTrue(all(abs(a-b)<=1 for a,b in zip(rows,rows[1:])))
        pre,writes=approach();self.assertFalse(any('block(' in line for line in pre))
        path=Path(__file__).resolve().parents[2]/'PNX-Terra-stages1-36-unified-candidate/tools/r16_guarded_flagship_profile.py'
        spec=importlib.util.spec_from_file_location('astral_bounds',path);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
        self.assertEqual(p.PINS[ROOT],'2511be7ac091d6c3cad3e2375864c45f2f989021afb9a82e675593ebbfd8bf2b');self.assertIsNone(p.analyze(b'changed source',ROOT))
if __name__=='__main__':unittest.main()
