import importlib.util
import unittest
from pathlib import Path
from compose_boreal_pier_guard import design,slope_floor,ENGINEERED_ENDS,engineered_approach
from flagship_boreal_deluxe import boreal_deluxe
from terrain_clearance import clear_supported_paths

class BorealPiers(unittest.TestCase):
    def test_exact_connected_slab_design(self):
        v=boreal_deluxe();self.assertTrue(clear_supported_paths(v)['applied'])
        cells={(x,y,z):m for x,y,z,m in v.entries()}
        bottoms={}
        for (x,y,z),m in cells.items():
            if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
        self.assertEqual(len(bottoms),11423)
        self.assertTrue(all(cells.get((x,y+1,z)) not in (None,'air') for (x,z),y in bottoms.items()))
        groups=design(bottoms)
        self.assertEqual(len(groups),258)
        self.assertEqual(sum(len(o) for _,_,o in groups),1333)
        self.assertEqual(sum(o[0][2]**2 for _,_,o in groups),957)
        self.assertEqual(max(d for _,_,o in groups for _,_,_,d in o),12)
    def test_engineered_stair_gradient_and_preflight(self):
        for end in ENGINEERED_ENDS:
            rows=[slope_floor(end,z) for z in range(69,81)]
            self.assertEqual((rows[0],rows[-1]),(0,end))
            self.assertTrue(all(abs(a-b)<=1 for a,b in zip(rows,rows[1:])))
        pre,writes=engineered_approach()
        self.assertFalse(any('block(' in line for line in pre))
        self.assertEqual(len(ENGINEERED_ENDS),17)
        self.assertTrue(any('if(engineeredChoice<0)fail;' in line for line in pre))
        self.assertTrue(any('sea_lantern' in line for line in writes))
    def test_source_pinned_ceiling(self):
        p=Path(__file__).resolve().parents[2]/'PNX-Terra-stages1-36-unified-candidate/tools/r16_boreal_pier_profile.py'
        spec=importlib.util.spec_from_file_location('boreal_bounds',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        self.assertEqual(m.operation_ceiling(),(375199,832481))
        self.assertIsNone(m.profile(b'altered bytes','fantasy_snow_labyrinth',None))
        self.assertIsNone(m.profile(b'not this structure','fantasy_forge',None))
if __name__=='__main__':unittest.main()
