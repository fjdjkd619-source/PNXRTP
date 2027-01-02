#!/usr/bin/env python3
"""Replay local exact downloaded Stage767 archive; original source unchanged."""
import sys
import urllib.request,io,zipfile,json,hashlib,gzip,struct,ctypes,collections
u=sys.argv[1]
data=open(u,'rb').read();assert len(data)==13346301 and hashlib.sha256(data).hexdigest()=='b62cab1072e4e4efd4c58afd4dae6e0850dfbda9eb9404b4964a1cf366f757c2';z=zipfile.ZipFile(io.BytesIO(data));assert z.testzip() is None
lib=ctypes.CDLL('libabsl_crc32c.so.20240722');crc=lib._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
assert crc(b'123456789',9)==0xe3069283
maps={};raws={}
for m in ['off','off-cold','on']:
 p='pair-evidence/'+m+'/';d=json.loads(z.read(p+'result.json'));g=z.read(p+'stage743-stopped-wal.gz');w=gzip.decompress(g);meta=d['stage743WalArchive']
 assert len(g)==meta['gzipSize'] and hashlib.sha256(g).hexdigest()==meta['gzipSha256']
 assert len(w)==meta['rawSize'] and hashlib.sha256(w).hexdigest()==meta['rawSha256']
 n=0;i=0;acks={};worlds=set();types=collections.Counter()
 while i<len(w):
  magic,size=struct.unpack_from('!II',w,i);assert magic==0x50584a31 and size>=14
  b=w[i+8:i+8+size];c=struct.unpack_from('!I',w,i+8+size)[0];i+=12+size;n+=1
  assert crc(b,len(b))==c and b[0]==4 and int.from_bytes(b[2:10],'big',signed=True)==n
  kind=b[1];types[kind]+=1
  if kind!=4:continue
  l=int.from_bytes(b[10:14],'big',signed=True);worlds.add(b[14:14+l].decode());x,y,j=struct.unpack_from('!iii',b,14+l);dg=b[26+l:].decode();key=f'{x},{y}'
  assert len(dg)==j==64 and acks.get(key,dg)==dg
  acks[key]=dg
 assert n==d['walFrames'] and acks==d['acks']
 maps[m]=acks;raws[m]=d['raw']
 print(m,i,n,dict(types),len(acks),len(raws[m]),worlds)
print('coldPreserved',len(maps['off']),all(maps['off-cold'].get(k)==v for k,v in maps['off'].items()),'fresh-cold raw overlap',len(set(raws['off'])&set(raws['off-cold'])))

