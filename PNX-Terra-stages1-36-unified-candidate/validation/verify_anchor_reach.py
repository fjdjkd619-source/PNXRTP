#!/usr/bin/env python3
"""Check the pinned pack's independent horizontal dependency certificate.

Only the exact reviewed programs, nested resources, sampler definitions, feature
routes and stage configuration qualify. The inequalities below are a manual
proof for those immutable inputs, not an expression evaluator for new scripts.
Never refresh the fingerprint for a new pack without revisiting the lemmas.
All bounds are absolute per horizontal axis, including children. Quarter turns
are signed permutations. Coordinate conversion is round-to-nearest, NaN rounds
to zero (a singular normalized direction). All nonzero normalized vectors have
components <= 1 up to floating-point error. Allow outward rounding at each call.
Feature resolution divides 16. Blending moves only the biome query. Thus any
eligible root starts in the source chunk even with inherited or extruded biomes.
"""
import argparse
import hashlib
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import generate_bounds_profiles as bounds

SOURCE = ROOT / "source/org/powernukkitx/terra/crosschunk/bounds"
REACH = 64


def require(test, message):
    if not test:
        raise ValueError(message)


def certified_reaches():
    caps = {}

    def cover(limit, names):
        for name in names.split():
            require(name not in caps and 0 <= limit <= REACH, (name, limit))
            caps[name] = limit

    # OpenSimplex2Sampler contributions: |grad . v| * (a - |v|^2)^4,
    # maximized at |v| = sqrt(a/9). Gradient norms <1.001 and <1.415,
    # 3 and 4 contributions. FBM has gain .5, weightedStrength 0 and
    # normalized amplitudes (4 octaves). No assumption of [-1,1] noise.
    for a, scale, grad, count, cap in ((.500001, 100, 1.001, 3, 2.8),
                                       (.600001, 33, 1.415, 4, 4)):
        require(count * scale * grad * math.sqrt(a / 9) * (a * 8 / 9) ** 4 < cap, "simplex")

    # Vertical writes. Vines also reach one cardinal neighbour. is_rock is read-only.
    cover(1, """
        bamboo large_ceiling_pointed_dripstone large_ceiling_vines lava_column pale_hanging_moss_caves
        small_ceiling_pointed_dripstone small_floor_pointed_dripstone
    """)

    # Patch radii <=5 (plantable only reads), brown disk <6. Wall boulders <2.5 + 2.8 warp.
    cover(6, """
        andesite_wall_boulder beetroot_patch carrot_patch firefly_bush melon_patch potato_patch
        pumpkin_patch small_brown_mushroom_disk stone_wall_boulder sweet_berry_bush_patch wheat_patch
    """)

    # Parabolic crowns have factor 1 - square <=1 and leafRadius <=6.
    # Negative radii cannot open a ring. Bee nest writes one cardinal neighbour.
    cover(7, """
        autumnal_birch_tree_procedural birch_tree_procedural dark_oak_tree_procedural
        douglas_fir_procedural_2 douglas_fir_procedural_3 douglas_fir_procedural_4 oak_tree_procedural
        small_azalea_tree_procedural spruce_tree_procedural tall_spruce_tree_procedural
    """)

    # Side lengths <=9 + 4. Top lengths interpolate between <=17 + 4
    # and <=14 + 4. Crowns <=6 plus rotated clumps, vines or propagules <=2.
    # Branch origins are at trunk XZ, scans only shrink radii. Roots (including
    # mangrove) travel <=30. Random vine anchors <=9. Heart/moss writes are vertical.
    cover(max(30, 22 + 6 + 2) + 1, """
        azalea_tree_procedural barren_large_birch_tree_procedural cherry_blossom_tree_procedural
        dead_large_pale_oak_tree_procedural dead_medium_swamp_tree_procedural dead_tree_procedural
        eucalyptus_tree_procedural large_autumnal_birch_tree_procedural large_birch_tree_procedural
        large_cherry_blossom_tree_procedural large_dark_oak_tree_procedural large_dry_tree_procedural
        large_flat_acacia_tree_procedural large_flat_dry_tree_procedural large_jungle_tree_procedural
        large_oak_tree_procedural large_oak_tree_procedural_2 large_pale_oak_tree_procedural
        large_swamp_tree_procedural large_thin_autumnal_birch_tree_procedural
        large_thin_birch_tree_procedural mangrove_tree_procedural medium_jungle_tree_procedural
        medium_swamp_tree_procedural mesquite_tree_procedural submerged_dead_tree_procedural
        tall_thin_pine_tree_procedural
    """)

    # Pine also subtracts 0.03 * height at most height times. Even the negative
    # endpoint is within 39 (height <=39, start >=8). Leaf radius only decreases.
    cover(39 + 6 + 2, """
        large_pine_tree_procedural
    """)

    # Baobab cardinal origin <=2, extension <=3.5, crown <=3.5, clump <=1.
    cover(2 + 4 + 4 + 1, """
        baobab_tree_procedural
    """)

    # Dragon blood adds three normalized segments (top uses t=ti=1, end a
    # convex combination, leaf t=ti=1). Ground scan <=16, roots <=4.
    cover(7 + 6 + 10 + 2 + 2, """
        dragon_blood_procedural
    """)

    # Redwood branch length simplifies to (height-i)/(4 or 5), i>=-2, height<=79.
    # Crown <=4, rounded trunk radius <=6, root <=8.
    cover(math.ceil(81 / 4) + 4 + 1, """
        general_sherman_tree_procedural giant_sequoia_tree_procedural sequoia_tree_procedural
    """)

    # Fallen trunks: length <=12 plus buffer <=7, cross section and vines <=3.
    # Ground search only moves Y. Root length <=5 plus randomInt(3).
    cover(12 + 7 + 3, """
        fallen_acacia_tree_procedural fallen_aspen_tree_procedural fallen_baobab_tree_procedural
        fallen_birch_tree_procedural fallen_cherry_tree_procedural fallen_dark_oak_tree_procedural
        fallen_large_dark_oak_tree_procedural fallen_large_jungle_tree_procedural
        fallen_large_pine_tree_procedural fallen_medium_jungle_tree_procedural fallen_oak_tree_procedural
        fallen_pale_oak_tree_procedural fallen_palm_tree_procedural fallen_pine_tree_procedural
        fallen_spruce_tree_procedural fallen_swamp_tree_procedural
    """)

    # Palm trunk drift <=1/3 per step then a normalized branch. Spruce length
    # <=15 with taper bounded by leafRadius 3.5.
    cover(max(19 / 3 + 9, 15 + 4) + 1, """
        palm_tree_procedural spruce_tree_procedural_2
    """)

    # Spine starts at -3, ends before 20. Only negative l increases rib base
    # (10 + (1+2+3)/8). Variation <=3 and rib section radius 1. Fossil children at 0.
    cover(19 + 14 + 1, """
        bare_fossil_ribcage_procedural fossil_ribcage_procedural
    """)

    # Coral tree integrates <=13 unit steps then <=11 end length. Coral tube
    # length <40, decreasing radius <=4. is_coral performs no writes.
    cover(max(13 + 11 + 1, 40 + 4) + 1, """
        coral_tree_procedural coral_tube_procedural
    """)

    # Bresenham from zero to rounded point at radius 16. Each axis moves
    # at most once per major step. Leaf segment adds one cardinal block.
    cover(16 + 1, """
        crossing_vines
    """)

    # Depth to height interpolant 0<=t<=1, diskRadius interpolates between
    # mid/min and endpoint radius <=10. Noise changes only the predicate.
    cover(11, """
        dripstone_column stone_column
    """)

    # Clam has 20 longitudinal steps (w rotates strands), rear offset 10,
    # teeth radius 1.25, pearl longitudinal offset -20.
    cover(20 + 10 + 2, """
        giant_clam_procedural
    """)

    # Hornito: height <=17, radius changes by at most |y|/14. Helix offset
    # <=2 and lake radius + warp <9.
    cover(max(6 + math.ceil(sum(map(abs, range(-6, 17))) / 14) + 3, 2 + 9), """
        hornito
    """)

    # Vent loops are bounded by three times (radius <2.5 plus warp <=2).
    cover(14, """
        hydrothermal_vent
    """)

    # Normalized spikes length <50, taper starts below 7. Includes both ice directions.
    cover(50 + 7 + 1, """
        ice_spike ice_stalactite ice_stalagmite stone_spike
    """)

    # Bee nest radius + warp = 15, entrance l <13 plus radius + warp 8.
    # Honey comb origin at most 3 plus loop radius <4.
    cover(13 + 8, """
        large_bee_nest
    """)

    # Mixed mushrooms: stem height <=15, cap radius horizontal <=12. Shift
    # <=10 * 2.8. Disk child center <=2.5 plus 8. Cap noise only filters writes.
    cover(math.ceil(10 * 2.8) + 12 + 1, """
        large_mixed_mushroom_procedural medium_mixed_mushroom_procedural
    """)

    # Room search offset <=3, cardinal step 7, four schematics extent 6.
    # State writes at the room center and corridor offsets <=3.
    cover(3 + 7 + 6, """
        mob_room
    """)

    # Pale tendril moves <=1 for <=19 steps, radius 1.5 and resin child <=1.
    # Sculk lateral walk is limited to half of 34, radius <=3.
    cover(max(19 + 2 + 1, 17 + 3) + 1, """
        pale_oak_tendril sculk_upward_tendril small_sculk_upward_tendril
    """)

    # Sculk blob radius <6.5 plus warp 1. Vein scan adds 10. Vein only writes at origin.
    cover(7 + 1 + 10, """
        sculk_blob
    """)

    # Unit spider strands shorten from 32, radius 1. Web cross strands shorten from 16.
    cover(32 + 1, """
        spider_nest web_cross_strand
    """)

    # Streams: half-length <=10.5, radius + warp <8.5. is_rock only reads.
    cover(11 + 9, """
        underground_lava_stream underground_water_stream
    """)

    # Carver chunk-center shift <=8. Before a main step translation norm <=16,
    # velocity component <=1 + .5 per half-step (32 total). Main loop radius
    # <9 including warp. Side translation is checked AFTER moving. Room <=14.
    cover(8 + 16 + (1 + 32 / 2) + 9 + 1, """
        cave_carver
    """)

    # Cobweb endpoints lie on radius 6 (or at zero). Horizontal separation H<=12.
    # For |dy|<=32 the 3D connector length is <35. Otherwise the projected slope
    # magnitude is >=32/12. The extra dx normalization makes the plane gradient
    # <=35 (smallest nonzero original component .015, vertical scale <=2).
    # MathUtil direction quantization error <.003 rad changes slope by <.11.
    # The y check therefore breaks within 13 steps for a steep connector. Equal
    # XZ endpoints have equal Y. Zero random vector gives NaN length, no connector.
    cover(6 + 36, """
        procedural_cobweb
    """)

    # Chunk-center wrappers add <=8. Cave entrance travels <18 with radius + warp <8.
    # Lava tunnel helix <=7 plus 2.25 * simplex3 <=9, radius <=10, hornito <=21.
    # Other tunnel loops <=4 + 7 with the tree at (0,0). Azalea <=21 unit
    # steps + end <=11 + crown 3 + clump 1. Willow <=12 + end <=15 + crown 3
    # + hanging branch 7, roots <=21 + 7 (stub/resin <=6). Baobab horizontal
    # offset <=3 + length <=7 + end <=4 + leaves 2 + clump 1. Great mushroom:
    # <=13 normalized steps, shifted stem/disks <=29 + disk 11. The cap writes
    # at px+x (|x|<=24), not at the noise sampling point. Allow an extra block
    # for outward rounding. Nested scripts rotate by quarter turns only.
    cover(8 + max(18 + 8, 7 + 9 + 10 + 21, 21 + 11 + 3 + 1,
                  12 + 15 + 3 + 8, 3 + 7 + 4 + 2 + 1, 13 + 29 + 11) + 1, """
        place_cave_entrance place_great_azalea_tree_underground place_great_baobab_tree_underground
        place_great_mushroom_underground place_lava_tunnel_underground
        place_weeping_willow_tree_underground
    """)
    return caps


def check_effects(pack, roots, visited=None):
    scripts = {p.stem: p for p in pack.rglob("*.tesf")}
    schematics = {p.stem: p for p in pack.rglob("*.schem")}
    seen = set()
    active = set()
    counts = {}
    effects = {"block", "structure", "state"}
    pure_or_read = set("""if for while sin cos atan ceil floor round abs max min sqrt pow pow2
                      randomInt getBlock check originX originZ originY getMark setMark
                      sampler recursions setWaterlog""".split())

    def visit(name):
        require(name not in active, f"recursive dependency {name}")
        if name in seen:
            return
        if name in schematics:
            require(name.startswith("mob_room_") and name not in scripts, name)
            box = bounds.schematic_bounds(bounds.load_schematic(schematics[name]))
            require(box == (-6, 0, -6, 6, 6, 6), name)
        else:
            active.add(name)
            src = bounds.strip_comments(scripts[name].read_text(encoding="utf-8"))
            code = bounds.mask_string_literals(src)
            # Scan every call, even inside conditions. Follow every possible literal
            # assignment to string aliases (including the four rotations).
            for match in re.finditer(r"\b(\w+)\s*\(", code):
                fn = match.group(1)
                if fn in pure_or_read:
                    continue
                require(fn in effects, (name, fn))
                counts[fn] = counts.get(fn, 0) + 1
                if fn != "structure":
                    continue
                start = match.end() - 1
                raw = src[start+1:bounds.matching(src, start)]
                arg = bounds.split_args(raw)[3].strip()
                choices = [arg]
                if not arg.startswith('"'):
                    require(re.fullmatch(r"\w+", arg), (name, arg))
                    choices = re.findall(r"\b" + arg + r"\s*=(?!=)\s*([^;]+);", src)
                require(choices, (name, arg))
                for literal in choices:
                    require(re.fullmatch(r'"\w+"', literal.strip()), (name, arg, literal))
                    visit(literal.strip()[1:-1])
            active.remove(name)
        seen.add(name)

    for root in roots:
        visit(root)
    if visited is not None:
        visited.update(seen)
    return len(seen - roots.keys()), counts


def verify(pack):
    proof = (SOURCE / "PinnedPackReach.java").read_text()
    catalog = (SOURCE / "OrigenBoundsCatalog.java").read_text()
    digest = hashlib.sha256()
    files = sorted((p.relative_to(pack).as_posix(), p) for p in pack.rglob("*")
                   if p.suffix.lower() in (".tesf", ".schem", ".yml", ".yaml"))
    for path, file in files:
        require(file.is_file() and not file.is_symlink(), path)
        digest.update(path.encode() + b"\0" + hashlib.sha256(file.read_bytes()).digest())
    require(f'INPUTS = "{digest.hexdigest()}"' in proof, "unreviewed pack: use general envelope")
    require(f"WRITE_REACH = {REACH};" in proof, "runtime/validation reach drift")
    caps = certified_reaches()
    dynamic = {line.split('"')[1] for line in catalog.splitlines()
               if 'Map.entry("' in line and "RUNTIME_BOUNDED_FALLBACK" in line}
    require(dynamic == caps.keys(), dynamic.symmetric_difference(caps))
    ids = hashlib.sha256(b"".join(n.encode() + b"\0" for n in sorted(dynamic)))
    require(f'DYNAMIC_ROOTS = "{ids.hexdigest()}"' in proof, "unreviewed dynamic root set")
    children, calls = check_effects(pack, caps)
    print(f"PASS files={len(files)} dynamic={len(caps)} childOnly={children} "
          f"auditedSites={calls} maximum={max(caps.values())} scheduler={REACH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config-pack", required=True, type=Path)
    verify(parser.parse_args().config_pack)
