"""Extend exact ten-flagship private panel by the independently guarded Astral Rift.
No merge conflict, route replacement or activation. Preserve the previous ten
exact roots, source hashes and all unrelated files.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
from compose_ten_flagship_panel import files
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
TEN='a35ef03043504bc7c9e9383fb4b08074feab5ad1efd0c853d9b4529533362891'
ASTRAL='f7694b86072267242acfc5267d7f4e7b58fb547e35f9ff7fa1ac3a346e922146'
PATHS={'features/fantasy/astral_gates.yml','structures/fantasy/fantasy_astral_gate.tesf'}
def compose(base,ten,astral,out,proof):
    assert tree(base)==(BASE,1591) and tree(ten)==(TEN,1596) and tree(astral)==(ASTRAL,1591)
    assert not out.exists() and not proof.exists()
    b,t,a=files(base),files(ten),files(astral)
    assert b.keys()==a.keys() and b.keys()<=t.keys()
    assert {p for p in b if b[p]!=a[p]}==PATHS and all(t[p]==b[p] for p in PATHS)
    shutil.copytree(ten,out);proof.mkdir()
    for p in PATHS:(out/p).write_bytes(a[p])
    new=files(out);assert new.keys()==t.keys() and {p for p in t if new[p]!=t[p]}==PATHS
    r={'scope':'separate eleven guarded roots, not active','base':BASE,'ten':TEN,'astral':ASTRAL,'candidate':tree(out)[0],'files':len(new),'exact_deltas':sorted(PATHS),'changed_sha256':{p:hashlib.sha256(new[p]).hexdigest() for p in sorted(PATHS)}}
    (proof/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','ten','astral','out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,a.ten,a.astral,a.out,a.proof)
