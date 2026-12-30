#!/usr/bin/env python3
"""Fresh native exact generated-catalog Astral Rift guard proof. Test-only detached terrain."""
import argparse,hashlib,os,shutil,subprocess,zipfile
from pathlib import Path
from biomes.biome_art_recipe import tree
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
PACK='f7694b86072267242acfc5267d7f4e7b58fb547e35f9ff7fa1ac3a346e922146'
CATALOG='eafe0bba0bb3b5f690f09b270aab32d2b70e8c0b992eaeceac485483fca38169'
CORE='5016ce1bb947ef41e294866d86fdb46431bf2b1d0407923620c5bb11e9356cf4'
ADAPTER='e09a7d201df47f2c5ca3df59053cebd35e1a49a02e42a7f5ccc84f7df5d74dac'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('pack','authored_proof','pier_proof','catalog','core','adapter','jdk','output'):p.add_argument(n,type=Path)
    a=p.parse_args()
    pack,proof,piers,catalog,core,adapter,jdk,out=[getattr(a,n).resolve() for n in ('pack','authored_proof','pier_proof','catalog','core','adapter','jdk','output')]
    assert tree(pack)==(PACK,1591) and sha(catalog)==CATALOG and sha(core)==CORE and sha(adapter)==ADAPTER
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
    log=java('StrictBorealPierWitness',[proof,piers,'--astral-sky'],out/'controlled.log')
    assert log.count('STRICT_ASTRAL_SKY_BEARING_PASS')==6 and log.count('STRICT_ASTRAL_SKY_BEARING_REFUSAL')==7
    for seed,x,z,q,positive in [(20261227,-11112,-10201,q,True) for q in range(4)]+[(20261228,-4141,4787,q,q in (0,3)) for q in range(4)]:
        tsv=out/f'{seed}-q{q}.tsv';java('RegisteredBorealPierSearch',[proof,piers,tsv,1,'--astral-sky',seed,x,z,q],out/f'{seed}-q{q}.log')
        rows=tsv.read_text().splitlines();assert len(rows)==2
        fields=rows[1].split('\t')
        if positive:assert fields[5]=='GUARD_AND_ROUTE_PASS' and fields[6:8]==['0','21'] and fields[-3]=='3' and fields[-1]=='235'
        else:assert fields[5]=='REFUSED' and fields[9]=='0'
        print(rows[1],flush=True)
if __name__=='__main__':main()
