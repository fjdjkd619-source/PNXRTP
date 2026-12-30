import importlib.util
import unittest
from pathlib import Path
from architecture import metrics
from flagship_hourglass_gardens import hourglass_gardens,CHESTS,SPAWNERS,TRIAL,VAULT,ROOT
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from compose_hourglass_pier_guard import group_plan,approach,floor,ENTRY,ENGINEERED_ENDS
from preview import route_audit

class ChronovaultTest(unittest.TestCase):
    def test_exact_connected_26_routes_and_eleven_actor_cells(self):
        v=hourglass_gardens();self.assertTrue(clear_supported_paths(v)['applied'])
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(len(route_audit(v)['goals']),26)
        self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        self.assertEqual(len(set(CHESTS)|set(SPAWNERS)|{TRIAL,VAULT}),11)
        for pos in CHESTS:self.assertEqual(v.names[v.at(*pos)],'chest')
        for pos in SPAWNERS:self.assertEqual(v.names[v.at(*pos)],'mob_spawner')
        self.assertEqual(v.names[v.at(*TRIAL)],'trial_spawner')
        self.assertEqual(v.names[v.at(*VAULT)],'vault')
        self.assertEqual(sum(len(x[1]) for x in CHESTS.values()),21)
    def test_distinct_geometry_and_source_pin(self):
        v=hourglass_gardens();self.assertTrue(clear_supported_paths(v)['applied'])
        m=metrics(v);self.assertEqual(m['dimensions'],[147,135,143]);self.assertEqual(m['explicit_cells'],364527)
        self.assertEqual(m['occupied_nonair'],180492)
        self.assertGreater(m['counts']['magenta_stained_glass'],7000)
        self.assertEqual(sum(m['counts'].get(k,0) for k in ('azalea_leaves','flowering_azalea_leaves')),1152)
        cells={(x,y,z):m for x,y,z,m in v.entries()}
        bottoms={}
        for (x,y,z),m in cells.items():
            if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
        groups=group_plan(cells,bottoms)
        self.assertEqual(len(bottoms),16245);self.assertEqual(len(groups),316)
        self.assertEqual(sum(len(opts) for y,s,opts in groups),1752)
        self.assertEqual(max(d for y,s,opts in groups for x,z,w,d in opts),12)
        for end in ENGINEERED_ENDS:
            rows=[floor(end,z) for z in range(ENTRY,ENTRY+12)]
            self.assertEqual((rows[0],rows[-1]),(0,end));self.assertTrue(all(abs(a-b)<=1 for a,b in zip(rows,rows[1:])))
        pre,writes=approach();self.assertFalse(any('block(' in line for line in pre))
        path=Path(__file__).resolve().parents[2]/'PNX-Terra-stages1-36-unified-candidate/tools/r16_hourglass_pier_profile.py'
        spec=importlib.util.spec_from_file_location('chronovault_bounds',path);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
        self.assertEqual(p.operation_ceiling(),(463838,1031547));self.assertIsNone(p.profile(b'altered bytes',ROOT,None))
if __name__=='__main__':unittest.main()
