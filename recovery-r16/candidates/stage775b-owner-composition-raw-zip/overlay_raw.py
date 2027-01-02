#!/usr/bin/env python3
"""Raw ZIP splice preserving all unrelated local records and central metadata exactly."""
import hashlib,io,json,pathlib,struct,sys,zipfile,zlib
H=lambda b:hashlib.sha256(b).hexdigest()
OLD='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
FAILED_OUTER='f19b2c211e622192f72f350b481551e8ebaa21ca41f77aa4184ffc98be27eeb5'
FAILED_JAR='3b48f4d1e6dcbbbe3bbd5ae858a0a8be29144e42b8830d767d40fe3053e3a817'
HELPER='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
ORIGINAL_HELPER='a9253b9c027758906e4f1cfbc511c90b83eb9f0acc0d1ac2ce97a4382b60dc53'
NEW_HELPER='24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105'
DEFLATE='96c86ef361b687fb87c2924a1744e8c54b6ba06f7cace2a3bcb53d23d46f0fd5'
MAIN='org/powernukkitx/terra/probe/R16NetworkReadinessProbe.class'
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
def build(old,donor,helper):
 a=openzip(old);d=openzip(donor)
 need(len(a.namelist())==9 and a.namelist()==d.namelist(),'old/member shape')
 ac,al,eo=records(old,a);dc,dl,_=records(donor,d)
 need(H(a.read(HELPER))==ORIGINAL_HELPER and H(a.read(MAIN))=='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21','old exact source')
 need(d.read(HELPER)==helper and len(helper)==16118 and H(helper)==NEW_HELPER and helper[:4]==b'\xca\xfe\xba\xbe' and helper[6:8]==b'\x00E','new exact compiled helper')
 comp=dl[HELPER]['compressed'];need(len(comp)==8245 and H(comp)==DEFLATE and zlib.decompress(comp,-15)==helper,'exact original captured donor compressed payload')
 oldi=a.getinfo(HELPER);newcrc=zlib.crc32(helper)&0xffffffff
 need(oldi.flag_bits==0x808 and oldi.compress_type==zipfile.ZIP_DEFLATED and len(al[HELPER]['trailer'])==16,'original descriptor form')
 delta=len(comp)-oldi.compress_size;need(delta==1213,'exact payload delta')
 output=bytearray()
 offsets={}
 for zi in sorted(a.infolist(),key=lambda i:i.header_offset):
  n=zi.filename;offsets[n]=len(output)
  if n==HELPER:
   output+=al[n]['header']+comp+struct.pack('<4s3I',b'PK\x07\x08',newcrc,len(comp),len(helper))
  else:output+=al[n]['record']
 new_cd=len(output);need(new_cd==a.start_dir+delta,'directory relocation')
 for n in a.namelist():
  c=bytearray(ac[n])
  if n==HELPER:struct.pack_into('<3I',c,16,newcrc,len(comp),len(helper))
  struct.pack_into('<I',c,42,offsets[n]);output+=c
 new_eo=bytearray(eo);struct.pack_into('<I',new_eo,16,new_cd);output+=new_eo
 final=bytes(output)
 b=openzip(final);bc,bl,be=records(final,b)
 need(a.namelist()==b.namelist() and len(final)==len(old)+delta,'final shape/size')
 attrs=('date_time','compress_type','create_system','create_version','external_attr','internal_attr','comment','extra','flag_bits','extract_version','reserved','volume')
 proof={}
 for n in a.namelist():
  x=a.getinfo(n);y=b.getinfo(n)
  need(all(getattr(x,k)==getattr(y,k) for k in attrs),('all member metadata exact',n))
  expected=bytearray(ac[n]);struct.pack_into('<I',expected,42,offsets[n])
  if n==HELPER:
   struct.pack_into('<3I',expected,16,newcrc,len(comp),len(helper))
   need(bl[n]['header']==al[n]['header'] and b.read(n)==helper and bl[n]['compressed']==comp,'helper header/descriptor body')
  else:
   need(bl[n]['record']==al[n]['record'] and b.read(n)==a.read(n),'unrelated raw local record byte-identical')
   need((x.CRC,x.file_size,x.compress_size)==(y.CRC,y.file_size,y.compress_size),'unrelated CRC/sizes exact')
  need(bytes(expected)==bc[n],('central record exact except required offset and helper CRC/sizes',n))
  proof[n]={'bodySHA':H(b.read(n)),'localRecordSHA':H(bl[n]['record']),'centralRecordSHA':H(bc[n]),'oldOffset':x.header_offset,'newOffset':y.header_offset,'rawLocalUnchanged':n!=HELPER,'changedOnlyHelperPayloadAndDescriptor':n==HELPER}
 need(be==bytes(new_eo),'EOCD exact except directory offset')
 return final,{'original':H(old),'donorFailedJar':H(donor),'candidate':H(final),'candidateSize':len(final),'changed':[HELPER],'unchanged':8,'helperSHA':H(helper),'donorDeflateSHA':H(comp),'delta':delta,'allMemberMetadataExact':True,'unrelatedRawLocalRecordsExact':True,'centralMetadataExactExceptRequiredOffsetsAndHelperCRCSizes':True,'eocdOnlyDirectoryOffsetChanged':True,'memberProof':proof,'coreOrAdapterOverlay':False,'nativeRun':False}
def main():
 base,cls,failed,out,proof=map(pathlib.Path,sys.argv[1:])
 old=base.read_bytes();helper=cls.read_bytes();outer=failed.read_bytes()
 need(len(old)==19555 and H(old)==OLD,'exact original Stage763 metrics')
 need(len(outer)==38544 and H(outer)==FAILED_OUTER,'exact failed Stage775 artifact')
 with openzip(outer) as z:
  need(len(z.namelist())==8,'failed artifact member count')
  donor=z.read('build775/NetworkReadinessProbe.jar')
  need(len(donor)==20704 and H(donor)==FAILED_JAR and z.read('build775/helper/'+HELPER)==helper,'exact donor and freshly compiled class')
 final,p=build(old,donor,helper);repeat,r=build(old,donor,helper)
 need(final==repeat and p==r,'deterministic raw splice')
 need(len(final)==20768 and H(final)=='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a','exact independently reconstructed complete metrics JAR')
 with out.open('xb') as f:f.write(final)
 p['deterministicRepeat']=True
 proof.write_text(json.dumps(p,indent=2,sort_keys=True)+'\n')
 print('P121_STAGE775B_RAW_OVERLAY',json.dumps(p,sort_keys=True))
if __name__=='__main__':main()
