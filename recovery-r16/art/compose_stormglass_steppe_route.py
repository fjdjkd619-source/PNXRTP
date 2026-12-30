#!/usr/bin/env python3
"""Separate rare northern astronomy-landmark route; no change to volcanic feature."""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
BASE='a5191aac007720cecfb2bb14434fdfdf3cae43fb3761792286726790022eaefc'
FEATURE='FANTASY_STORMGLASS_NORTHERN_OBSERVATORIES'
BIOME='biomes/land/dry/cold_semi_arid/cold_steppe.yml'
NEW='features/fantasy/stormglass_northern_observatories.yml'
OLD='features/fantasy/ashen_sky_observatories.yml'
def compose(source,output,proof):
    assert tree(source)==(BASE,1591) and not output.exists() and not proof.exists()
    shutil.copytree(source,output);proof.mkdir()
    content=(source/OLD).read_text()
    for a,b in [('FANTASY_ASHEN_SKY_OBSERVATORIES',FEATURE),('width: 1408','width: 1792'),('padding: 128','padding: 256'),('salt: 52613','salt: 56812')]:
        assert content.count(a)==1;content=content.replace(a,b)
    (output/NEW).write_text(content)
    p=output/BIOME;s=p.read_text();line='    - FANTASY_RUINED_WATCHTOWERS\n';assert s.count(line)==1
    p.write_text(s.replace(line,line+'    - '+FEATURE+'\n'))
    assert (source/OLD).read_bytes()==(output/OLD).read_bytes()
    delta=sorted(p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p.read_bytes()!=(output/p.relative_to(source)).read_bytes())
    assert delta==[BIOME]
    digest,n=tree(output);assert n==1592
    result={'base':BASE,'candidate':digest,'candidate_files':n,'scope':'separate rare COLD_STEPPE observatory placement experiment; same architecture, not a second structure','modified':delta,'new':[NEW],'feature':FEATURE}
    (proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof)
