#!/usr/bin/env python3
"""Minimal Sponge v2/v3 schematic NBT reader shared by the Terra audits."""
from __future__ import annotations

import gzip
import io
import struct
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Schematic:
    version: int
    width: int
    height: int
    length: int
    offset_x: int
    offset_y: int
    offset_z: int
    palette: tuple[str, ...]


def _read_exact(stream: io.BytesIO, size: int) -> bytes:
    value = stream.read(size)
    if len(value) != size:
        raise ValueError("truncated Sponge schematic NBT")
    return value


def _string(stream: io.BytesIO) -> str:
    size = struct.unpack(">H", _read_exact(stream, 2))[0]
    return _read_exact(stream, size).decode("utf-8")


def _payload(stream: io.BytesIO, tag: int, depth: int = 0):
    if depth > 64:
        raise ValueError("Sponge NBT nesting exceeds 64 levels")
    if tag == 1:
        return struct.unpack(">b", _read_exact(stream, 1))[0]
    if tag == 2:
        return struct.unpack(">h", _read_exact(stream, 2))[0]
    if tag == 3:
        return struct.unpack(">i", _read_exact(stream, 4))[0]
    if tag == 4:
        return struct.unpack(">q", _read_exact(stream, 8))[0]
    if tag == 5:
        return struct.unpack(">f", _read_exact(stream, 4))[0]
    if tag == 6:
        return struct.unpack(">d", _read_exact(stream, 8))[0]
    if tag == 7:
        count = struct.unpack(">i", _read_exact(stream, 4))[0]
        if count < 0 or count > 64 * 1024 * 1024:
            raise ValueError("invalid Sponge NBT byte-array length")
        _read_exact(stream, count)
        return None
    if tag == 8:
        return _string(stream)
    if tag == 9:
        element_tag = struct.unpack(">B", _read_exact(stream, 1))[0]
        count = struct.unpack(">i", _read_exact(stream, 4))[0]
        if count < 0 or count > 1_000_000:
            raise ValueError("invalid Sponge NBT list length")
        return [_payload(stream, element_tag, depth + 1) for _ in range(count)]
    if tag == 10:
        result = {}
        while True:
            child_tag = struct.unpack(">B", _read_exact(stream, 1))[0]
            if child_tag == 0:
                return result
            if child_tag > 12:
                raise ValueError(f"unknown Sponge NBT tag {child_tag}")
            name = _string(stream)
            result[name] = _payload(stream, child_tag, depth + 1)
    if tag == 11:
        count = struct.unpack(">i", _read_exact(stream, 4))[0]
        if count < 0 or count > 1_000_000:
            raise ValueError("invalid Sponge NBT int-array length")
        return list(struct.unpack(">" + "i" * count, _read_exact(stream, 4 * count)))
    if tag == 12:
        count = struct.unpack(">i", _read_exact(stream, 4))[0]
        if count < 0 or count > 1_000_000:
            raise ValueError("invalid Sponge NBT long-array length")
        _read_exact(stream, 8 * count)
        return None
    raise ValueError(f"unsupported Sponge NBT tag {tag}")


def strip_block_entity_nbt(state: str) -> str:
    """Remove the trailing compound payload, preserving block properties."""
    result = []
    depth = 0
    quote = None
    escaped = False
    for char in state:
        if depth:
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\\\":
                    escaped = True
                elif char == quote:
                    quote = None
            elif char in ("'", '"'):
                quote = char
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
            continue
        if char == "{":
            depth = 1
        elif char == "}":
            raise ValueError(f"unexpected closing brace in block state: {state}")
        else:
            result.append(char)
    if depth or quote:
        raise ValueError(f"unterminated block-entity NBT in block state: {state}")
    return "".join(result).strip()


def load_schematic(path: Path) -> Schematic:
    raw = path.read_bytes()
    if raw.startswith(b"\\x1f\\x8b"):
        raw = gzip.decompress(raw)
    stream = io.BytesIO(raw)
    root_tag = struct.unpack(">B", _read_exact(stream, 1))[0]
    if root_tag != 10:
        raise ValueError("Sponge schematic root tag is not a compound")
    _string(stream)  # Root compound name.
    root = _payload(stream, root_tag)
    version = int(root.get("Version", 0))
    width, height, length = (int(root.get(key, 0)) for key in ("Width", "Height", "Length"))
    if version not in (2, 3):
        raise ValueError(f"unsupported Sponge schematic version {version}")
    if min(width, height, length) <= 0:
        raise ValueError("Sponge schematic dimensions must be positive")
    if version == 3:
        offset = root.get("Offset")
        if not isinstance(offset, list) or len(offset) != 3:
            raise ValueError("Sponge v3 schematic has no valid Offset int-array")
        ox, oy, oz = (int(value) for value in offset)
    else:
        metadata = root.get("Metadata") or {}
        values = [metadata.get(key) for key in ("WEOffsetX", "WEOffsetY", "WEOffsetZ")]
        if any(value is not None for value in values) and not all(value is not None for value in values):
            raise ValueError("Sponge v2 schematic has incomplete WorldEdit offsets")
        ox, oy, oz = (int(value) for value in values) if all(value is not None for value in values) else (0, 0, 0)
    palette = root.get("Palette")
    if not isinstance(palette, dict) or not palette:
        raise ValueError("Sponge schematic Palette is missing or empty")
    return Schematic(version, width, height, length, ox, oy, oz, tuple(sorted(palette)))


def schematic_bounds(schematic: Schematic):
    """Return an all-quarter-turn write envelope for Terra's SpongeStructure."""
    xs = (schematic.offset_x, schematic.offset_x + schematic.width - 1)
    zs = (schematic.offset_z, schematic.offset_z + schematic.length - 1)
    corners = [(x, z) for x in xs for z in zs]
    rotated = []
    for x, z in corners:
        rotated.extend(((x, z), (z, -x), (-x, -z), (-z, x)))
    min_x = min(x for x, _ in rotated)
    max_x = max(x for x, _ in rotated)
    min_z = min(z for _, z in rotated)
    max_z = max(z for _, z in rotated)
    return (min_x, schematic.offset_y, min_z,
            max_x, schematic.offset_y + schematic.height - 1, max_z)
