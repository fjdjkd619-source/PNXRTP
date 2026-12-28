"""Regression tests use the accepted TSV, then corrupt independent conditions."""
import csv
from pathlib import Path
import tempfile
import unittest

from verify_history_v3 import COLUMNS, targets, verify


class HistoryV3Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.reset_inputs()

    def reset_inputs(self):
        for name in ["before.tsv", "after.tsv"]:
            (self.directory / name).write_bytes(
                Path(__file__).with_name(name).read_bytes())

    def check(self):
        return verify(self.directory / "before.tsv", self.directory / "after.tsv")

    def mutate(self, field=None, value=None, remove=False, duplicate=False):
        path = self.directory / "after.tsv"
        with path.open() as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        index = next(i for i, r in enumerate(rows)
                     if (int(r["x"]), int(r["z"])) in targets())
        if field:
            rows[index][field] = value
        if duplicate:
            rows.append(dict(rows[index]))
        if remove:
            rows.pop(index)
        with path.open("w", newline="") as stream:
            writer = csv.DictWriter(stream, COLUMNS, delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)

    def test_accepted(self):
        result = self.check()
        self.assertEqual(result["targets"], 120)
        self.assertEqual(result["minimum_non_air"], 20040)
        self.assertEqual(result["outside_target_rows_not_accepted"],
                         {"before": 49, "after": 49})

    def test_missing_target_rejected(self):
        self.mutate(remove=True)
        with self.assertRaisesRegex(ValueError, "missing required"):
            self.check()

    def test_duplicate_rejected(self):
        self.mutate(duplicate=True)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check()

    def test_invalid_target_data_rejected(self):
        for field, value in [("state", "MISSING"), ("finalization", "NEEDS_POPULATION"),
                             ("nonAir", "0"), ("blockStatesSHA256", "bad"),
                             ("biomesSHA256", ""), ("minSurface", "-65"),
                             ("maxSurface", "320")]:
            with self.subTest(field=field):
                self.reset_inputs()
                self.mutate(field, value)
                with self.assertRaises(ValueError):
                    self.check()

    def test_content_changes_rejected(self):
        for field, value in [("nonAir", "1"), ("blockStatesSHA256", "0" * 64),
                             ("biomesSHA256", "0" * 64),
                             ("minSurface", "0"), ("maxSurface", "319")]:
            with self.subTest(field=field):
                self.reset_inputs()
                self.mutate(field, value)
                with self.assertRaisesRegex(ValueError, "changed"):
                    self.check()

    def test_transient_runtime_state_may_change(self):
        self.mutate("state", "COMPLETE")
        self.assertTrue(self.check()["passed"])


if __name__ == "__main__":
    unittest.main()
