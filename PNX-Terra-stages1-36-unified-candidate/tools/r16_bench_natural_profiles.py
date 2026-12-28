"""Finite read/write proof for two exact, restored R16 bench script resources.

This authorizes no different source, pack, sampler implementation or edition.
The proof bounds block operations, not wall-clock time or journal admission.
"""
import hashlib
import math

from r16_roost_profile import BOX

ROOST = "046bac1767d6524e7ef5e410749c1633434949c55d88c44d0c5f3a2c07bf088b"
ROOST_HEADER = "1638c56686b34c868fa6fd32ae2d968858bb664b85649c7459ac1d531526131e"
ISLAND = "504b5b6b0628b0b59388fe1763171023939d180d300ae40871c774252f0a8f12"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def roost_metrics(data: bytes):
    if digest(data) != ROOST:
        raise ValueError("unreviewed R16 bench roost bytes")
    rows = data.decode("utf-8").splitlines()
    if len(rows) != 186 or digest(rows[0].encode()) != ROOST_HEADER:
        raise ValueError("unreviewed R16 bench roost field")
    # Immutable x/z [-62,62], y advances from -4. The existing y<=46
    # guard covers both mutually exclusive material writes, even if h is high.
    # No claim about the number of skipped loop iterations or wall time.
    low, high = [-62, -4, -62], [62, 46, 62]
    field = 125 * 125 * 51
    boxes = 0
    for row in rows[1:]:
        match = BOX.fullmatch(row)
        if match is None:
            raise ValueError("nonliteral cuboid after R16 bench roost field")
        values = list(map(int, match.groups()))
        lengths = []
        for axis in range(3):
            lo, hi = values[2 * axis:2 * axis + 2]
            if not -256 <= lo <= hi <= 256:
                raise ValueError("invalid cuboid bound")
            low[axis] = min(low[axis], lo)
            high[axis] = max(high[axis], hi)
            lengths.append(hi - lo + 1)
        boxes += math.prod(lengths)
    return low, high, field + boxes


def island_metrics(data: bytes):
    if digest(data) != ISLAND:
        raise ValueError("unreviewed R16 bench island bytes")
    # The exact script's x/z and y loops are literal; noise and q/top/bottom
    # can only remove writes or select one of mutually exclusive block types.
    # For each column there is at most one integer y satisfying y<=top<y+1.
    # Java's pinned Terra ModuloOperation uses double remainder; on these
    # exact integer loop counters, x%11==0 and z%13==0 select 11*11 columns.
    # Upper bound leaves by the full 11*11 square on each of nine levels,
    # ignoring the circular mask. The fern and tree paths may both write.
    columns = 131 * 131
    tree_columns = len(range(-55, 56, 11)) * len(range(-65, 66, 13))
    maximum_writes = columns * 78 + columns + tree_columns * (10 + 9 * 121) + 27 * 27
    # x/z offset up to 5; y up to 32 + 12. Tarn stays inside these bounds.
    return [-70, -45, -70], [70, 44, 70], maximum_writes


def profile(data: bytes, sid: str, generator):
    identity = digest(data)
    if sid == "fantasy_dragon_roost" and identity == ROOST:
        lo, hi, count = roost_metrics(data)
        detail = "exact masked field and 185 literal cuboids"
    elif sid == "fantasy_floating_island" and identity == ISLAND:
        lo, hi, count = island_metrics(data)
        detail = "literal field, unique surface, integer modulo tree lattice, tarn"
    else:
        return None
    if count > generator.MAX_OPERATIONS:
        raise generator.AnalysisError("exact natural root exceeds runtime operation budget")
    bounds = generator.Bounds(*(generator.Interval(a, b) for a, b in zip(lo, hi)))
    # Pinned Terra 016961c19 BlockFunction.setBlock reads once per attempted
    # block() even on overwrite=true. No explicit getBlock/nested/actor call.
    # SamplerFunction reads the world seed, not a block.
    return generator.Profile(sid, bounds, bounds, count, count, 0, {sid},
                             f"{generator.PACK_SOURCE}; Terra 016961c19; exact bench script sha256={identity}; {detail}")
