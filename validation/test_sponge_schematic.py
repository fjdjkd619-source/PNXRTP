#!/usr/bin/env python3
"""Unit tests for Sponge v2/v3 NBT dimensions, offsets and palette keys."""
from __future__ import annotations

import gzip
import struct
import tempfile
import unittest
from pathlib import Path

from sponge_schematic import load_schematic, schematic_bounds, strip_block_entity_nbt


def named(tag: int, name: str, payload: bytes) -> bytes:
    encoded = name.encode("utf-8")
    return bytes([tag]) + struct.pack(">H", len(encoded)) + encoded + payload


def int_tag(name: str, value: int) -> bytes:
    return named(3, name, struct.pack(">i", value))


def short_tag(name: str, value: int) -> bytes:
    return named(2, name, struct.pack(">h", value))


def compound(name: str, children: bytes) -> bytes:
    return named(10, name, children + b"\x00")


def string_tag(name: str, value: str) -> bytes:
    encoded = value.encode("utf-8")
    return named(8, name, struct.pack(">H", len(encoded)) + encoded)


def make_root(version: int) -> bytes:
    children = [
        int_tag("Version", version),
        short_tag("Width", 4),
        short_tag("Height", 5),
        short_tag("Length", 3),
        compound("Palette", int_tag("minecraft:stone", 0) + int_tag(
            "minecraft:chest[facing=north]{LootTable:'x'}", 1)),
    ]
    if version == 2:
        children.append(compound("Metadata", int_tag("WEOffsetX", -2)
                                  + int_tag("WEOffsetY", 1) + int_tag("WEOffsetZ", 3)))
    else:
        children.append(named(11, "Offset", struct.pack(">i", 3)
                              + struct.pack(">iii", -2, 1, 3)))
    return b"\x0a\x00\x00" + b"".join(children) + b"\x00"


class SpongeSchematicTests(unittest.TestCase):
    def test_v2_gzip_offsets_and_palette(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "v2.schem"
            path.write_bytes(gzip.compress(make_root(2)))
            schematic = load_schematic(path)
        self.assertEqual((schematic.width, schematic.height, schematic.length), (4, 5, 3))
        self.assertEqual((schematic.offset_x, schematic.offset_y, schematic.offset_z), (-2, 1, 3))
        self.assertEqual(len(schematic.palette), 2)
        self.assertEqual(strip_block_entity_nbt(next(state for state in schematic.palette if state.startswith("minecraft:chest"))),
                         "minecraft:chest[facing=north]")

    def test_v3_offsets_and_all_rotations(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "v3.schem"
            path.write_bytes(make_root(3))
            schematic = load_schematic(path)
        self.assertEqual(schematic_bounds(schematic), (-5, 1, -5, 5, 5, 5))

    def test_block_entity_payload_stripping_preserves_nested_properties(self):
        self.assertEqual(
            strip_block_entity_nbt("minecraft:chest[facing=north]{Items:[{id:'minecraft:stone'}]}"),
            "minecraft:chest[facing=north]")
        self.assertEqual(strip_block_entity_nbt("minecraft:stone[axis=y]"),
                         "minecraft:stone[axis=y]")

    def test_malformed_block_entity_payload_fails_closed(self):
        with self.assertRaises(ValueError):
            strip_block_entity_nbt("minecraft:chest{LootTable:'unfinished'")


if __name__ == "__main__":
    unittest.main(verbosity=2)
