#!/usr/bin/env python3
"""Compare already-closed derived index trees by every shard path and byte. Never opens or changes WAL."""
import argparse,hashlib,json,pathlib as P,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument('first',type=P.Path);p.add_argument('second',type=P.Path)
def digests(root):
 if root.is_symlink() or not root.is_dir():raise ValueError('invalid root')
 out={};size=0
 for f in root.rglob('*'):
  if f.is_symlink():raise ValueError('link not allowed')
  if f.is_dir():continue
  name=str(f.relative_to(root))
  if not re.fullmatch(r'[a-z][a-z0-9_-]{0,31}/[0-9a-f]{2}/[0-9a-f]{2}\.idx',name) or not f.is_file():raise ValueError('not a registered shard: '+name)
  size+=f.stat().st_size
  if len(out)>=32768 or size>320*1024*1024:raise ValueError('evidence index budget exceeded')
  with f.open('rb') as s:out[name]=hashlib.file_digest(s,'sha256').hexdigest()
 if not out:raise ValueError('no shards')
 return out,size
a=p.parse_args();aa,sa=digests(a.first);bb,sb=digests(a.second);total=hashlib.sha256()
for path,digest in sorted(aa.items()):total.update(path.encode()+b'\0'+bytes.fromhex(digest))
result={'sourceShards':len(aa),'candidateShards':len(bb),'sourceBytes':sa,'candidateBytes':sb,'sourceTree':total.hexdigest(),'allShardPathsAndBytesMatch':aa==bb}
print(json.dumps(result,indent=2));raise SystemExit(0 if aa==bb else 1)
