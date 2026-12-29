#!/usr/bin/env python3
"""Fresh native exact generated-catalog Boreal engineered candidate witnesses."""
import argparse,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
PACK='1002554018ac8af0df48d8f58eeb7304a068cef5afb020a32f12e7321e41ba42'
CATALOG='c0f341d9e8d8e56ac7fcb3110198006bd7464689bfc06eadfa3dbf112c9d7e20'
CORE='8d347ce8822f94e2e4ac8d0dbd1f492e08ba1222a3e17c9b73ed35108c83a1d2'
ADAPTER='a8fabda6da040abca36c89c31dd9e65d8cb7eb34c1e8ba35df55d5f426c370f7'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('pack','authored_proof','pier_proof','catalog','core','adapter','jdk','output'):p.add_argument(n,type=Path)
    a=p.parse_args()
    pack,proof,piers,catalog,core,adapter,jdk,out=[getattr(a,n).resolve() for n in ('pack','authored_proof','pier_proof','catalog','core','adapter','jdk','output')]
    assert tree(pack)==(PACK,1592) and sha(catalog)==CATALOG and sha(core)==CORE and sha(adapter)==ADAPTER
    assert not out.exists();out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)))
    w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
    with zipfile.ZipFile(adapter) as z:
        names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
        for n in names:
            assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
    generated=out/'OrigenBoundsCatalog.java';shutil.copy2(catalog,generated)
    subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(generated),str(VALID/'NativeTidalTerrain.java'),str(HERE/'NaturalArchitectureRouteWitness.java'),str(HERE/'RegisteredBorealPierSearch.java'),str(HERE/'StrictBorealPierWitness.java')],check=True)
    def java(cls,args,log):
        with log.open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx2500m','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.'+cls,*map(str,args)],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
        content=log.read_text(errors='replace');assert 'Failed to place block at location' not in content and 'Failed to generate structure at' not in content
        return content
    log=java('StrictBorealPierWitness',[proof,piers,'--deluxe','--engineered'],out/'controlled.log')
    assert log.count('STRICT_BOREAL_BEARING_PASS')==6 and log.count('STRICT_BOREAL_BEARING_REFUSAL')==7
    for seed,x,z,q in ((20261227,36525,-63173,0),(20261228,27243,-7245,0),(20261228,27243,-7245,1),(20261228,27243,-7245,2)):
        tsv=out/f'{seed}-q{q}.tsv';java('RegisteredBorealPierSearch',[proof,piers,tsv,1,'--deluxe-northern-engineered',seed,x,z,q],out/f'{seed}-q{q}.log')
        rows=tsv.read_text().splitlines();assert len(rows)==2
        fields=rows[1].split('\t');assert fields[5]=='GUARD_AND_ROUTE_PASS' and fields[6:8]==['0','26'] and fields[-3]=='3' and fields[-1]=='235'
        print(rows[1],flush=True)
if __name__=='__main__':main()
