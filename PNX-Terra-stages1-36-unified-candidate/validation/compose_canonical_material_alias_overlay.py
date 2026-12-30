"""Diagnostic exact alias repair only. Native getBlock returns rooted_dirt
for PNX dirt_with_roots, as separately proven by native alias witness.
No new physical material admitted, no change to authored geometry/loot suffix."""
import argparse,hashlib,json,os,re,shutil,zipfile
from pathlib import Path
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
 for name in ('source','source_proof','output','proof'):p.add_argument(name,type=Path)
 p.add_argument('--archive',type=Path,help='fresh exact ZIP of the output source tree')
 p.add_argument('--expected-base-tree',choices=('94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9','2cdc995f165d5635a9f65e029af0cb1391a9674510e7c16aa8763154228b60da','20667bbf8f711257b1760142cd59bc6a0cae36cc392fde55b9a360847c790825','304fd9d09414988bfa56cd6904bdbc586d13d6f4883f810562ea7f030f623daf','2101ba8b9c2a74dd56b81354cc85f12f504fa392bc4b6a1ea6d43cb0b4e4c76f','e21c4a556800e46a0c063ad2151d6ea7635365ab63f76cb243c5f0b09e6e121f','aba479fd64c3570279995befe52b9fa29834f67c67d53222d26013e22be9f593','f793ec1b6b4e44af9376225a586a463d67b6dd8c96221a2193a55273226ea9f9','dc7debea52a2afc8a677d86cd38f515bb563fa09e6817edbbf18aa99f9d914f6','b94ad62906c9d6af0f15e40672270761cd0110e7205da90c039a983aa1b32518','378e26d33d86a3e8cb11252dad0a8808f085cb77e5ed3963d2bb6442544e4c63'),default='94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9')
 a=p.parse_args();source,baseProof,out,proof=(getattr(a,n).resolve() for n in ('source','source_proof','output','proof'))
 assert not out.exists() and not proof.exists() and source not in out.parents and baseProof not in proof.parents
 old=mapping(source);m=json.loads((baseProof/'manifest.json').read_text())
 assert tree(old)==m['output_tree']==a.expected_base_tree and len(old)==1893 and len(m['records'])==151
 shutil.copytree(source,out,copy_function=os.link);proof.mkdir()
 for p in sorted(baseProof.iterdir()):
  if p.name!='manifest.json':
   assert p.is_file() and not p.is_symlink();os.link(p,proof/p.name)
 oldMarker=b'if(material=="minecraft:dirt_with_roots")allowed=true;'
 newMarker=oldMarker+b'if(material=="minecraft:rooted_dirt")allowed=true;'
 changed={};total=0
 for root,r in m['records'].items():
  name=r['script'];raw=(source/name).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['script_sha256']
  # Source writes are explicit lowercase block(...); getBlock has uppercase B.
  lines=raw.splitlines(keepends=True)
  boundary=next(i for i,line in enumerate(lines) if re.search(rb'(?<![A-Za-z])block\(',line))
  prefix=b''.join(lines[:boundary]);suffix=b''.join(lines[boundary:]);assert b'block(' in suffix
  n=prefix.count(oldMarker)
  if not n:continue
  assert b'if(material=="minecraft:rooted_dirt")allowed=true;' not in prefix
  fixed=prefix.replace(oldMarker,newMarker)+suffix
  dest=out/name;tmp=dest.with_name(dest.name+'.canonical-alias');tmp.write_bytes(fixed);os.replace(tmp,dest)
  assert dest.read_bytes().endswith(suffix)
  digest=hashlib.sha256(fixed).hexdigest();changed[name]={'old':r['script_sha256'],'new':digest,'aliasGuardOccurrences':n,'unchangedGeometryActorSuffixSHA256':hashlib.sha256(suffix).hexdigest()}
  r['script_sha256']=digest;total+=n
 new=mapping(out);assert old.keys()==new.keys() and set(changed)=={k for k in old if old[k]!=new[k]} and mapping(source)==old
 result=dict(scope='exact physical-material alias correction only; no natural admission, original authored geometry/actor suffix byte-exact',baseQualityTree=tree(old),candidateTree=tree(new),packFiles=len(new),scriptChanges=len(changed),guardOccurrences=total,changed=changed)
 m['output_tree']=result['candidateTree'];m['canonicalAliasOverlay']={k:v for k,v in result.items() if k!='changed'}
 (proof/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');(proof/'alias-delta.json').write_text(json.dumps(result,indent=2)+'\n')
 if a.archive:
  archive=a.archive.resolve();assert not archive.exists() and not any(x in archive.parents for x in (source,baseProof,out,proof))
  with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
   for name in sorted(new):
    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
    z.writestr(info,(out/name).read_bytes())
  with zipfile.ZipFile(archive) as z:
   assert z.testzip() is None and len(z.namelist())==len(new) and set(z.namelist())==set(new)
   for name,digest in new.items():
    with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
  print('CANONICAL_ALIAS_EXACT_ARCHIVE',sha(archive),archive.stat().st_size,len(new))
 print({k:v for k,v in result.items() if k!='changed'})
if __name__=='__main__':main()
