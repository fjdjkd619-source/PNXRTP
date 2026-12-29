#!/usr/bin/env python3
"""Separate rare open-prairie route; original flowering forest route unchanged."""
import argparse,json,hashlib,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
BASE='7c9a1f7fdff7cd8bec789cc3b540343b3dde996fbd71b51d7f3089096d01c5b9'
FEATURE='FANTASY_CHRONOVAULT_PRAIRIE'
BIOME='biomes/land/continental/humid_continental/plain/sunflower_prairie.yml'
NEW='features/fantasy/chronovault_prairie.yml'
def compose(source,output,manifest):
    assert tree(source)==(BASE,1591) and not output.exists() and not manifest.exists()
    shutil.copytree(source,output)
    original=source/'features/fantasy/glasshouses.yml'
    s=original.read_text().replace('FANTASY_GLASSHOUSES',FEATURE).replace('width: 1408','width: 2176').replace('padding: 128','padding: 256').replace('salt: 48303','salt: 59217')
    assert all(v in s for v in ('width: 2176','padding: 256','salt: 59217','fantasy_glasshouse'))
    (output/NEW).write_text(s)
    p=output/BIOME;original=p.read_text();line='    - FANTASY_HAY_BARNS\n'
    assert original.count(line)==1 and FEATURE not in original
    p.write_text(original.replace(line,line+'    - '+FEATURE+'\n'))
    digest,n=tree(output);assert n==1592
    assert (source/'features/fantasy/glasshouses.yml').read_bytes()==(output/'features/fantasy/glasshouses.yml').read_bytes()
    result={'scope':'separate rare prairie feature; original flowering forest unchanged; same root counted once','base':BASE,'candidate':digest,'candidate_files':n,'new_feature':NEW,'changed_biome':BIOME,'feature_id':FEATURE,'feature_sha256':hashlib.sha256((output/NEW).read_bytes()).hexdigest()}
    manifest.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','manifest'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.manifest)
