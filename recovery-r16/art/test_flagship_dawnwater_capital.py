import unittest
from flagship_dawnwater_capital import dawnwater_capital,CHESTS,SPAWNERS
from architecture import metrics
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry
from preview import route_audit

class DawnwaterCapitalTest(unittest.TestCase):
    def test_exact_capital_and_playable_routes(self):
        v=dawnwater_capital(); self.assertTrue(clear_supported_paths(v)['applied'])
        m=metrics(v)
        self.assertEqual(m['voxel_sha256'],'407cbd06aec6fcb7ac6757fbc95a234bc49f589f71cdda00a25eb3b945c56565')
        self.assertEqual(m['dimensions'],[199,121,182]);self.assertEqual(m['explicit_cells'],283763)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(len(v.goals),39); self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        cells={(x,y,z):m for x,y,z,m in v.entries()}
        water={p for p,m in cells.items() if m=='water'};self.assertEqual(len(water),174)
        for x,y,z in water:
            for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)):
                self.assertNotIn(cells.get((x+dx,y+dy,z+dz)),(None,'air'))
        self.assertEqual(len(CHESTS),6);self.assertEqual(len(SPAWNERS),2)
        for p in CHESTS:self.assertEqual(cells[p],'chest')
        for p in SPAWNERS:self.assertEqual(cells[p],'mob_spawner')
if __name__=='__main__':unittest.main()
