"""Private twelve-flagship candidate, preserving exact previous eleven and adding generic Hollow Star guard only."""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
from compose_ten_flagship_panel import files
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
ELEVEN='ba64a28050c0e0758c7ee61e93fba1a33dc85b9853205fd880e0ef53cebcef6e'
HOLLOW='f864d7d22db39fa90014747666188980b730d0a4d8a3ac26442de360efc6896d'
PATHS={'features/fantasy/echo_labyrinths.yml','structures/fantasy/fantasy_echo_labyrinth.tesf'}
def compose(base,eleven,hollow,out,proof):
    assert tree(base)==(BASE,1591) and tree(eleven)==(ELEVEN,1596) and tree(hollow)==(HOLLOW,1591)
    assert not out.exists() and not proof.exists()
    b,t,a=files(base),files(eleven),files(hollow)
    assert b.keys()==a.keys() and b.keys()<=t.keys()
    assert {p for p in b if b[p]!=a[p]}==PATHS and all(t[p]==b[p] for p in PATHS)
    shutil.copytree(eleven,out);proof.mkdir()
    for p in PATHS:(out/p).write_bytes(a[p])
    new=files(out);assert new.keys()==t.keys() and {p for p in t if new[p]!=t[p]}==PATHS
    r={'scope':'separate twelve guarded roots, not active','base':BASE,'eleven':ELEVEN,'hollow':HOLLOW,'candidate':tree(out)[0],'files':len(new),'exact_deltas':sorted(PATHS),'changed_sha256':{p:hashlib.sha256(new[p]).hexdigest() for p in sorted(PATHS)}}
    (proof/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','eleven','hollow','out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,a.eleven,a.hollow,a.out,a.proof)
