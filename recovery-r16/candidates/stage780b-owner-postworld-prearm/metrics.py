#!/usr/bin/env python3
"""Exact archived Stage775b metrics main insertion plus new bridge entry; raw unrelated local records retained."""
import importlib.util,pathlib,zipfile,copy,sys,json,hashlib,io,struct,zlib
base=pathlib.Path(__file__).resolve().parents[1]
P=base/'stage777-publisher-branch-build/transform.py'
spec=importlib.util.spec_from_file_location('t777',P);t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
Q=base/'stage775b-owner-composition-raw-zip/overlay_raw.py'
spec2=importlib.util.spec_from_file_location('r775',Q);r=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(r)
M='org/powernukkitx/terra/probe/R16NetworkReadinessProbe'
B='org/powernukkitx/terra/probe/Stage780bPersistPrepareBridge'
K=('onEnable','()V');OLD='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21';JAR='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'
DESC='(Lorg/powernukkitx/Server;Lorg/powernukkitx/plugin/Plugin;)Z'
h=t.h
def utfify(x):
 if isinstance(x,tuple):
  if len(x)==2 and x[0]==1:return bytes.fromhex(x[1]).decode()
  return tuple(utfify(v) for v in x)
 return x
def transform(old):
 assert h(old)==OLD;e=t.Editor(old);cf=e.cf
 ac,attrs=cf.methods[K];ms,ml,code,rows,handlers,nested=t.decode(cf,attrs)
 assert len(rows)==266 and h(code)=='154ece2533abbb8430b422295f4430e67768b1a5ae1239c77af6f22cd35adcb1' and not handlers
 assert rows[250][0]==590 and rows[249][0]==587
 assert all((not a or op not in t.raw.BR2 or a[0][1]<590) for p,op,c,a,x in rows)
 assert set(nested)<={'LineNumberTable','LocalVariableTable','LocalVariableTypeTable','StackMapTable'}
 sem=t.raw.method(cf,K,cf.methods[K])[0];assert all(x[0]<250 for x in sem['stackMap'])
 insert=b'\x2a\xb6'+t.U(e.ref(10,M,'getServer','()Lorg/powernukkitx/Server;'))+b'\x2a\xb8'+t.U(e.ref(10,B,'prepare',DESC))+b'\x57'
 newcode=code[:590]+insert+code[590:];ix=next(i for i,m in enumerate(e.methods) if e.key(m)==K)
 e.methods[ix]=e.member(K,ac,{**attrs,'Code':t.codeattr(e,ms,ml,newcode,handlers,{'StackMapTable':nested['StackMapTable']})})
 out=e.output();a=t.CF(old);b=t.CF(out)
 assert set(a.methods)==set(b.methods) and a.fields==b.fields and a.attrs==b.attrs and a.interfaces==b.interfaces and a.this==b.this and a.super==b.super
 for k in a.methods:
  if k!=K:assert a.methods[k]==b.methods[k],k
 orig=t.raw.method(a,K,a.methods[K])[0];new=t.raw.method(b,K,b.methods[K])[0]
 expected=[(0x2a,()),(0xb6,((10,(7,M),(12,'getServer','()Lorg/powernukkitx/Server;')),)),(0x2a,()),(0xb8,((10,(7,B),(12,'prepare',DESC)),)),(0x57,())]
 assert [utfify(x) for x in new['instructions'][250:255]]==expected
 inv=copy.deepcopy(new);del inv['instructions'][250:255];assert inv==orig
 print('P121_STAGE780B_METRICS_INVERSE exact onEnable only, original266 inserted5 unchangedMethods='+str(len(a.methods)-1)+' frames/handlers exact')
 return out
def overlay(old,main,bridge):
 a=r.openzip(old);ac,al,eo=r.records(old,a);mn=M+'.class';bn=B+'.class'
 assert len(a.namelist())==9 and bn not in a.namelist()
 oldi=a.getinfo(mn);assert oldi.flag_bits==0x808 and oldi.compress_type==zipfile.ZIP_DEFLATED
 cc=zlib.compressobj(9,zlib.DEFLATED,-15);comp=cc.compress(main)+cc.flush();assert zlib.decompress(comp,-15)==main
 crc=zlib.crc32(main)&0xffffffff
 data=bytearray();offs={}
 for info in sorted(a.infolist(),key=lambda i:i.header_offset):
  n=info.filename;offs[n]=len(data)
  if n==mn:data+=al[n]['header']+comp+struct.pack('<4s3I',b'PK\x07\x08',crc,len(comp),len(main))
  else:data+=al[n]['record']
 # New bridge stored entry added only at end of local record sequence.
 name=bn.encode();bc=zlib.crc32(bridge)&0xffffffff;offs[bn]=len(data)
 local=struct.pack('<4s5H3I2H',b'PK\x03\x04',20,0x800,0,0,0x21,bc,len(bridge),len(bridge),len(name),0)+name+bridge
 data+=local;newcd=len(data)
 for n in a.namelist():
  x=bytearray(ac[n]);struct.pack_into('<I',x,42,offs[n])
  if n==mn:struct.pack_into('<3I',x,16,crc,len(comp),len(main))
  data+=x
 central=struct.pack('<4s6H3I5H2I',b'PK\x01\x02',20,20,0x800,0,0,0x21,bc,len(bridge),len(bridge),len(name),0,0,0,0,0,offs[bn])+name
 data+=central
 tail=bytearray(eo);struct.pack_into('<2H2I',tail,8,10,10,len(data)-newcd,newcd);data+=tail
 out=bytes(data);b=r.openzip(out);bcen,bl,be=r.records(out,b)
 assert b.namelist()==a.namelist()+[bn] and b.read(mn)==main and b.read(bn)==bridge
 for n in a.namelist():
  expect=bytearray(ac[n]);struct.pack_into('<I',expect,42,offs[n])
  if n==mn:
   struct.pack_into('<3I',expect,16,crc,len(comp),len(main));assert bl[n]['header']==al[n]['header']
  else:
   assert bl[n]['record']==al[n]['record'] and b.read(n)==a.read(n)
  assert bytes(expect)==bcen[n]
 assert bl[bn]['record']==local and bcen[bn]==central and be==bytes(tail)
 return out
oldpath,bridgepath,outpath,proofpath=map(pathlib.Path,sys.argv[1:]);old=oldpath.read_bytes();bridge=bridgepath.read_bytes()
assert h(old)==JAR and bridge[:8]==b'\xca\xfe\xba\xbe\x00\x00\x00E'
with zipfile.ZipFile(io.BytesIO(old)) as z:
 assert h(z.read('org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'))=='24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105'
 main=transform(z.read(M+'.class'))
out=overlay(old,main,bridge);assert out==overlay(old,main,bridge)
with outpath.open('xb') as f:f.write(out)
p={'METRICS_SHA':h(out),'MAIN_SHA':h(main),'BRIDGE_SHA':h(bridge),'actualOldMetricsSHA':JAR,'unchangedRawLocalRecords':8,'originalStage775bHelperExact':True,'nativeRun':False}
proofpath.write_text(json.dumps(p,indent=2,sort_keys=True)+'\n');print('P121_STAGE780B_METRICS_EXACT '+json.dumps(p,sort_keys=True))
