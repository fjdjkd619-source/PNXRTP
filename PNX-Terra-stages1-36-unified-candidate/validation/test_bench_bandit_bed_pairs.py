"""Exact restored-bed candidate preserves original cells and all four rotations."""
import importlib.util
import re
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("bed_repair", HERE / "repair-authorized-bandit-bed-pairs.py")
REPAIR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPAIR)
SOURCE = HERE.parents[1] / "recovery-r16/bench/pack-overlay/structures/fantasy/fantasy_bandit_den.tesf"


class BenchBedTest(unittest.TestCase):
    def test_existing_furnishings_and_exact_pairs(self):
        data = SOURCE.read_bytes()
        candidate = REPAIR.create(data).decode()
        prefix, tail = candidate.split("// Keep both matched halves", 1)
        # Original byte-order/block writes remain, except exactly the ten orphan beds.
        expected = [line for line in data.decode().splitlines() if '"minecraft:bed"' not in line]
        self.assertEqual(prefix.strip().splitlines(), '\n'.join(expected).strip().splitlines())
        self.assertEqual(len(re.findall(r'block\(-?\d+, 4, -?\d+, "minecraft:iron_chain", true\);', tail)), 10)
        self.assertEqual(tail.count('"minecraft:air", true);'), 60)
        cases = re.findall(r'if \(rotation\(\) == "(\w+)"\) \{(.*?)\n\}', tail, re.S)
        self.assertEqual([x[0] for x in cases], ["NONE", "CW_90", "CW_180", "CCW_90"])
        for (rotation, body), direction in zip(cases, (3, 2, 1, 0)):
            pairs = re.findall(r'block\((-?\d+), 1, (-?\d+), "minecraft:bed\[direction=(\d),head_piece_bit=(true|false),occupied_bit=false\]\{color:14b\}", true\);', body)
            self.assertEqual(len(pairs), 20, rotation)
            cells = {(int(x), int(z), int(d), head) for x, z, d, head in pairs}
            for x in (-8, -4, 0, 4, 8):
                for z in (-5, 5):
                    self.assertIn((x, z, direction, "false"), cells)
                    self.assertIn((x + 1, z, direction, "true"), cells)
        with self.assertRaises(ValueError):
            REPAIR.create(data + b"\n")


if __name__ == "__main__":
    unittest.main()
