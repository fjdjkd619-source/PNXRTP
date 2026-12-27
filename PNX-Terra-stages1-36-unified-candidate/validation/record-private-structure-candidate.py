#!/usr/bin/env python3
"""Compare alternate private Git source in a disposable, deliberately UNCERTIFIED recording world.
Validates the real base pack, supplied Git blob identities and physical extent; never releases or edits either input.
"""
import argparse,csv,hashlib,importlib.util,json,os,pathlib as P,re,shutil,subprocess,sys,tempfile,zipfile
here=P.Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',required=True,type=P.Path);p.add_argument('--private-sources',required=True,type=P.Path)
p.add_argument('--structure',action='append',required=True,help='fantasy_name=full-Git-blob-sha1 as independently read from pinned source')
p.add_argument('--source-commit',required=True,help='full Git commit');p.add_argument('--core',required=True,type=P.Path);p.add_argument('--adapter',required=True,type=P.Path);p.add_argument('--output',required=True,type=P.Path)
p.add_argument('--seed',nargs='+',type=int,default=[20261227,20261228]);a=p.parse_args()
if not re.fullmatch('[0-9a-f]{40}',a.source_commit) or not 1<=len(a.seed)<=16:p.error('pinned source and bounded seed count required')
base,src,core,adapter,out=map(lambda k:k.resolve(),(a.base,a.private_sources,a.core,a.adapter,a.output))
refs={}
for x in a.structure:
 n,_,b=x.partition('=')
 if not re.fullmatch('fantasy_[a-z0-9_]+',n) or not re.fullmatch('[0-9a-f]{40}',b) or n in refs:p.error('bad/duplicate expected blob')
 refs[n]=b
if not 1<=len(refs)<=169:p.error('bad count')
subprocess.run([sys.executable,str(here/'validate-exact-r16-input.py'),str(base),'--adapter',str(adapter)],check=True)
subprocess.run([sys.executable,str(here/'verify-pinned-addon-bundle.py'),str(adapter)],check=True)
audit=importlib.util.spec_from_file_location('r16_tree',here/'audit-terra-pack.py');mod=importlib.util.module_from_spec(audit);audit.loader.exec_module(mod)
out.mkdir(exist_ok=False)
with tempfile.TemporaryDirectory(prefix='r16-private-source-record-') as tmp:
 t=P.Path(tmp);pack=t/'terra/packs/OVERWORLD';shutil.copytree(base,pack); provenance={}
 for n,b in sorted(refs.items()):
  f=src/(n+'.tesf');old=pack/'structures/fantasy'/(n+'.tesf')
  if not old.is_file() or f.is_symlink() or not f.is_file() or not 0<f.stat().st_size<=512*1024:raise ValueError(n)
  raw=f.read_bytes();actual=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()
  if actual!=b:raise ValueError('Git blob mismatch: '+n)
  pdata={'gitBlob':actual,'baseBytes':old.stat().st_size,'baseSHA256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidateBytes':len(raw),'candidateSHA256':hashlib.sha256(raw).hexdigest()}
  if pdata['baseSHA256']==pdata['candidateSHA256']:raise ValueError('unchanged alternate '+n)
  old.write_bytes(raw);provenance[n]=pdata
 with zipfile.ZipFile(adapter) as z:
  for name in z.namelist():
   if name.startswith('addons/') and name.endswith('.jar'):
    path=P.Path(name)
    if path.is_absolute() or '..' in path.parts:raise ValueError(name)
    f=t/'terra'/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(z.read(name))
 classes=t/'classes'; classes.mkdir();subprocess.run(['javac','-J-XX:ActiveProcessorCount=1','-proc:none','-d',str(classes),'-cp',str(core)+os.pathsep+str(adapter),str(here/'ExactGeometryProbe.java')],check=True)
 ids=t/'ids';ids.write_text('\n'.join(sorted(refs))+'\n')
 report={'sourceCommit':a.source_commit,'mode':'isolated source/composition review only; NO exact write certificate, no claim of terrain-aware placement, broad runtime durability, client or artistic approval','baseTree':mod.archive_tree_sha256(base),'candidateTree':mod.archive_tree_sha256(pack),'provenance':provenance,'runs':{}}
 for seed in a.seed:
  output=out/(str(seed)+'.tsv');log=out/(str(seed)+'.log')
  with log.open('wb') as l:
   subprocess.run(['java','-XX:ActiveProcessorCount=1','-Xmx840m','-XX:+UseG1GC','-cp',os.pathsep.join(map(str,(classes,core,adapter))),'org.powernukkitx.terra.ExactGeometryProbe',str(seed),str(ids),str(output),'256'],cwd=t,stdout=l,stderr=subprocess.STDOUT,check=True,timeout=240)
  with output.open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
  if {r['id'] for r in rows}!=refs.keys() or any(r['script_result']!='true' or r['recording_error']!='none' or int(r['occupied_nonair'])==0 for r in rows):raise ValueError('recording failure; see outputs')
  report['runs'][str(seed)]={r['id']:{k:v for k,v in r.items() if k not in ('id','script_result','recording_error')} for r in rows}
 (out/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print('PASS independently compiled candidate roots:',len(refs),'seeds:',len(a.seed),'stale reach certificate rejected (256).')
