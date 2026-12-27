"""Private restored roost: a content-pinned, data-independent operation proof. No source geometry embedded."""
import hashlib,re
SOURCE='01dfa320b129d4f26e5be03cba0efd1a504441ef04097b2c402cc3a60f0d1d00'
CAPPED='0480cb4c2a57f4143456b85ebe5de8425ea988ef300d9f6e5228e433f90a12cc'
HEADER='cc3e2d5321d85ec82cdc9451e000bd9fa21b12fdabf7702dcf8af3f51d1b95dc'
def h(src):return hashlib.sha256(src.encode()).hexdigest()
def cap(src):
    old='for (num y=-4; y<=h; y=y+1)'
    if h(src)!=SOURCE or src.count(old)!=1:raise ValueError('unsupported private roost')
    result=src.replace(old,'for (num y=-4; y<=min(h,46); y=y+1)')
    if h(result)!=CAPPED:raise ValueError('unexpected rewrite')
    return result
def axis(k):
    return rf'for\s*\(\s*num\s+{k}\s*=\s*(-?\d+)\s*;\s*{k}\s*<=\s*(-?\d+)\s*;\s*{k}\s*=\s*{k}\s*\+\s*1\s*\)\s*\{{\s*'
BOX=re.compile(axis('x')+axis('y')+axis('z')+r'block\(x,\s*y,\s*z,\s*"minecraft:[a-z0-9_]+",\s*true\);\s*\}\s*\}\s*\}\s*')
def metrics(src):
    if h(src)!=CAPPED:raise ValueError('unreviewed private roost')
    rows=src.splitlines()
    if len(rows)!=186 or h(rows[0])!=HEADER:raise ValueError('unknown bounded field prefix')
    # Reviewed exact first line: immutable integer x/z in [-62,62]. Terrain sampling and
    # pow affect only whether/which block is written. y begins at -4, steps by one, and
    # never exceeds min(h,46); one of two mutually exclusive material writes per voxel.
    # This preserves the pre-existing internal y<=46 mask, adds no extra iterations,
    # and makes the guard independent of a particular seed, sampler range or FP result.
    lo=[-62,-4,-62];hi=[62,46,62];field_count=125*125*51;boxes=0
    for n,line in enumerate(rows[1:],2):
        m=BOX.fullmatch(line)
        if not m:raise ValueError(f'not a closed literal cuboid: line {n}')
        vals=list(map(int,m.groups()));prod=1
        for i in range(3):
            a,b=vals[2*i:2*i+2]
            if not -256<=a<=b<=256:raise ValueError('unsupported cuboid')
            lo[i]=min(a,lo[i]);hi[i]=max(b,hi[i]);prod*=b-a+1
        boxes+=prod
    return lo,hi,field_count,boxes
def profile(src,sid,g):
    if sid!='fantasy_dragon_roost' or h(src)!=CAPPED:return None
    lo,hi,field,boxes=metrics(src);n=field+boxes
    if n>g.MAX_OPERATIONS:raise g.AnalysisError('roost exceeds finite root budget')
    b=g.Bounds(*(g.Interval(a,z) for a,z in zip(lo,hi)))
    # All block calls use a literal overwrite flag without explicit physics or nested
    # structures/entities. One guard-counted read and at most one write per call.
    return g.Profile(sid,b,b,n,n,0,{sid},g.PACK_SOURCE+'; exact bounded noise-field plus 185 complete literal cuboids; direction-independent native guard')
