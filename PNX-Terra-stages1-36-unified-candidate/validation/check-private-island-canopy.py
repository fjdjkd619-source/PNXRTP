#!/usr/bin/env python3
"""Exercise the actual old/repaired medium-island spruce crown body in two compiled Terra scripts.
The original tree noise threshold may not fire at a chosen seed, so isolate only the crown loop
at the same explicitly eligible origin. Then compare full unchanged island paths separately.
Private program bytes are neither emitted nor redistributed.
"""
import argparse,csv,hashlib,json,shutil,subprocess,tempfile,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def body(raw):
 start=raw.index(b'for (num h = 4; h <= 12; h = h + 1) {')
 depth=0
 for i in range(raw.index(b'{',start),len(raw)):
  if raw[i]==123:depth+=1
  if raw[i]==125:
   depth-=1
   if depth==0:return b'num x = 0; num y = 0; num z = 0;\n'+raw[start:i+1]+b'\n'
 raise ValueError('unterminated crown')
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ['pack','original','corrected','core','adapter','output']:ap.add_argument('--'+name,required=True,type=Path)
 a=ap.parse_args();a.output=a.output.resolve();a.output.mkdir(exist_ok=False)
 original=a.original.read_bytes();fixed=a.corrected.read_bytes();old=b'block(x+dx,y+h,z,"minecraft:spruce_leaves",true);';new=old.replace(b',z,',b',z+dz,')
 if sha(original)!='69b7ee74c7e39c32a6e85aee882f0f5f531f091504de99b49a4c44632da16d62' or original.count(old)!=2 or fixed!=original.replace(old,new):raise ValueError('wrong/review required source pair')
 ids=['fantasy_floating_island','fantasy_elder_tree'];ctx={'sourceSha256':sha(original),'fixedSha256':sha(fixed),'coreSha256':sha(a.core.read_bytes()),'adapterSha256':sha(a.adapter.read_bytes()),'scope':'real compiled extracted crown on synthetic flat world at selected height; not naturally observed tree density, visual quality or full pack acceptance','seeds':{}}
 with tempfile.TemporaryDirectory(prefix='r16-private-spruce-') as tmp:
  work=Path(tmp);pack=work/'terra/packs/OVERWORLD';shutil.copytree(a.pack,pack)
  for id,src in zip(ids,[original,fixed]):(pack/'structures/fantasy'/(id+'.tesf')).write_bytes(body(src))
  with zipfile.ZipFile(a.adapter) as jar:
   for name in jar.namelist():
    if name.startswith('addons/') and name.endswith('.jar'):
     if Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError(name)
     dest=work/'terra'/name;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(jar.read(name))
  classes=work/'classes';classes.mkdir();cp=str(a.core.resolve())+':'+str(a.adapter.resolve())
  subprocess.run(['javac','-proc:none','-d',str(classes),'-cp',cp,str(HERE/'ExactGeometryProbe.java')],check=True)
  idfile=work/'roots.txt';idfile.write_text('\n'.join(ids)+'\n')
  for seed in [20261227,20261228]:
   table=a.output/f'{seed}.tsv';log=a.output/f'{seed}.log'
   with log.open('wb') as l:subprocess.run(['java','-Xmx840m','-XX:ActiveProcessorCount=1','-cp',str(classes)+':'+cp,'org.powernukkitx.terra.ExactGeometryProbe',str(seed),str(idfile),str(table),'256'],cwd=work,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=140)
   with table.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
   if [r['id'] for r in rows]!=ids or any(r['script_result']!='true' or r['recording_error']!='none' for r in rows):raise AssertionError('incomplete executions')
   x,y=rows
   if not (x['writes']==y['writes'] and int(x['sizeZ'])==1 and int(y['sizeX'])==int(y['sizeZ'])>1 and x['sizeX']==y['sizeX'] and x['sizeY']==y['sizeY'] and int(y['occupied_nonair'])>int(x['occupied_nonair'])):raise AssertionError('no collapse/repair witness')
   ctx['seeds'][str(seed)]={k:{f:int(r[f]) for f in ('writes','occupied_nonair','sizeX','sizeY','sizeZ')} for k,r in zip(('before','corrected'),rows)}
 (a.output/'report.json').write_text(json.dumps(ctx,indent=2)+'\n');print(json.dumps(ctx['seeds']))
if __name__=='__main__':main()
