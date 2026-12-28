"""Use actual saved R16 bytes; changed scripts never inherit an exact proof."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import generate_bounds_profiles as g
import r16_bench_natural_profiles as proof

SOURCES = ROOT.parent / "recovery-r16/bench/pack-overlay/structures/fantasy"


class NaturalProofTest(unittest.TestCase):
    def read(self, identifier):
        return (SOURCES / (identifier + ".tesf")).read_bytes()

    def test_exact_profiles(self):
        cases = (("fantasy_dragon_roost", [-62, -4, -62], [62, 46, 62], 801870),
                 ("fantasy_floating_island", [-70, -45, -70], [70, 44, 70], 1489427))
        for sid, low, high, count in cases:
            with self.subTest(sid=sid):
                data = self.read(sid)
                p = proof.profile(data, sid, g)
                self.assertIsNotNone(p)
                self.assertEqual(p.max_writes, count)
                self.assertEqual(p.max_reads, count)
                self.assertEqual(p.max_entities, 0)
                self.assertEqual(p.dependencies, {sid})
                self.assertEqual([p.writes.x.low, p.writes.y.low, p.writes.z.low], low)
                self.assertEqual([p.writes.x.high, p.writes.y.high, p.writes.z.high], high)
                self.assertEqual(p.writes, p.reads)
                self.assertFalse(p.bounded_fallback)
                self.assertIsNone(proof.profile(data + b"\n", sid, g))
                self.assertIsNone(proof.profile(data, "unknown", g))

    def test_checked_formula_for_island_surface_and_lattice(self):
        xs = [x for x in range(-65, 66) if x % 11 == 0]
        zs = [z for z in range(-65, 66) if z % 13 == 0]
        self.assertEqual(len(xs) * len(zs), 121)
        for top in [-46, -45, -11.2, 0, 0.9, 31.7, 32, 33, float("nan")]:
            ys = [y for y in range(-45, 33) if y <= top < y + 1]
            self.assertLessEqual(len(ys), 1)
        self.assertEqual(proof.island_metrics(self.read("fantasy_floating_island"))[2],
                         131**2 * (78 + 1) + 121 * (10 + 9 * 11**2) + 27**2)


if __name__ == "__main__":
    unittest.main()
