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

raw={id:pathlib.Path(p).read_bytes() for id,p in zip(['18461787962','18460994042','18457217207'],sys.argv[1:])}
assert H(raw['18461787962'])=='553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559'
assert H(raw['18460994042'])=='34eff0186766a12ccbeef35cc1b084d15461fbf836050e35c26db6d37d97d2ed'
assert H(raw['18457217207'])=='649441a3fdc410a86470c122841fa3877fc5fdfff55ff7e50bfeb39744b9835e'
z=openzip(raw['18461787962']);pins={"build782/compose-proof.json":"18b7097838f8cbd1d31475e4b969ba7d8da16ca8bc4a898e05c5e523c554da42","build782/raw-guard.log":"0c29679ffac6086f8af3e4eeebcb1241022939003c363faf811103c5f1341ede","build782/NetworkReadinessProbe.jar":"4fd5a23cbbd80d51c4e184b552a41bfdd3e156f090b2b35383b3181931251345","build771/fixture-trace.jar":"fdd46dfde84fd3be21274f6acae20e81a91aa448bfc7afcbbde402d773e8614f","build771/proof/raw-gate.log":"95ccb45f4aac765d3b909c7fcabbe6cd961487674b5cab00decfa242418e1066","build776/proof/exact-metrics.json":"84e7c3403031dcb3d3a4c89781235d84f7d2fa3cd97f8adcf192b1282904e7e4","build705/767-fixture-core-sha.txt":"1c5d6bd5f4dcf31f113c611635826e6ab8205f619ae518fc16e4efb8e545bcd4","build705/767-metrics-sha.txt":"f40b6147d900fd1ceea60f944e31bc02038bc5132471f8f37f2db8a8a0f3d0bc"}
assert {n:H(z.read(n)) for n in z.namelist()}==pins
proof=json.loads(z.read('build782/compose-proof.json'))
b=openzip(raw['18460994042']);payload={n:b.read('candidate-classes/'+n) for n in proof['payloadSHA']}
assert all(H(payload[n])==h for n,h in proof['payloadSHA'].items())
m='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
core=z.read('build771/fixture-trace.jar');metrics=openzip(raw['18457217207']).read('build775/NetworkReadinessProbe.jar')
changes={n:v for n,v in payload.items() if n.startswith('org/') and n!=m};add={n:v for n,v in payload.items() if n.startswith('stage778/')}
candidate,ep=splice(core,changes,add);mc,mp=splice(metrics,{m:payload[m]}, {})
assert ep==proof['engine'] and mp==proof['metrics']
assert H(candidate)==z.read('build705/767-fixture-core-sha.txt').decode().strip()
assert H(mc)==z.read('build705/767-metrics-sha.txt').decode().strip()
assert mc==z.read('build782/NetworkReadinessProbe.jar')
guard=z.read('build782/raw-guard.log').decode().splitlines()
assert [l for l in guard if l.startswith('P121_STAGE778B_BUILD_GUARD')]==['P121_STAGE778B_BUILD_GUARD mode='+mode+' setupOnly=true ordinalPlanExact=true noServerOrLevelStarted=true' for mode in ('off','positive','missing-marker')]
assert sum('P121_STAGE763_PROFILE_READY ' in l for l in guard)==2 and sum('P121_STAGE763_PROFILE_REFUSE guard=IllegalStateException' in l for l in guard)==1
assert 'P121_STAGE773C_EXACT_RAW_GATE classes=17 unchangedMethods=142 allowedChanged=13 unallowed=0 oldAndNewClassPins=47 nativeRunBeforeGate=false' in z.read('build771/proof/raw-gate.log').decode()
g=json.loads(z.read('build776/proof/exact-metrics.json'));assert g['actualCandidateEngineTracePins'] and g['exactGuardBuildEvidence'] and g['noNativeRunHere']
print(json.dumps({'actualBuildArtifactSHA':H(raw['18461787962']),'artifactMemberPins':pins,'independentFullFixtureRawExactInverse':True,'engine':ep,'metrics':mp,'actualMetricsCandidateByteExact':True,'setupGuardLog':guard,'nativeRun':False,'nativeActivationAuthorized':False},indent=2))
