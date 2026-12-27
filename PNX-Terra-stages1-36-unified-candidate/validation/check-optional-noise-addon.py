#!/usr/bin/env python3
"""Verify patched and unpatched check noise against the real sampler; never enables a new production addon."""
import argparse,hashlib,io,json,shutil,subprocess,tempfile,zipfile
from pathlib import Path
H=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('core','adapter','pack','corrected-check-addon','output'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();a.output=a.output.resolve();a.output.mkdir(exist_ok=False)
 cp=str(a.core.resolve())+':'+str(a.adapter.resolve())
 with tempfile.TemporaryDirectory(prefix='r16-check-noise-') as tmp:
  tmp=Path(tmp);classes=tmp/'classes';classes.mkdir();subprocess.run(['javac','-proc:none','-d',str(classes),'-cp',cp,str(H/'ExactGeometryProbe.java'),str(H/'CheckNoiseOrientationWitness.java')],check=True)
  result={'mode':'isolated optional dependency patch; outside existing pack/addon certificate; no production enablement','core':sha(a.core.read_bytes()),'adapter':sha(a.adapter.read_bytes()),'runs':{}}
  for label in ('original','corrected'):
   work=tmp/label;pack=work/'terra/packs/OVERWORLD';shutil.copytree(a.pack,pack)
   (pack/'structures/fantasy/fantasy_floating_island.tesf').write_text('if(check(7,0,13)=="LAND"){block(0,0,0,"minecraft:stone",true);}\n')
   hits=0
   with zipfile.ZipFile(a.adapter) as jar:
    for n in jar.namelist():
     if not n.startswith('addons/') or not n.endswith('.jar'):continue
     if Path(n).is_absolute() or '..' in Path(n).parts:raise ValueError(n)
     raw=jar.read(n)
     if 'terrascript-function-check-noise-3d-' in n:
      hits+=1
      if label=='corrected':
       old=raw;raw=a.corrected_check_addon.read_bytes()
       if raw==old:raise ValueError('unchanged subject addon')
       with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(io.BytesIO(old)) as z0:
        if z.testzip() is not None or z.read('terra.addon.yml')!=z0.read('terra.addon.yml'):raise ValueError('invalid replacement addon API')
      result['runs'][label]={'addonSha256':sha(raw),'controls':[]}
     d=work/'terra'/n;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(raw)
   if hits!=1:raise ValueError('wrong addon count')
   for s in (20261227,20261228):
    log=a.output/f'{label}-{s}.log'
    with log.open('wb') as l:subprocess.run(['java','-Xmx840m','-XX:ActiveProcessorCount=1','-cp',str(classes)+':'+cp,'org.powernukkitx.terra.CheckNoiseOrientationWitness',label,str(s)],cwd=work,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=140)
    lines=log.read_text().splitlines();last=[r for r in lines if r.startswith('CHECK_NOISE_CONTROLS=PASS')];asym=[r for r in lines if r.startswith('ASYMMETRIC ')]
    if len(last)!=1 or len(asym)!=2:raise ValueError('incomplete controls')
    result['runs'][label]['controls'].append({'seed':s,'asymmetric':asym,'result':last[0]})
  (a.output/'report.json').write_text(json.dumps(result,indent=2)+'\n');print(result['runs'])
if __name__=='__main__':main()
