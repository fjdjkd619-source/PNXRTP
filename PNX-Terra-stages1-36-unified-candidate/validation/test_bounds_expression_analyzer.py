#!/usr/bin/env python3
"""Focused interval-analysis tests for the TerraScript syntax used by the pinned pack."""
import sys
import math
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import generate_bounds_profiles as analyzer


class TerraScriptIntervalTests(unittest.TestCase):
    def test_pinned_gaussian_blend_quantization_has_finite_coordinate_bound(self):
        # Pinned Terra WhiteNoiseSampler maps a 52-bit mantissa to increments of
        # 2^-51. For accepted Box-Muller samples, s >= 2^-102 and v1^2 <= s.
        gaussian_abs_bound = math.sqrt(204 * math.log(2))
        self.assertLess(gaussian_abs_bound, 12)
        amplitude = 30
        self.assertLess(gaussian_abs_bound * amplitude, 360)
        maximum_integer_offset = math.ceil(amplitude * 12) - 1
        self.assertEqual(maximum_integer_offset, 359)
        self.assertEqual((-maximum_integer_offset) // 16, -23)
        self.assertEqual((15 + maximum_integer_offset) // 16, 23)

    def test_generated_dependency_horizon_includes_runtime_bounded_profiles(self):
        source = analyzer.generate_catalog([
            analyzer.fallback_profile("runtime_bounded_root", "unresolved loop"),
            analyzer.Profile(
                "small_static_root",
                analyzer.Bounds(analyzer.Interval(-8, 8), analyzer.Interval(0, 4), analyzer.Interval(-6, 6)),
                analyzer.Bounds(analyzer.Interval(-9, 9), analyzer.Interval(-1, 5), analyzer.Interval(-7, 7)),
                64, 128, 0, set(), "generated static interval proof",
            ),
        ])
        horizon = source.split("public static int maxHorizontalReach() {", 1)[1].split(
            "public static ScriptBoundsProfile requireProfile", 1
        )[0]
        self.assertNotIn("RUNTIME_BOUNDED_FALLBACK", horizon)
        self.assertNotIn(".filter(", horizon)
        self.assertIn("Math.abs(p.writeBounds().maxX())", horizon)
        self.assertIn("Math.abs(p.writeBounds().maxZ())", horizon)
        self.assertIn(".max().orElse(0)", horizon)

    def test_math_and_random_functions(self):
        env = {
            "radius": analyzer.Interval(4, 6),
            "randPrecision": analyzer.Interval.point(100),
        }
        self.assertEqual(analyzer.eval_expr("pow(radius, 2)", env), analyzer.Interval(16, 36))
        self.assertEqual(analyzer.eval_expr("sqrt(pow(radius, 2))", env), analyzer.Interval(4, 6))
        self.assertEqual(analyzer.eval_expr("ceil(radius)", env), analyzer.Interval(4, 6))
        self.assertEqual(analyzer.eval_expr("randomInt(6) + 1", env), analyzer.Interval(1, 6))
        self.assertEqual(analyzer.eval_expr("abs(-radius)", env), analyzer.Interval(4, 6))
        self.assertEqual(analyzer.eval_expr("pow2(radius)", env), analyzer.Interval(16, 36))
        self.assertEqual(analyzer.eval_expr("sin(radius)", env), analyzer.Interval(-1, 1))
        self.assertEqual(analyzer.eval_expr("cos(radius)", env), analyzer.Interval(-1, 1))
        self.assertEqual(analyzer.eval_expr("round(-radius)", env), analyzer.Interval(-6, -4))
        self.assertEqual(analyzer.eval_expr("originX() % 16", env), analyzer.Interval(-15, 15))
        self.assertEqual(analyzer.eval_expr("randomInt(randomInt(6) + 1)", env), analyzer.Interval(0, 5))

    def test_numeric_assignments_and_reassignments(self):
        source = """
num radius = randomInt(3) + 4;
num squared = pow(radius, 2);
radius = radius + 3;
num padded = ceil(sqrt(squared)) + radius;
"""
        env = analyzer.variable_contexts(source)
        self.assertEqual(env["radius"], analyzer.Interval(4, 9))
        self.assertEqual(env["squared"], analyzer.Interval(16, 36))
        self.assertEqual(env["padded"], analyzer.Interval(8, 15))

    def test_unresolved_conditional_reassignment_invalidates_previous_bound(self):
        source = """
num x = 1;
if (randomInt(2) == 0) {
    x = unsupportedCoordinate();
}
x = 2;
block(x, 0, 0, "minecraft:stone");
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "conditional_reassignment.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(analyzer.AnalysisError, "unsupported expression node"):
                analyzer.static_script(
                    "conditional_reassignment",
                    {"conditional_reassignment": path},
                )

    def test_string_targets_and_nested_script_bounds(self):
        root_source = """
str leafTarget = "leaf_piece";
block(0, 0, 0, "minecraft:stone");
structure(2, 0, -1, leafTarget, "NONE");
"""
        leaf_source = 'block(1, 2, 3, "minecraft:oak_log");'
        with tempfile.TemporaryDirectory() as directory:
            root_path = Path(directory) / "root.tesf"
            leaf_path = Path(directory) / "leaf_piece.tesf"
            root_path.write_text(root_source, encoding="utf-8")
            leaf_path.write_text(leaf_source, encoding="utf-8")
            profile = analyzer.static_script("root", {"root": root_path, "leaf_piece": leaf_path})
        self.assertEqual(profile.writes.x, analyzer.Interval(0, 3))
        self.assertEqual(profile.writes.y, analyzer.Interval(0, 2))
        self.assertEqual(profile.writes.z, analyzer.Interval(0, 2))
        self.assertIn("leaf_piece", profile.dependencies)

    def test_nested_script_lookup_is_case_insensitive(self):
        root_source = """
block(0, 0, 0, "minecraft:stone");
structure(1, 0, 0, "LEAF_PIECE", "NONE");
"""
        leaf_source = 'block(1, 2, 3, "minecraft:oak_log");'
        with tempfile.TemporaryDirectory() as directory:
            root_path = Path(directory) / "root.tesf"
            leaf_path = Path(directory) / "leaf_piece.tesf"
            root_path.write_text(root_source, encoding="utf-8")
            leaf_path.write_text(leaf_source, encoding="utf-8")
            profile = analyzer.static_script(
                "ROOT", {"root": root_path, "leaf_piece": leaf_path}
            )
        self.assertEqual(profile.writes.x, analyzer.Interval(0, 2))
        self.assertEqual(profile.writes.y, analyzer.Interval(0, 2))
        self.assertEqual(profile.writes.z, analyzer.Interval(0, 3))
        self.assertIn("leaf_piece", profile.dependencies)

    def test_inherited_terra_ore_bounds(self):
        definitions = {
            "ABSTRACT_DEPOSIT": ({
                "id": "ABSTRACT_DEPOSIT",
                "type": "ORE",
                "abstract": True,
                "replace": ["minecraft:stone"],
                "size": 32,
            }, Path("abstract_deposit.yml")),
            "ANDESITE_DEPOSIT": ({
                "id": "ANDESITE_DEPOSIT",
                "type": "ORE",
                "extends": "ABSTRACT_DEPOSIT",
                "material": "minecraft:andesite",
            }, Path("andesite_deposit.yml")),
        }
        profile = analyzer.static_yaml_ore("ANDESITE_DEPOSIT", definitions)
        self.assertEqual(profile.writes.x, analyzer.Interval(-7, 7))
        self.assertEqual(profile.writes.y, analyzer.Interval(-5, 3))
        self.assertEqual(profile.reads.x, analyzer.Interval(-8, 8))
        self.assertEqual(profile.max_writes, 62_720)
        self.assertEqual(profile.max_reads, 439_040)
        self.assertIn("ABSTRACT_DEPOSIT", profile.dependencies)
        self.assertFalse(profile.bounded_fallback)

    def test_entity_loot_and_block_world_accesses(self):
        source = """
entity(2, 3, -4, "minecraft:bee");
loot(0, 0, 0, "minecraft:chests/simple_dungeon");
block(1, 1, 1, "minecraft:stone");
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world_accesses.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("world_accesses", {"world_accesses": path})
        self.assertEqual(profile.writes.x, analyzer.Interval(-5, 3))
        self.assertEqual(profile.writes.z, analyzer.Interval(-5, 3))
        self.assertEqual(profile.writes.y, analyzer.Interval(0, 3))
        self.assertEqual(profile.max_entities, 1)
        self.assertEqual(profile.max_writes, 2)
        self.assertEqual(profile.max_reads, 2)

    def test_check_reads_are_included_in_static_bounds(self):
        # TerraScript check() calls CheckBlockFunction and reads the target block.
        # The vanilla glow_berries helper probes the support block below its writes.
        source = """
block(0, 0, 0, "minecraft:glow_berries");
check(0, -1, 0, "minecraft:cave_vines");
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "checked_structure.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("checked_structure", {"checked_structure": path})
        self.assertEqual(profile.writes.y, analyzer.Interval(0, 0))
        self.assertEqual(profile.reads.y, analyzer.Interval(-1, 0))
        self.assertEqual(profile.max_reads, 2)

    def test_predeclared_counter_loop_covers_glow_berries_support_reads(self):
        # The pinned TerraOverworldConfig glow_berries script uses a counter
        # declared before the loop. Its getBlock probe descends below placements.
        source = """
num leafDepth = 2 + randomInt(4);
num i = 0;
for (i; i < leafDepth; i = i + 1) {
    if (getBlock(0, -i - 1, 0) != "minecraft:air") {
        break;
    }
    block(0, -i, 0, "minecraft:cave_vines_plant[berries=true]", false);
}
block(0, -i, 0, "minecraft:cave_vines", false);
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "glow_berries.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("glow_berries", {"glow_berries": path})
        self.assertEqual(profile.writes.y, analyzer.Interval(-5, 0))
        self.assertEqual(profile.reads.y, analyzer.Interval(-6, 0))
        self.assertFalse(profile.bounded_fallback)

    def test_generated_profile_rounds_interval_bounds_outward(self):
        profile = analyzer.Profile(
            "fractional",
            analyzer.Bounds(
                analyzer.Interval(1.2, 2.2),
                analyzer.Interval(-2.2, -1.2),
                analyzer.Interval(-0.2, 0.2),
            ),
            analyzer.Bounds(
                analyzer.Interval(0.2, 3.2),
                analyzer.Interval(-3.2, -0.2),
                analyzer.Interval(-1.2, 1.2),
            ),
            10, 10, 0,
        )
        entry = analyzer.profile_entry(profile)
        self.assertIn('"fractional", 1, -3, -1, 3, -1, 1,', entry)
        self.assertIn('0, -4, -2, 4, 0, 2,', entry)

    def test_schematic_root_has_complete_read_envelope(self):
        schematic = SimpleNamespace(
            version=3, width=5, height=4, length=7,
            offset_x=-2, offset_y=3, offset_z=-3,
        )
        with patch.object(analyzer, "load_schematic", return_value=schematic), \
             patch.object(analyzer, "schematic_bounds", return_value=(-5, 3, -5, 5, 6, 5)):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "schematic_root.schem"
                path.write_bytes(b"fixture")
                profile = analyzer.static_schematic("schematic_root", path)
        self.assertEqual(profile.writes.x, analyzer.Interval(-5, 5))
        self.assertEqual(profile.writes.y, analyzer.Interval(3, 6))
        self.assertEqual(profile.writes.z, analyzer.Interval(-5, 5))
        self.assertEqual(profile.reads.x, analyzer.Interval(-6, 6))
        self.assertEqual(profile.reads.y, analyzer.Interval(1, 8))
        self.assertEqual(profile.reads.z, analyzer.Interval(-6, 6))
        self.assertEqual(profile.max_writes, 5 * 4 * 7)
        self.assertEqual(profile.max_reads, 5 * 4 * 7)
        self.assertFalse(profile.bounded_fallback)

    def test_pull_fails_closed(self):
        source = 'pull(0, 8, 0, "minecraft:stone");'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pull.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(analyzer.AnalysisError, "world minimum height"):
                analyzer.static_script("pull", {"pull": path})

    def test_read_only_nested_helper_is_analyzed(self):
        root_source = """
block(0, 0, 0, "minecraft:stone");
structure(1, 0, 0, "is_replaceable", "NONE");
"""
        helper_source = 'getBlock(0, 0, 0);'
        with tempfile.TemporaryDirectory() as directory:
            root_path = Path(directory) / "root.tesf"
            helper_path = Path(directory) / "is_replaceable.tesf"
            root_path.write_text(root_source, encoding="utf-8")
            helper_path.write_text(helper_source, encoding="utf-8")
            profile = analyzer.static_script("root", {"root": root_path, "is_replaceable": helper_path})
        self.assertEqual(profile.writes.x, analyzer.Interval(0, 0))
        self.assertEqual(profile.reads.x, analyzer.Interval(0, 1))

    def test_loop_carried_mutation_fails_closed(self):
        source = """
num drift = 0;
for (num i = 0; i < 4; i = i + 1) {
    drift = drift + 1;
    block(drift, 0, 0, "minecraft:stone");
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mutating.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(analyzer.AnalysisError, "loop-carried assignment"):
                analyzer.static_script("mutating", {"mutating": path})

    def test_loop_dependent_coordinate_assignment_fails_closed(self):
        # A non-predeclared value assigned in a loop must not be treated as a
        # constant when it feeds a world-coordinate call.
        source = """
for (num i = 0; i < 4; i = i + 1) {
    offset = i * 2;
    block(offset, 0, 0, "minecraft:stone");
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "loop_coordinate_dependency.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(
                analyzer.AnalysisError,
                "loop-dependent coordinate/range variable offset",
            ):
                analyzer.static_script(
                    "loop_coordinate_dependency",
                    {"loop_coordinate_dependency": path},
                )

    def test_loop_local_single_update_can_prove_normalized_branch_bounds(self):
        source = """
num precision = 100;
num branchLength = 9;
for (num branch = 0; branch < 4; branch = branch + 1) {
    num dx = (randomInt(precision) / precision - 0.5) * 1.5;
    num dy = 0.7 + randomInt(100) / 100;
    num dz = (randomInt(precision) / precision - 0.5) * 1.5;
    num magnitude = sqrt(pow(dx, 2) + pow(dy, 2) + pow(dz, 2));
    dx = dx / magnitude;
    dy = dy / magnitude;
    dz = dz / magnitude;
    for (num length = 0; length <= branchLength; length = length + 1) {
        block(dx * length, dy * length, dz * length, "minecraft:oak_log");
    }
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "normalized_branch.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("normalized_branch", {"normalized_branch": path})
        self.assertLessEqual(profile.writes.x.low, -9)
        self.assertGreaterEqual(profile.writes.x.high, 9)
        self.assertLessEqual(profile.writes.y.low, 0)
        self.assertGreaterEqual(profile.writes.y.high, 10)
        self.assertLessEqual(profile.writes.z.low, -9)
        self.assertGreaterEqual(profile.writes.z.high, 9)

    def test_loop_carried_angle_is_bounded_when_only_used_by_sin_cos(self):
        source = """
num angle = randomInt(100) / 100 * 6;
num increment = 2;
for (num branch = 0; branch < 8; branch = branch + 1) {
    block(sin(angle) * branch, 0, cos(angle) * branch, "minecraft:oak_log");
    angle = angle + increment;
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rotating_branches.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("rotating_branches", {"rotating_branches": path})
        self.assertEqual(profile.writes.x, analyzer.Interval(-8, 8))
        self.assertEqual(profile.writes.z, analyzer.Interval(-8, 8))

    def test_loop_carried_angle_used_as_coordinate_still_fails_closed(self):
        source = """
num angle = 0;
for (num branch = 0; branch < 8; branch = branch + 1) {
    block(angle, 0, 0, "minecraft:oak_log");
    angle = angle + 1;
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unbounded_angle.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(analyzer.AnalysisError, "loop-carried assignment to angle"):
                analyzer.static_script("unbounded_angle", {"unbounded_angle": path})

    def test_loop_carried_non_coordinate_flag_does_not_invalidate_envelope(self):
        source = """
bool found = false;
for (num i = 0; i < 8; i = i + 1) {
    block(i, 0, 0, "minecraft:stone");
    found = true;
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "irrelevant_flag.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("irrelevant_flag", {"irrelevant_flag": path})
        self.assertEqual(profile.writes.x, analyzer.Interval(0, 8))

    def test_loop_carried_indirect_coordinate_dependency_fails_closed(self):
        source = """
num drift = 0;
for (num i = 0; i < 8; i = i + 1) {
    drift = drift + 1;
}
num offset = drift;
block(offset, 0, 0, "minecraft:stone");
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "indirect_coordinate.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(analyzer.AnalysisError, "loop-carried assignment to drift"):
                analyzer.static_script("indirect_coordinate", {"indirect_coordinate": path})

    def test_variable_and_loop_validation_ignore_quoted_code(self):
        source = 'string note = "num radius = 99; while (true) { block(1,2,3,state); }";'
        self.assertNotIn("radius", analyzer.variable_contexts(source))
        analyzer.validate_loop_mutations(source)
        masked = analyzer.mask_string_literals(source)
        self.assertNotIn("radius", masked)
        self.assertNotIn("while", masked)

    def test_call_scanner_ignores_call_like_text_inside_strings(self):
        self.assertEqual(
            list(analyzer.iter_calls('string note = "block(1, 2, 3, fakeState)";')),
            [],
        )
        calls = list(analyzer.iter_calls(
            'string note = "block(1, 2, 3, fakeState)"; '
            'block(4, 5, 6, "minecraft:stone");'
        ))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "block")
        self.assertEqual(calls[0][1], '4, 5, 6, "minecraft:stone"')

    def test_loop_scanner_ignores_for_text_inside_strings(self):
        self.assertEqual(
            analyzer.count_for_headers('string note = "for (int fake = 0; fake < 9; fake++)";'),
            0,
        )
        self.assertEqual(
            analyzer.count_for_headers(
                'string note = "for (int fake = 0; fake < 9; fake++)"; '
                'for (int real = 0; real < 2; real++) { }'
            ),
            1,
        )

    def test_unsupported_for_loop_syntax_fails_closed(self):
        source = """
for (int i = 0; i < 8; i++) {
    block(0, 0, 0, "minecraft:stone");
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unsupported_for_loop.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(
                analyzer.AnalysisError,
                "unsupported for-loop syntax",
            ):
                analyzer.static_script(
                    "unsupported_for_loop",
                    {"unsupported_for_loop": path},
                )

    def test_while_loop_fails_closed(self):
        source = """
num y = 0;
while (y < 4) {
    y = y + 1;
    block(0, y, 0, "minecraft:stone");
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "while.tesf"
            path.write_text(source, encoding="utf-8")
            with self.assertRaisesRegex(analyzer.AnalysisError, "while loop"):
                analyzer.static_script("while", {"while": path})

    def test_procedural_structure_static_bounds(self):
        source = """
num radius = randomInt(3) + 4;
num squared = pow(radius, 2);
radius = radius + 3;
for (num x = -radius; x <= radius; x = x + 1) {
    for (num y = 0; y <= ceil(sqrt(squared)); y = y + 1) {
        block(x, y, 0, "minecraft:stone");
    }
}
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "procedural.tesf"
            path.write_text(source, encoding="utf-8")
            profile = analyzer.static_script("procedural", {"procedural": path})
        self.assertEqual(profile.writes.x, analyzer.Interval(-9, 9))
        self.assertEqual(profile.writes.y, analyzer.Interval(0, 6))
        self.assertFalse(profile.bounded_fallback)




if __name__ == "__main__":
    unittest.main(verbosity=2)
