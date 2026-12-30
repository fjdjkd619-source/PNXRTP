#!/usr/bin/env python3
"""Separate rare cold-steppe route for the guarded deluxe Crown.
Keeps original snowy birch route unchanged; no global distribution changes.
"""
import argparse,json,hashlib,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
BASE='8318d9cd119e247443e89be98fd1862e4a182e948e2e3859147a5964688f42a1'
FEATURE='FANTASY_BOREAL_CROWN_STEPPE'
BIOME='biomes/land/dry/cold_semi_arid/cold_steppe.yml'
NEW='features/fantasy/boreal_crown_steppe.yml'
def compose(source,output,manifest):
    assert tree(source)==(BASE,1591) and not output.exists() and not manifest.exists()
    shutil.copytree(source,output)
    original=source/'features/fantasy/snow_labyrinths.yml'
    s=original.read_text().replace('FANTASY_SNOW_LABYRINTHS',FEATURE).replace('width: 1408','width: 2176').replace('padding: 128','padding: 256').replace('salt: 51117','salt: 56891')
    assert all(v in s for v in ('width: 2176','padding: 256','salt: 56891','fantasy_snow_labyrinth'))
    (output/NEW).write_text(s)
    p=output/BIOME;original=p.read_text();line='    - FANTASY_RUINED_WATCHTOWERS\n'
    assert original.count(line)==1 and FEATURE not in original
    p.write_text(original.replace(line,line+'    - '+FEATURE+'\n'))
    digest,n=tree(output);assert n==1592
    assert (source/'features/fantasy/snow_labyrinths.yml').read_bytes()==(output/'features/fantasy/snow_labyrinths.yml').read_bytes()
    result={'scope':'separate rare cold-steppe feature; original snowy birch route untouched; same structure root counted once','base':BASE,'candidate':digest,'candidate_files':n,'new_feature':NEW,'changed_biome':BIOME,'feature_id':FEATURE,'feature_sha256':hashlib.sha256((output/NEW).read_bytes()).hexdigest()}
    manifest.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','manifest'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.manifest)
