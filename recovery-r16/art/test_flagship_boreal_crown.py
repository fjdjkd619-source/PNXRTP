import unittest
from architecture import metrics
from flagship_boreal_crown import boreal_crown,CHESTS,SPAWNER,TRIAL,VAULT
from flagship_boreal_deluxe import boreal_deluxe,CHESTS as DELUXE_CHESTS,TRIAL as DELUXE_TRIAL,VAULT as DELUXE_VAULT
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
class Boreal(unittest.TestCase):
    def check_model(self,model,expected_cells,expected_goals,chests,trial,vault):
        clear=clear_supported_paths(model);self.assertTrue(clear['applied'],clear)
        self.assertEqual(clear['walkable_routes'],expected_goals)
        r=metrics(model);self.assertEqual(r['explicit_cells'],expected_cells)
        self.assertEqual(check_geometry(model)['connected_components_6'],1)
        cells={(x,y,z):m for x,y,z,m in model.entries()}
        self.assertEqual(sum(m=='chest' for m in cells.values()),6)
        self.assertEqual(sum(m=='mob_spawner' for m in cells.values()),1)
        self.assertEqual(sum(m=='trial_spawner' for m in cells.values()),1)
        self.assertEqual(sum(m=='vault' for m in cells.values()),1)
        for pos,type in [(p,'chest') for p in chests]+[(SPAWNER,'mob_spawner'),(trial,'trial_spawner'),(vault,'vault')]:
            self.assertEqual(cells[pos],type);self.assertNotIn(cells.get((pos[0],pos[1]-1,pos[2])),(None,'air'))
        bottoms={}
        for (x,y,z),m in cells.items():
            if m!='air' and y<=0:bottoms[x,z]=min(bottoms.get((x,z),y),y)
        self.assertEqual(len(bottoms),11423)
        self.assertFalse(any((x,y-d,z) in cells for (x,z),y in bottoms.items() for d in range(1,13)))
    def test_founded_single_vault(self):
        self.check_model(boreal_crown(),241722,21,CHESTS,TRIAL,VAULT)
    def test_deluxe_two_distinct_levels(self):
        self.check_model(boreal_deluxe(),296000,26,DELUXE_CHESTS,DELUXE_TRIAL,DELUXE_VAULT)
        self.assertEqual(DELUXE_TRIAL[1],-26);self.assertEqual(DELUXE_VAULT[1],-26)
        self.assertEqual(SPAWNER[1],-12)
if __name__=='__main__':unittest.main()
