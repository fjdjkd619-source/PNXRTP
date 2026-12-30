"""Generate bounded *negative-only* samples of exact mandatory native TESF guards.
No candidate is admitted by sampling, and no existing full guard is modified.
"""
import argparse, csv, hashlib, re, zipfile
from pathlib import Path
from collections import Counter

LOOP = re.compile(r'for\(num ([xyz])=(-?\d+);\1<=(-?\d+);\1=\1\+1\)\{')
SUPPORT = re.compile(r'material=getBlock\(([^,]+),([^,]+),([^,)]+)\);allowed=false;((?:if\(material=="minecraft:[a-z0-9_]+"\)allowed=true;)+)if\(!allowed\)fail;')
AIR = re.compile(r'if\(getBlock\(([^,]+),([^,]+),([^,)]+)\)!="minecraft:air"\)fail;')
MATERIAL = re.compile(r'if\(material=="(minecraft:[a-z0-9_]+)"\)allowed=true;')

def line_guard(line):
    loops = {}
    while m := LOOP.match(line):
        axis, lo, hi = m.groups()
        lo, hi = int(lo), int(hi)
        if axis in loops or not -256 <= lo <= hi <= 256:
            raise ValueError('unsupported loop domain')
        loops[axis] = (lo, hi)
        line = line[m.end():]
    if not line.endswith('}' * len(loops)):
        raise ValueError('not a standalone conjunction')
    if loops:
        line = line[:-len(loops)]
    if m := SUPPORT.fullmatch(line):
        material = tuple(sorted(set(MATERIAL.findall(m[4]))))
        kind = 'allowed-set'
    elif m := AIR.fullmatch(line):
        material = ('minecraft:air',)
        kind = 'clearance'
    else:
        raise ValueError('unsupported mandatory guard')
    xyz = []
    for arg in m.groups()[:3]:
        if arg in loops:
            xyz.append(loops[arg])
        elif re.fullmatch(r'-?\d+', arg) and -256 <= int(arg) <= 256:
            xyz.append((int(arg), int(arg)))
        else:
            raise ValueError('unsupported coordinate')
    return kind, tuple(xyz), material

def root_samples(raw):
    lines = raw.decode('utf-8').splitlines()
    if lines[:3] != ['// R16 initial test alias, not production admission.',
                     '// Full exact preflight: all checks precede any physical or actor write.',
                     'str material="minecraft:air";bool allowed=false;']:
        raise ValueError('unrecognized guard prologue')
    guards = {'allowed-set': [], 'clearance': []}
    for line in lines[3:]:
        if 'block(' in line:
            break
        k, xyz, mats = line_guard(line)
        guards[k].append((xyz, mats))
    else:
        raise ValueError('no write phase')
    result = set()
    for kind, group in guards.items():
        if not group:
            raise ValueError('missing mandatory guard family')
        # Deterministic equal strata in original source order. Eight lines,
        # up to three positions each, maximum 48 reads per candidate.
        count = min(8, len(group))
        picks = [0] if count == 1 else [i*(len(group)-1)//(count-1) for i in range(count)]
        for idx in picks:
            xyz, mats = group[idx]
            for corner in (0, 1, 2):
                point = tuple(lo if corner==0 else (lo+hi)//2 if corner==1 else hi for lo,hi in xyz)
                result.add((kind, *point, ','.join(mats)))
    assert 0 < len(result) <= 48
    return sorted(result), Counter({k:len(v) for k,v in guards.items()})

def main():
    p=argparse.ArgumentParser()
    p.add_argument('pack',type=Path);p.add_argument('routes',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    roots=[r[0] for r in csv.reader(a.routes.open(),delimiter='\t') if len(r)==6 and r[2]=='dry_natural']
    assert len(roots)==len(set(roots))==58
    stats=Counter()
    with zipfile.ZipFile(a.pack) as z, a.output.open('x') as out:
        print('root\tsha256\tkind\tdx\tdy\tdz\tallowed',file=out)
        for sid in sorted(roots):
            raw=z.read('structures/fantasy/'+sid+'.tesf'); samples, counts=root_samples(raw);stats.update(counts)
            sha=hashlib.sha256(raw).hexdigest()
            for row in samples:print(sid,sha,*row,sep='\t',file=out)
            stats['sample_rows']+=len(samples)
    print('EXACT_NEGATIVE_SAMPLE_PROPOSAL',len(roots),dict(stats),'max48 per origin; full guard required; no native/site acceptance')

if __name__=='__main__':main()
