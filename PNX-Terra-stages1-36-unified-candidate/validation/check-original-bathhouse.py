#!/usr/bin/env python3
"""Compare ORIGINAL authored bath against both histories kept intact: installs only into a NEW private fixture."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,shutil,subprocess,tempfile,zipfile
H=Path(__file__).resolve().parent
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('core','adapter','pack','out'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();d=a.out.resolve();d.mkdir(exist_ok=False);source=H.parent/'tools/original-content/spring_bathhouse.py'
 spec=importlib.util.spec_from_file_location('r16_author_bath',source);author=importlib.util.module_from_spec(spec);spec.loader.exec_module(author);cells=author.build();recipe=author.emit(cells)
 with tempfile.TemporaryDirectory(prefix='r16-authored-bath-') as tmp:
  w=Path(tmp);pack=w/'terra/packs/OVERWORLD';shutil.copytree(a.pack,pack);original=pack/'structures/fantasy/fantasy_spring_bathhouse.tesf';mosaic=pack/'structures/fantasy/fantasy_mosaic_bath.tesf'
  originalHash=sha(original);mosaicHash=sha(mosaic);original.write_bytes(recipe);tsv=w/'original-cells.tsv';tsv.write_text(''.join(f'{x}\t{y}\t{z}\t{b}\n' for (x,y,z),b in sorted(cells.items())))
  auditSpec=importlib.util.spec_from_file_location('r16_tree',H/'audit-terra-pack.py');audit=importlib.util.module_from_spec(auditSpec);auditSpec.loader.exec_module(audit);candidateTree=audit.archive_tree_sha256(pack)
  with zipfile.ZipFile(a.adapter) as jar:
   for n in jar.namelist():
    if n.startswith('addons/') and n.endswith('.jar'):
     if Path(n).is_absolute() or '..' in Path(n).parts:raise ValueError(n)
     dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(jar.read(n))
  cl=w/'classes';cl.mkdir();cp=str(a.core.resolve())+':'+str(a.adapter.resolve())
  subprocess.run(['javac','-proc:none','-d',str(cl),'-cp',cp,str(H/'ExactGeometryProbe.java'),str(H/'OriginalBathhouseWitness.java')],check=True)
  tests=[]
  for seed in (20261227,20261228):
   f=d/f'{seed}.log'
   with f.open('wb') as l:subprocess.run(['java','-Xmx840m','-XX:ActiveProcessorCount=1','-cp',str(cl)+':'+cp,'org.powernukkitx.terra.OriginalBathhouseWitness',str(seed),str(tsv),candidateTree],cwd=w,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=140)
   lines=[l for l in f.read_text().splitlines() if l.startswith('BATHHOUSE_PASS ')]
   if len(lines)!=4:raise ValueError('incomplete four-rotation proof')
   tests.extend(lines)
  report={'scope':'real compiled TerraScript material/geometry + explicit headroom route on an otherwise entirely solid hostile fixture, real matching runtime guard, not proof of natural site, protected client, texture appearance, or artistic acceptance','originalAuthoredSHA256':hashlib.sha256(recipe).hexdigest(),'candidateTree':candidateTree,'inputSpringSourceSHA256':originalHash,'originalHistoricalSpringSHA256':'25a72982eec19d5ff8b763158b3018ada53f2b876da9e8eadf150a9ebdff224c','unchangedPrivateMosaicSHA256':mosaicHash,'coreSHA256':sha(a.core),'adapterSHA256':sha(a.adapter),'authenticatedTestRows':tests}
  (d/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(*tests,sep='\n')
if __name__=='__main__':main()
