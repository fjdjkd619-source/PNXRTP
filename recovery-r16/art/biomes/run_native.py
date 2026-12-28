#!/usr/bin/env python3
import argparse, csv, hashlib, json, os, shutil, subprocess, zipfile
from pathlib import Path
from collections import Counter
from biome_art_recipe import tree
SCOPE_ROOT=Path(__file__).resolve().parents[3]
VALID=SCOPE_ROOT/'PNX-Terra-stages1-36-unified-candidate/validation'
SEEDS=['20261227','20261228','0','1','-1','777','1341','24567']
def checksum(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser();
 for n in ('baseline','candidate','core','adapter','jdk','output'):p.add_argument(n,type=Path)
 p.add_argument('--seeds',nargs='+',default=SEEDS);a=p.parse_args();orig,new,core,adapter,jdk,out=[getattr(a,n).resolve() for n in ('baseline','candidate','core','adapter','jdk','output')]
 out.mkdir();cl=out/'classes';cl.mkdir();cp=str(core)+':'+str(adapter)
 subprocess.run([str(jdk/'bin/javac'),'-J-XX:ActiveProcessorCount=1','-J-Xmx256m','-proc:none','-d',str(cl),'-cp',cp,str(VALID/'ExactBiomeProviderProbe.java'),str(VALID/'NativeTidalTerrain.java'),str(Path(__file__).with_name('ArtTerrainProbe.java').resolve())],check=True)
 scope=json.loads((VALID/'exact-r16-v2.biome-scope.json').read_text());scope_path=out/'scope.tsv';scope_path.write_text(''.join(i+'\t'+c+'\n' for c in ('ordinary','rare') for i in scope[c]));
 def mkwork(name,pack):
  w=out/name;(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD');(w/'terra/addons').mkdir()
  with zipfile.ZipFile(adapter) as z:
   names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];assert len(names)==len(set(names))==37
   for n in names:
    assert '..' not in Path(n).parts
    dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
  return w
 dirs={k:mkwork(k,v) for k,v in [('baseline',orig),('candidate',new)]}
 java=[str(jdk/'bin/java'),'-XX:ActiveProcessorCount=1','-Xmx840m','-XX:+UseG1GC','-cp',str(cl)+':'+cp]
 def run(k,probe,params,tag):
  with (out/(k+'-'+tag+'.log')).open('wb') as l:subprocess.run(java+['org.powernukkitx.terra.'+probe]+[str(x) for x in params],cwd=dirs[k],stdout=l,stderr=subprocess.STDOUT,check=True,timeout=500)
 for k in dirs:
  run(k,'ExactBiomeProviderProbe',[scope_path,out/(k+'-panel.tsv'),*a.seeds],'provider')
  shutil.copyfile(out/'provider-declared.tsv',out/(k+'-declared.tsv'))
 for filename in ('panel.tsv','declared.tsv'):
  if (out/('baseline-'+filename)).read_bytes()!=(out/('candidate-'+filename)).read_bytes():raise AssertionError('provider result changed '+filename)
 rows=list(csv.DictReader((out/'candidate-panel.tsv').open(),delimiter='\t'));seen={}
 for r in rows:
  if r['category'] in ('ordinary','rare') and int(r['whole_panel_hits'])>0:seen.setdefault(r['biome'],[r['seed'],*r['first_observed_xyz'].split(',')])
 # Native terrain/color proof at naturally observed changed art profile locations only.
 selected=json.loads((Path(__file__).with_name('manifest.json')).read_text());geo={r['biome'] for r in selected['palettes']};chosen={k:v for k,v in sorted(seen.items()) if k in geo};w=out/'terrain-witness.tsv';w.write_text('biome\tseed\tx\ty\tz\n'+''.join(k+'\t'+'\t'.join(v)+'\n' for k,v in chosen.items()))
 for k in dirs:run(k,'ArtTerrainProbe',[w,out/(k+'-terrain.tsv')],'terrain')
 old=list(csv.DictReader((out/'baseline-terrain.tsv').open(),delimiter='\t'));updated=list(csv.DictReader((out/'candidate-terrain.tsv').open(),delimiter='\t'));assert len(old)==len(updated)==len(chosen)
 result=[]
 for b,c in zip(old,updated):
  for key in ('biome','seed','x','y','z','mask_sha256','solid_count','air_count','water_count'):
   if b[key]!=c[key]:raise AssertionError('shape or provider changed '+str((key,b,c)))
  result.append({'biome':b['biome'],'material_changed':b['material_sha256']!=c['material_sha256'],'baseline_materials':json.loads(b['materials']),'candidate_materials':json.loads(c['materials']),'mask_unchanged':True})
 summary={'scope':'native pinned Terra pack and sampler, natural provider query panels and generated base chunk blocks; not client, population, complete biome visuals, frequency estimate, or Nexuz','core_sha256':checksum(core),'adapter_sha256':checksum(adapter),'baseline':tree(orig),'candidate':tree(new),'seeds':a.seeds,'samples_per_version':sum(int(r['whole_panel_hits']) for r in rows),'provider_equal':True,'target_declared':sum(r.endswith('\ttrue') for r in (out/'candidate-declared.tsv').read_text().splitlines()),'target_observed':len(seen),'observed_categories':dict(Counter('ordinary' if k in scope['ordinary'] else 'rare' for k in seen)),'material_witnesses':len(result),'material_changes':sum(r['material_changed'] for r in result),'material_details':result}
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print({k:v for k,v in summary.items() if k!='material_details'})
if __name__=='__main__':main()
