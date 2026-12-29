#!/usr/bin/env python3
"""Build a guarded *site-specific diagnostic* from exact Echo draft and native plan.

Not a general production locator: every exterior read is pinned to an actual
previously sampled site. The original 332939 authored writes are preserved.
The exact proposed path is allowed only after all guards succeed.
"""
import argparse, csv, gzip, hashlib, json, shutil
from pathlib import Path
from biomes.biome_art_recipe import tree

BASE='a05edbbfa1f37b27dc046d89a39cbb58ebc338a03196823b0f7af3280a6b3bef'
ROOT='fantasy_echo_labyrinth'
def rows(path,seed):
    with path.open(newline='') as f:
        return [r for r in csv.DictReader(f,delimiter='\t') if int(r['seed'])==seed and r['quarter']=='0']
def pos(row):return tuple(int(row[n]) for n in ('relX','relY','relZ'))
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ('source','original_proof','plan','guards','output','proof'):
        parser.add_argument(n,type=Path)
    parser.add_argument('seed',type=int);parser.add_argument('--abyss',action='store_true')
    a=parser.parse_args()
    base_sha='9c1ebb8de97ab8dc91c3355fb8ecf84dd4981f0673f71e62db1007a2b9f6ebc0' if a.abyss else BASE
    base_cells=449699 if a.abyss else 332939
    if tree(a.source)!=(base_sha,1591):raise ValueError('exact separate Echo source required')
    assert not a.output.exists() and not a.proof.exists()
    route_rows=rows(a.plan,a.seed);guard_rows=rows(a.guards,a.seed)
    assert route_rows and guard_rows
    route=[pos(r) for r in route_rows if r['role']=='route']
    carve={pos(r) for r in route_rows if r['role']=='carve'}
    guard={pos(r):r['material'] for r in guard_rows}
    assert len(guard)==len(guard_rows) and route[0]==(0,1,-59)
    assert carve<=guard.keys() and all(guard[g]!='minecraft:air' for g in carve)
    # The original gate floor is at z=-59 but the earlier geometry left its
    # entrance headroom unwritten. Add it explicitly to match the planner.
    gate={(x,y,-59) for x in range(-3,4) for y in range(1,6)}
    extra=gate|carve
    with gzip.open(a.original_proof/f'{ROOT}.tsv.gz','rt') as f:
        base={(int(x),int(y),int(z)):m for x,y,z,m in (l.rstrip('\n').split('\t') for l in f)}
    assert len(base)==base_cells and not extra&base.keys()
    assert len(gate)==35 and not gate&carve
    shutil.copytree(a.source,a.output);a.proof.mkdir()
    script=a.output/'structures/fantasy'/f'{ROOT}.tesf'
    original=script.read_bytes()
    assert hashlib.sha256(original).hexdigest()==('3aa9eb992779e1bccc1ef46cce8fa479e7bd1cf57034e2ac003f089e9e8d1b1c' if a.abyss else 'a8a6917918d2881c75e496b1974c4bc9ebfd2213f4e792f814775932c647bc00')
    lines=['// Isolated exact-site diagnostic. NOT for active production packs.']
    import re
    for (x,y,z),material in sorted(guard.items()):
        assert re.fullmatch(r'minecraft:[a-z0-9_]+',material)
        lines.append(f'if(getBlock({x},{y},{z})!="{material}")fail;')
    end=[f'block({x},{y},{z},"minecraft:air",true);' for x,y,z in sorted(extra)]
    script.write_bytes(('\n'.join(lines)+'\n').encode()+original+('\n'.join(end)+'\n').encode())
    with gzip.open(a.proof/f'{ROOT}.tsv.gz','wt') as f:
        for (x,y,z),m in sorted(base.items()|{p:'minecraft:air' for p in extra}.items()):
            f.write(f'{x}\t{y}\t{z}\t{m}\n')
    goal_data=json.loads((a.original_proof/'manifest.json').read_text())['structures'][ROOT]['goals']
    goal_data.append(['natural dry cave pocket',*route[-1]])
    (a.proof/'goals.tsv').write_text(''.join('\t'.join(map(str,g))+'\n' for g in goal_data))
    (a.proof/'guards.tsv').write_text(''.join('\t'.join(map(str,(*p,m)))+'\n' for p,m in sorted(guard.items())))
    (a.proof/'extra.tsv').write_text(''.join('\t'.join(map(str,(*p,'gate' if p in gate else 'carve')))+'\n' for p in sorted(extra)))
    (a.proof/'site.tsv').write_text('\t'.join(route_rows[0][n] for n in ('seed','x','y','z'))+'\n')
    (a.proof/'route.tsv').write_text(''.join('\t'.join(map(str,p))+'\n' for p in route))
    candidate,count=tree(a.output)
    result={'scope':'separate diagnostic exact site only, not production','seed':a.seed,'site':[int(route_rows[0][n]) for n in ('x','y','z')],
            'base':base_sha,'candidate':candidate,'files':count,'guard_reads':len(guard),'base_cells':len(base),
            'gate_clearance':len(gate),'excavation':len(carve),'explicit_cells':len(base)+len(extra),'route_steps':len(route),
            'script_sha256':hashlib.sha256(script.read_bytes()).hexdigest()}
    (a.proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':main()
