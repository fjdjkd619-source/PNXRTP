#!/usr/bin/env python3
"""Fresh exact ten-flagship native route + bounds witness; private diagnostic only."""
import argparse,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
PACK='a35ef03043504bc7c9e9383fb4b08074feab5ad1efd0c853d9b4529533362891'
CATALOG='bce15e9e4007003816ae93c0450be8443ebea65ff8c6fa540656c3a3fc7f5b45'
CORE='2d11ef75ee1dbcec82b424edf864bfa6dc9950b136b0854cbd1bffde65c4b5fa'
ADAPTER='d442cf05cc1e6854d30a6fb1be6eb95168acd81f86de63e3f5cbe22398acee37'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('pack','catalog','core','adapter','jdk','six_routes','output'):p.add_argument(n,type=Path)
    a=p.parse_args();pack,catalog,core,adapter,jdk,six,out=[getattr(a,n).resolve() for n in ('pack','catalog','core','adapter','jdk','six_routes','output')]
    assert tree(pack)==(PACK,1596) and sha(catalog)==CATALOG and sha(core)==CORE and sha(adapter)==ADAPTER
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)))
    w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
    with zipfile.ZipFile(adapter) as z:
        names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
        for n in names:
            assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
    generated=out/'OrigenBoundsCatalog.java';shutil.copy2(catalog,generated)
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(generated),str(VALID/'NativeTidalTerrain.java'),str(HERE/'NaturalArchitectureRouteWitness.java'),str(HERE/'TenFlagshipPanelWitness.java'),str(HERE/'TenFlagshipBoundsWitness.java')],check=True)
    for cls,args,expected in [('TenFlagshipPanelWitness',['panel',out/'routes.tsv'],'TEN_FLAGSHIP_PANEL_LOAD_PASS'),('TenFlagshipBoundsWitness',[out/'bounds-native.tsv'],'TEN_PANEL_BOUNDS_COMPLETE')]:
        log=out/(cls+'.log')
        with log.open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx3g','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.'+cls,*map(str,args)],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
        content=log.read_text(errors='replace');assert expected in content and 'Failed to place block at location' not in content and 'Failed to generate structure at' not in content
    old=six.read_text().splitlines();new=(out/'routes.tsv').read_text().splitlines();assert len(old)==len(new)==3666
    diff=[(x,y) for x,y in zip(old,new) if x!=y]
    assert len(diff)==1 and diff[0][0].startswith('COLD_STEPPE\tstructures\t') and diff[0][1]==diff[0][0]+',FANTASY_STORMGLASS_NORTHERN_OBSERVATORIES,FANTASY_BOREAL_CROWN_STEPPE'
    print('TEN PANEL exact ten native natural sites, routes 3665 unchanged one known additive row; not full scheduler/client acceptance')
if __name__=='__main__':main()
