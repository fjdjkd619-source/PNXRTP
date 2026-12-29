"""One additive route to the rare Whispering Plains: a huge titan temple
fits the broad, old settlement terrain better than high, steep peaks.
Do not change existing crystal highlands routes, distribution, or the guard.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
from biomes.biome_art_recipe import tree
BASE='c4a9bcfde0021b877d77006e05b654f8ba6cfb5c546adcddd33a0df5a0070417'
PATH='biomes/land/temperate/oceanic/fantasy/whispering_plains.yml'
def compose(src,out,proof):
    assert tree(src)==(BASE,1591) and not out.exists() and not proof.exists()
    shutil.copytree(src,out);proof.mkdir();p=out/PATH
    s=p.read_text();line='  - FANTASY_SUNDIAL_PLAZAS\n';assert s.count(line)==1 and 'FANTASY_PRISM_ENGINES' not in s
    p.write_text(s.replace(line,line+'  - FANTASY_PRISM_ENGINES\n',1))
    r={'scope':'separate rare plains additive route only','base':BASE,'candidate':tree(out)[0],'files':1591,'path':PATH,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()};(proof/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('src','out','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.src,a.out,a.proof)
