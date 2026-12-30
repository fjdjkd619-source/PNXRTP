from pathlib import Path
import sys,struct,hashlib,zlib
old,new=map(Path,sys.argv[1:])
def entries(p):
 data=p.read_bytes()
 magic,version,count,size=struct.unpack_from('>4I',data)
 assert magic==0x50584A49 and version==1 and 0<=count<=4096 and len(data)==20+size
 off=16
 for _ in range(count):
  klen,vlen=struct.unpack_from('>2I',data,off);off+=8
  assert 0<klen<=4096 and 0<vlen<=64*1024*1024 and off+klen+vlen<=len(data)-4
  key=data[off:off+klen];off+=klen;value=data[off:off+vlen];off+=vlen
  yield key,value
 assert off==len(data)-4
a={p.relative_to(old):p for p in old.rglob('*.idx')}
b={p.relative_to(new):p for p in new.rglob('*.idx')}
assert set(a)==set(b), (len(a),len(b),set(a)-set(b),set(b)-set(a))
total=values=compressed=oldsize=newsize=0
for name,p in sorted(a.items()):
 q=b[name]
 if name.parts[0]!='placements':
  assert p.read_bytes()==q.read_bytes(),name
  total+=1;continue
 oldsize+=p.stat().st_size;newsize+=q.stat().st_size
 before=list(entries(p));after=list(entries(q));assert len(before)==len(after)
 for (key,raw),(key2,encoded) in zip(before,after):
  assert key==key2
  if encoded[0]==0x58:
   length,crc=struct.unpack_from('>II',encoded,1);assert length==len(raw) and 1024<=length<=8*1024*1024
   inf=zlib.decompressobj();out=inf.decompress(encoded[9:],length+1);assert inf.eof and not inf.unused_data and not inf.unconsumed_tail
   assert out==raw,(name,key);compressed+=1
  else:assert raw==encoded,(name,key)
  values+=1
print('EXACT_INDEX_TREE samePaths',len(a),'nonPlacementShardsByteExact',total,'placementValuesByteExact',values,'compressed',compressed,'oldPlacementBytes',oldsize,'newPlacementBytes',newsize,'savings',oldsize-newsize)
assert values==615765
