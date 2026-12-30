#!/usr/bin/env python3
"""Fresh exact twelve-flagship native route + bounds witness; private diagnostic only."""
import argparse,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
PACK='a46176e78e7475d4bed50d717c657580b265bdf92539cb29b94cd4405aa02f2e'
CATALOG='0d051762cb0370a0bbc176355ab203a9aabb42b300b709aeb3393380e16a35ae'
CORE='d1f69620bad01dc25380505b0f50a7ed8c007354baa7f51533293678737dafe2'
ADAPTER='905ac95ad0e26c1f78bb6a2c6436f6c1d565844333f630ef4f319045e5a6be70'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('pack','catalog','core','adapter','jdk','eleven_routes','eleven_bounds','output'):p.add_argument(n,type=Path)
    a=p.parse_args();pack,catalog,core,adapter,jdk,ten,bounds,out=[getattr(a,n).resolve() for n in ('pack','catalog','core','adapter','jdk','eleven_routes','eleven_bounds','output')]
    assert tree(pack)==(PACK,1596) and sha(catalog)==CATALOG and sha(core)==CORE and sha(adapter)==ADAPTER
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)))
    w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
    with zipfile.ZipFile(adapter) as z:
        names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
        for n in names:
            assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
    generated=out/'OrigenBoundsCatalog.java';shutil.copy2(catalog,generated)
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(generated),str(VALID/'NativeTidalTerrain.java'),str(HERE/'NaturalArchitectureRouteWitness.java'),str(HERE/'TenFlagshipPanelWitness.java'),str(HERE/'TenFlagshipBoundsWitness.java')],check=True)
    for cls,args,expected in [('TenFlagshipPanelWitness',['twelve',out/'routes.tsv'],'TEN_FLAGSHIP_PANEL_LOAD_PASS'),('TenFlagshipBoundsWitness',[out/'bounds-native.tsv','--twelve'],'TEN_PANEL_BOUNDS_COMPLETE')]:
        log=out/(cls+'.log')
        with log.open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx3g','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.'+cls,*map(str,args)],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
        content=log.read_text(errors='replace');assert expected in content and 'Failed to place block at location' not in content and 'Failed to generate structure at' not in content
    assert ten.read_bytes()==(out/'routes.tsv').read_bytes(),"previous native routes changed"
    previous=bounds.read_text().splitlines();current=(out/'bounds-native.tsv').read_text().splitlines()
    assert len(previous)==12 and len(current)==13
    # Runtime proof source notes can change with the combined catalog hash;
    # all previously witnessed physical blocks, counts and bounds stay exact.
    assert previous==current[:12],"prior eleven native results changed"
    print('TWELVE PANEL exact twelve native natural sites, all 3666 native route rows unchanged and eleven prior physical hashes identical; not full scheduler/client acceptance')
if __name__=='__main__':main()
