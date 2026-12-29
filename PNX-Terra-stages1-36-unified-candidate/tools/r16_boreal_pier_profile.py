"""Finite source-bound proof for the exact separate Boreal engineered candidate.

Not a wildcard for another geometry or branch: any byte change must be reviewed.
Does not rely on mutually exclusive pad/slope choices for the operation ceiling.
"""
import hashlib

BOREAL_ENGINEERED="97d569859a32d31a97fb11cf0e32bfe909560dbdb699f1726d3664531c953949"

def operation_ceiling():
    # 296000 exact disjoint authored block() cells; one explicit clearance
    # read per cell. All 1333 candidate pads at most 2x2 (even the exact
    # 1x1 edge pads are counted as 2x2); preflight d=1..13, stamping d=1..12.
    # All 17 approach slopes counted, even though only one can write:
    # five-wide 11-row deck, max 12 supports per column, plus 235 deck,
    # rail and cleared-headroom cells (including 15 at the original forecourt).
    authored=296_000
    pad_columns=1_333*4
    approach_choices=17
    approach_columns=5*11
    approach_architecture=235
    write=authored+pad_columns*12+approach_choices*(approach_columns*12+approach_architecture)
    # Endpoint three lanes x three candidate feet <=4 reads each,
    # forecourt 5*3, each deck column four clearance +13 bearing reads,
    # and up to12 re-read before footing writes. Count even failed choices.
    explicit=authored+pad_columns*(13+12)+approach_choices*(3*3*4+5*3+approach_columns*(4+13+12))
    # Pinned Terra BlockFunction does one implicit read for every attempted
    # forced block() including inline actor NBT, plus the explicit getBlock.
    return write,explicit+write

def profile(data,sid,generator):
    if sid!="fantasy_snow_labyrinth" or hashlib.sha256(data).hexdigest()!=BOREAL_ENGINEERED:return None
    # Exact authored x[-79,79], y[-29,88], z[-45,69]; support down12,
    # below-foot read down13. Approach x[-2,2], end height [-8,8],
    # z<=80 write and z81 endpoint reads; entirely within the y hull.
    write,read=operation_ceiling()
    if max(write,read)>generator.MAX_OPERATIONS:raise generator.AnalysisError("Boreal exact operation budget exceeded")
    bounds=generator.Bounds(generator.Interval(-79,79),generator.Interval(-41,88),generator.Interval(-45,80))
    reads=generator.Bounds(generator.Interval(-79,79),generator.Interval(-42,88),generator.Interval(-45,81))
    return generator.Profile(sid,bounds,reads,write,read,0,{sid},
        f"{generator.PACK_SOURCE}; Terra 016961c19; exact engineered Boreal source sha256={BOREAL_ENGINEERED}; all 1333 pad and 17 slope alternatives counted conservatively")
