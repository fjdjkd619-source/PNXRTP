#!/usr/bin/env python3
"""Actual compiled natural TESF geometry, fresh recorder, not Minecraft server."""
import argparse,hashlib,subprocess,shutil,zipfile,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
VALID=HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/validation'
def main():
 p=argparse.ArgumentParser()
 for n in ('pack','core','adapter','jdk','output'):p.add_argument(n,type=Path)
 p.add_argument('--seed',type=int,default=20261227);p.add_argument('--ids',nargs='+',default=['fantasy_floating_island','fantasy_floating_island_giant','fantasy_floating_island_small','fantasy_elder_tree']);a=p.parse_args()
 pack,core,adapter,jdk,out=[getattr(a,n).resolve() for n in ('pack','core','adapter','jdk','output')]
 out.mkdir();cl=out/'classes';cl.mkdir();cp=os.pathsep.join(map(str,(core,adapter)));w=out/'fixture';(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD')
 with zipfile.ZipFile(adapter) as z:
  names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
  for n in names:
   assert '..' not in Path(n).parts and not Path(n).is_absolute();dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
 subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=2','-proc:none','-d',str(cl),'-cp',cp,str(VALID/'ExactGeometryProbe.java'),str(HERE/'NaturalArtWitness.java')],check=True)
 with (out/'native.log').open('wb') as l:subprocess.run([str(jdk/'bin/java'),'-XX:ActiveProcessorCount=2','-Xmx2500m','-XX:+UseG1GC','-cp',str(cl)+os.pathsep+cp,'org.powernukkitx.terra.NaturalArtWitness',str(out),str(a.seed),*a.ids],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=600)
 log=(out/'native.log').read_text(errors='replace');assert 'Failed to place block at location' not in log and 'Failed to generate structure at' not in log;print((out/'natural.tsv').read_text())
if __name__=='__main__':main()
