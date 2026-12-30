"""Read-only-source diagnostic alternative density of the same 58 dry author
routes. Keep padding/salt, geometry, all historical features and original source
bytes. No world writes, no automatic natural admission."""
import argparse,hashlib,json,os,re,shutil
from pathlib import Path
import yaml
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def mapping(d):
 out={}
 for p in sorted(d.rglob('*')):
  assert not p.is_symlink() and (p.is_file() or p.is_dir()),p
  if p.is_file():out[p.relative_to(d).as_posix()]=sha(p)
 return out
def tree(m):
 h=hashlib.sha256()
 for p,d in sorted(m.items()):h.update(p.encode()+b'\0'+bytes.fromhex(d))
 return h.hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('source','manifest','output','proof'):p.add_argument(name,type=Path)
 a=p.parse_args();source,manifest,out,proof=(getattr(a,n).resolve() for n in ('source','manifest','output','proof'))
 assert not out.exists() and not proof.exists() and source not in out.parents and source not in proof.parents
 m=json.loads(manifest.read_text());old=mapping(source)
 assert tree(old)==m['output_tree']=='94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9' and len(old)==1893
 dry={k:r for k,r in m['records'].items() if r['mode']=='dry_natural'};assert len(dry)==58
 radius=max(max(abs(r['guard']['bounds'][i]) for i in (0,2,3,5)) for r in dry.values());assert radius==66
 # Native padded-grid result = cellWidth=width+padding and nextInt(width),
 # so neighboring distinct-cell origins have >=padding+1 separation on
 # some axis. All dry author local read/write radii are <=66 in any turn.
 oldWidth,newWidth,padding=4096,256,256
 assert padding+1>2*radius
 shutil.copytree(source,out,copy_function=os.link)
 changes={}
 for root,r in sorted(dry.items()):
  n=r['feature_path'];raw=(source/n).read_text();f=yaml.safe_load(raw);assert f['id']==r['feature'] and f['type']=='FEATURE'
  assert f['distributor']=={'type':'PADDED_GRID','width':oldWidth,'padding':padding,'salt':59317},n
  assert raw.count('  width: 4096\n')==1
  changed=raw.replace('  width: 4096\n','  width: 256\n');g=yaml.safe_load(changed);f['distributor']['width']=newWidth;assert f==g
  dest=out/n;tmp=dest.with_name(dest.name+'.new-density');tmp.write_text(changed);os.replace(tmp,dest)
  changes[n]={'old':old[n],'new':sha(dest)}
 new=mapping(out);assert old.keys()==new.keys() and set(changes)=={k for k in old if old[k]!=new[k]} and mapping(source)==old
 result=dict(scope='isolated source density diagnostic: same dry geometry/read radii and minimum distinct-grid-cell spacing only; no overlap proof within one cell or against historical structures, no natural admission',sourceTree=tree(old),candidateTree=tree(new),files=len(new),dryRoutes=len(dry),maxRotatedHorizontalRadius=radius,oldCellWidth=oldWidth+padding,newCellWidth=newWidth+padding,minDistinctCellAxisSpacing=padding+1,minWorstPairFootprintAxisGap=padding+1-2*radius,candidateDensityMultiplier=((oldWidth+padding)/(newWidth+padding))**2,changed=changes)
 proof.mkdir();(proof/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='changed'})
if __name__=='__main__':main()
