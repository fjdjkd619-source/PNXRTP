"""Combine independently guarded flagship candidates against the same exact Study11.
Only one known cold-steppe route conflict is merged, by preserving native list order
and appending both exact feature IDs. All selected TESF bytes stay unchanged.
Private candidate; not an active pack replacement or artistic acceptance claim."""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
INPUTS={
 'six':('9c3014450feafa6542a543b8241efdf652d203caae75bc4ff6408c6a8b3f28e2',1594),
 'storm':('436f6aff7a86402db929f4b5622fdbedca3cc5e584f5fbde603eefb03b7aec23',1592),
 'boreal':('1002554018ac8af0df48d8f58eeb7304a068cef5afb020a32f12e7321e41ba42',1592),
 'dragon':('711c25fe355880dfbda347c285dc0751b8a0ae5f6078c55c99b9a8b4008cafa9',1591),
 'chrono':('7c9a1f7fdff7cd8bec789cc3b540343b3dde996fbd71b51d7f3089096d01c5b9',1591),
}
COLD='biomes/land/dry/cold_semi_arid/cold_steppe.yml'
ANCHOR=b'    - FANTASY_RUINED_WATCHTOWERS\n'
STORM=b'    - FANTASY_STORMGLASS_NORTHERN_OBSERVATORIES\n'
BOREAL=b'    - FANTASY_BOREAL_CROWN_STEPPE\n'
def files(root):return {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
def compose(base,sources,out,proof):
    assert tree(base)==(BASE,1591) and not out.exists() and not proof.exists()
    baseline=files(base);new=dict(baseline);owners={};deltas={}
    for name,value in INPUTS.items():
        src=sources[name];assert tree(src)==value
        current=files(src);assert baseline.keys()<=current.keys(),'deletion not permitted'
        delta={p:v for p,v in current.items() if baseline.get(p)!=v}
        deltas[name]=sorted(delta)
        for p,v in delta.items():
            if p in owners:
                assert p==COLD and (owners[p],name)==('storm','boreal'),'unexpected overlap '+p
                original=baseline[p];assert original.count(ANCHOR)==1
                assert new[p]==original.replace(ANCHOR,ANCHOR+STORM) and v==original.replace(ANCHOR,ANCHOR+BOREAL)
                new[p]=original.replace(ANCHOR,ANCHOR+STORM+BOREAL);owners[p]='storm+boreal'
            else:new[p]=v;owners[p]=name
    assert len(owners)==25 and len(new)==1596
    shutil.copytree(base,out);proof.mkdir()
    for p in owners:
        dest=out/p;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(new[p])
    assert files(out)==new
    result={'scope':'separate ten guarded roots (six plus Stormglass, Boreal, Dragon Oath, Chronovault); not active',
        'base':BASE,'inputs':INPUTS,'candidate':tree(out)[0],'files':len(new),'exact_deltas':deltas,
        'merged_conflict':COLD,'file_sha256':{p:hashlib.sha256(new[p]).hexdigest() for p in sorted(owners)}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base',*INPUTS,'out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,{k:getattr(a,k) for k in INPUTS},a.out,a.proof)
