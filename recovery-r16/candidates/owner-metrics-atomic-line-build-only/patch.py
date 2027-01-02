#!/usr/bin/env python3
"""Prospective exact capture-only metric callsite patch. No server, no historical log edits."""
import hashlib,io,json,pathlib,re,struct,sys,zipfile
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent
repo=here.parent.parent.parent
# Exact already-reviewed parser and raw ZIP splicer, no altered copies.
def load(path,sha):
 b=path.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 ns={'__name__':'capture_contract_dependency'};exec(compile(b,str(path),'exec'),ns);return ns
raw=load(repo/'recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py','7c4ead185f8ece3862f809be138983919088e015')
sp=load(repo/'recovery-r16/candidates/stage782-heartbeat-native-contrast-design/raw_splice.py','305bbd032b56f30d5193401ffdf9591a1711d739')
CF,R,insns=raw['CF'],raw['R'],raw['insns']
PRE='org/powernukkitx/terra/probe/'
MAIN=PRE+'R16NetworkReadinessProbe.class'
HELPER=PRE+'AtomicMetricLine.class'
OWNER=PRE+'AtomicMetricLine'
D0='(Ljava/lang/String;[Ljava/lang/Object;)Ljava/io/PrintStream;'
D1='(Ljava/util/Locale;Ljava/lang/String;[Ljava/lang/Object;)Ljava/io/PrintStream;'
S0='(Ljava/io/PrintStream;'+D0[1:]
S1='(Ljava/io/PrintStream;'+D1[1:]
# method descriptor, Code length/SHA, PC, old invocation bytes, exact format PC and contents.
ROWS={
 ('login','(Lorg/powernukkitx/event/player/PlayerLoginEvent;)V'):(70,'4e5e511507adca7a00c76560ae22371e8de8dd5c7615d57c6bec2b2c141939f6',[
  (65,'b60169',44,'P121_LOCAL_IDENTITY name=%s uuid=%s%n')]),
 ('sample','()V'):(541,'a1999a60438fcea93b35840994e95d2759797510668a071d396502dea457d3ca',[
  (151,'b601a8',36,'P121_TICK_SAMPLE intervalMs=%.2f tps=%.2f compute=%d active=%d queued=%d atMs=%d heapUsed=%d heapMax=%d%n'),
  (294,'b60169',254,'P121_LOCAL_DUAL connected=%d distinct=%d online=%d%n'),
  (467,'b60169',422,'P121_LOCAL_NAME_INDEX name=%s uuid=%s matched=%s%n'),
  (527,'b60169',493,'P121_LOCAL_INVENTORY name=%s id=%s count=%d%n')]),
 ('sampleCacheMode','(Lorg/powernukkitx/level/Level;)V'):(404,'89ccdd83c08c6ba36b083a2475ab4600ccd2bbb3c0f96f75e494253ee9426cae',[
  (377,'b60169',338,'P121_STAGE705_CACHE_MODE enabled=%s shadow=%s header=%s closeOwner=%s%n')]),
 ('sampleLevelCadence','(Lorg/powernukkitx/level/Level;)V'):(197,'6dd79ba3b56828eaeac83514a644221dcab1aca8af4d2ac6efc29ee8aeb6ef4f',[
  (169,'b601a8',41,'P121_ACTUAL_LEVEL_CADENCE auto=%s threaded=%s base=%d limit=%d serverTick=%d schedulerTick=%d rate=%d counter=%d lastMs=%.3f levelTps=%.3f atMs=%d%n')]),
 ('samplePlayer','(Lorg/powernukkitx/Player;)V'):(1486,'e24b36470d2deb9d34919ef2d8fdb4b676e9cad28c31f2a73d664405ef64f6ec',[
  (66,'b601a8',6,'R16_MOTION_POS name=%s x=%.3f y=%.3f z=%.3f flying=%s%n'),
  (687,'b601a8',554,'P121_SURVIVAL_STATE name=%s x=%.3f y=%.3f z=%.3f survival=%s flying=%s grounded=%s sprint=%s nearReady=%d nearUsed=%d atMs=%d health=%.3f%n'),
  (750,'b601a8',697,'P121_NEAR_SAMPLE center=%d,%d ready=%d sent=%d demand=%d holes=%s%n'),
  (1466,'b60169',1239,'R16_NETWORK_READINESS center=%d,%d view=%d visible=%d physical=%d states=%s physicalStates=%s complete=%d light=%d available=%d publicationPending=%d ready=%d sendQueue=%d readyQueue=%d loading=%d inFlight=%d sentSet=%d sent=%d threshold=%s chunkLoadCount=%s respawnReady=%s spawned=%s%n')])
}
DONORS={
 'publisher':(53514,'8a897d7f18642a591347832bf9d646e811123288679398fe5fd62b8ff5710a7a','build777b/NetworkReadinessProbe.jar','bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04','8802db3212329dee5fca8267a88f17536123e5ec1e50d454d85d212c4fc63191','a9253b9c027758906e4f1cfbc511c90b83eb9f0acc0d1ac2ce97a4382b60dc53'),
 'heartbeat':(89805706,'553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559','build782/NetworkReadinessProbe.jar','4fd5a23cbbd80d51c4e184b552a41bfdd3e156f090b2b35383b3181931251345','761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21','436df2fb609a40cae3607767c59c1c4c23293e433a79629b3e149d018f702162')
}
def ref(cf,i):
 t,cl,nt=cf.cp[i]
 assert t in (9,10,11) and cf.cp[cl][0]==7 and cf.cp[nt][0]==12
 return cf.utf(cf.cp[cl][1]),cf.utf(cf.cp[nt][1]),cf.utf(cf.cp[nt][2])
def strconstant(cf,i):
 assert cf.cp[i][0]==8;return cf.utf(cf.cp[i][1])
def codepos(b,cf):
 r=R(b);assert r.u4()==0xcafebabe;r.take(4);n=r.u2();assert n==len(cf.cp)
 i=1
 while i<n:
  tag=r.u1()
  if tag==1:r.take(r.u2())
  elif tag in (3,4):r.take(4)
  elif tag in (5,6):r.take(8)
  elif tag in (7,8,16,19,20):r.take(2)
  elif tag in (9,10,11,12,17,18):r.take(4)
  elif tag==15:r.take(3)
  else:raise AssertionError(tag)
  i+=2 if tag in (5,6) else 1
 end=r.p;r.take(6);r.take(2*r.u2())
 def attrs():
  p={}
  for _ in range(r.u2()):
   name=cf.utf(r.u2());sz=r.u4();start=r.p;r.take(sz);assert name not in p;p[name]=(start,sz)
  return p
 for _ in range(r.u2()):r.take(6);attrs()
 methods={}
 for _ in range(r.u2()):
  r.u2();name=cf.utf(r.u2());desc=cf.utf(r.u2());a=attrs()
  if 'Code' in a:
   pos,sz=a['Code'];q=R(b[pos:pos+sz]);q.take(4);ln=q.u4();code=q.take(ln);methods[name,desc]=(pos+8,code)
 attrs();r.done();return end,methods
def u2(n):return struct.pack('>H',n)
def utf(s):
 b=s.encode('ascii');return b'\x01'+u2(len(b))+b
def patch_class(b,expected):
 assert H(b)==expected;cf=CF(b);end,methods=codepos(b,cf);cpn=len(cf.cp)
 extra=[utf(OWNER),b'\x07'+u2(cpn),utf('printf'),utf(S0),b'\x0c'+u2(cpn+2)+u2(cpn+3),b'\x0a'+u2(cpn+1)+u2(cpn+4),utf(S1),b'\x0c'+u2(cpn+2)+u2(cpn+6),b'\x0a'+u2(cpn+1)+u2(cpn+7)]
 changed=bytearray(b[end:]);calls=[];all_old=[]
 for key,(pos,code) in methods.items():
  rs=insns(cf,code)[0];rmap={r[0]:r for r in rs}
  for pc,op,_,_,hexraw in rs:
   if op==0xb6 and ref(cf,int(hexraw[2:],16))[:2]==('java/io/PrintStream','printf'):all_old.append((key,pc))
  if key not in ROWS:continue
  length,sha,sites=ROWS[key];assert len(code)==length and H(code)==sha
  for pc,old,fmtpc,fmt in sites:
   assert code[pc:pc+3].hex()==old and rmap[pc][1]==0xb6
   desc=D1 if old=='b601a8' else D0
   assert ref(cf,int(old[2:],16))==('java/io/PrintStream','printf',desc)
   f=rmap[fmtpc];assert f[1] in (0x12,0x13) and strconstant(cf,int(f[4][2:],16))==fmt
   idx=cpn+8 if desc==D1 else cpn+5;new=b'\xb8'+u2(idx)
   off=pos+pc-end;assert changed[off:off+3]==bytes.fromhex(old);changed[off:off+3]=new
   calls.append({'method':key[0],'descriptor':key[1],'pc':pc,'old':old,'new':new.hex(),'fmtPC':fmtpc,'format':fmt,'explicitLocale':desc==D1})
 expected_sites={(k,pc) for k,(_,_,sites) in ROWS.items() for pc,_,_,_ in sites}
 assert len(all_old)==len(calls)==len(expected_sites)==11 and set(all_old)==expected_sites
 out=b[:8]+u2(cpn+len(extra))+b[10:end]+b''.join(extra)+bytes(changed)
 assert H(out)=={'8802db3212329dee5fca8267a88f17536123e5ec1e50d454d85d212c4fc63191':'43c17e885d960fe3246c75c9a80e574c4e88bdc2b9b3a962bd1145e901d8619e','761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21':'e0db2de8835ee42cc7505446ac8003875ab312c2a3e839f9e39830af99b15ae8'}[expected]
 cf2=CF(out);end2,methods2=codepos(out,cf2)
 assert cf.cp==cf2.cp[:cpn] and cf.attrs==cf2.attrs and cf.fields==cf2.fields and cf.access==cf2.access and cf.this==cf2.this and cf.super==cf2.super and cf.interfaces==cf2.interfaces
 assert set(cf.methods)==set(cf2.methods) and set(methods)==set(methods2)
 inverse=bytearray(out[end2:])
 for c in calls:
  key=(c['method'],c['descriptor']);pos,code=methods2[key];pc=c['pc']
  assert code[pc:pc+3].hex()==c['new']
  assert ref(cf2,int(c['new'][2:],16))==(OWNER,'printf',S1 if c['explicitLocale'] else S0)
  off=pos+pc-end2;inverse[off:off+3]=bytes.fromhex(c['old'])
 assert b[:end]+inverse==b
 unaffected=[]
 for key,(access,a) in cf.methods.items():
  access2,a2=cf2.methods[key];assert access==access2
  if key not in ROWS:assert a==a2;unaffected.append(key[0]+key[1]);continue
  assert set(a)==set(a2) and all(a[x]==a2[x] for x in a if x!='Code')
  restored=bytearray(a2['Code'])
  for c in calls:
   if (c['method'],c['descriptor'])==key:restored[8+c['pc']:11+c['pc']]=bytes.fromhex(c['old'])
  assert bytes(restored)==a['Code']
 assert all(not(op==0xb6 and ref(cf2,int(hx[2:],16))[:2]==('java/io/PrintStream','printf')) for _,code in methods2.values() for _,op,_,_,hx in insns(cf2,code)[0])
 return out,{'oldSHA':expected,'newSHA':H(out),'constantPoolPrefixExact':True,'exactWholeClassInverse':True,'unaffectedMethods':unaffected,'calls':calls}
def verify_source(source):
 b=source.read_bytes();assert H(b)=='636026a3416cbc444080cef08ab3fa3ff5ae902c8751fac8a91044ef20b875c7'
 actual=re.findall(r'System\.out\.printf\(\s*(Locale\.ROOT,\s*)?"([^"]+)"',b.decode())
 expected=[(old=='b601a8',fmt) for _,_,sites in ROWS.values() for _,old,_,fmt in sites]
 assert len(actual)==11 and sorted((bool(loc),fmt) for loc,fmt in actual)==sorted(expected)
 return H(b)
def donor(label,archive):
 size,sha,member,jsha,main,owner=DONORS[label]
 assert len(archive)==size and H(archive)==sha
 z=sp['openzip'](archive);assert len(z.namelist())==(15 if label=='publisher' else 8)
 jar=z.read(member);assert H(jar)==jsha
 j=sp['openzip'](jar);assert len(j.namelist())==9 and H(j.read(MAIN))==main and H(j.read(PRE+'Stage763OwnerPhaseProbe.class'))==owner
 cf=CF(j.read(PRE+'Stage763OwnerPhaseProbe.class'))
 for key,a in cf.methods.values():
  if 'Code' not in a:continue
  q=R(a['Code']);q.take(4);code=q.take(q.u4())
  assert not any(op==0xb6 and ref(cf,int(hx[2:],16))[:2]==('java/io/PrintStream','printf') for _,op,_,_,hx in insns(cf,code)[0])
 return jar,j,main,z
def main(argv):
 src,helper,publisher,heartbeat,out=map(P,argv);out.mkdir(exist_ok=True)
 source=verify_source(src);hb=helper.read_bytes();hc=CF(hb)
 assert hc.utf(hc.cp[hc.this][1])==OWNER
 assert all(hc.methods['printf',d][0]&9==9 for d in (S0,S1))
 proof={'scope':'build only; capture candidate; native activation forbidden','sourceSHA':source,'helperSHA':H(hb),'noNativeRun':True,'noHistoricalLogReparse':True,'arms':{}}
 for label,path in [('publisher',publisher),('heartbeat',heartbeat)]:
  jar,j,main,z=donor(label,path.read_bytes());new,cp=patch_class(j.read(MAIN),main)
  output,zproof=sp['splice'](jar,{MAIN:new},{HELPER:hb})
  (out/(label+'-metrics-capture-only.jar')).write_bytes(output)
  proof['arms'][label]={'class':cp,'rawZip':zproof}
  if label=='heartbeat':
   core=z.read('build771/fixture-trace.jar');assert H(core)=='fdd46dfde84fd3be21274f6acae20e81a91aa448bfc7afcbbde402d773e8614f';(out/'link-core.jar').write_bytes(core)
  else:
   prefix='build777b/classes/'
   for i in z.namelist():
    if i.startswith(prefix) and i.endswith('.class'):
     p=out/'publisher-link'/i[len(prefix):];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(i))
 (out/'patch-proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 print('P121_ATOMIC_METRIC_PATCH both exact class inverse and 11 sites, no native')
if __name__=='__main__':main(sys.argv[1:])
