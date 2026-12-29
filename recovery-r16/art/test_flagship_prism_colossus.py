import sys,unittest,json
from pathlib import Path
from flagship_prism_colossus import colossus,ROOT,CHESTS,SPAWNERS,TRIAL,VAULT,ENTRY
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry
from compose_dragon_pier_guard import group_plan
from compose_flagship_prism_colossus import RELICS
class PrismColossusTest(unittest.TestCase):
    def test_exact_connected_geometry_and_protected_routes(self):
        v=colossus();proof=clear_supported_paths(v);self.assertEqual((proof['applied'],proof['walkable_routes']),(True,26));self.assertEqual(v.bounds(),[-68,-13,-40,72,133,40])
        self.assertEqual(check_geometry(v)['connected_components_6'],1);cells={(x,y,z):m for x,y,z,m in v.entries()}
        self.assertEqual((len(cells),sum(m!='air'for m in cells.values())),(179502,111655))
        self.assertEqual(len(CHESTS),7);self.assertEqual(len(SPAWNERS),2);self.assertEqual(len(RELICS),7);self.assertEqual(sum(bool(x[2])for x in RELICS.values()),6)
        self.assertEqual(cells[TRIAL],'trial_spawner');self.assertEqual(cells[VAULT],'vault');self.assertEqual({cells[p] for p in CHESTS},{'chest'})
        for p in [(x,y,ENTRY)for x in range(-2,3)for y in range(1,4)]:self.assertEqual(cells[p],'air')
        bottom={}
        for (x,y,z),m in cells.items():
            if y<=0 and m!='air':bottom[x,z]=min(bottom.get((x,z),y),y)
        groups=group_plan(cells,bottom);self.assertEqual((len(bottom),len(groups),sum(len(o)for _,_,o in groups)),(5721,344,1087));self.assertEqual(max(o[3]for _,_,opts in groups for o in opts),12)
    def test_source_pinned_not_general_bypass(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'PNX-Terra-stages1-36-unified-candidate/tools'))
        import r16_guarded_flagship_profile as p
        self.assertEqual(p.PINS[ROOT],'cda5a5b9b972c4124167c176fc6c7e52937f14b2f113b0f19d0be25433baaaee');self.assertIsNone(p.analyze(b'changed source',ROOT))
if __name__=='__main__':unittest.main()
