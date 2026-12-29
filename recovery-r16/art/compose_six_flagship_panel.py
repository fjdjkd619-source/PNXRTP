#!/usr/bin/env python3
"""Merge the separately proved Everbloom guard into exact five-flagship panel."""
from pathlib import Path
import argparse,hashlib,json,shutil
from biomes.biome_art_recipe import tree
BASE='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8'
FIVE='32cb3de524c400cd15ba85e5ff7e62373e751eb138630d1c4c99d45a9032f42a'
EVER='a13354b818a23f7d863935a03d1cf642983cc21adbe18b9dec10786f5028e698'
FILES=('features/fantasy/canopy_walks.yml','structures/fantasy/fantasy_canopy_walk.tesf')
def compose(base,five,ever,out,proof):
    assert tree(base)==(BASE,1591) and tree(five)==(FIVE,1594) and tree(ever)==(EVER,1591)
    assert not out.exists() and not proof.exists()
    paths={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
    assert paths=={p.relative_to(ever).as_posix() for p in ever.rglob('*') if p.is_file()}
    delta=sorted(p for p in paths if (base/p).read_bytes()!=(ever/p).read_bytes())
    assert delta==list(FILES)
    assert all((base/p).read_bytes()==(five/p).read_bytes() for p in FILES),'overlapping changes'
    shutil.copytree(five,out);proof.mkdir()
    for p in FILES:shutil.copy2(ever/p,out/p)
    candidate,n=tree(out);assert n==1594
    result={'scope':'separate six guarded flagship candidate; no production activation','base':BASE,'five':FIVE,'everbloom':EVER,'candidate':candidate,'files':n,'exact_delta_from_five':delta,'sha256':{p:hashlib.sha256((out/p).read_bytes()).hexdigest() for p in delta}}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','five','ever','out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.base,a.five,a.ever,a.out,a.proof)
