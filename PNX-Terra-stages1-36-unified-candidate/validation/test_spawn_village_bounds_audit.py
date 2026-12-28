#!/usr/bin/env python3
"""Pinned-source proof regression; independent of any generated-world evidence."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "spawn_audit", ROOT / "tools/audit_spawn_village_bounds.py"
)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class SpawnAuditTest(unittest.TestCase):
    def test_exact_village_cuboids(self):
        profile = AUDIT.audit()["fantasy_village"]
        self.assertEqual(profile["bounds"], [-43, -5, -43, 43, 16, 43])
        self.assertEqual((profile["writes"], profile["reads"]), (22666, 22666))
        self.assertEqual(profile["dependencies"], ["fantasy_village"])

    def test_wrapper_budgets_include_native_reads_and_child(self):
        profile = AUDIT.audit()["fantasy_spawn_village"]
        self.assertEqual(profile["bounds"], [-47, -8, -47, 47, 253, 47])
        self.assertEqual(profile["writes"], 95 * 95 * (8 + 2 + 253) + 22666)
        self.assertEqual(profile["reads"], 95 * 95 * (8 * 4 + 2 + 253 * 2) + 22666)
        self.assertEqual(profile["dependencies"], ["fantasy_spawn_village", "fantasy_village"])

    def test_changed_source_is_not_admitted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in AUDIT.HASHES:
                data = (AUDIT.FIXTURES / (name + ".tesf")).read_bytes()
                (root / (name + ".tesf")).write_bytes(data + b"\n")
            with self.assertRaisesRegex(ValueError, "unaudited source bytes"):
                AUDIT.audit(root)

    def test_catalog_is_current_idempotent_and_only_two_rows_change(self):
        source = AUDIT.CATALOG.read_text()
        self.assertEqual(source, AUDIT.update_catalog(source, AUDIT.audit()))
        self.assertEqual(source.count('Map.entry("fantasy_spawn_village"'), 1)
        self.assertEqual(source.count('Map.entry("fantasy_village"'), 1)
        simulated_old = source.replace(AUDIT.entry("fantasy_village", AUDIT.audit()["fantasy_village"]),
                                       '            Map.entry("fantasy_village", OLD),')
        simulated_old = "\n".join(
            line for line in simulated_old.split("\n")
            if not line.startswith('            Map.entry("fantasy_spawn_village"')
        )
        self.assertEqual(source, AUDIT.update_catalog(simulated_old, AUDIT.audit()))


if __name__ == "__main__":
    unittest.main()
