#!/usr/bin/env python3
"""Stage782 deterministic raw ZIP splice. Exact record parser reused from Stage775b overlay_raw.py; build-only packaging proof."""
import hashlib,io,json,pathlib,struct,sys,zipfile,zlib
H=lambda b:hashlib.sha256(b).hexdigest()
def need(x,reason):
 if not x:raise AssertionError(reason)
def openzip(raw):
 z=zipfile.ZipFile(io.BytesIO(raw))
 need(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),'exact ZIP CRC/unique members')
 return z
def records(raw,z):
 # Explicitly reject ZIP64, multidisk, comment/trailer ambiguity.
 need(len(raw)>=22,'EOCD')
 e=struct.unpack_from('<4s4H2IH',raw,len(raw)-22);sig,disk,cd_disk,on_disk,count,cd_size,cd_offset,comment=e
 need(sig==b'PK\x05\x06' and disk==cd_disk==comment==0 and on_disk==count==len(z.namelist()) and cd_offset==z.start_dir and cd_offset+cd_size==len(raw)-22,'exact single disk EOCD')
 p=cd_offset;central={}
 for zi in z.infolist():
  f=struct.unpack_from('<4s6H3I5H2I',raw,p)
  sig,made,ver,flags,method,tm,dt,crc,csize,usize,nlen,xlen,clen,disknum,iattr,eattr,offset=f
  q=p+46+nlen+xlen+clen
  need(sig==b'PK\x01\x02' and disknum==0 and raw[p+46:p+46+nlen].decode('utf-8')==zi.filename and (flags,method,crc,csize,usize,offset,eattr,iattr)==(zi.flag_bits,zi.compress_type,zi.CRC,zi.compress_size,zi.file_size,zi.header_offset,zi.external_attr,zi.internal_attr),'central exact fields')
  central[zi.filename]=raw[p:q];p=q
 need(p==cd_offset+cd_size,'central exact length')
 local={}
 by=sorted(z.infolist(),key=lambda i:i.header_offset)
 need(by[0].header_offset==0,'no archive prefix')
 for i,zi in enumerate(by):
  p=zi.header_offset;q=by[i+1].header_offset if i+1<len(by) else cd_offset
  f=struct.unpack_from('<4s5H3I2H',raw,p)
  sig,ver,flags,method,tm,dt,crc,csize,usize,nlen,xlen=f
  start=p+30+nlen+xlen;end=start+zi.compress_size
  need(sig==b'PK\x03\x04' and raw[p+30:p+30+nlen].decode('utf-8')==zi.filename and (flags,method)==(zi.flag_bits,zi.compress_type) and end<=q,'local exact fields')
  trailer=raw[end:q]
  if flags&8:
   need((crc,csize,usize)==(0,0,0) and trailer==struct.pack('<4s3I',b'PK\x07\x08',zi.CRC,zi.compress_size,zi.file_size),'exact signed data descriptor')
  else:
   need((crc,csize,usize)==(zi.CRC,zi.compress_size,zi.file_size) and not trailer,'exact non-descriptor local')
  local[zi.filename]={'record':raw[p:q],'header':raw[p:start],'compressed':raw[start:end],'trailer':trailer,'offset':p}
 return central,local,raw[-22:]

def splice(old,changes,additions):
 a=openzip(old);ac,al,eo=records(old,a)
 names=a.namelist();nameSet=set(names)
 need(set(changes)<=nameSet and not(set(additions)&nameSet) and not(set(changes)&set(additions)),'target sets')
 # deterministic added-member metadata; no original member metadata altered.
 donor=io.BytesIO()
 with zipfile.ZipFile(donor,'w') as z:
  for n,b in sorted(additions.items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(i,b,compresslevel=6)
 if additions:
  d=openzip(donor.getvalue());dc,dl,_=records(donor.getvalue(),d)
 else:dc={};dl={}
 local={};central={};offsets={};output=bytearray()
 for n in [i.filename for i in sorted(a.infolist(),key=lambda i:i.header_offset)]+sorted(additions):
  offsets[n]=len(output)
  if n in changes:
   i=a.getinfo(n);body=changes[n];crc=zlib.crc32(body)&0xffffffff
   need(not(i.flag_bits&1) and i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),'changed compression/encryption')
   if i.compress_type==zipfile.ZIP_STORED:comp=body
   else:
    q=zlib.compressobj(6,zlib.DEFLATED,-15);comp=q.compress(body)+q.flush()
    need(zlib.decompress(comp,-15)==body,'raw deflate exact')
   meta=(crc,len(comp),len(body));hdr=bytearray(al[n]['header'])
   if i.flag_bits&8:
    trailer=struct.pack('<4s3I',b'PK\x07\x08',*meta)
   else:
    struct.pack_into('<3I',hdr,14,*meta);trailer=b''
   local[n]=bytes(hdr)+comp+trailer
   cd=bytearray(ac[n]);struct.pack_into('<3I',cd,16,*meta);central[n]=cd
  elif n in additions:local[n]=dl[n]['record'];central[n]=bytearray(dc[n])
  else:local[n]=al[n]['record'];central[n]=bytearray(ac[n])
  output+=local[n]
 cdStart=len(output)
 allnames=names+sorted(additions)
 for n in allnames:
  struct.pack_into('<I',central[n],42,offsets[n]);output+=central[n]
 cdSize=len(output)-cdStart
 need(len(allnames)<65535 and cdStart<2**32 and cdSize<2**32,'nonZIP64 bounds')
 e=bytearray(eo);struct.pack_into('<HHII',e,8,len(allnames),len(allnames),cdSize,cdStart);output+=e
 out=bytes(output);b=openzip(out);bc,bl,be=records(out,b)
 need(b.namelist()==allnames and be==bytes(e),'final exact inventory+EOCD')
 attrs=('date_time','compress_type','create_system','create_version','external_attr','internal_attr','comment','extra','flag_bits','extract_version','reserved','volume')
 for n in allnames:
  need(bl[n]['record']==local[n] and bc[n]==bytes(central[n]),('candidate raw record exact',n))
  if n in additions:need(b.read(n)==additions[n],('added payload',n));continue
  x=a.getinfo(n);y=b.getinfo(n);need(all(getattr(x,k)==getattr(y,k) for k in attrs),('original member metadata',n))
  if n in changes:need(b.read(n)==changes[n],('changed payload',n))
  else:
   need(bl[n]['record']==al[n]['record'] and b.read(n)==a.read(n),('untouched raw local/payload',n))
   expected=bytearray(ac[n]);struct.pack_into('<I',expected,42,offsets[n]);need(bytes(expected)==bc[n],('untouched central relocation only',n))
 # Reverse using candidate's actual untouched local records and central entries with original offsets,
 # plus retained originals only for changed records. Added records omitted. Exact archive inverse.
 inv=bytearray()
 for i in sorted(a.infolist(),key=lambda i:i.header_offset):
  n=i.filename;need(len(inv)==i.header_offset,'inverse original local offset')
  inv+=al[n]['record'] if n in changes else bl[n]['record']
 need(len(inv)==a.start_dir,'inverse original central offset')
 for n in names:
  if n in changes:inv+=ac[n]
  else:
   cd=bytearray(bc[n]);struct.pack_into('<I',cd,42,al[n]['offset']);inv+=cd
 inv+=eo
 need(bytes(inv)==old,'exact raw original archive inverse')
 return out,{'originalSHA':H(old),'candidateSHA':H(out),'inverseSHA':H(bytes(inv)),'originalEntries':len(names),'changedEntries':sorted(changes),'addedEntries':sorted(additions),'untouchedRawLocalRecordsExact':len(names)-len(changes),'allOriginalMetadataExact':True,'exactArchiveInverse':True,'metadataException':'required changed CRC/sizes and central offsets; fixed added member metadata','nativeRun':False}
