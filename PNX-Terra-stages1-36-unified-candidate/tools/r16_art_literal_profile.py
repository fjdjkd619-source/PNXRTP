"""Strict grammar for disjoint authored R16 voxel scripts (native reads included).
No generic fallback, no sampler, no calls beyond literal forced block writes.
"""
import hashlib
import math
import re

HEADER='// Original Fantasy R16 architecture: deterministic, disjoint cells; authoring source recovery-r16/art/architecture.py.'
LOOP=re.compile(r'for\(num ([xyz])=(-?\d+);\1<=(-?\d+);\1=\1\+1\)\{')
BLOCK=re.compile(r'block\(([xyz]|-?\d+),([xyz]|-?\d+),([xyz]|-?\d+),"minecraft:[a-z0-9_]+(?:\[[a-z0-9_]+=[a-z0-9_-]+(?:,[a-z0-9_]+=[a-z0-9_-]+)*\])?",true\);')


def profile(data, sid, generator):
    text=data.decode('utf-8');lines=text.splitlines()
    if not lines or lines[0]!=HEADER:return None
    if not sid.startswith('fantasy_'):raise generator.AnalysisError('art proof only applies to identified fantasy roots')
    low=[2**31-1]*3;high=[-(2**31)]*3;count=0
    for line in lines[1:]:
        domains={};offset=0
        while match:=LOOP.match(line,offset):
            axis,a,b=match.groups();a,b=int(a),int(b)
            if axis in domains or not -256<=a<=b<=256:raise generator.AnalysisError('invalid literal art loop')
            domains[axis]=(a,b);offset=match.end()
        m=BLOCK.match(line,offset)
        if m is None or line[m.end():]!='}'*len(domains):raise generator.AnalysisError('nonliteral art block statement')
        used=set();box=[]
        for k,arg in enumerate(m.groups()):
            if arg in 'xyz':
                if arg!='xyz'[k] or arg not in domains:raise generator.AnalysisError('invalid art axis binding')
                a,b=domains[arg];used.add(arg)
            else:a=b=int(arg)
            if not -256<=a<=b<=256:raise generator.AnalysisError('art coordinate out of domain')
            low[k]=min(low[k],a);high[k]=max(high[k],b);box.append(b-a+1)
        if used!=set(domains):raise generator.AnalysisError('unused art loop variable')
        count+=math.prod(box)
        if count>generator.MAX_OPERATIONS:raise generator.AnalysisError('art operation budget exceeded')
    if count==0:raise generator.AnalysisError('empty art source')
    bounds=generator.Bounds(*(generator.Interval(a,b) for a,b in zip(low,high)))
    return generator.Profile(sid,bounds,bounds,count,count,0,{sid},f'{generator.PACK_SOURCE}; exact literal authored voxel proof sha256={hashlib.sha256(data).hexdigest()}; one native pre-write read per forced call')
