import unittest
from flagship_obsidian_crown import obsidian_crown,audit_guardian_darkness,CHESTS,SPAWNERS
from architecture import metrics
from terrain_clearance import clear_supported_paths
from compose_natural_draft import check_geometry
from preview import route_audit

class ObsidianCrownTest(unittest.TestCase):
    def test_exact_fortress_routes_and_contained_lava(self):
        v=obsidian_crown(); self.assertTrue(clear_supported_paths(v)['applied'])
        m=metrics(v);self.assertEqual(m['voxel_sha256'],'e1a757b3daa18c92fb5754ea42957f9fb5e262808a0653a2284abe6b2d12fe1f')
        self.assertEqual(m['dimensions'],[188,154,187]);self.assertEqual(m['explicit_cells'],457470)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertEqual(len(v.goals),28);self.assertTrue(all(g['reachable'] for g in route_audit(v)['goals']))
        entries={(x,y,z):m for x,y,z,m in v.entries()};lava={p for p,m in entries.items() if m=='lava'}
        self.assertEqual(len(lava),141)
        for x,y,z in lava:
            for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)):
                self.assertNotIn(entries.get((x+dx,y+dy,z+dz)),(None,'air'))
        self.assertEqual(len(CHESTS),6);self.assertEqual(len(SPAWNERS),4)
        self.assertTrue(all(entries[p]=='chest' for p in CHESTS));self.assertTrue(all(entries[p]=='mob_spawner' for p in SPAWNERS))
        self.assertTrue(all(p['passed'] for p in audit_guardian_darkness(v)))
        # A nearby light makes the authored darkness gate reject the chamber.
        x,y,z=next(iter(SPAWNERS));v.set(x+1,y,z,'sea_lantern')
        self.assertFalse(audit_guardian_darkness(v)[0]['passed'])
if __name__=='__main__':unittest.main()
