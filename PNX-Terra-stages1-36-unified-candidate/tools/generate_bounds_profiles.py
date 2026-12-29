#!/usr/bin/env python3
"""Generate OrigenBoundsCatalog.java from a Terra configpack inventory.

The analyzer is conservative:
* X/Y/Z are tracked independently.
* TerraScript loops and coordinate expressions are interval-evaluated.
* Literal nested calls are recursively analyzed and translated per axis.
* YAML structure definitions are parsed and inheritance is resolved.
* Anything not proven statically remains behind a finite runtime guard. Its full
  conservative envelope still contributes to cross-chunk dependency planning.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validation"))
from sponge_schematic import load_schematic, schematic_bounds

try:
    import yaml
except ImportError:
    yaml = None

PACK_ID = "overworld"
UPSTREAM_PACK_SOURCE = "PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681"
PACK_SOURCE = UPSTREAM_PACK_SOURCE
FALLBACK_RADIUS = 256
MAX_CALL_DEPTH = 48
MAX_OPERATIONS = 2_000_000
FALLBACK_WRITES = MAX_OPERATIONS
FALLBACK_READS = MAX_OPERATIONS
FALLBACK_ENTITIES = 128


class AnalysisError(Exception):
    pass


@dataclass(frozen=True)
class Interval:
    low: float
    high: float

    def __post_init__(self):
        if not math.isfinite(self.low) or not math.isfinite(self.high) or self.low > self.high:
            raise AnalysisError(f"Invalid interval [{self.low}, {self.high}]")

    @staticmethod
    def point(v: float) -> "Interval":
        return Interval(v, v)

    def __add__(self, other):
        return Interval(self.low + other.low, self.high + other.high)

    def __sub__(self, other):
        return Interval(self.low - other.high, self.high - other.low)

    def __mul__(self, other):
        v = (self.low * other.low, self.low * other.high,
             self.high * other.low, self.high * other.high)
        return Interval(min(v), max(v))

    def __truediv__(self, other):
        if other.low <= 0 <= other.high:
            raise AnalysisError("division by interval containing zero")
        v = (self.low / other.low, self.low / other.high,
             self.high / other.low, self.high / other.high)
        return Interval(min(v), max(v))

    def union(self, other):
        return Interval(min(self.low, other.low), max(self.high, other.high))

    def shifted(self, other):
        return self + other


@dataclass
class Bounds:
    x: Optional[Interval] = None
    y: Optional[Interval] = None
    z: Optional[Interval] = None

    def include(self, other: "Bounds"):
        for axis in ("x", "y", "z"):
            a, b = getattr(self, axis), getattr(other, axis)
            if b is not None:
                setattr(self, axis, b if a is None else a.union(b))

    def translated(self, offset: "Bounds"):
        return Bounds(
            self.x + offset.x if self.x and offset.x else self.x,
            self.y + offset.y if self.y and offset.y else self.y,
            self.z + offset.z if self.z and offset.z else self.z,
        )

    def complete(self):
        return self.x is not None and self.y is not None and self.z is not None


@dataclass
class Profile:
    structure_id: str
    writes: Bounds
    reads: Bounds
    max_writes: int
    max_reads: int
    max_entities: int
    dependencies: set[str] = field(default_factory=set)
    evidence: str = ""
    bounded_fallback: bool = False


def merge_interval(a: Optional[Interval], b: Optional[Interval]):
    if a is None:
        return b
    if b is None:
        return a
    return a.union(b)


def strip_comments(source: str) -> str:
    # Preserve quoted strings while removing line/block comments.
    out, i, quote, escaped = [], 0, None, False
    while i < len(source):
        c = source[i]
        if quote:
            out.append(c)
            if c == quote and not escaped:
                quote = None
            escaped = (c == "\\" and not escaped)
            if c != "\\":
                escaped = False
            i += 1
        elif c in ("'", '"'):
            quote = c
            out.append(c)
            i += 1
        elif source.startswith("//", i):
            end = source.find("\n", i)
            if end < 0:
                break
            out.append("\n")
            i = end + 1
        elif source.startswith("/*", i):
            end = source.find("*/", i + 2)
            if end < 0:
                raise AnalysisError("unterminated block comment")
            out.append(" ")
            i = end + 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def matching(source: str, opening: int, left="(", right=")") -> int:
    depth, quote, escaped = 0, None, False
    for i in range(opening, len(source)):
        c = source[i]
        if quote:
            if c == quote and not escaped:
                quote = None
            escaped = c == "\\" and not escaped
            if c != "\\":
                escaped = False
        elif c in ("'", '"'):
            quote = c
        elif c == left:
            depth += 1
        elif c == right:
            depth -= 1
            if depth == 0:
                return i
    raise AnalysisError(f"unclosed {left}{right} expression")


def split_args(s: str) -> list[str]:
    parts, start, depth, quote, escaped = [], 0, 0, None, False
    for i, c in enumerate(s):
        if quote:
            if c == quote and not escaped:
                quote = None
            escaped = c == "\\" and not escaped
            if c != "\\":
                escaped = False
        elif c in ("'", '"'):
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append(s[start:i].strip())
            start = i + 1
    parts.append(s[start:].strip())
    return parts


def eval_expr(text: str, env: dict[str, Interval]) -> Interval:
    text = text.strip()
    try:
        node = ast.parse(text, mode="eval").body
    except SyntaxError as e:
        raise AnalysisError(f"unsupported expression: {text}") from e

    def visit(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return Interval.point(float(n.value))
        if isinstance(n, ast.Name) and n.id in env:
            return env[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            a = visit(n.operand)
            return Interval(-a.high, -a.low)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.UAdd):
            return visit(n.operand)
        if isinstance(n, ast.BinOp):
            a, b = visit(n.left), visit(n.right)
            if isinstance(n.op, ast.Add): return a + b
            if isinstance(n.op, ast.Sub): return a - b
            if isinstance(n.op, ast.Mult): return a * b
            if isinstance(n.op, ast.Div): return a / b
            if isinstance(n.op, ast.Mod):
                if b.low != b.high or b.low == 0:
                    raise AnalysisError("modulo requires a non-zero constant divisor")
                radius = abs(b.low)
                if all(float(v).is_integer() for v in (a.low, a.high, b.low)):
                    return Interval(-(radius - 1), radius - 1)
                return Interval(-radius, radius)
            if isinstance(n.op, ast.Pow):
                if b.low != b.high or b.low < 0 or not float(b.low).is_integer():
                    raise AnalysisError("pow exponent must be a non-negative integer constant")
                exponent = int(b.low)
                if exponent == 0:
                    return Interval.point(1)
                values = (a.low ** exponent, a.high ** exponent)
                low = 0.0 if exponent % 2 == 0 and a.low <= 0 <= a.high else min(values)
                return Interval(low, max(values))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            name = n.func.id
            args = [visit(arg) for arg in n.args]
            if name == "randomInt" and len(args) == 1:
                a = args[0]
                if a.low < 1 or a.high > 1_000_000 or not all(float(v).is_integer() for v in (a.low, a.high)):
                    raise AnalysisError("randomInt argument is not a bounded positive integer interval")
                return Interval(0, a.high - 1)
            if name == "pow" and len(args) == 2:
                a, b = args
                if b.low != b.high or b.low < 0 or not float(b.low).is_integer():
                    raise AnalysisError("pow exponent must be a non-negative integer constant")
                exponent = int(b.low)
                if exponent == 0:
                    return Interval.point(1)
                values = (a.low ** exponent, a.high ** exponent)
                low = 0.0 if exponent % 2 == 0 and a.low <= 0 <= a.high else min(values)
                return Interval(low, max(values))
            if name == "sqrt" and len(args) == 1:
                a = args[0]
                if a.low < 0:
                    raise AnalysisError("sqrt interval includes negative values")
                return Interval(math.sqrt(a.low), math.sqrt(a.high))
            if name == "ceil" and len(args) == 1:
                return Interval(math.ceil(args[0].low), math.ceil(args[0].high))
            if name == "floor" and len(args) == 1:
                return Interval(math.floor(args[0].low), math.floor(args[0].high))
            if name == "abs" and len(args) == 1:
                a = args[0]
                low = 0 if a.low <= 0 <= a.high else min(abs(a.low), abs(a.high))
                return Interval(low, max(abs(a.low), abs(a.high)))
            if name == "pow2" and len(args) == 1:
                a = args[0]
                high = max(a.low * a.low, a.high * a.high)
                low = 0 if a.low <= 0 <= a.high else min(a.low * a.low, a.high * a.high)
                return Interval(low, high)
            if name in ("sin", "cos") and len(args) == 1:
                return Interval(-1, 1)
            if name == "round" and len(args) == 1:
                return Interval(math.floor(args[0].low + 0.5), math.floor(args[0].high + 0.5))
            if name == "rsqrt" and len(args) == 1:
                a = args[0]
                if a.low <= 0:
                    raise AnalysisError("rsqrt interval must be strictly positive")
                return Interval(1 / math.sqrt(a.high), 1 / math.sqrt(a.low))
            if name == "log" and len(args) == 1:
                a = args[0]
                if a.low <= 0:
                    raise AnalysisError("log interval must be strictly positive")
                return Interval(math.log(a.low), math.log(a.high))
            if name in ("asin", "acos") and len(args) == 1:
                a = args[0]
                if a.low < -1 or a.high > 1:
                    raise AnalysisError(f"{name} input outside [-1, 1]")
                values = (math.asin(a.low), math.asin(a.high)) if name == "asin" else (math.acos(a.low), math.acos(a.high))
                return Interval(min(values), max(values))
            if name == "atan" and len(args) == 1:
                return Interval(-math.pi / 2, math.pi / 2)
            if name in ("min", "max") and args:
                if name == "min":
                    return Interval(min(a.low for a in args), min(a.high for a in args))
                return Interval(max(a.low for a in args), max(a.high for a in args))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.args:
            if n.func.id in ("originX", "originY", "originZ"):
                return Interval(-2_147_483_648, 2_147_483_647)
        raise AnalysisError(f"unsupported expression node: {ast.dump(n)}")
    return visit(node)


ASSIGNMENT_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:num\s+)?([A-Za-z_]\w*)\s*=\s*(?![=])(.*?);",
    re.S,
)


def mask_string_literals(source: str) -> str:
    """Replace quoted literal contents with spaces while preserving source offsets."""
    output = list(source)
    quote = None
    escaped = False
    for index, char in enumerate(source):
        if quote is not None:
            if char != "\n":
                output[index] = " "
            if char == quote and not escaped:
                quote = None
            if char == "\\" and not escaped:
                escaped = True
            else:
                escaped = False
        elif char in ("'", '"'):
            quote = char
            output[index] = " "
    if quote is not None:
        raise AnalysisError("unterminated string while masking TerraScript source")
    return "".join(output)


def variable_contexts(source: str, inherited: Optional[dict[str, Interval]] = None):
    """Resolve TerraScript numeric declarations and assignments conservatively."""
    env = dict(inherited or {})
    unresolved = set()
    # Loop headers are handled separately so their initializer/condition/step
    # are not mistaken for ordinary assignments.
    masked = mask_string_literals(source)
    body = re.sub(r"for\s*\([^)]*\)", " ", masked, flags=re.S)
    for match in ASSIGNMENT_RE.finditer(body):
        name, expression = match.groups()
        if name in unresolved:
            continue
        try:
            value = eval_expr(expression, env)
        except AnalysisError:
            # Never retain an earlier, narrower value after an assignment that
            # cannot be evaluated. The assignment may execute on a conditional
            # path, so every later coordinate use must fail closed.
            env.pop(name, None)
            unresolved.add(name)
            continue
        env[name] = env[name].union(value) if name in env else value
    return env


STRING_ASSIGNMENT_RE = re.compile(
    r'(?<![A-Za-z0-9_])(?:str\s+)?([A-Za-z_]\w*)\s*=\s*"([A-Za-z0-9_:/.-]+)"\s*;',
    re.S,
)


def string_contexts(source: str):
    """Resolve literal TerraScript string variables outside other string literals."""
    env = {}
    masked = mask_string_literals(source)
    for match in STRING_ASSIGNMENT_RE.finditer(source):
        if masked[match.start()] == " ":
            continue
        name, value = match.groups()
        env.setdefault(name, set()).add(value)
    return env


LOOP_RE = re.compile(
    # TerraScript supports loop-local and predeclared counters. The latter is
    # used by vanilla helpers (e.g. glow_berries); omitting it under-bounds reads.
    r"for\s*\(\s*(?:num\s+)?([A-Za-z_]\w*)\s*(?:=\s*(.*?))?\s*;\s*"
    r"\1\s*(<=|<|>=|>)\s*(.*?)\s*;\s*"
    r"\1\s*=\s*\1\s*([+-])\s*(.*?)\s*\)\s*\{",
    re.S,
)


def count_for_headers(source: str) -> int:
    """Count for-keywords outside quoted TerraScript strings."""
    count = 0
    quote = None
    escaped = False
    i = 0
    while i < len(source):
        char = source[i]
        if quote is not None:
            if char == quote and not escaped:
                quote = None
            if char == "\\" and not escaped:
                escaped = True
            else:
                escaped = False
            i += 1
            continue
        if char in ("'", '"'):
            quote = char
            i += 1
            continue
        if source.startswith("for", i):
            before = source[i - 1] if i else " "
            after_index = i + 3
            after = source[after_index] if after_index < len(source) else " "
            if not (before.isalnum() or before == "_") and not (after.isalnum() or after == "_"):
                j = after_index
                while j < len(source) and source[j].isspace():
                    j += 1
                if j < len(source) and source[j] == "(":
                    count += 1
            i += 3
            continue
        i += 1
    if quote is not None:
        raise AnalysisError("unterminated string while scanning TerraScript loops")
    return count


def loop_contexts(source: str, inherited: dict[str, Interval]):
    env = dict(inherited)
    operation_multiplier = 1
    loops = list(LOOP_RE.finditer(mask_string_literals(source)))
    declared_loop_count = count_for_headers(source)
    if len(loops) != declared_loop_count:
        raise AnalysisError(
            "unsupported for-loop syntax requires runtime-bounded analysis"
        )
    for m in loops:
        name, start_s, cmp, end_s, sign, step_s = m.groups()
        if start_s is None:
            start = env.get(name)
            if start is None:
                raise AnalysisError(f"loop {name} has no statically known predeclared counter")
        else:
            start = eval_expr(start_s, env)
        end, step = eval_expr(end_s, env), eval_expr(step_s, env)
        if step.low != step.high:
            raise AnalysisError(f"loop {name} has non-constant step")
        delta = step.low * (1 if sign == "+" else -1)
        if delta == 0:
            raise AnalysisError(f"loop {name} has zero step")
        if (cmp in ("<", "<=") and delta < 0) or (cmp in (">", ">=") and delta > 0):
            raise AnalysisError(f"loop {name} step moves away from its bound")
        inclusive = cmp in ("<=", ">=")
        if delta > 0:
            a, b = start.low, end.high
            span = max(0.0, b - a)
            count = (math.floor(span / delta) + 1) if inclusive else math.ceil(span / delta)
            interval = Interval(a, max(a, b))
        else:
            a, b = start.high, end.low
            span = max(0.0, a - b)
            count = (math.floor(span / abs(delta)) + 1) if inclusive else math.ceil(span / abs(delta))
            interval = Interval(min(b, a), a)
        count = max(0, int(count))
        if count > 1_000_000:
            raise AnalysisError(f"loop {name} exceeds iteration cap")
        operation_multiplier = min(MAX_OPERATIONS, operation_multiplier * count)
        env[name] = env[name].union(interval) if name in env else interval
    return env, operation_multiplier


def validate_loop_mutations(source: str):
    """Reject control-flow whose repeated assignments need path-sensitive analysis."""
    masked = mask_string_literals(source)
    if re.search(r"\bwhile\s*\(", masked):
        raise AnalysisError("while loop requires runtime-bounded analysis")
    declarations = re.compile(r"(?m)^\s*(?:num|str|bool)\s+([A-Za-z_]\w*)\s*=")
    # This interval analyzer is not path-sensitive. A variable assigned inside
    # a loop may depend on the loop counter or conditional branches. If it later
    # controls a nested loop range or a world-coordinate call, certifying its
    # initializer as the final value silently under-bounds structures.
    coordinate_uses = []
    for _, raw in iter_calls(masked):
        args = split_args(raw)
        coordinate_uses.extend(args[:3])
    coordinate_text = " ".join(coordinate_uses)
    loop_headers = " ".join(m.group(0) for m in LOOP_RE.finditer(mask_string_literals(source)))
    # Tokenize identifiers instead of interpolating source identifiers into a
    # dynamically compiled regular expression. This keeps arbitrary TerraScript
    # variable names out of the regex parser and makes the dependency check exact.
    coordinate_identifiers = set(re.findall(r"[A-Za-z_]\w*", coordinate_text))
    header_identifiers = set(re.findall(r"[A-Za-z_]\w*", loop_headers))
    relevant_identifiers = coordinate_identifiers | header_identifiers
    assignment_dependencies = {}
    for assignment in ASSIGNMENT_RE.finditer(masked):
        assignment_dependencies.setdefault(assignment.group(1), set()).update(
            re.findall(r"[A-Za-z_]\w*", assignment.group(2))
        )
    changed = True
    while changed:
        changed = False
        for name in tuple(relevant_identifiers):
            dependencies = assignment_dependencies.get(name, set())
            if not dependencies.issubset(relevant_identifiers):
                relevant_identifiers.update(dependencies)
                changed = True

    def only_used_as_periodic_input(name: str) -> bool:
        remaining = list(masked)
        for assignment in ASSIGNMENT_RE.finditer(masked):
            if assignment.group(1) == name:
                remaining[assignment.start():assignment.end()] = " " * (
                    assignment.end() - assignment.start()
                )
        text = "".join(remaining)
        periodic_argument = re.compile(rf"\b(?:sin|cos)\s*\(\s*{re.escape(name)}\s*\)")
        text = periodic_argument.sub(" ", text)
        return re.search(rf"\b{re.escape(name)}\b", text) is None

    for loop in LOOP_RE.finditer(masked):
        opening = loop.end() - 1
        closing = matching(masked, opening, "{", "}")
        declared_before = set(declarations.findall(masked[:loop.start()]))
        body = masked[opening + 1:closing]
        # Nested loop bodies have their own iteration semantics and are checked
        # independently. Excluding them also prevents their declarations from
        # being mistaken for locals of the enclosing loop.
        body_without_nested_loops = list(body)
        for nested in LOOP_RE.finditer(body):
            nested_opening = nested.end() - 1
            nested_closing = matching(body, nested_opening, "{", "}")
            body_without_nested_loops[nested.start():nested_closing + 1] = " " * (
                nested_closing + 1 - nested.start()
            )
        scoped_body = "".join(body_without_nested_loops)
        local_declarations = set(declarations.findall(scoped_body))
        assignments_by_name = {}
        for assignment in ASSIGNMENT_RE.finditer(scoped_body):
            assignments_by_name.setdefault(assignment.group(1), []).append(assignment)
        for name, assignments in assignments_by_name.items():
            if name in declared_before or name not in local_declarations or len(assignments) != 2:
                continue
            declaration, update = assignments
            # A local declaration is re-evaluated on each enclosing iteration.
            # Permit one subsequent value update so static interval evaluation
            # can prove common normalize-vector patterns. Repeated updates and
            # loop-carried variables remain rejected below.
            if (not declaration.group(0).lstrip().startswith(("num ", "str ", "bool "))
                    or update.start() <= declaration.start()):
                continue
            assignments_by_name[name] = [declaration]

        for assignment in ASSIGNMENT_RE.finditer(scoped_body):
            name = assignment.group(1)
            statement = assignment.group(0).lstrip()
            if statement.startswith(("num ", "str ", "bool ")):
                continue
            if name in local_declarations and len(assignments_by_name.get(name, ())) == 1:
                continue
            if name in declared_before and name in relevant_identifiers \
                    and not only_used_as_periodic_input(name):
                raise AnalysisError(
                    f"loop-carried assignment to {name} requires runtime-bounded analysis"
                )
            if name in relevant_identifiers and not only_used_as_periodic_input(name):
                raise AnalysisError(
                    f"loop-dependent coordinate/range variable {name} requires runtime-bounded analysis"
                )


def iter_calls(source: str):
    """Yield executable Terra calls, ignoring call-like text inside quoted strings."""
    names = {
        "block", "debugBlock", "getBlock", "check", "structure", "entity",
        "loot", "pull", "spawnEntity", "spawn_entity",
    }
    i = 0
    quote = None
    escaped = False
    while i < len(source):
        char = source[i]
        if quote is not None:
            if char == quote and not escaped:
                quote = None
            if char == "\\" and not escaped:
                escaped = True
            else:
                escaped = False
            i += 1
            continue
        if char in ("'", '"'):
            quote = char
            i += 1
            continue
        if char.isalpha() or char == "_":
            end_name = i + 1
            while end_name < len(source) and (source[end_name].isalnum() or source[end_name] == "_"):
                end_name += 1
            name = source[i:end_name]
            if name in names:
                opening = end_name
                while opening < len(source) and source[opening].isspace():
                    opening += 1
                if opening < len(source) and source[opening] == "(":
                    closing = matching(source, opening)
                    yield name, source[opening + 1:closing]
                    i = closing + 1
                    continue
            i = end_name
            continue
        i += 1
    if quote is not None:
        raise AnalysisError("unterminated string while scanning TerraScript calls")


def static_schematic(script_id: str, path: Path) -> Profile:
    schematic = load_schematic(path)
    min_x, min_y, min_z, max_x, max_y, max_z = schematic_bounds(schematic)
    writes = Bounds(Interval(min_x, max_x), Interval(min_y, max_y), Interval(min_z, max_z))
    volume = schematic.width * schematic.height * schematic.length
    # Sponge structures are nested placement roots too. Give them the same
    # conservative read halo used for TerraScript roots so generated catalog
    # entries always carry complete read bounds; the volume is an upper bound
    # for the per-cell staged write/read operations.
    reads = Bounds(
        Interval(min_x - 1, max_x + 1),
        Interval(min_y - 2, max_y + 2),
        Interval(min_z - 1, max_z + 1),
    )
    return Profile(
        script_id, writes, reads,
        min(MAX_OPERATIONS, max(1, volume)),
        min(MAX_OPERATIONS, max(1, volume)),
        0, {script_id},
        f"{PACK_SOURCE}; Sponge v{schematic.version} palette/dimensions proof; "
        "read halo x/z=1 y=2"
    )


def static_script(script_id: str, files: dict[str, Path], stack=(), schematics=None) -> Profile:
    if len(stack) >= MAX_CALL_DEPTH:
        raise AnalysisError("nested call depth cap reached")
    normalized_id = script_id.casefold()
    if normalized_id in stack:
        raise AnalysisError("recursive nested call: " + " -> ".join(stack + (normalized_id,)))
    path = files.get(script_id.casefold())
    if path is None:
        schematic_path = (schematics or {}).get(script_id.casefold())
        if schematic_path is None:
            raise AnalysisError(f"missing TerraScript or Sponge schematic source for {script_id}")
        return static_schematic(script_id, schematic_path)
    if not path.is_file():
        raise AnalysisError(f"missing TerraScript source for {script_id}")

    src = strip_comments(path.read_text(encoding="utf-8"))
    validate_loop_mutations(src)
    variables = variable_contexts(src)
    strings = string_contexts(src)
    env, multiplier = loop_contexts(src, variables)
    writes, reads = Bounds(), Bounds()
    write_count = read_count = entity_count = 0
    deps = {script_id}

    for fn, raw in iter_calls(src):
        args = split_args(raw)
        if len(args) < 3:
            raise AnalysisError(f"malformed {fn} call")
        xyz = [eval_expr(args[i], env) for i in range(3)]
        point = Bounds(*xyz)

        if fn in ("block", "debugBlock"):
            writes.include(point)
            reads.include(point)  # Terra BlockFunction reads the old block before staging a write.
            write_count += multiplier
            read_count += multiplier
        elif fn in ("getBlock", "check"):
            # TerraScript check(x, y, z, blockState) performs a real world read.
            # Omitting it under-bounds common vanilla helpers such as glow_berries,
            # whose support check can probe one block below their write envelope.
            reads.include(point)
            read_count += multiplier
        elif fn == "loot":
            # LootFunction reads a block entity and its staged delegate records an update intent.
            reads.include(point)
            writes.include(point)
            read_count += multiplier
            write_count += multiplier
        elif fn == "entity":
            # EntityFunction adds 0.5 to X/Z and the adapter floors the final world position.
            # A symmetric one-block horizontal halo also covers all quarter-turn rotations.
            horizontal = Interval(
                min(point.x.low, point.z.low) - 1,
                max(point.x.high, point.z.high) + 1,
            )
            writes.include(Bounds(horizontal, point.y, horizontal))
            entity_count += multiplier
        elif fn == "pull":
            raise AnalysisError("pull descends to world minimum height; runtime-bounded profile required")
        elif fn == "structure":
            if len(args) < 4:
                raise AnalysisError(f"malformed nested structure call in {script_id}")
            target_expr = args[3].strip()
            if re.fullmatch(r'"[A-Za-z0-9_:/.-]+"', target_expr):
                targets = {target_expr[1:-1]}
            elif re.fullmatch(r"[A-Za-z_]\w*", target_expr) and target_expr in strings:
                targets = strings[target_expr]
            else:
                raise AnalysisError(f"dynamic nested target in {script_id}: {target_expr}")
            for target_value in targets:
                target = target_value.split(":")[-1].casefold()
                child = static_script(target, files, stack + (normalized_id,), schematics)
                offset = point
                if child.writes.complete():
                    writes.include(child.writes.translated(offset))
                if child.reads.complete():
                    reads.include(child.reads.translated(offset))
                write_count += child.max_writes * multiplier
                read_count += child.max_reads * multiplier
                entity_count += child.max_entities * multiplier
                deps.update(child.dependencies)
        else:
            entity_count += multiplier

    if not writes.complete() and not stack:
        raise AnalysisError(f"{script_id}: no fully proven block-write envelope")
    if writes.complete() and not reads.complete():
        # The runtime read envelope includes a one-block halo around writes.
        reads = Bounds(
            Interval(writes.x.low - 1, writes.x.high + 1),
            Interval(writes.y.low - 2, writes.y.high + 2),
            Interval(writes.z.low - 1, writes.z.high + 1),
        )
    # Operation counts are guard ceilings, not placement estimates. The shared
    # runtime guard enforces the same hard cap against actual writes/reads/entities.
    # Clamp conservative static products instead of dropping a root when many
    # independent loops make the coarse multiplier exceed the cap.
    return Profile(script_id, writes, reads,
                   min(MAX_OPERATIONS, max(1, write_count)),
                   min(MAX_OPERATIONS, max(1, read_count)),
                   min(FALLBACK_ENTITIES, entity_count), deps,
                   f"{PACK_SOURCE}; generated static interval proof")


def fallback_profile(script_id: str, reason: str, dependencies=None) -> Profile:
    """Admit an unproven root only behind a strict finite runtime guard.

    The shared root guard also covers nested scripts, so the wildcard dependency is
    safe only when the runtime-bounded evidence marker and non-zero budgets are present.
    Any envelope/budget violation aborts the whole placement transaction.
    """
    r = FALLBACK_RADIUS
    return Profile(
        script_id,
        Bounds(Interval(-r, r), Interval(-r, r), Interval(-r, r)),
        Bounds(Interval(-r-1, r+1), Interval(-r-2, r+2), Interval(-r-1, r+1)),
        FALLBACK_WRITES, FALLBACK_READS, FALLBACK_ENTITIES,
        {"*"},
        f"{PACK_SOURCE}; RUNTIME_BOUNDED_FALLBACK radius={r}; "
        f"write_budget={FALLBACK_WRITES}; read_budget={FALLBACK_READS}; "
        f"entity_budget={FALLBACK_ENTITIES}; static_analysis={reason}",
        True,
    )


def load_yaml_definitions(inventory, source_root: Path):
    """Parse every indexed YAML definition and resolve inheritance metadata.

    Terra's YAML feature types do not share one universal geometry schema.
    Therefore YAML entries are validated and dependency-linked, but receive
    the bounded runtime profile unless a future type-specific proof is added.
    """
    if yaml is None:
        raise AnalysisError("PyYAML is required to parse Terra YAML definitions")

    definitions = {}
    errors = {}
    ambiguous_ids = set()
    for item in inventory.get("structure_definitions", []):
        sid, rel = item.get("id"), item.get("path")
        if not sid or not rel:
            continue
        key = sid.casefold()
        if key in ambiguous_ids:
            continue
        if key in definitions:
            definitions.pop(key, None)
            errors[key] = "ambiguous case-insensitive YAML structure ID"
            ambiguous_ids.add(key)
            continue
        path = source_root / rel
        if not path.is_file():
            errors[key] = f"missing YAML source: {rel}"
            continue
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            if data is None:
                data = {}
            if not isinstance(data, dict):
                raise AnalysisError("YAML root must be a mapping")
            definitions[key] = (data, path)
        except Exception as exc:
            errors[key] = f"invalid YAML: {exc}"

    return definitions, errors


def lookup_yaml_definition(sid, definitions):
    """Resolve YAML structure IDs case-insensitively while preserving source keys."""
    if sid in definitions:
        return sid
    normalized = sid.casefold()
    return next((key for key in definitions if key.casefold() == normalized), None)


def yaml_dependencies(sid, definitions, stack=()):
    key = lookup_yaml_definition(sid, definitions)
    normalized = sid.casefold()
    if normalized in stack:
        raise AnalysisError("YAML inheritance cycle: " + " -> ".join(stack + (normalized,)))
    if key is None:
        return set()
    data, _ = definitions[key]
    deps = {key}
    parent = data.get("extends")
    if isinstance(parent, str):
        deps.update(yaml_dependencies(parent, definitions, stack + (normalized,)))
    return deps


def resolve_yaml_data(sid, definitions, stack=()):
    key = lookup_yaml_definition(sid, definitions)
    normalized = sid.casefold()
    if normalized in stack:
        raise AnalysisError("YAML inheritance cycle: " + " -> ".join(stack + (normalized,)))
    if key is None:
        raise AnalysisError(f"missing YAML structure definition: {normalized}")
    data, _ = definitions[key]
    resolved = {}
    parent = data.get("extends")
    if isinstance(parent, str):
        resolved.update(resolve_yaml_data(parent, definitions, stack + (normalized,)))
    resolved.update(data)
    return resolved


def static_yaml_ore(sid, definitions) -> Profile:
    """Derive a finite envelope from Terra 6.6.1's pinned VanillaOre implementation."""
    data = resolve_yaml_data(sid, definitions)
    own_key = lookup_yaml_definition(sid, definitions)
    if own_key is None:
        raise AnalysisError(f"missing YAML structure definition: {sid.casefold()}")
    own_data, _ = definitions[own_key]
    if str(data.get("type", "")).upper() != "ORE":
        raise AnalysisError(f"unsupported YAML structure type: {data.get('type')}")
    # The abstract marker describes the template itself; it is not inherited by
    # concrete children even though the parent supplies geometry defaults.
    if own_data.get("abstract") is True:
        raise AnalysisError("abstract YAML structure cannot be a feature root")
    size = data.get("size")
    if not isinstance(size, (int, float)) or not math.isfinite(float(size)) or size <= 0:
        raise AnalysisError("ORE size must be a positive finite number")
    if not isinstance(data.get("material"), str) or not data.get("material"):
        raise AnalysisError("ORE material is missing")
    if not isinstance(data.get("replace"), list) or not data.get("replace"):
        raise AnalysisError("ORE replace list is missing after inheritance")
    size = float(size)
    size_int = int(size)
    if size_int < 1 or size > 256:
        raise AnalysisError(f"ORE size outside certified range: {size}")
    eighth_size = size / 8.0
    radius_max = size / 16.0 + 0.5
    outset = math.ceil(size / 16.0 + 0.5)
    horizontal_size = 2 * (math.ceil(eighth_size) + outset)
    vertical_size = 2 * (2 + outset)
    horizontal_reach = math.ceil(eighth_size + radius_max)
    min_y = -2 - outset
    max_y = math.ceil(radius_max)
    writes = Bounds(
        Interval(-horizontal_reach, horizontal_reach),
        Interval(min_y, max_y),
        Interval(-horizontal_reach, horizontal_reach),
    )
    reads = Bounds(
        Interval(writes.x.low - 1, writes.x.high + 1),
        Interval(writes.y.low - 1, writes.y.high + 1),
        Interval(writes.z.low - 1, writes.z.high + 1),
    )
    write_budget = size_int * horizontal_size * horizontal_size * vertical_size
    read_budget = write_budget * 7
    if read_budget > MAX_OPERATIONS:
        raise AnalysisError(f"ORE candidate read budget exceeds cap: {read_budget}")
    deps = yaml_dependencies(sid, definitions)
    evidence = (
        f"{PACK_SOURCE}; Terra 6.6.1 VanillaOre.java@016961c19c41c2501737599175937ae40699beb1 "
        f"size={size}; xz_reach={horizontal_reach}; y=[{min_y},{max_y}]; "
        f"candidate_write_budget={write_budget}; read_budget={read_budget}; "
        "includes 6-neighbor exposure reads"
    )
    return Profile(sid, writes, reads, max(1, write_budget), max(1, read_budget), 0,
                   deps, evidence)


def bound_low(v: float) -> int:
    """Round a lower interval endpoint outward toward negative infinity."""
    if not math.isfinite(v) or abs(v) > 2_147_483_647:
        raise AnalysisError(f"coordinate outside Java int range: {v}")
    return math.floor(v)


def bound_high(v: float) -> int:
    """Round an upper interval endpoint outward toward positive infinity."""
    if not math.isfinite(v) or abs(v) > 2_147_483_647:
        raise AnalysisError(f"coordinate outside Java int range: {v}")
    return math.ceil(v)


def java_string(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def profile_entry(p: Profile) -> str:
    w, r = p.writes, p.reads
    assert w.complete() and r.complete()
    deps = ", ".join(java_string(x) for x in sorted(p.dependencies))
    return (
        f"            Map.entry({java_string(p.structure_id)}, profile("
        f"{java_string(p.structure_id)}, "
        f"{bound_low(w.x.low)}, {bound_low(w.y.low)}, {bound_low(w.z.low)}, "
        f"{bound_high(w.x.high)}, {bound_high(w.y.high)}, {bound_high(w.z.high)}, "
        f"{bound_low(r.x.low)}, {bound_low(r.y.low)}, {bound_low(r.z.low)}, "
        f"{bound_high(r.x.high)}, {bound_high(r.y.high)}, {bound_high(r.z.high)}, "
        f"{p.max_writes}, {p.max_reads}, {p.max_entities}, "
        f"List.of({deps}), {java_string(p.evidence)}))"
    )


def generate_catalog(profiles: list[Profile]) -> str:
    # Include every feature root. Static profiles use a proven envelope; other roots
    # use the finite RUNTIME_BOUNDED_FALLBACK envelope enforced by PlacementRuntimeGuard.
    catalog_profiles = profiles
    entries = ",\n".join(profile_entry(p) for p in catalog_profiles)
    r = FALLBACK_RADIUS
    return f'''package org.powernukkitx.terra.crosschunk.bounds;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Generated from the {"pinned TerraOverworldConfig inventory" if PACK_SOURCE == UPSTREAM_PACK_SOURCE else "identified extracted archive inventory"}. Do not edit manually. */
public final class OrigenBoundsCatalog {{
    public static final String PACK_ID = "overworld";
    public static final String PACK_SOURCE = "{PACK_SOURCE}";

    private static final Map<String, ScriptBoundsProfile> PROFILES = Map.ofEntries(
{entries}
    );

    private static final ScriptBoundsProfile BOUNDED_FALLBACK = profile(
            "<unverified-deny-all>", 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0,
            0, 0, 0, List.of(),
            "UNVERIFIED_DENY_ALL; unknown structure id");
    private static final ScriptBoundsProfile SINGLETON_RUNTIME_PROFILE = profile(
            "TERRA_SINGLETON_RUNTIME", 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 1, 0, 0, List.of(),
            "Terra 6.6.1 SingletonStructure.generate bytecode: one setBlockState at supplied origin; adapter implicit prior-state inspection is bounded at the same coordinate and charged to the write budget");

    private OrigenBoundsCatalog() {{}}

    private static ScriptBoundsProfile profile(String id,
            int minX, int minY, int minZ, int maxX, int maxY, int maxZ,
            int readMinX, int readMinY, int readMinZ,
            int readMaxX, int readMaxY, int readMaxZ,
            int maxWrites, int maxReads, int maxEntities,
            List<String> dependencies, String evidence) {{
        return new ScriptBoundsProfile(PACK_ID, id,
                new Bounds3i(minX, minY, minZ, maxX, maxY, maxZ),
                new Bounds3i(readMinX, readMinY, readMinZ, readMaxX, readMaxY, readMaxZ),
                maxWrites, maxReads, maxEntities, dependencies, evidence);
    }}

    private static String normalize(String id) {{
        if (id == null || id.isBlank()) throw new IllegalArgumentException("Structure ID is required");
        int namespace = id.lastIndexOf(':');
        return namespace >= 0 ? id.substring(namespace + 1) : id;
    }}

    public static Optional<ScriptBoundsProfile> find(String structureId) {{
        return Optional.ofNullable(PROFILES.get(normalize(structureId)));
    }}

    public static ScriptBoundsProfile resolveRuntimeProfile(String structureId) {{
        return PROFILES.getOrDefault(normalize(structureId), BOUNDED_FALLBACK);
    }}

    /** Resolve only pinned Terra wrapper types whose placement contract has an audited envelope. */
    public static ScriptBoundsProfile resolveRuntimeProfile(String featureId, String structureId) {{
        if ("com.dfsek.terra.addons.palette.shortcut.block.SingletonStructure".equals(structureId)) {{
            return SINGLETON_RUNTIME_PROFILE;
        }}
        if ("com.dfsek.terra.addons.ore.ores.VanillaOre".equals(structureId)
                && featureId != null && !featureId.isBlank()) {{
            String profileId = featureId;
            if (profileId.startsWith("MOUNTAIN_RIVER_")) profileId = profileId.substring("MOUNTAIN_RIVER_".length());
            if (profileId.endsWith("_HIGH")) profileId = profileId.substring(0, profileId.length() - 5);
            else if (profileId.endsWith("_UNIFORM")) profileId = profileId.substring(0, profileId.length() - 8);
            else if (profileId.endsWith("_DEPOSITS")) profileId = profileId.substring(0, profileId.length() - 1);
            if (profileId.startsWith("UNDERGROUND_")) profileId = profileId.substring("UNDERGROUND_".length());
            return PROFILES.getOrDefault(normalize(profileId), BOUNDED_FALLBACK);
        }}
        return resolveRuntimeProfile(structureId);
    }}

    public static ScriptBoundsProfile boundedFallbackProfile() {{ return BOUNDED_FALLBACK; }}
    public static Map<String, ScriptBoundsProfile> allProfiles() {{ return PROFILES; }}
    public static Map<String, ScriptBoundsProfile> allVerified() {{
        return PROFILES.entrySet().stream()
                .filter(entry -> !entry.getValue().evidence().contains("RUNTIME_BOUNDED_FALLBACK"))
                .collect(java.util.stream.Collectors.toUnmodifiableMap(Map.Entry::getKey, Map.Entry::getValue));
    }}

    public static int maxHorizontalReach() {{
        // Every admitted profile can write within its own envelope. Include finite
        // runtime-bounded roots so dependency barriers cannot finalize too early.
        return PROFILES.values().stream()
                .mapToInt(p -> Math.max(
                Math.max(Math.abs(p.writeBounds().minX()), Math.abs(p.writeBounds().maxX())),
                Math.max(Math.abs(p.writeBounds().minZ()), Math.abs(p.writeBounds().maxZ()))))
                .max().orElse(0);
    }}

    public static ScriptBoundsProfile requireProfile(String structureId) {{
        return find(structureId).orElseThrow(() ->
                new IllegalStateException("No Terra bounds profile for structure: " + structureId));
    }}

    public static ScriptBoundsProfile requireVerified(String structureId) {{
        return find(structureId)
                .filter(profile -> !profile.evidence().contains("RUNTIME_BOUNDED_FALLBACK"))
                .orElseThrow(() -> new IllegalStateException(
                        "No statically verified Terra bounds profile for structure: " + structureId));
    }}
}}
'''



def exact_spawn_profiles(script_files: dict[str, Path]) -> dict[str, Profile]:
    """Use the native-read-aware audit on the exact village and matching wrapper.

    This is deliberately separate from the generic interval analyzer. The
    legacy build and edited scripts retain their existing analysis path; an
    ambiguous/missing script ID can never inherit a fixture's proof.
    """
    from audit_spawn_village_bounds import HASHES, audit_sources, evidence
    paths = {name: script_files[name] for name in HASHES
             if name in script_files and
             hashlib.sha256(script_files[name].read_bytes()).hexdigest() == HASHES[name]}
    # The audited child stands alone; a wrapper proof requires both sources.
    if "fantasy_village" not in paths:
        return {}
    result = {}
    for name, audited in audit_sources(paths).items():
        lo_x, lo_y, lo_z, hi_x, hi_y, hi_z = audited["bounds"]
        bounds = Bounds(Interval(lo_x, hi_x), Interval(lo_y, hi_y), Interval(lo_z, hi_z))
        result[name] = Profile(name, bounds, bounds, audited["writes"], audited["reads"],
                               0, set(audited["dependencies"]), evidence(audited))
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", required=True, type=Path)
    ap.add_argument("--source-root", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--strict", action="store_true",
                    help="fail if any root lacks a static bounds proof")
    ap.add_argument("--minimum-roots", type=int, default=228,
                    help="fail closed when the post-overlay inventory has fewer feature roots")
    ap.add_argument("--private-scoped-block-proofs",action="store_true",help="Additional closed pure-block language proof for a private candidate only. Does not alter default exact/legacy catalogs.")
    args = ap.parse_args()
    if args.minimum_roots < 1:
        raise AnalysisError("--minimum-roots must be positive")

    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    global PACK_SOURCE
    tree = inventory.get("summary", {}).get("config_pack_tree_sha256")
    if tree is not None and (not isinstance(tree, str) or not re.fullmatch(r"[0-9a-f]{64}", tree)):
        raise AnalysisError("invalid archive-tree provenance in inventory")
    PACK_SOURCE = f"archive-sha256:{tree}" if tree else UPSTREAM_PACK_SOURCE
    script_files = {}
    ambiguous_scripts = set()
    for item in inventory.get("scripts", []):
        if not item.get("id") or not item.get("path"):
            continue
        key = item["id"].casefold()
        if key in script_files:
            ambiguous_scripts.add(key)
        else:
            script_files[key] = args.source_root / item["path"]
    for key in ambiguous_scripts:
        script_files.pop(key, None)

    schematic_candidates = {}
    ambiguous_schematics = set()
    for schematic_path in args.source_root.rglob("*.schem"):
        key = schematic_path.stem.casefold()
        if key in schematic_candidates:
            ambiguous_schematics.add(key)
        else:
            schematic_candidates[key] = schematic_path
    for key in ambiguous_schematics:
        schematic_candidates.pop(key, None)
    yaml_defs, yaml_errors = load_yaml_definitions(inventory, args.source_root)

    roots = set()
    for feature in inventory.get("features", []):
        roots.update(x for x in feature.get("structure_ids", []) if isinstance(x, str))
    roots = sorted(roots)
    if len(roots) < args.minimum_roots:
        raise AnalysisError(
            f"post-overlay inventory has {len(roots)} feature roots; expected at least {args.minimum_roots}"
        )
    required_fantasy_roots = {
        "fantasy_ancient_city", "fantasy_ancient_sanctuary", "fantasy_castle_keep",
        "fantasy_crystal_cluster", "fantasy_floating_island", "fantasy_homestead",
        "fantasy_lake", "fantasy_ruined_watchtower", "fantasy_underground_crypt",
        "fantasy_underground_hall", "fantasy_underground_catacombs",
        "fantasy_village", "fantasy_coastal_beacon", "fantasy_grain_market", "fantasy_windmill", "fantasy_amphitheatre", "fantasy_snow_shelter", "fantasy_astral_gate", "fantasy_caravan_camp", "fantasy_aqueduct", "fantasy_sawmill", "fantasy_moon_pavilion", "fantasy_witch_hut", "fantasy_stone_circle", "fantasy_sun_tomb", "fantasy_burial_mound", "fantasy_forge", "fantasy_glasshouse", "fantasy_timber_stockade", "fantasy_smokehouse", "fantasy_hunting_lodge", "fantasy_hay_barn", "fantasy_beached_cutter", "fantasy_salt_pan", "fantasy_drowned_colonnade", "fantasy_wrecked_galley", "fantasy_tide_temple", "fantasy_whale_skeleton", "fantasy_pearl_vault", "fantasy_vent_foundry", "fantasy_abyssal_spire", "fantasy_submerged_lock", "fantasy_fossil_gallery", "fantasy_root_library", "fantasy_frost_throne", "fantasy_abandoned_mine", "fantasy_silk_prison", "fantasy_moss_cistern", "fantasy_magma_conduit", "fantasy_alpine_chapel", "fantasy_star_dome", "fantasy_quarry_crane", "fantasy_mountain_viaduct", "fantasy_bell_tower", "fantasy_termite_cathedral", "fantasy_raised_granary", "fantasy_orchid_cloister", "fantasy_camel_corral", "fantasy_sandstone_maze", "fantasy_falcon_roost", "fantasy_jousting_field", "fantasy_ice_dock", "fantasy_net_loft", "fantasy_basalt_furnace", "fantasy_stepped_ziggurat", "fantasy_river_weir", "fantasy_bamboo_dojo", "fantasy_hanging_garden", "fantasy_rain_court", "fantasy_potter_workshop", "fantasy_glacier_rift", "fantasy_caravan_sled", "fantasy_salt_blossom_field", "fantasy_canyon_station", "fantasy_sand_oracle", "fantasy_woodland_school", "fantasy_fur_trader", "fantasy_canopy_walk", "fantasy_spore_garden", "fantasy_gatehouse", "fantasy_bandit_den", "fantasy_sundial_plaza", "fantasy_olive_press", "fantasy_peat_cutting", "fantasy_apothecary_hall", "fantasy_rope_bridge", "fantasy_paper_mill", "fantasy_winter_arena", "fantasy_ranger_outpost", "fantasy_resin_distillery", "fantasy_archery_range", "fantasy_ancient_rib_vault", "fantasy_fishing_blind", "fantasy_cliff_signal", "fantasy_wind_harp", "fantasy_tar_extractor", "fantasy_avalanche_shelter", "fantasy_hunting_pit", "fantasy_dragon_roost", "fantasy_mirage_pool", "fantasy_toll_barrier", "fantasy_charcoal_depot", "fantasy_cliff_dwelling", "fantasy_fairy_ring", "fantasy_prism_engine", "fantasy_oath_hall", "fantasy_snow_labyrinth", "fantasy_tidal_trap", "fantasy_reed_weaver", "fantasy_mangrove_boardwalk", "fantasy_wreckers_cove", "fantasy_sea_organ", "fantasy_sunken_forum", "fantasy_anchor_graveyard", "fantasy_glacial_chimney", "fantasy_drowned_greenhouse", "fantasy_mosaic_bath", "fantasy_basalt_causeway", "fantasy_ice_fang_ring", "fantasy_pearl_stair", "fantasy_leviathan_cage", "fantasy_sunken_astrolabe", "fantasy_clam_bed", "fantasy_broken_drydock", "fantasy_frost_seal", "fantasy_echo_labyrinth", "fantasy_resin_workshop", "fantasy_crystal_choir", "fantasy_spore_terrace", "fantasy_abyss_checkpoint", "fantasy_spring_bathhouse", "fantasy_cacao_dryer", "fantasy_jaguar_court", "fantasy_polar_survey_camp", "fantasy_avalanche_fence", "fantasy_dark_citadel", "fantasy_hide_tannery", "fantasy_spore_bell", "fantasy_caravanserai", "fantasy_oil_cistern", "fantasy_tree_fort", "fantasy_sky_burial", "fantasy_rune_library", "fantasy_harvest_fair", "fantasy_ice_boathouse", "fantasy_cliff_kiln", "fantasy_pearl_diver_camp", "fantasy_tidal_clock", "fantasy_water_bridge", "fantasy_charcoal_kiln",
    }
    present_fantasy_roots = {sid.casefold() for sid in roots} & required_fantasy_roots
    missing_fantasy_roots = sorted(required_fantasy_roots - present_fantasy_roots)
    if missing_fantasy_roots:
        raise AnalysisError("post-overlay inventory is missing fantasy roots: " + ", ".join(missing_fantasy_roots))
    root_ids_by_casefold = {}
    for sid in roots:
        key = sid.casefold()
        previous = root_ids_by_casefold.get(key)
        if previous is not None and previous != sid:
            raise AnalysisError(
                f"case-insensitive feature root collision: {previous!r} and {sid!r}"
            )
        root_ids_by_casefold[key] = sid

    exact_spawn = exact_spawn_profiles(script_files)
    profiles = []
    runtime_bounded_count = 0
    yaml_static_count = 0
    runtime_bounded_reasons = {}
    for sid in roots:
        try:
            if sid.casefold() in ambiguous_scripts:
                raise AnalysisError("ambiguous case-insensitive TerraScript ID")
            if sid in exact_spawn:
                p = exact_spawn[sid]
            elif sid.casefold() in script_files:
                if args.private_scoped_block_proofs and tree and sid.startswith("fantasy_"):
                    from scoped_block_proof import analyze
                    try:
                        # Old syntactic analysis sometimes *succeeds with an underbound*,
                        # e.g. earlier burial_mound Y max 7 vs actual 9. Use the complete
                        # typed proof first, never collapse its result to a smaller old box.
                        from r16_roost_profile import profile as bounded_roost
                        from r16_bench_natural_profiles import profile as bench_natural
                        from r16_art_literal_profile import profile as art_literal
                        from r16_boreal_pier_profile import profile as boreal_pier
                        from r16_dragon_pier_profile import profile as dragon_pier
                        from r16_hourglass_pier_profile import profile as hourglass_pier
                        from r16_guarded_flagship_profile import profile as guarded_flagship
                        data = script_files[sid.casefold()].read_bytes()
                        text = data.decode("utf-8")
                        p = guarded_flagship(data, sid, sys.modules[__name__])
                        if p is None:
                            p = hourglass_pier(data, sid, sys.modules[__name__])
                        if p is None:
                            p = dragon_pier(data, sid, sys.modules[__name__])
                        if p is None:
                            p = boreal_pier(data, sid, sys.modules[__name__])
                        if p is None:
                            p = art_literal(data, sid, sys.modules[__name__])
                        if p is None:
                            p = bench_natural(data, sid, sys.modules[__name__])
                        if p is None:
                            p = bounded_roost(text, sid, sys.modules[__name__])
                        if p is None:
                            p = analyze(text, sid, sys.modules[__name__])
                    except AnalysisError:
                        p = static_script(sid, script_files, schematics=schematic_candidates)
                else:
                    p = static_script(sid, script_files, schematics=schematic_candidates)
            elif sid.casefold() in yaml_defs:
                p = static_yaml_ore(sid, yaml_defs)
            else:
                reason = yaml_errors.get(sid.casefold(), "root has no indexed script/YAML source")
                p = fallback_profile(sid, reason)
        except Exception as exc:
            reason = f"static analysis rejected: {exc}"
            p = fallback_profile(sid, reason)
        if not p.writes.complete():
            raise AnalysisError(f"{sid}: generated profile has incomplete write bounds")
        if not p.reads.complete():
            raise AnalysisError(f"{sid}: generated profile has incomplete read bounds")
        profiles.append(p)
        if sid.casefold() in yaml_defs and not p.bounded_fallback:
            yaml_static_count += 1
        if p.bounded_fallback:
            runtime_bounded_count += 1
            runtime_bounded_reasons[sid] = reason

    if len(profiles) != len(roots):
        raise AnalysisError("not every feature root received exactly one profile")
    static_root_ids = {p.structure_id.casefold() for p in profiles if not p.bounded_fallback}
    non_static_fantasy = sorted(required_fantasy_roots - static_root_ids)
    if non_static_fantasy:
        raise AnalysisError(
            "fantasy structure roots must have generated static interval proofs: " + ", ".join(non_static_fantasy)
        )
    if args.strict and runtime_bounded_count:
        raise AnalysisError(f"{runtime_bounded_count} roots require runtime-bounded profiles")

    output = generate_catalog(profiles)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")

    print(json.dumps({
        "feature_roots": len(roots),
        "profiles_generated": len(profiles),
        "static_profiles": len(profiles) - runtime_bounded_count,
        "runtime_bounded_profiles": runtime_bounded_count,
        "yaml_static_profiles": yaml_static_count,
        "unverified_deny_all_profiles": 0,
        "runtime_bounded_reasons": [
            {"structure_id": sid, "reason": reason}
            for sid, reason in sorted(runtime_bounded_reasons.items())
        ],
        "yaml_definitions_parsed": len(yaml_defs),
        "yaml_parse_errors": len(yaml_errors),
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
