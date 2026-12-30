#!/usr/bin/env python3
"""Fresh exact thirteen-flagship native route + bounds witness; private diagnostic only."""
import argparse,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
PACK='99d4e066b8d0bfe28f3083c506244297da51b809200a9105fedf6523694d495a'
CATALOG='2ffd80660baf06aeec12e986aec97537de7c61397acc93bf72b3cdc542a1a411'
CORE='5132d5dc0943216fc94325b3bf84b8c61657c85465b520c5a6987af2e92ddf45'
ADAPTER='7c7651344e64a5a596a1f09430caf6df57923ddb68a57f6048924c354ddac5f1'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('pack','catalog','core','adapter','jdk','twelve_routes','twelve_bounds','output'):p.add_argument(n,type=Path)
    a=p.parse_args();pack,catalog,core,adapter,jdk,ten,bounds,out=[getattr(a,n).resolve() for n in ('pack','catalog','core','adapter','jdk','twelve_routes','twelve_bounds','output')]
    assert tree(pack)==(PACK,1596) and sha(catalog)==CATALOG and sha(core)==CORE and sha(adapter)==ADAPTER
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)))
    w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
    with zipfile.ZipFile(adapter) as z:
        names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
        for n in names:
            assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
    generated=out/'OrigenBoundsCatalog.java';shutil.copy2(catalog,generated)
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(generated),str(VALID/'NativeTidalTerrain.java'),str(HERE/'NaturalArchitectureRouteWitness.java'),str(HERE/'TenFlagshipPanelWitness.java'),str(HERE/'TenFlagshipBoundsWitness.java')],check=True)
    for cls,args,expected in [('TenFlagshipPanelWitness',['thirteen',out/'routes.tsv'],'TEN_FLAGSHIP_PANEL_LOAD_PASS'),('TenFlagshipBoundsWitness',[out/'bounds-native.tsv','--thirteen'],'TEN_PANEL_BOUNDS_COMPLETE')]:
        log=out/(cls+'.log')
        with log.open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx3g','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.'+cls,*map(str,args)],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
        content=log.read_text(errors='replace');assert expected in content and 'Failed to place block at location' not in content and 'Failed to generate structure at' not in content
    old=ten.read_text().splitlines();new=(out/'routes.tsv').read_text().splitlines();assert len(old)==len(new)==3666
    changes=[(a,b) for a,b in zip(old,new) if a!=b];assert len(changes)==1
    a,b=changes[0];assert a.startswith('FANTASY_WHISPERING_PLAINS\tstructures\t') and b==a+',FANTASY_PRISM_ENGINES',"unexpected native route change"
    previous=bounds.read_text().splitlines();current=(out/'bounds-native.tsv').read_text().splitlines()
    assert len(previous)==13 and len(current)==14
    # Runtime proof source notes can change with the combined catalog hash;
    # all previously witnessed physical blocks, counts and bounds stay exact.
    assert previous==current[:13],"prior twelve native results changed"
    print('THIRTEEN PANEL exact thirteen native natural sites, 3665/3666 native route rows unchanged, one rare plains route appended and twelve prior physical hashes identical; not full scheduler/client acceptance')
if __name__=='__main__':main()
