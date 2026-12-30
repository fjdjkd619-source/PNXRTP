#!/usr/bin/env python3
"""Ground truth: Core DimensionEnum inclusive top, actual adapter methods, executing real NOISE_3D output.
Uses only a privately copied pack rewritten into a constant-positive, no-carving test biome.
"""
import argparse,hashlib,json,shutil,subprocess,tempfile,zipfile
from pathlib import Path
import yaml
H=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('core','original','corrected','pack','out'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();d=a.out.resolve();d.mkdir(exist_ok=False)
 if sha(a.original)==sha(a.corrected):raise ValueError('identical candidate')
 report={'core':sha(a.core),'scope':'native exported heights and actual pinned generator/check in positive synthetic terrain; no production enablement, migration, or host claim','runs':{}}
 with tempfile.TemporaryDirectory(prefix='r16-native-height-') as tmp:
  tmp=Path(tmp);cl=tmp/'classes';cl.mkdir();subprocess.run(['javac','-proc:none','-d',str(cl),'-cp',str(a.core.resolve())+':'+str(a.original.resolve()),str(H/'ExactGeometryProbe.java'),str(H/'NativeHeightWitness.java')],check=True)
  for label,jar in [('original',a.original),('corrected',a.corrected)]:
   w=tmp/label;pack=w/'terra/packs/OVERWORLD';shutil.copytree(a.pack,pack)
   pfile=pack/'pack.yml';doc=yaml.safe_load(pfile.read_text());doc['biomes']={'type':'SINGLE','biome':'R16_POSITIVE_HEIGHT_TEST'};pfile.write_text(yaml.safe_dump(doc,sort_keys=False))
   # Start from one valid local concrete biome, retain its materials/config but force terrain density.
   unit=next(f for f in (pack/'biomes').rglob('*.yml') if (yaml.safe_load(f.read_text()) or {}).get('id')=='TEMPERATE_GRASSLAND')
   b=yaml.safe_load(unit.read_text());b['id']='R16_POSITIVE_HEIGHT_TEST';b['terrain']={'sampler':{'type':'CONSTANT','dimensions':3,'value':1},'sampler-2d':{'type':'CONSTANT','dimensions':2,'value':0}};b['carving']={'sampler':{'type':'CONSTANT','dimensions':3,'value':-1}}
   (pack/'biomes/r16_positive_height_test.yml').write_text(yaml.safe_dump(b,sort_keys=False));(pack/'structures/fantasy/fantasy_floating_island.tesf').write_text('if(check(0,0,0)=="LAND"){block(0,0,0,"minecraft:stone",true);}\n')
   with zipfile.ZipFile(jar) as z:
    for n in z.namelist():
     if n.startswith('addons/') and n.endswith('.jar'):
      if Path(n).is_absolute() or '..' in Path(n).parts:raise ValueError(n)
      f=w/'terra'/n;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(z.read(n))
   cp=str(cl)+':'+str(a.core.resolve())+':'+str(jar.resolve());l=d/(label+'.log')
   with l.open('wb') as o:subprocess.run(['java','-Xmx840m','-XX:ActiveProcessorCount=1','-cp',cp,'org.powernukkitx.terra.NativeHeightWitness',label],cwd=w,stdout=o,stderr=subprocess.STDOUT,check=True,timeout=140)
   lines=[l for l in l.read_text().splitlines() if l.startswith('NATIVE_HEIGHT_PASS ')]
   if len(lines)!=3:raise ValueError('incomplete dimension proofs')
   report['runs'][label]={'adapter':sha(jar),'nativeDimensionWitnesses':lines}
 (d/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
