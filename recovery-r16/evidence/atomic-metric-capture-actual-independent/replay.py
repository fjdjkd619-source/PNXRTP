#!/usr/bin/env python3
"""Independent actual atomic metrics capture readback; no native run."""
import hashlib,io,json,pathlib,re,struct,sys,zipfile
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent
repo=here.parent.parent.parent
def load(path,sha):
 b=path.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 ns={'__name__':'audit_dependency'};exec(compile(b,str(path),'exec'),ns);return ns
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
OUTER='b857712a6cc4ee5fcf12068d2d83ca4daf0c507e374f940435026dd07ad1815b'
PINS={
'out/capture-proof.json':'a4e181db64c544313e1e9a8bbc90ee875ae53807332588adbd8c75ff1d90c929',
'out/expected.log':'7ba26a277b822cefc8cdafa25e972b8c2ce334fc80dad01a825c43bbc78d855e',
'out/heartbeat-link.log':'3c09234d6222edb2465cd984f1bda867f5d0f4ff6af8e89e3a76925a8f69cdfc',
'out/heartbeat-metrics-capture-only.jar':'2aeac63e741d3746c3b624f933e6fdec2e70aa932f59b7f77eec43baf7402ae4',
'out/merged-regular-descriptor.log':'78ab033f8ec6fbc4469492bb59ecd2dbf4b229dbcb9ee0f8d75f09b046eedd5d',
'out/patch-proof.json':'d46e7356050f9343744028b266ff95d685e885ed4f7485363aad533b044e0efd',
'out/publisher-link.log':'3c09234d6222edb2465cd984f1bda867f5d0f4ff6af8e89e3a76925a8f69cdfc',
'out/publisher-metrics-capture-only.jar':'ede228bcb675d3362543c4011783ca741d69cc50ccee2aa7d0c4b1d0994c1718',
'out/unit.log':'df63a852fdbcc6db74b18f337491d2b81203ee21d7dd7c13f2effea32006223d',
'helper/'+HELPER:'80f4e05098ce1910f2efcd98bac2ce21716f4765c13a10b3f13da53a1403716e'
}
DONORS={
'publisher':(53514,'8a897d7f18642a591347832bf9d646e811123288679398fe5fd62b8ff5710a7a','build777b/NetworkReadinessProbe.jar','bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04','8802db3212329dee5fca8267a88f17536123e5ec1e50d454d85d212c4fc63191','43c17e885d960fe3246c75c9a80e574c4e88bdc2b9b3a962bd1145e901d8619e'),
'heartbeat':(89805706,'553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559','build782/NetworkReadinessProbe.jar','4fd5a23cbbd80d51c4e184b552a41bfdd3e156f090b2b35383b3181931251345','761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21','e0db2de8835ee42cc7505446ac8003875ab312c2a3e839f9e39830af99b15ae8')
}
SITES={'login':[65],'sample':[151,294,467,527],'sampleCacheMode':[377],'sampleLevelCadence':[169],'samplePlayer':[66,687,750,1466]}
def ref(cf,i):
 t,cl,nt=cf.cp[i];assert t in (9,10,11)
 return cf.utf(cf.cp[cl][1]),cf.utf(cf.cp[nt][1]),cf.utf(cf.cp[nt][2])
def code(a):
 r=R(a['Code']);r.take(4);return r.take(r.u4())
def cp_end(b):
 r=R(b);assert r.u4()==0xcafebabe;r.take(4);n=r.u2();i=1
 while i<n:
  t=r.u1()
  if t==1:r.take(r.u2())
  elif t in (3,4):r.take(4)
  elif t in (5,6):r.take(8)
  elif t in (7,8,16,19,20):r.take(2)
  elif t in (9,10,11,12,17,18):r.take(4)
  elif t==15:r.take(3)
  else:raise AssertionError(t)
  i+=2 if t in (5,6) else 1
 return r.p
def class_audit(old,new):
 a,b=CF(old),CF(new)
 assert a.major==b.major==69 and a.cp==b.cp[:len(a.cp)] and len(b.cp)-len(a.cp)==9
 assert a.fields==b.fields and a.attrs==b.attrs and a.access==b.access and a.this==b.this and a.super==b.super and a.interfaces==b.interfaces
 assert set(a.methods)==set(b.methods)
 ea,eb=cp_end(old),cp_end(new)
 assert old[:8]==new[:8] and old[10:ea]==new[10:ea]
 inverse=bytearray(new[eb:]);seen=[];sites=[]
 for key,(acc,attrs) in a.methods.items():
  acc2,attrs2=b.methods[key];assert acc==acc2
  if key[0] not in SITES:assert attrs==attrs2;seen.append(key[0]+key[1]);continue
  assert set(attrs)==set(attrs2) and all(attrs[n]==attrs2[n] for n in attrs if n!='Code')
  ca,cb=code(attrs),code(attrs2);ra,rb=insns(a,ca)[0],insns(b,cb)[0]
  assert len(ca)==len(cb) and len(ra)==len(rb)
  changed=[];restored=bytearray(attrs2['Code'])
  assert new.count(attrs2['Code'])==1;pos=new.index(attrs2['Code'])-eb+8;assert pos>=8
  for x,y in zip(ra,rb):
   assert x[0]==y[0]
   if x[4]==y[4]:continue
   pc=x[0];changed.append(pc)
   assert x[1]==0xb6 and y[1]==0xb8 and len(x[4])==len(y[4])==6
   o=ref(a,int(x[4][2:],16));n=ref(b,int(y[4][2:],16))
   assert o[:2]==('java/io/PrintStream','printf') and o[2] in (D0,D1)
   assert n==(OWNER,'printf',S0 if o[2]==D0 else S1)
   restored[8+pc:11+pc]=bytes.fromhex(x[4]);inverse[pos+pc:pos+pc+3]=bytes.fromhex(x[4])
   sites.append({'method':key[0],'pc':pc,'old':x[4],'new':y[4],'descriptor':n[2]})
  assert changed==SITES[key[0]] and bytes(restored)==attrs['Code']
 assert old[:ea]+inverse==old and len(sites)==11 and len(seen)==6
 return {'oldClassSHA':H(old),'newClassSHA':H(new),'changedInstructions':sites,'unchangedMethods':seen,'exactWholeClassInverse':True}
def helper_audit(hb):
 c=CF(hb);assert not c.fields and len(c.methods)==4
 refs={}
 for key,(acc,attrs) in c.methods.items():
  instr=insns(c,code(attrs))[0]
  refs[key[0]+key[1]]={'codeSHA':H(code(attrs)),'refs':[(pc,ref(c,int(x[2:],16))) for pc,op,_,_,x in instr if op in (0xb6,0xb7,0xb8)]}
 for d,fmt,pc in [(S0,D0,8),(S1,D1,9)]:
  v=refs['printf'+d]['refs']
  assert v==[(1,('java/util/Objects','requireNonNull','(Ljava/lang/Object;)Ljava/lang/Object;')),(pc,('java/lang/String','format',fmt.replace('Ljava/io/PrintStream;','Ljava/lang/String;'))),(pc+3,(OWNER,'write','(Ljava/io/PrintStream;Ljava/lang/String;)Ljava/io/PrintStream;'))]
 assert refs['write(Ljava/io/PrintStream;Ljava/lang/String;)Ljava/io/PrintStream;']['refs']==[(2,('java/io/PrintStream','charset','()Ljava/nio/charset/Charset;')),(5,('java/lang/String','getBytes','(Ljava/nio/charset/Charset;)[B')),(14,('java/io/PrintStream','write','([BII)V'))]
 return refs
def zip_audit(old,new,hb,oldsha,newsha):
 a=sp['openzip'](old);b=sp['openzip'](new);assert H(a.read(MAIN))==oldsha and H(b.read(MAIN))==newsha and b.read(HELPER)==hb
 ac,al,eo=sp['records'](old,a);bc,bl,be=sp['records'](new,b)
 names=a.namelist();assert len(names)==9 and b.namelist()==names+[HELPER]
 assert {n for n in names if a.read(n)!=b.read(n)}=={MAIN}
 attrs=('date_time','compress_type','create_system','create_version','external_attr','internal_attr','comment','extra','flag_bits','extract_version','reserved','volume')
 inv=bytearray()
 for n in sorted(names,key=lambda n:al[n]['offset']):
  assert len(inv)==al[n]['offset']
  if n!=MAIN:assert al[n]['record']==bl[n]['record']
  inv+=al[n]['record'] if n==MAIN else bl[n]['record']
 assert len(inv)==a.start_dir
 for n in names:
  assert all(getattr(a.getinfo(n),k)==getattr(b.getinfo(n),k) for k in attrs)
  cd=bytearray(bc[n]);struct.pack_into('<I',cd,42,al[n]['offset'])
  if n==MAIN:
   cd[16:28]=ac[n][16:28]
   oldhdr=al[n]['header'];newhdr=bytearray(bl[n]['header']);newhdr[14:26]=oldhdr[14:26];assert bytes(newhdr)==oldhdr
  assert bytes(cd)==ac[n];inv+=cd
 inv+=eo;assert bytes(inv)==old
 return {'oldJARSHA':H(old),'newJARSHA':H(new),'oldEntries':len(names),'unchangedRawLocalRecords':8,'wholeArchiveInverse':True,'class':class_audit(a.read(MAIN),b.read(MAIN))}
def audit(outer,inputs):
 assert len(outer)==52035 and H(outer)==OUTER
 z=sp['openzip'](outer);assert {n:H(z.read(n)) for n in z.namelist()}==PINS
 hb=z.read('helper/'+HELPER);assert len(hb)==1123
 helper=helper_audit(hb)
 expected=z.read('out/expected.log').splitlines(keepends=True)
 actual=z.read('out/merged-regular-descriptor.log').splitlines(keepends=True)
 assert len(expected)==1100 and all(l.endswith(b'\n') for l in expected)
 import collections
 prefixes={l.split(b' ',1)[0]+b' ' for l in expected};assert len(prefixes)==11
 obs=[l for l in actual if any(p in l for p in prefixes)];assert obs==expected
 cnt=collections.Counter(l.split(b' ',1)[0].decode() for l in obs);assert set(cnt.values())=={100}
 warns=[int(m[1]) for l in actual if (m:=re.fullmatch(rb'WARNING: P121_CAPTURE_JUL_WARNING_([0-9]{4})\n',l))]
 assert warns==list(range(1100))
 for row in obs:
  if row.startswith(b'P121_TICK_SAMPLE '):assert re.search(rb'P121_TICK_SAMPLE intervalMs=([\d.]+) tps=([\d.]+) compute=(\d+) active=(\d+) queued=(\d+) atMs=(\d+) heapUsed=(\d+) heapMax=(\d+)',row)
  if row.startswith(b'P121_ACTUAL_LEVEL_CADENCE '):assert re.search(rb'levelTps=([\d.]+) atMs=(\d+)',row)
 assert z.read('out/unit.log')==b'P121_METRIC_LINE_UNIT exactCases=66 splitNegatives=2 wholePositive=2 delegateWrites=1\n'
 for label in DONORS:assert z.read('out/'+label+'-link.log')==b'P121_METRIC_LINE_LINK noServerStarted=true\n'
 report={'actualArtifactSHA':OUTER,'outerEntries':len(z.namelist()),'actualHelperSHA':H(hb),'helperRefs':helper,'metricsRows':len(obs),'JulWarnings':len(warns),'actualLines':len(actual),'eachMarker':dict(cnt),'strictTextExact':True,'nativeRun':False,'nativeActivationAuthorized':False,'donors':{}}
 for label,res in inputs.items():
  size,sha,member,jsha,oldmain,newmain=DONORS[label]
  assert len(res)==size and H(res)==sha;dz=sp['openzip'](res);old=dz.read(member);assert H(old)==jsha
  new=z.read('out/'+label+'-metrics-capture-only.jar')
  report['donors'][label]=zip_audit(old,new,hb,oldmain,newmain)
 return report
def main(argv):
 outer,publisher,heartbeat=map(P,argv)
 print(json.dumps(audit(outer.read_bytes(),{'publisher':publisher.read_bytes(),'heartbeat':heartbeat.read_bytes()}),indent=2,sort_keys=True))
if __name__=='__main__':main(sys.argv[1:])
