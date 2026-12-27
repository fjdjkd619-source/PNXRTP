#!/usr/bin/env python3
"""Build a NEW private source candidate, not an accepted pack. No fetch, no credentials, no publishing.
Uses a local authorized checkout of the pinned rich GitLab source or independently checked connector export.
Never retain a previous private script with a newer mismatched distributor just to make validation pass.
"""
import argparse, csv, hashlib, importlib.util, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import yaml

HERE=Path(__file__).resolve().parent
RICH='44acd2934ee3543b63805b70124fcc678bbf3204'
CORE='94366754702c88cdeea4a2f6316a6785c1099251'
PHONE='8c5ba0a2dc72a7b1e5078095abf6d5372678b4a78e56437c37e231ed48501e06'
spec=importlib.util.spec_from_file_location('r16audit',HERE/'audit-terra-pack.py'); audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args])
def load_delta(base, repo, index):
 if repo:
  if git(repo,'rev-parse',RICH+'^{commit}').decode().strip()!=RICH:raise ValueError('pinned Git source unavailable')
  tree={}
  for row in git(repo,'ls-tree','-r','-z',RICH).split(b'\x00'):
   if not row:continue
   meta,path=row.split(b'\t',1);mode,typ,key=meta.decode().split()
   if typ=='blob' and mode=='100644':tree[path.decode()]=key
  delta={}
  for f in base.rglob('*'):
   if not f.is_file():continue
   p=f.relative_to(base).as_posix();o=blob(f.read_bytes());n=tree.get(p)
   if n is None: raise ValueError('missing rich GitLab path: '+p)
   if o!=n:delta[p]=(o,n)
 else:
  if not index or digest(index)!=INDEX_SHA256:raise ValueError('wrong exported delta inventory hash')
  with index.open() as f:delta={p:(o,n) for p,o,n,_ in csv.reader(f,delimiter='\t')}
 if len(delta)!=332 or [sum(p.startswith(x) for p in delta) for x in ('biomes/','features/fantasy/','structures/fantasy/')]!=[20,143,169]:raise ValueError('unexpected baseline scope')
 for p,(o,n) in delta.items():
  if '..' in Path(p).parts or Path(p).is_absolute() or not re.fullmatch(r'[0-9a-f]{40}',n) or blob((base/p).read_bytes())!=o:raise ValueError('baseline identity mismatch: '+p)
 return delta
INDEX_SHA256='542be61afd7c368e7e339beb1bdbe4e7ec990c8d3be9c71e207b7d2e7938dd8a'
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--base',required=True,type=Path);source=ap.add_mutually_exclusive_group(required=True);source.add_argument('--git',type=Path);source.add_argument('--connector-dir',type=Path);ap.add_argument('--connector-index',type=Path);ap.add_argument('--core-source',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--root',action='append',help='Only select listed IDs. Default: require all 169 rich scripts and all 143 associated changed distributors.');ap.add_argument('--scoped-proof',action='store_true',help='Opt into additional closed, fail-closed pure-block proof (no existing certificate reused)');ap.add_argument('--registered-sanctuary-material',action='store_true',help='Fix the unregistered mud-brick carving only in the independently pinned termite-cathedral source');ap.add_argument('--island-canopy-axis',action='store_true',help='Repair only the two reviewed missing Z offsets in the pinned rich medium island spruce canopy');ap.add_argument('--original-spring-hospice',action='store_true',help='Replace the selected rich duplicate spring bath with the project-original asymmetric hospice. Both original private inputs stay untouched.');a=ap.parse_args()
 base=a.base.resolve();dest=a.output.resolve()
 if dest.exists() or dest==base or base in dest.parents:ap.error('new output outside the verified input required')
 if audit.archive_tree_sha256(base)!=PHONE:ap.error('wrong base: preserve exact phone improvements')
 delta=load_delta(base,a.git,a.connector_index)
 features={}
 for f in sorted((base/'features/fantasy').glob('*.yml')):
  doc=yaml.safe_load(f.read_bytes());sid=doc['structures']['structures']
  if not isinstance(sid,str) or sid in features:raise ValueError('ambiguous feature ownership: '+f.name)
  features[sid]=f.relative_to(base).as_posix()
 all_ids={Path(p).stem for p in delta if p.startswith('structures/fantasy/')}
 if features.keys()!=all_ids:raise ValueError('expected one matching feature per root')
 selected=all_ids if not a.root else set(a.root)
 if not selected or not selected<=all_ids:raise ValueError('unknown root')
 effective={};matrix=[];missing=[];repairs=[];authored=[]
 for sid in sorted(all_ids):
  script='structures/fantasy/'+sid+'.tesf';feat=features[sid];changed=feat in delta
  status='not selected; phone originals retained'
  if sid in selected:
   status='selected; compiled and terrain placement still require separate evidence'
   for path in [script]+([feat] if changed else []):
    old_id,new_id=delta[path]
    if a.git:raw=git(a.git,'cat-file','blob',new_id)
    else:
     local=a.connector_dir/('features' if path.startswith('features/') else '')/Path(path).name
     if local.is_symlink() or not local.is_file():missing.append(path);continue
     if local.stat().st_size>512*1024:raise ValueError('unsupported file size: '+path)
     raw=local.read_bytes()
    if not raw or len(raw)>512*1024 or blob(raw)!=new_id:raise ValueError('rich source mismatch: '+path)
    if path==feat and yaml.safe_load(raw)['structures']['structures']!=sid:raise ValueError('changed feature no longer owns named root: '+sid)
    if a.registered_sanctuary_material and sid=='fantasy_termite_cathedral' and path==script:
     old=b'"minecraft:chiseled_mud_bricks"';new=b'"minecraft:chiseled_sandstone"'
     if new_id!='82071bdf1aea68664352b5e168f512803c6b8b93' or raw.count(old)!=1:raise ValueError('review exact material change again')
     raw=raw.replace(old,new);repairs.append({'id':sid,'originalBlob':new_id,'newBlob':blob(raw),'replacements':1,'reason':'Unregistered carved mud brick on 7x7 sanctuary floor; use existing registered carved warm sandstone, not air. No coordinates or distribution changed.'})
    if a.island_canopy_axis and sid=='fantasy_floating_island' and path==script:
     old=b'block(x+dx,y+h,z,"minecraft:spruce_leaves",true);';new=old.replace(b',z,',b',z+dz,')
     if new_id!='85eaea465288c8ae642c346d4dbc2a4148d12cf0' or raw.count(old)!=2:raise ValueError('review exact spruce crown sources again')
     raw=raw.replace(old,new);repairs.append({'id':sid,'originalBlob':new_id,'newBlob':blob(raw),'replacements':2,'reason':'Apply both horizontal loop offsets to canopy leaves, instead of collapsing the crown onto one Z coordinate. Spruce eligibility, density, soils, trunk, and island geometry are unchanged.'})
    if a.original_spring_hospice and sid=='fantasy_spring_bathhouse' and path==script:
     if new_id!='136e2f176041d2b8e5b6c0a461ca5b159626d837':raise ValueError('review previous spring bath version before replacing')
     spec=importlib.util.spec_from_file_location('r16_author_bath',HERE.parent/'tools/original-content/spring_bathhouse.py')
     author=importlib.util.module_from_spec(spec);spec.loader.exec_module(author);cells=author.build()
     if not set(author.GOALS.values())<=author.flood(cells):raise ValueError('original hospice route invalid')
     raw=author.emit(cells);authored.append({'id':sid,'previousPrivateBlob':new_id,'newOriginalBlob':blob(raw),'source':'tools/original-content/spring_bathhouse.py','reason':'Two rich baths produced identical normalized block geometry. Retain the old mosaic bath; introduce this independent accessible thermal hospice with unflooded boiler, outdoor plunge and covered bath hall.'})
     status='project-original asymmetric hospice; all private inputs otherwise retained; not in-world or artistic acceptance'
    effective[path]=raw
  matrix.append({'id':sid,'script':script,'phoneScriptBlob':delta[script][0],'privateScriptBlob':delta[script][1],'feature':feat,'pairedFeatureChanged':changed,'sourceSelection':status,'artisticAcceptance':False})
 if missing:raise ValueError('missing verified private sources; NO partial substitution: '+', '.join(missing))
 core=a.core_source.resolve(); expected='860fb993326ea56d984764e2f880501c661048a7'
 if git(core,'rev-parse','HEAD').decode().strip()!=CORE or git(core,'rev-parse','HEAD:src/main/resources/mappings/blocks.json').decode().strip()!=expected or blob((core/'src/main/resources/mappings/blocks.json').read_bytes())!=expected:raise ValueError('unsupported PNX mapping provenance')
 with tempfile.TemporaryDirectory(prefix='.r16-composition-',dir=dest.parent) as tmp:
  staging=Path(tmp)/'candidate'; staging.mkdir();pack=staging/'OVERWORLD';shutil.copytree(base,pack)
  for path,raw in effective.items():(pack/path).write_bytes(raw)
  for path in delta:
   if path.startswith('biomes/') and (base/path).read_bytes()!=(pack/path).read_bytes():raise ValueError('phone biome regression')
  h=audit.archive_tree_sha256(pack);inv=staging/'inventory.json';cat=staging/'OrigenBoundsCatalog.java'
  subprocess.run([sys.executable,str(HERE/'audit-terra-pack.py'),'--root',str(pack),'--expected-tree-sha256',h,'--pnx-root',str(core),'--pnx-expected-head',CORE,'--output',str(inv)],check=True)
  cproc=subprocess.run([sys.executable,str(HERE.parent/'tools/generate_bounds_profiles.py'),*(['--private-scoped-block-proofs'] if a.scoped_proof else []),'--inventory',str(inv),'--source-root',str(pack),'--minimum-roots','391','--output',str(cat)],capture_output=True,text=True)
  if cproc.returncode:
   print(cproc.stderr,file=sys.stderr);raise ValueError('catalog generation failed with code '+str(cproc.returncode)+'; no candidate committed')
  report=json.loads(cproc.stdout);profiles=set(re.findall(r'Map\.entry\("([^"]+)", profile',cat.read_text()))
  if len(profiles)!=391 or not all_ids<=profiles:raise ValueError('catalog coverage regression')
  report={k:v for k,v in report.items() if k not in ('runtime_bounded_reasons','output')}
  report.update(materialRepairs=repairs,extraScopedProofEnabled=a.scoped_proof,baseTree=PHONE,candidateTree=h,privateGitCommit=RICH,changedPrivateScripts=len(selected),pairedPrivateFeatures=len(effective)-len(selected),phoneBiomeCorrectionsRetained=20,catalogSHA256=digest(cat),selectionQualityAccepted=0,narrowedReachCertified=False,scope='Private composition and static catalog; compile, live placement, distribution, collisions, durability, performance and quality remain separate gates.')
  if authored:report.update(originalAuthoredReplacements=authored,selectedHistoricalRoots=len(selected),changedPrivateScripts=len(selected)-len(authored))
  (staging/'composition.json').write_text(json.dumps(report,indent=2)+'\n');(staging/'per-root-matrix.json').write_text(json.dumps(matrix,indent=2)+'\n');staging.rename(dest)
 print(json.dumps(report))
if __name__=='__main__':main()
