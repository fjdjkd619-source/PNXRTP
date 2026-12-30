#!/usr/bin/env python3
"""Merge only the exact 3-cell trial variant into guarded northern candidate.
The existing guard preflight and all native feature routes remain unchanged.
"""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
ROOT='fantasy_ashen_sky_observatory'
SCRIPT='structures/fantasy/'+ROOT+'.tesf'
ORIGINAL='2d28aff2f1ab8746f1753ea4b4f5ccbdb210954d160a7a0e944a4a5a69bfce66'
NORTHERN='cfe16a4ce931921204ddd30330ebd1b87cef538ec2609f4761a091dbf528f236'
TRIAL='8c910dc51b08ae1148e793b2a202eba372e0f88697b935377ab6b55a2d913d98'
def read_cells(proof):
    with gzip.open(proof/(ROOT+'.tsv.gz'),'rt') as f:
        return {tuple(map(int,parts[:3])):parts[3] for parts in (l.rstrip('\n').split('\t') for l in f)}
def compose(original,northern,trial,original_proof,trial_proof,output,proof):
    assert tree(original)==(ORIGINAL,1591) and tree(northern)==(NORTHERN,1592) and tree(trial)==(TRIAL,1591)
    assert not output.exists() and not proof.exists()
    a,b=read_cells(original_proof),read_cells(trial_proof)
    assert a.keys()==b.keys()
    delta={p:(a[p],b[p]) for p in a if a[p]!=b[p]}
    assert delta=={(20,-8,-10):('minecraft:mob_spawner','minecraft:air'),(16,-8,-16):('minecraft:air','minecraft:trial_spawner'),(22,-8,-18):('minecraft:air','minecraft:vault')}
    # Exact same explicit coordinate set and every changed cell is above a
    # solid authored floor. The below-foot set and all preflight bounds stay identical.
    assert all(a[(x,y-1,z)]!='minecraft:air' for x,y,z in delta)
    original_bytes=(original/SCRIPT).read_bytes();guarded=(northern/SCRIPT).read_bytes()
    assert guarded.endswith(original_bytes)
    prefix=guarded[:-len(original_bytes)];assert len(prefix)>0
    shutil.copytree(northern,output);proof.mkdir()
    new=prefix+(trial/SCRIPT).read_bytes();(output/SCRIPT).write_bytes(new)
    digest,n=tree(output);assert n==1592
    result={'base':NORTHERN,'candidate':digest,'candidate_files':n,'scope':'separate guarded northern trial variant; same structure, only 3 interior cells changed','changed_cells':[list(p) for p in sorted(delta)],'guard_prefix_sha256':hashlib.sha256(prefix).hexdigest(),'script_sha256':hashlib.sha256(new).hexdigest()}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('original','northern','trial','original_proof','trial_proof','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.original,a.northern,a.trial,a.original_proof,a.trial_proof,a.output,a.proof)
