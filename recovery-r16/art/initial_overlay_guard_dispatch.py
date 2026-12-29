#!/usr/bin/env python3
"""Experimental exact read-mask dispatch for initial-author overlays.

No coordinate or whitelist change is permitted. Not the active composer.
Native TerraScript parser and execution must be independently verified before use.
"""
import hashlib,re

def sha(data):return hashlib.sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)

def coords(box):
    x0,y0,z0,x1,y1,z1,_=box
    loops=[];pos=[]
    for axis,lo,hi in zip("xyz",(x0,y0,z0),(x1,y1,z1)):
        if lo==hi:pos.append(str(lo))
        else:pos.append(axis);loops.append(f"for(num {axis}={lo};{axis}<={hi};{axis}={axis}+1){{")
    return "".join(loops),pos,"}"*len(loops)

def guard_statement(pos,allowed):
    if len(allowed)==1:
        return 'if(getBlock('+','.join(pos)+')!="minecraft:'+allowed[0]+'")fail;'
    stmt='material=getBlock('+','.join(pos)+');allowed=false;'
    stmt+=''.join('if(material=="minecraft:'+m+'")allowed=true;' for m in allowed)
    return stmt+'if(!allowed)fail;'

def check_materials(boxes,allowed,tag,plans=None):
    names=("g"+tag+"X0","g"+tag+"Y0","g"+tag+"Z0","g"+tag+"X1","g"+tag+"Y1","g"+tag+"Z1")
    index="g"+tag+"Index"
    canonical=[tuple(b[:6]) for b in boxes]
    compact=len(boxes)>=8 and len(allowed)>1
    if plans is not None:
        plans.append(dict(tag=tag,box_count=len(boxes),mode="exact_balanced_dispatch" if compact else "exact_literal_boxes",
                          coordinate_boxes_sha256=sha(("\n".join(",".join(map(str,b)) for b in canonical)).encode()),
                          read_cells=sum((b[3]-b[0]+1)*(b[4]-b[1]+1)*(b[5]-b[2]+1) for b in canonical),
                          allowed=list(allowed)))
    if not compact:
        lines=[]
        for b in boxes:
            pre,pos,end=coords(b);lines.append(pre+guard_statement(pos,allowed)+end)
        return lines
    # Dispatch once per cuboid, then apply the identical whitelist once per
    # exact coordinate. Two complementary comparisons avoid parser-dependent
    # boolean conjunctions and avoid any O(boxes^2) flat index dispatch.
    # No extra coordinates or material allowances are introduced.
    leaves=[]
    def emit(lo,hi):
        if hi-lo==1:
            b=canonical[lo];leaves.append((lo,b))
            return "".join(var+"="+str(value)+";" for var,value in zip(names,b))
        mid=(lo+hi)//2
        return "if("+index+"<"+str(mid)+"){"+emit(lo,mid)+"}if("+index+">="+str(mid)+"){"+emit(mid,hi)+"}"
    tree=emit(0,len(boxes))
    require(leaves==list(enumerate(canonical)),"guard dispatch leaf mismatch")
    # Recover literal six-number leaves from the emitted program, not only
    # from the Python side. Their order must equal the exact original cuboids.
    pattern="".join(re.escape(n)+r"=(-?\d+);" for n in names)
    decoded=[tuple(map(int,m.groups())) for m in re.finditer(pattern,tree)]
    require(decoded==canonical,"serialized guard dispatch coordinate drift")
    # Independently parse the emitted balanced predicates. Each interval
    # must split into a disjoint <mid and >=mid pair covering its whole
    # index domain; leaves have exactly one index and the exact six bounds.
    def parse_span(offset,lo,hi):
        if hi-lo==1:
            match=re.compile(pattern).match(tree,offset)
            require(match is not None and tuple(map(int,match.groups()))==canonical[lo],
                    "serialized dispatch leaf predicate mismatch")
            return match.end()
        left=re.compile(r"if\("+re.escape(index)+r"<(\d+)\)\{").match(tree,offset)
        require(left is not None,"missing left dispatch predicate")
        mid=int(left.group(1));require(lo<mid<hi,"nonpartitioning dispatch split")
        end=parse_span(left.end(),lo,mid)
        right="}if("+index+">="+str(mid)+"){"
        require(tree.startswith(right,end),"incompatible sibling predicate")
        end=parse_span(end+len(right),mid,hi)
        require(tree.startswith("}",end),"unterminated dispatch predicate")
        return end+1
    require(parse_span(0,0,len(boxes))==len(tree),"trailing dispatch tokens")
    init="".join("num "+n+"=0;" for n in names)
    pre="for(num "+index+"=0;"+index+"<"+str(len(boxes))+";"+index+"="+index+"+1){"
    loops="".join("for(num "+axis+"="+lo+";"+axis+"<="+hi+";"+axis+"="+axis+"+1){" for axis,lo,hi in zip("xyz",names[:3],names[3:]))
    return [init,pre,tree,loops+guard_statement(["x","y","z"],allowed)+"}}}}"]


def exact_partition(points,boxes):
    got={(x,y,z) for x0,y0,z0,x1,y1,z1,_ in boxes for x in range(x0,x1+1) for y in range(y0,y1+1) for z in range(z0,z1+1)}
    require(got==points and sum((b[3]-b[0]+1)*(b[4]-b[1]+1)*(b[5]-b[2]+1) for b in boxes)==len(points),"guard mask decomposition mismatch")
    return len(got)

def witness(output):
    """Emit a tiny standalone guarded TESF and expected coordinate evidence.
    An actual native recorder must check exactly these getBlock calls, then
    one block write only if all reads returned approved air or stone. Negative
    controls: non-approved first, middle or last read; unrelated holes never read.
    """
    import json
    from pathlib import Path
    output=Path(output)
    require(not output.exists(),"fresh output required")
    output.mkdir()
    boxes=[(-5,0,-3,-4,0,-2,"stone"),(-1,0,-3,-1,1,-2,"stone"),
           (2,0,-3,3,1,-3,"stone"),(5,-1,-1,5,0,0,"stone"),
           (-4,-1,1,-4,0,2,"stone"),(-1,0,1,1,0,2,"stone"),
           (3,1,2,4,1,3,"stone"),(6,0,3,6,0,3,"stone"),
           (-6,2,4,-5,2,4,"stone")]
    allowed=("air","stone");plans=[]
    lines=["// Exact dispatch test-only synthetic witness","str material=\"minecraft:air\";bool allowed=false;"]
    lines+=check_materials(boxes,allowed,"witness",plans)
    lines+=['block(0,5,0,"minecraft:gold_block",true);']
    text="\n".join(lines)+"\n"
    points=[(x,y,z) for x0,y0,z0,x1,y1,z1,_ in boxes for x in range(x0,x1+1) for y in range(y0,y1+1) for z in range(z0,z1+1)]
    exact_partition(set(points),boxes)
    (output/"r16_guard_dispatch_witness.tesf").write_text(text)
    (output/"expected.json").write_text(json.dumps(dict(reads=points,allowed=allowed,write=[0,5,0,"minecraft:gold_block"],negative_first=points[0],negative_mid=points[len(points)//2],negative_last=points[-1],unrelated_hole=[0,4,0],plans=plans),indent=2)+"\n")
    print("GUARD_DISPATCH_WITNESS",len(points),sha(text.encode()))

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("output")
    witness(parser.parse_args().output)
