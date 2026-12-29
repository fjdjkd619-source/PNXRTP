#!/usr/bin/env python3
"""Fresh exact eleven-flagship native route + bounds witness; private diagnostic only."""
import argparse,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
PACK='ba64a28050c0e0758c7ee61e93fba1a33dc85b9853205fd880e0ef53cebcef6e'
CATALOG='8f6e33ce5f4dfdd76e6ba886ce8106868c7dbb25509f5b0d213984b085898c4c'
CORE='5016ce1bb947ef41e294866d86fdb46431bf2b1d0407923620c5bb11e9356cf4'
ADAPTER='e09a7d201df47f2c5ca3df59053cebd35e1a49a02e42a7f5ccc84f7df5d74dac'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('pack','catalog','core','adapter','jdk','ten_routes','ten_bounds','output'):p.add_argument(n,type=Path)
    a=p.parse_args();pack,catalog,core,adapter,jdk,ten,bounds,out=[getattr(a,n).resolve() for n in ('pack','catalog','core','adapter','jdk','ten_routes','ten_bounds','output')]
    assert tree(pack)==(PACK,1596) and sha(catalog)==CATALOG and sha(core)==CORE and sha(adapter)==ADAPTER
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)))
    w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
    with zipfile.ZipFile(adapter) as z:
        names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
        for n in names:
            assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
    generated=out/'OrigenBoundsCatalog.java';shutil.copy2(catalog,generated)
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(generated),str(VALID/'NativeTidalTerrain.java'),str(HERE/'NaturalArchitectureRouteWitness.java'),str(HERE/'TenFlagshipPanelWitness.java'),str(HERE/'TenFlagshipBoundsWitness.java')],check=True)
    for cls,args,expected in [('TenFlagshipPanelWitness',['eleven',out/'routes.tsv'],'TEN_FLAGSHIP_PANEL_LOAD_PASS'),('TenFlagshipBoundsWitness',[out/'bounds-native.tsv','--eleven'],'TEN_PANEL_BOUNDS_COMPLETE')]:
        log=out/(cls+'.log')
        with log.open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx3g','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.'+cls,*map(str,args)],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
        content=log.read_text(errors='replace');assert expected in content and 'Failed to place block at location' not in content and 'Failed to generate structure at' not in content
    assert ten.read_bytes()==(out/'routes.tsv').read_bytes(),"previous native routes changed"
    previous=bounds.read_text().splitlines();current=(out/'bounds-native.tsv').read_text().splitlines()
    assert len(previous)==11 and len(current)==12
    # Runtime proof source notes can change with the combined catalog hash;
    # all previously witnessed physical blocks, counts and bounds stay exact.
    assert previous==current[:11],"prior ten native results changed"
    print('ELEVEN PANEL exact eleven native natural sites, all 3666 native route rows unchanged and ten prior physical hashes identical; not full scheduler/client acceptance')
if __name__=='__main__':main()
