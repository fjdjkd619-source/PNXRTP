#!/usr/bin/env python3
"""Fail-closed wiring checks for the seasonal climate Java integration."""

from __future__ import annotations

import argparse
import pathlib


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=pathlib.Path, required=True)
    root = parser.parse_args().candidate.resolve()
    model_path = root / "source/org/powernukkitx/terra/SeasonalClimateModel.java"
    controller_path = root / "source/org/powernukkitx/terra/SeasonalClimateController.java"
    test_path = root / "tests/org/powernukkitx/terra/SeasonalClimateModelTest.java"
    for path in (model_path, controller_path, test_path):
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f"missing seasonal climate source/test: {path}")

    model = model_path.read_text(encoding="utf-8")
    controller = controller_path.read_text(encoding="utf-8")
    overlay = (root / "apply-stages1-48.sh").read_text(encoding="utf-8")
    runner = (root / "validation/run-core-tests.sh").read_text(encoding="utf-8")
    plugin = (root / "source/org/powernukkitx/terra/TerraPlugin.java").read_text(encoding="utf-8")

    checks = {
        "four seasons and bounded weather window": all(
            token in model for token in ("DAYS_PER_SEASON = 7", "WEATHER_WINDOW_TICKS = 2_400", "enum Season", "enum Weather")
        ),
        "native Yellowstone and Oak Savanna parents override misleading biome names": all(
            token in model for token in ("yellowstone", "oak_savanna", "humid continental", "temperate oceanic")
        ) and "nativeClimateOverridesMatchPinnedParents" in test_path.read_text(encoding="utf-8"),
        "weather samples Terra base biome before vertical fallback": all(
            token in controller for token in ("getBaseBiome(x, z, level.getSeed())", "orElseGet", "SeasonalClimateModel.resolve")
        ),
        "runtime weather uses the mapped Bedrock biome climate": all(
            token in controller for token in (
                "getPlatformBiome().getHandle()", "Registries.BIOME.get(number.intValue())",
                "registeredBiome.second().getTemperature()", "registeredBiome.second().getDownfall()",
            )
        ) and "double baseTemperature, double downfall" in model
        and "downfall * 75.0" in model,
        "adapter overlay installs model/controller/test and preserves canonical entrypoint": all(
            name in overlay for name in ("SeasonalClimateModel.java", "SeasonalClimateController.java", "SeasonalClimateModelTest.java")
        ) and 'install -D "$ROOT/source/org/powernukkitx/terra/TerraPlugin.java"' in overlay
        and 'cmp "$ROOT/source/org/powernukkitx/terra/TerraPlugin.java"' in overlay
        and 'python3 - "$ADAPTER/src/main/java/org/powernukkitx/terra/TerraPlugin.java"' not in overlay,
        "core runner compiles model and executes its test": 'find "$ROOT/source" "$ROOT/tests" -name \'*.java\'' in runner
        and "SeasonalClimateModel.java$" not in runner
        and "SeasonalClimateModelTest.java$" not in runner,
        "core runner defers only the PNX/Terra-dependent controller": "grep -v '/terra/SeasonalClimateController.java$'" in runner,
        "plugin owns scheduled weather task and preserves journal shutdown": all(
            token in plugin
            for token in (
                "scheduleRepeatingTask(",
                "new SeasonalClimateController(), 100",
                "seasonalClimateTask.cancel()",
                "SeasonalClimateController.resetOnlinePlayers()",
                "try (java.io.Closeable drain = TerraCrossChunkRuntime::closeAll)",
            )
        ),
    }
    failed = [name for name, passed in checks.items() if not passed]
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    if failed:
        raise SystemExit("Seasonal climate integration contract failed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
