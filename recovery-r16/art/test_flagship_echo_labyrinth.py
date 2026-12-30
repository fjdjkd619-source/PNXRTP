"""Non-native draft art contracts; runtime actor and natural evidence is separate."""
import unittest
from flagship_echo_labyrinth import hollow_star,CHESTS,SPAWNERS
from compose_natural_draft import check_geometry
from terrain_clearance import clear_supported_paths
from preview import route_audit
from architecture import metrics

class EchoLabyrinthTest(unittest.TestCase):
    def test_authored_three_level_routes_and_loot(self):
        v=hollow_star()
        m=metrics(v)
        self.assertEqual(m['dimensions'],[123,73,121])
        self.assertEqual(m['voxel_sha256'],'017f168b3b90118e7dc996bbd7544d493fa979f5596dc512a4c413569b2af61b')
        self.assertEqual(m['explicit_cells'],332939)
        self.assertEqual(check_geometry(v)['connected_components_6'],1)
        self.assertTrue(clear_supported_paths(v)['applied'])
        report=route_audit(v)
        self.assertEqual(len(report['goals']),16)
        self.assertTrue(all(g['reachable'] for g in report['goals']))
        self.assertEqual(set(p[1] for p in CHESTS),{1,-15,-31})
        self.assertEqual(len(CHESTS),6)
        self.assertEqual(len(SPAWNERS),2)
        self.assertEqual(sum(len(items) for _,items in CHESTS.values()),18)
        for pos,(label,items) in CHESTS.items():
            self.assertEqual(v.names[v.at(*pos)],'chest')
            self.assertEqual(len({slot for slot,_,_ in items}),len(items))
            self.assertTrue(any(sum(abs(a-b) for a,b in zip(pos,g['position']))==1
                                for g in report['goals']),f'no reachable interaction stand: {label}')
        for pos in SPAWNERS:
            self.assertEqual(v.names[v.at(*pos)],'mob_spawner')

if __name__=='__main__':unittest.main()
