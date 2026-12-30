"""Independent geometry and gameplay-content assertions for Dragon Oath."""
import unittest
from architecture import metrics
from flagship_dragon_oath import dragon_oath,CHESTS,SPAWNERS,TRIAL,VAULT,BONE,RUBY
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit

class DragonOathTest(unittest.TestCase):
    def test_exact_connected_22_routes_and_eleven_actor_cells(self):
        v=dragon_oath();self.assertTrue(clear_supported_paths(v)['applied'])
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        routes=route_audit(v)['goals'];self.assertEqual(len(routes),22)
        self.assertTrue(all(g['reachable'] for g in routes))
        self.assertEqual(len(set(CHESTS)|set(SPAWNERS)|{TRIAL,VAULT}),11)
        for pos in CHESTS:self.assertEqual(v.names[v.at(*pos)],'chest')
        for pos in SPAWNERS:self.assertEqual(v.names[v.at(*pos)],'mob_spawner')
        self.assertEqual(v.names[v.at(*TRIAL)],'trial_spawner')
        self.assertEqual(v.names[v.at(*VAULT)],'vault')
        self.assertEqual(sum(len(x[1]) for x in CHESTS.values()),21)
    def test_determinism_and_giant_wing_architecture(self):
        a,b=dragon_oath(),dragon_oath()
        for v in (a,b): self.assertTrue(clear_supported_paths(v)['applied'])
        x,y=metrics(a),metrics(b)
        self.assertEqual(x['voxel_sha256'],y['voxel_sha256'])
        self.assertEqual(x['dimensions'],[187,123,159])
        self.assertEqual(x['explicit_cells'],404276)
        self.assertGreater(x['counts'][BONE],7000)
        self.assertGreater(x['counts'][RUBY],8000)
        self.assertGreater(x['occupied_nonair'],220000)
        # An actually accessible mouth and two separate negative-Y dungeon levels.
        self.assertIn(('dragon_mouth',0,55,57),a.goals)
        self.assertTrue(any(g[2]==-23 for g in a.goals))
        self.assertTrue(any(g[2]==-10 for g in a.goals))
    def test_exact_engineered_group_and_source_ceiling(self):
        import importlib.util
        from pathlib import Path
        from compose_dragon_pier_guard import group_plan,approach,floor,ENTRY,ENGINEERED_ENDS
        v=dragon_oath();self.assertTrue(clear_supported_paths(v)['applied'])
        cells={(x,y,z):m for x,y,z,m in v.entries()}
        bottoms={}
        for (x,y,z),m in cells.items():
            if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
        groups=group_plan(cells,bottoms)
        self.assertEqual(len(bottoms),10622)
        self.assertEqual(len(groups),786)
        self.assertEqual(sum(len(opts) for y,s,opts in groups),1773)
        self.assertEqual(sum(len(s)==1 and opts[0][2]==1 for y,s,opts in groups),581)
        self.assertEqual(max(d for y,s,opts in groups for x,z,w,d in opts),12)
        for end in ENGINEERED_ENDS:
            rows=[floor(end,z) for z in range(ENTRY,ENTRY+12)]
            self.assertEqual((rows[0],rows[-1]),(0,end))
            self.assertTrue(all(abs(a-b)<=1 for a,b in zip(rows,rows[1:])))
        pre,writes=approach();self.assertFalse(any('block(' in line for line in pre))
        path=Path(__file__).resolve().parents[2]/'PNX-Terra-stages1-36-unified-candidate/tools/r16_dragon_pier_profile.py'
        spec=importlib.util.spec_from_file_location('dragon_bounds',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        self.assertEqual(m.operation_ceiling(),(504595,1114153))
        self.assertIsNone(m.profile(b'altered bytes','fantasy_dragon_roost',None))
        self.assertIsNone(m.profile(b'other','fantasy_forge',None))
if __name__=='__main__':unittest.main()
