#!/usr/bin/env python3
"""Exact metrics onEnable prearm composition; no lifecycle/scheduler replacement."""
import importlib.util,pathlib,zipfile,copy,sys,json,hashlib
P=pathlib.Path(__file__).resolve().parents[1]/'stage777-publisher-branch-build/transform.py'
spec=importlib.util.spec_from_file_location('t777',P);t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
M='org/powernukkitx/terra/probe/R16NetworkReadinessProbe';H=t.H;K=('onEnable','()V')
OLD='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21';JAR='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
DESC='(Lorg/powernukkitx/Server;Lorg/powernukkitx/plugin/Plugin;)Z'
def require(x,m):assert x,m
def utfify(x):
 if isinstance(x,tuple):
  if len(x)==2 and x[0]==1:return bytes.fromhex(x[1]).decode()
  return tuple(utfify(v) for v in x)
 return x
def transform(old):
 require(t.h(old)==OLD,'exact metrics original');e=t.Editor(old);cf=e.cf
 ac,attrs=cf.methods[K];ms,ml,code,rows,handlers,nested=t.decode(cf,attrs)
 require(len(rows)==266 and t.h(code)=='154ece2533abbb8430b422295f4430e67768b1a5ae1239c77af6f22cd35adcb1' and not handlers,'exact original onEnable raw')
 require(rows[250][0]==590 and rows[249][0]==587,'exact validated setup insertion')
 require(all((not a or op not in t.raw.BR2 or a[0][1]<590) for p,op,c,a,x in rows),'no jump across insert')
 require(set(nested)<= {'LineNumberTable','LocalVariableTable','LocalVariableTypeTable','StackMapTable'},'code metadata')
 rawsem=t.raw.method(cf,K,cf.methods[K])[0]
 require(all(x[0]<250 for x in rawsem['stackMap']),'no frame beyond insert')
 insertion=b'\x2a\xb6'+t.U(e.ref(10,M,'getServer','()Lorg/powernukkitx/Server;'))+b'\x2a'+e.call('prepare',DESC)+b'\x57'
 newcode=code[:590]+insertion+code[590:];ix=next(i for i,m in enumerate(e.methods) if e.key(m)==K)
 e.methods[ix]=e.member(K,ac,{**attrs,'Code':t.codeattr(e,ms,ml,newcode,handlers,{'StackMapTable':nested['StackMapTable']})})
 out=e.output();proof(old,out);return out
def proof(old,new):
 a=t.CF(old);b=t.CF(new)
 require(set(a.methods)==set(b.methods) and a.fields==b.fields and a.attrs==b.attrs and a.interfaces==b.interfaces and a.this==b.this and a.super==b.super,'all class metadata')
 for k in a.methods:
  if k!=K:require(a.methods[k]==b.methods[k],'raw non-target exact '+str(k))
 o=t.raw.method(a,K,a.methods[K])[0];n=t.raw.method(b,K,b.methods[K])[0];inst=n['instructions']
 expect=[
  (0x2a,()),(0xb6,((10,(7,M),(12,'getServer','()Lorg/powernukkitx/Server;')),)),
  (0x2a,()),(0xb8,((10,(7,H),(12,'prepare',DESC)),)),(0x57,())]
 require([utfify(x) for x in inst[250:255]]==expect,'exact prepare call')
 x=copy.deepcopy(n);del x['instructions'][250:255]
 require(x==o,'full original onEnable inverse')
 print('P121_STAGE777B_METRICS_INVERSE_PASS originalInstructions=266 inserted=5 unchangedMethods='+str(len(a.methods)-1)+' originalHandlers=0 frameExact=true')
def overlay(oldbytes):
 require(t.h(oldbytes)==JAR,'metrics exact archived jar')
 import io
 stream=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(oldbytes)) as a,zipfile.ZipFile(stream,'w') as b:
  require(a.testzip() is None and len(a.namelist())==len(set(a.namelist())),'metrics CRC/unique')
  out=transform(a.read(M+'.class'))
  # Fixed stored ZIP avoids timestamps/compressor-dependent pin. Same member metadata/path order.
  for info in a.infolist():
   copyinfo=copy.copy(info);copyinfo.compress_type=zipfile.ZIP_STORED
   b.writestr(copyinfo,out if info.filename==M+'.class' else a.read(info))
 data=stream.getvalue()
 with zipfile.ZipFile(io.BytesIO(oldbytes)) as a,zipfile.ZipFile(io.BytesIO(data)) as b:
  require(a.namelist()==b.namelist() and b.testzip() is None,'jar member list/CRC')
  require({n for n in a.namelist() if a.read(n)!=b.read(n)}=={M+'.class'},'exact metrics one changed entry')
 return data,out
if __name__=='__main__':
 source,dest=map(pathlib.Path,sys.argv[1:]);data,out=overlay(source.read_bytes());dest.write_bytes(data);print('P121_STAGE777B_METRICS_IMAGE classSHA='+t.h(out)+' jarSHA='+t.h(data))
