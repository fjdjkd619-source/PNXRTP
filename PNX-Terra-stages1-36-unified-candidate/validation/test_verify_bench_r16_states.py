import copy
import hashlib
from unittest.mock import patch
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("bench_registry", Path(__file__).with_name("verify-bench-r16-states.py"))
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class BenchRegistryGateTest(unittest.TestCase):
    @staticmethod
    def fixture():
        # Synthetic IDs only exercise gate selection; the native Java gate tests real inputs.
        return {
            "summary": {"config_pack_tree_sha256": GATE.TREE},
            "block_mapping_audit": {
                "exact_or_normalized_matches": [f"fixture:{n}" for n in range(646)],
                "property_order_only_matches": [], "property_subset_compatible_states": [],
                "unmatched_property_variants": [], "missing_block_identifiers": copy.deepcopy(GATE.EXPECTED_MISSING),
                "dynamic_block_unknown_identifiers": {},
            }, "schematics": []
        }

    def test_exact_native_omission_included_and_eight_extra_states(self):
        states = GATE.states_for_inventory(self.fixture())
        self.assertEqual(len(states), 655)
        self.assertIn("minecraft:bed", states)
        self.assertEqual(sum(s.startswith("minecraft:bed[") for s in states), 8)

    def test_art_requires_exact_identity_not_merely_count(self):
        data = self.fixture()
        data["summary"]["config_pack_tree_sha256"] = GATE.ART_TREE
        ids = data["block_mapping_audit"]["exact_or_normalized_matches"]
        ids.extend(f"fixture:{n}" for n in range(646, 650))
        fingerprint = hashlib.sha256(("\n".join(sorted([*ids, "minecraft:bed"])) + "\n").encode()).hexdigest()
        with patch.object(GATE, "ART_STATE_SHA256", fingerprint):
            self.assertEqual(len(GATE.states_for_inventory(data)), 659)
            ids[0] = "fixture:substituted"
            with self.assertRaises(ValueError):
                GATE.states_for_inventory(data)

    def test_study03_exact_inventory_identity(self):
        data = self.fixture()
        data["summary"]["config_pack_tree_sha256"] = GATE.STUDY03_ART_TREE
        ids = data["block_mapping_audit"]["exact_or_normalized_matches"]
        ids.extend(f"fixture:{n}" for n in range(646, 649))
        fingerprint = hashlib.sha256(("\n".join(sorted([*ids, "minecraft:bed"])) + "\n").encode()).hexdigest()
        with patch.object(GATE, "STUDY03_STATE_SHA256", fingerprint):
            self.assertEqual(len(GATE.states_for_inventory(data)), 658)
            ids[0] = "fixture:substituted"
            with self.assertRaises(ValueError):
                GATE.states_for_inventory(data)

    def test_refuses_new_unknown_and_wrong_tree(self):
        data = self.fixture()
        data["block_mapping_audit"]["missing_block_identifiers"]["minecraft:new_missing"] = ["other"]
        with self.assertRaises(ValueError):
            GATE.states_for_inventory(data)
        data = self.fixture()
        data["summary"]["config_pack_tree_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            GATE.states_for_inventory(data)
        data = self.fixture()
        data["block_mapping_audit"]["exact_or_normalized_matches"].pop()
        with self.assertRaises(ValueError):
            GATE.states_for_inventory(data)


if __name__ == "__main__":
    unittest.main()
