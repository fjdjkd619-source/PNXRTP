#!/usr/bin/env python3
"""Pinned-source proof regression; independent of any generated-world evidence."""
import importlib.util
from pathlib import Path
import tempfile
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "spawn_audit", ROOT / "tools/audit_spawn_village_bounds.py"
)
sys.path.insert(0, str(ROOT / "tools"))
import generate_bounds_profiles as generator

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

    def test_exact_profiles_survive_catalog_regeneration(self):
        paths = {name: AUDIT.FIXTURES / (name + ".tesf") for name in AUDIT.HASHES}
        audited = AUDIT.audit()
        generated = generator.exact_spawn_profiles(paths)
        self.assertEqual(set(generated), set(audited))
        # The old generic call clamps the wrapper below its proven native ceiling.
        old = generator.static_script("fantasy_spawn_village", paths)
        self.assertLess(old.max_writes, generated["fantasy_spawn_village"].max_writes)
        self.assertLess(old.max_reads, generated["fantasy_spawn_village"].max_reads)
        for name, profile in generated.items():
            self.assertEqual(generator.profile_entry(profile) + ",", AUDIT.entry(name, audited[name]))
            self.assertFalse(profile.bounded_fallback)
        unrelated = generator.fallback_profile("unrelated", "unresolved")
        catalog = generator.generate_catalog([unrelated, *generated.values()])
        for profile in generated.values():
            self.assertIn(generator.profile_entry(profile), catalog)
        self.assertIn(generator.profile_entry(unrelated), catalog)

    def test_legacy_or_incomplete_inventory_does_not_inherit_the_fixture(self):
        paths = {name: AUDIT.FIXTURES / (name + ".tesf") for name in AUDIT.HASHES}
        self.assertEqual(set(generator.exact_spawn_profiles({"fantasy_village": paths["fantasy_village"]})), {"fantasy_village"})
        self.assertEqual(generator.exact_spawn_profiles({"fantasy_spawn_village": paths["fantasy_spawn_village"]}), {})
        for changed in paths:
            with self.subTest(changed=changed), tempfile.TemporaryDirectory() as directory:
                modified = Path(directory) / (changed + ".tesf")
                modified.write_bytes(paths[changed].read_bytes() + b"\n")
                expected = {"fantasy_village"} if changed == "fantasy_spawn_village" else set()
                self.assertEqual(set(generator.exact_spawn_profiles({**paths, changed: modified})), expected)


if __name__ == "__main__":
    unittest.main()
