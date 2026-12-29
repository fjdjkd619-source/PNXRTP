"""Finite source-bound proof for the separate exact Dragon Oath guarded block map.
All alternatives conservatively counted; no generic relaxation. Any changed
byte must pass ordinary analysis or have its own reviewed proof.
"""
import hashlib

DRAGON_ENGINEERED="128a5dbfe3b4dc8e55aec53a59ae3c4ac6b64400b615526f3122d1aa72466f33"

def operation_ceiling():
    authored=404_276
    # 1773 options, deliberately count even exact single-column pads as 2x2.
    pad_columns=1_773*4
    # All 17 possible grades, not just the first successful one.
    approach_choices=17
    approach_columns=5*11
    approach_architecture=235
    write=authored+pad_columns*12+approach_choices*(approach_columns*12+approach_architecture)
    # Every explicit authored/volume read, each possible pad d=1..13 plus
    # d=1..12 before stamping. Each approach candidate has up to four reads
    # per feet test, 15 original entry cells, 4 volume +13 bearing +12
    # support reads per new deck column. Plus every implicit forced-write read.
    explicit=authored+pad_columns*(13+12)+approach_choices*(3*3*4+5*3+approach_columns*(4+13+12))
    return write,explicit+write

def profile(data,sid,generator):
    if sid!="fantasy_dragon_roost" or hashlib.sha256(data).hexdigest()!=DRAGON_ENGINEERED:return None
    write,read=operation_ceiling()
    if max(write,read)>generator.MAX_OPERATIONS:raise generator.AnalysisError("Dragon Oath exact operation budget exceeded")
    bounds=generator.Bounds(generator.Interval(-93,93),generator.Interval(-38,96),generator.Interval(-80,89))
    reads=generator.Bounds(generator.Interval(-93,93),generator.Interval(-39,96),generator.Interval(-80,90))
    return generator.Profile(sid,bounds,reads,write,read,0,{sid},
        f"{generator.PACK_SOURCE}; Terra 016961c19; exact engineered Dragon Oath sha256={DRAGON_ENGINEERED}; all 1773 pad and 17 slope alternatives counted conservatively")
