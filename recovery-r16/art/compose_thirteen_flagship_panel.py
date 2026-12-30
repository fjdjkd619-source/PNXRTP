"""Private thirteen-flagship candidate with only the exact guarded Prism
Colossus, height-limited locator, and one rare plains route added.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
from compose_ten_flagship_panel import files
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
TWELVE='a46176e78e7475d4bed50d717c657580b265bdf92539cb29b94cd4405aa02f2e'
PRISM='ec4b2de341a1141c3ae5225938b22f4b324d9a0fd4d17e1c1ef83e7da13f7d6d'
PATHS={'features/fantasy/prism_engines.yml','structures/fantasy/fantasy_prism_engine.tesf','biomes/land/temperate/oceanic/fantasy/whispering_plains.yml'}
def compose(base,twelve,prism,out,proof):
    assert tree(base)==(BASE,1591) and tree(twelve)==(TWELVE,1596) and tree(prism)==(PRISM,1591)
    assert not out.exists() and not proof.exists()
    b,t,a=files(base),files(twelve),files(prism);assert b.keys()==a.keys() and b.keys()<=t.keys()
    assert {p for p in b if b[p]!=a[p]}==PATHS and all(t[p]==b[p] for p in PATHS)
    shutil.copytree(twelve,out);proof.mkdir()
    for p in PATHS:(out/p).write_bytes(a[p])
    new=files(out);assert new.keys()==t.keys() and {p for p in t if new[p]!=t[p]}==PATHS
    r={'scope':'separate thirteen guarded roots not active','base':BASE,'twelve':TWELVE,'prism':PRISM,'candidate':tree(out)[0],'files':len(new),'exact_deltas':sorted(PATHS),'changed_sha256':{p:hashlib.sha256(new[p]).hexdigest() for p in sorted(PATHS)}}
    (proof/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','twelve','prism','out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,a.twelve,a.prism,a.out,a.proof)
