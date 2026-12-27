"""Dependency-free source-contract regressions; runtime behaviour is tested in GenerationTest."""
from pathlib import Path
import unittest

SOURCE = Path(__file__).parents[2] / "main/java/ru/leshaxarisha/pnxrtp/PNXRTP.java"


class GeneratorContract(unittest.TestCase):
    def setUp(self):
        self.source = SOURCE.read_text()

    def test_explicit_complete_future_instead_of_queue_snapshot(self):
        self.assertTrue("requestChunkGenerationToState" in self.source, "missing explicit COMPLETE future")
        self.assertFalse("isChunkGenerating(" in self.source, "queue snapshot still used")

    def test_hard_capacity_before_cursor_advance(self):
        start = self.source.index("private void generatorTickInternal")
        end = self.source.index("private int pendingCount", start)
        loop = self.source[start:end]
        self.assertTrue("if (pendingCount() >= pendingLimit()) return;" in loop, "missing hard bound")
        self.assertLess(loop.index("pendingCount() >= pendingLimit()"), loop.index("cursor.next("))

    def test_radius_drain_before_region_rotation(self):
        start = self.source.index('RTPGen reached configured radius.')
        before = self.source[self.source.rfind("if (step == null)", 0, start):start]
        self.assertTrue("if (pendingCount() != 0) return;" in before, "radius does not drain pending futures")
        self.assertLess(before.index("pendingCount() != 0"), before.index("advanceRegionProfile()"))

    def test_version_record_not_used_as_generation_completion(self):
        start = self.source.index("private void generatorTickInternal")
        end = self.source.index("private int pendingCount", start)
        self.assertFalse("if (index.chunkSet.contains(packed))" in self.source[start:end],
                         "VERSION record still treated as completion")

    def test_safe_pending_checkpoint(self):
        self.assertTrue("generationQueue.checkpoint(currentCursor())" in self.source, "unsafe restart cursor")


if __name__ == "__main__":
    unittest.main()
