#!/usr/bin/env python3
"""Produce reviewable exact author-script pin proposals from independently composed pack bytes.
Never writes a catalog, alters existing pins, or admits unpinned content at runtime.
The candidate scripts must pass the existing finite lexical proof plus exact manifest bounds.
"""
import argparse,hashlib,json,pathlib,re,stat,sys,zipfile

def require(ok,message):
 if not ok:raise ValueError(message)

def index(z):
 files={}
 for i in z.infolist():
  p=pathlib.PurePosixPath(i.filename)
  require(not i.is_dir() and not p.is_absolute() and '..' not in p.parts and '\\' not in i.filename and p.as_posix()==i.filename,'invalid pack path '+i.filename)
  require(stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG) and i.file_size<=16*1024*1024,'unsafe pack member '+i.filename)
  require(i.filename not in files,'duplicate '+i.filename)
  with z.open(i) as f:files[i.filename]=hashlib.file_digest(f,'sha256').hexdigest()
 require(len(files)==1893,'wrong frozen author pack file count')
 h=hashlib.sha256()
 for n,d in sorted(files.items()):h.update(n.encode()+b'\0'+bytes.fromhex(d))
 return h.hexdigest(),files

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('tools','prior','candidate','manifest','output'):p.add_argument(n,type=pathlib.Path)
 p.add_argument('--expected-prior-tree',required=True);p.add_argument('--expected-candidate-tree',required=True)
 a=p.parse_args();require(not a.output.exists(),'fresh output required');sys.path.insert(0,str(a.tools.resolve()))
 import r16_guarded_flagship_profile as proof,generate_bounds_profiles as g
 m=json.loads(a.manifest.read_text());records=m['records'];require(len(records)==m['new_aliases']==151 and m['output_files']==1893 and m['base_paths_retained']==m['base_files']==1591,'wrong manifest counts')
 require(m['attached_natural_candidates']==58 and m['unreferenced_lab_aliases']==93,'routing changed: separate review required')
 require(m['output_tree']==a.expected_candidate_tree,'manifest candidate tree mismatch')
 with zipfile.ZipFile(a.prior) as old,zipfile.ZipFile(a.candidate) as new:
  old_tree,old_files=index(old);new_tree,new_files=index(new);require(old_tree==a.expected_prior_tree and new_tree==a.expected_candidate_tree,'pack identity mismatch');require(old_files.keys()==new_files.keys(),'path set drift')
  allowed=set();changed_scripts={};changed_features=[]
  for sid,r in records.items():
   require(re.fullmatch(r'fantasy_r16_author_[a-z0-9_]+',sid) is not None,'bad author ID')
   script='structures/fantasy/'+sid+'.tesf';feature='features/fantasy/'+sid+'.yml';require(r['script']==script and r['feature_path']==feature,'manifest path mismatch '+sid)
   require(new_files[script]==r['script_sha256'] and new_files[feature]==r['feature_sha256'],'manifest source hash mismatch '+sid)
   allowed.update((script,feature))
   if old_files[script]!=new_files[script]:changed_scripts[sid]=new_files[script]
   if old_files[feature]!=new_files[feature]:changed_features.append(feature)
  changed={n for n in old_files if old_files[n]!=new_files[n]};require(changed and changed<=allowed,'unreviewed base/routing paths changed: '+str(sorted(changed-allowed)))
  # Temporary in-process identity only for the existing lexical analysis; do not
  # save this dictionary into runtime state or auto-accept additional bytes.
  saved=proof.AUTHOR_REV10_PINS;proof.AUTHOR_REV10_PINS=dict(saved,**changed_scripts)
  evidence={}
  try:
   for sid,digest in sorted(changed_scripts.items()):
    r=records[sid];raw=new.read(r['script']);result=proof.analyze(raw,sid);require(result is not None,'lexical proof refused '+sid);bounds,counts=result;w=bounds['block'];rr=[(min(b,c),max(e,f)) for (b,e),(c,f) in zip(w,bounds['getBlock'])]
    writes=counts['block'];reads=counts['getBlock']+writes;require(max(writes,reads)<=g.MAX_OPERATIONS,'operation cap '+sid)
    def contains(box,target):return all(box[i][0]<=target[i] and box[i][1]>=target[i+3] for i in range(3))
    require(contains(w,r['bounds_all_writes']) and contains(rr,r['guard']['bounds']),'lexical bound does not contain manifest '+sid)
    require(max(abs(rr[i][j]) for i in (0,2) for j in (0,1))<=256,'horizontal reach '+sid)
    require(r['origin_min']+rr[1][0]>=-64 and r['origin_max']+rr[1][1]<=319,'height range '+sid)
    require(proof.analyze(raw+b'\n// unpinned mutation\n',sid) is None,'unrecognized script mutation admitted '+sid)
    evidence[sid]={'sha256':digest,'writeBounds':w,'readBounds':rr,'writesUpper':writes,'readsUpper':reads,'unpinnedMutationRefused':True}
  finally:proof.AUTHOR_REV10_PINS=saved
  require(len(evidence)==len(changed_scripts),'missing proofs');a.output.write_text(json.dumps({'scope':'reviewable exact source pin proposal only; native runtime acceptance pending','priorTree':old_tree,'candidateTree':new_tree,'scriptPins':changed_scripts,'changedFeatures':sorted(changed_features),'proofs':evidence},indent=2,sort_keys=True)+'\n')
  print('EXACT_AUTHOR_PIN_PROPOSAL_PASS',len(changed_scripts),len(changed_features),new_tree)
if __name__=='__main__':main()
