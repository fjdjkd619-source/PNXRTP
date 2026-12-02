import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "bds_runtime_smoke.py"
SPEC = importlib.util.spec_from_file_location("bds_runtime_smoke", TOOL)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class EntityCountTests(unittest.TestCase):
    def test_zero_entities(self):
        self.assertEqual(MODULE.parse_entity_count("No entities were found"), 0)
    def test_one_entity(self):
        self.assertEqual(MODULE.parse_entity_count("Found Villager"), 1)
    def test_two_entities(self):
        self.assertEqual(MODULE.parse_entity_count("Found Villager, Villager"), 2)
    def test_more_than_two_entities(self):
        self.assertEqual(MODULE.parse_entity_count("Found Villager, Villager, Villager"), 3)
    def test_numeric_entity_count(self):
        self.assertEqual(MODULE.parse_entity_count("Found 4 entities"), 4)
    def test_incomplete_log_is_unknown(self):
        self.assertIsNone(MODULE.parse_entity_count("testfor command submitted"))


class ClassificationTests(unittest.TestCase):
    def test_pass_requires_two_successes_and_exactly_two_entities(self):
        self.assertEqual(MODULE.classify_entity_status(
            [{"status": "PASS"}, {"status": "PASS"}], 2), "PASS")
    def test_zero_one_and_more_than_two_are_failures(self):
        results = [{"status": "PASS"}, {"status": "PASS"}]
        for count in (0, 1, 3, 4):
            with self.subTest(count=count):
                self.assertEqual(MODULE.classify_entity_status(results, count), "FAIL")
    def test_explicit_creation_error_is_failure(self):
        self.assertEqual(MODULE.classify_entity_status(
            [{"status": "FAIL"}, {"status": "PASS"}], 2), "FAIL")
    def test_command_timeout_after_partial_success_is_partial(self):
        self.assertEqual(MODULE.classify_entity_status(
            [{"status": "PASS"}, {"status": "INCONCLUSIVE"}], None), "PARTIAL")
    def test_both_command_timeouts_are_inconclusive(self):
        self.assertEqual(MODULE.classify_entity_status(
            [{"status": "INCONCLUSIVE"}, {"status": "INCONCLUSIVE"}], None),
            "INCONCLUSIVE")
    def test_two_entities_without_two_command_acks_is_partial(self):
        self.assertEqual(MODULE.classify_entity_status(
            [{"status": "INCONCLUSIVE"}, {"status": "INCONCLUSIVE"}], 2), "PARTIAL")
    def test_overall_statuses(self):
        self.assertEqual(MODULE.classify_overall("PASS", "PASS"), "PASS")
        self.assertEqual(MODULE.classify_overall("PASS", "FAIL"), "FAIL")
        self.assertEqual(MODULE.classify_overall("PASS", "PARTIAL"), "PARTIAL")
        self.assertEqual(MODULE.classify_overall("INCONCLUSIVE", "PASS"), "INCONCLUSIVE")
        self.assertEqual(MODULE.classify_overall("FAIL", "INCONCLUSIVE"), "FAIL")
    def test_fail_and_inconclusive_return_nonzero(self):
        for status in ("FAIL", "INCONCLUSIVE"):
            self.assertNotEqual(MODULE.exit_code_for_status(status), 0)
        self.assertEqual(MODULE.exit_code_for_status("PASS"), 0)
        self.assertEqual(MODULE.exit_code_for_status("PARTIAL"), 0)


    def test_timeout_without_matching_log_is_inconclusive(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "runtime.log"
            log.write_text("partial startup output", encoding="utf-8")
            _, matched = MODULE.wait_log(log, 0, re.compile("Server started"), 0.01)
            self.assertFalse(matched)

    def test_report_matches_machine_status_and_count(self):
        evidence = {
            "overall_status": "FAIL",
            "startup_status": "PASS",
            "entity_status": "FAIL",
            "summon_results": [{"status": "PASS"}, {"status": "FAIL"}],
            "observed_entity_count": 1,
            "run_id": "123", "run_attempt": "1", "commit_sha": "abc",
        }
        report = MODULE.render_report(evidence)
        self.assertIn("Overall status: **FAIL**", report)
        self.assertIn("Entity verification: **FAIL**", report)
        self.assertIn("Independently observed villager count: **1**", report)
        self.assertNotIn("confirmed both entities", report)



if __name__ == "__main__":
    unittest.main()
