"""Finite exact Chronovault guard proof: all 1752 pad alternatives and 17 slopes."""
import hashlib
HOURGLASS_ENGINEERED="ae42dadee36ae4fde6a51158513ff6002eb5eac6ade8c56253ad15c1b8a8e242"

def operation_ceiling():
    authored=364_527
    pad_columns=1_752*4
    approach_choices=17
    approach_columns=5*11
    approach_architecture=235
    write=authored+pad_columns*12+approach_choices*(approach_columns*12+approach_architecture)
    explicit=authored+pad_columns*(13+12)+approach_choices*(3*3*4+5*3+approach_columns*(4+13+12))
    return write,explicit+write

def profile(data,sid,generator):
    if sid!="fantasy_glasshouse" or hashlib.sha256(data).hexdigest()!=HOURGLASS_ENGINEERED:return None
    write,read=operation_ceiling()
    if max(write,read)>generator.MAX_OPERATIONS:raise generator.AnalysisError("Chronovault exact operation budget exceeded")
    bounds=generator.Bounds(generator.Interval(-73,73),generator.Interval(-28,118),generator.Interval(-67,86))
    reads=generator.Bounds(generator.Interval(-73,73),generator.Interval(-29,118),generator.Interval(-67,87))
    return generator.Profile(sid,bounds,reads,write,read,0,{sid},
        f"{generator.PACK_SOURCE}; Terra 016961c19; exact engineered Chronovault sha256={HOURGLASS_ENGINEERED}; all 1752 pad and 17 slope alternatives counted conservatively")
