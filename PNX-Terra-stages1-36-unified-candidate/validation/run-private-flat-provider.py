#!/usr/bin/env python3
"""Paired natural provider controls. Consumes private packs, writes only isolated fixtures and evidence."""
import argparse, csv, hashlib, importlib.util, json, os, shutil, subprocess, sys, zipfile
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
S=importlib.util.spec_from_file_location('climate_composer',HERE/'compose-private-flat-climate-candidate.py');M=importlib.util.module_from_spec(S);S.loader.exec_module(M)
ORIG='7c34f580fd50565da9349358e1098c64d0f8cd97eb05e12157793624125f89d6';NEW='efeb3ca48dc62d84fd2c36fd9787cc70fbb02156fabf9e17975873c6cdafd170'
CORE='85b7aaaae54c35804ec39d04bd978e0f1eb95d8fefbfb6c61743aa2962bcf496';ADAPTER='bd273b199087e9f058ec819a66615de704ab93c5bffa53fca9d72fb197c81f8d'
SEEDS=['20261227','20261228','0','1','-1','777','1341','24567','-15371','314159265','7856456','-12606787','4294967296','-8589934592','9223372036854775807','-9223372036854775808']
FIVE={'AZURE_MIST_FEN','FANTASY_WHISPERING_PLAINS','MESQUITE_RIFTS','MOONLIT_CYPRESS_MARSH','WRAITHBONE_STEPPE'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def report(rows):
 groups=Counter();biomes=Counter();witness={};seeds=Counter()
 for r in rows:
  n=int(r['whole_panel_hits']);groups[r['category']]+=n;biomes[r['biome']]+=n;seeds[r['seed']]+=n
  if n>0 and r['category'] in ('ordinary','rare') and r['biome'] not in witness:witness[r['biome']]={'category':r['category'],'seed':int(r['seed']),'xyz':[int(v) for v in r['first_observed_xyz'].split(',')]}
 if set(seeds)!=set(SEEDS) or set(seeds.values())!={12800} or sum(groups.values())!=204800:raise ValueError('incomplete panel')
 return dict(groups),dict(biomes),witness
def run(a):
 old,green,core,adapter,old_panel,out=[getattr(a,n).resolve() for n in ('old','green','core','adapter','old_panel','new_output')]
 if out.exists() or M.tree(M.hashes(old))!=ORIG or M.tree(M.hashes(green))!=NEW or sha(core)!=CORE or sha(adapter)!=ADAPTER or sha(old_panel)!='15b4717fc868a6979b46f089a7c191b2f726a2363df854f60bceb0bf866a56f8':raise ValueError('wrong version, provenance, or existing output')
 if any(os.environ.get(k,'') for k in ('JAVA_TOOL_OPTIONS','JDK_JAVA_OPTIONS','_JAVA_OPTIONS')):raise ValueError('unknown inherited JVM switches')
 out.mkdir();cl=out/'classes';cl.mkdir();subprocess.run(['javac','-J-XX:ActiveProcessorCount=1','-proc:none','-d',str(cl),'-cp',str(core)+':'+str(adapter),str(HERE/'FlatClimateProviderWitness.java'),str(HERE/'ExactBiomeProviderProbe.java')],check=True)
 def mkwork(name,pack):
  w=out/name;(w/'terra/packs').mkdir(parents=True);shutil.copytree(pack,w/'terra/packs/OVERWORLD');d=w/'terra/addons';d.mkdir()
  with zipfile.ZipFile(adapter) as z:
   names=[n for n in z.namelist() if n.startswith('addons/') and n.endswith('.jar')];
   if len(names)!=37 or len(set(names))!=37 or any(Path(n).parts[:1]!=('addons',) or '..' in Path(n).parts for n in names):raise ValueError('unexpected addon corpus')
   for n in names:
    dest=w/'terra'/n;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(z.read(n))
  return w
 gw=mkwork('fresh-green',green);rw=mkwork('fresh-red',old)
 java=['java','-XX:ActiveProcessorCount=1','-Xmx840m','-XX:+UseG1GC','-cp',':'.join(map(str,(cl,core,adapter)))]
 def call(name,w,entry,args,timeout):
  with (out/(name+'.log')).open('wb') as log:subprocess.run([*java,'org.powernukkitx.terra.'+entry,*[str(x) for x in args]],cwd=w,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=timeout)
 scope=json.loads((HERE/'exact-r16-v2.biome-scope.json').read_text());scope_path=out/'scope.tsv';scope_path.write_text(''.join(i+'\t'+c+'\n' for c in ('ordinary','rare') for i in scope[c]));panel=out/'green-biomes.tsv';call('green-panel',gw,'ExactBiomeProviderProbe',[scope_path,panel,*SEEDS],1000)
 if 'ACTUAL PACK REACH 256' not in (out/'green-panel.log').read_text(errors='replace'):raise ValueError('wrong physical reach (no narrower proof)')
 og,ob,ow=report(read(old_panel));ng,nb,nw=report(read(panel));wp=out/'natural-witnesses.tsv';selected={k:v for k,v in nw.items() if k in FIVE}
 if set(selected)!=FIVE:
  disc=out/'discovery.tsv';call('discovery',gw,'FlatClimateProviderWitness',['discover',HERE/'evidence/exact-r16-biomes/flat-route-search-origin-hints.tsv',disc,16],1000)
  for v in read(disc):
   if v['biome'] in FIVE:selected.setdefault(v['biome'],{'category':'rare','seed':int(v['seed']),'xyz':[int(v[k]) for k in ('x','y','z')]})
 wp.write_text('seed\tx\ty\tz\tbiome\n'+''.join(str(v['seed'])+'\t'+'\t'.join(map(str,v['xyz']))+'\t'+k+'\n' for k,v in sorted(selected.items())))
 summary={'scope':'16 fixed stratified seed panels from two pack versions, not production biome frequency, aesthetic, old-world upgrade, or live chunks','baseline_reference':'phone exact prior genuine provider dataset; paired old-rich/new-rich comparison at the same five coords runs below','originalPackTree':ORIG,'candidatePackTree':NEW,'candidateCatalogMatchedForGeneration':False,'oldPanelSHA256':sha(old_panel),'newPanelSHA256':sha(panel),'newPackReachForProbe':256,'seeds':SEEDS,'samplesPerVersion':204800,'ordinaryRareOutsideHits':{'old':og,'candidate':ng},'oldTargetCount':len(ow),'candidateTargetCount':len(nw),'observedCandidateSplit':dict(Counter(v['category'] for v in nw.values())),'candidateMissing':{c:sorted(set(scope[c])-nw.keys()) for c in ('ordinary','rare')},'targetChangesOverPanel':{n:{'old':ob.get(n,0),'new':nb.get(n,0)} for n in [*scope['ordinary'],*scope['rare']]},'newNaturalWitnesses':selected,'realChunksGenerated':False}
 (out/'partial-panel-summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
 if set(selected)!=FIVE:raise ValueError('not all five observed; panel preserved')
 for mode,w in [('verify-red',rw),('verify-green',gw)]:call(mode,w,'FlatClimateProviderWitness',[mode,wp,out/(mode+'.tsv')],120)
 summary['sameCoordsFreshJVMRequery']={'original':read(out/'verify-red.tsv'),'candidate':read(out/'verify-green.tsv')};(out/'paired-results.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');print(json.dumps({k:summary[k] for k in ('samplesPerVersion','ordinaryRareOutsideHits','oldTargetCount','candidateTargetCount','observedCandidateSplit','candidateMissing','newNaturalWitnesses')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('old','green','core','adapter','old_panel','new_output'):p.add_argument(n,type=Path)
 run(p.parse_args())
