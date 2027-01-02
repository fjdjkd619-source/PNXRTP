import io,zipfile,hashlib,struct,json,sys
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def zchecked(b,expected):
 assert sha(b)==expected,(len(b),sha(b))
 z=zipfile.ZipFile(io.BytesIO(b));assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
 return z
def fileattrs(z): return {n:{'size':len(z.read(n)),'sha256':sha(z.read(n))} for n in z.namelist()}
A='stage797-output/'
J='org/powernukkitx/terra/crosschunk/journal/'
S='org/powernukkitx/terra/crosschunk/bounds/'
T='org/powernukkitx/terra/delegate/PNXServerWorld.class'
H=J+'pnx/GeneratedVibrationDefaults797.class'
def parse_class(b):
 assert b[:4]==b'\xca\xfe\xba\xbe'
 pos=8
 def n(k):
  nonlocal pos
  v=int.from_bytes(b[pos:pos+k],'big');pos+=k;return v
 cpcount=n(2);cp=[None]
 while len(cp)<cpcount:
  st=pos;t=n(1)
  if t==1:
   l=n(2);v=b[pos:pos+l];pos+=l
  elif t in (3,4):v=n(4)
  elif t in (5,6):
   v=n(8);cp.append((t,v,b[st:pos]));cp.append(None);continue
  elif t in (7,8,16,19,20):v=n(2)
  elif t in (9,10,11,12,17,18):v=n(2),n(2)
  elif t==15:v=n(1),n(2)
  else:raise AssertionError(t)
  cp.append((t,v,b[st:pos]))
 end=pos
 def utf(i): assert cp[i][0]==1;return cp[i][1].decode('utf8','replace')
 def attrs():
  nonlocal pos
  a={}
  for _ in range(n(2)):
   k=utf(n(2));l=n(4);a[k]=(pos,b[pos:pos+l]);pos+=l
  return a
 def methods():
  out={}
  for _ in range(n(2)):
   st=pos;fl=n(2);name=utf(n(2));desc=utf(n(2));a=attrs()
   out[(name,desc)]=(b[st:pos],a,fl)
  return out
 pos+=6
 ni=n(2);pos+=2*ni
 fields=methods();m=methods();attrs();assert pos==len(b)
 return cp,end,fields,m
def audit(outer,base,comp):
 assert len(outer)==11627584
 z=zchecked(outer,'375d238eda8c19c2de9e8afb1ef1ff84224f22131f4e4d6c88b55965ae34247c')
 assert len(z.namelist())==11
 p=json.loads(z.read(A+'797-proof.json'));p796=json.loads(z.read(A+'796-exact-composition.json'));p712=json.loads(z.read(A+'712-historical-proof.json'))
 assert p['nativeRun'] is p['productionAcceptance'] is p796['nativeRun'] is p796['productionAcceptance'] is False
 assert p712['rawInverse'] and p712['exactAllMembers'] and p712['localAndCentralOnly']
 assert set(p712['timestampNames'].values())=={'2027-01-02T16:22:30+00:00'}
 assert p712['exactHistoricalSparseSHA']==p796['sparseStage712SHA256']=='71ced499faa95736c24f6a2b294101da31c0e41f55bc3932aa06ac1c66308b2f'
 assert p796['combinedSHA256']==p['stage796AdapterSHA']=='079b54e6a621eba19896df845ecde2bb245c002d08564990abaf3e6b0f89a6f4'
 sums=dict((path,digest) for digest,path in (l.split() for l in z.read(A+'SHA256SUMS').decode().splitlines()))
 assert len(sums)==2 and all(sha(z.read(k))==v for k,v in sums.items())
 a=z.read(A+'PNX-Terra-Stage797-UNACCEPTED.jar');probe=z.read(A+'Stage797TargetProbe-TEST-ONLY.jar')
 cand=zchecked(a,'ed32a1002503622bc33ae261e8ad918de6a690547df64b6fa1156affbed680ac')
 pr=zchecked(probe,'7e5fc49fdc5f6d2f4f3eda8c257c2273cdc58d011f1e75169aa803205deeee2a')
 assert len(a)==12593774 and len(probe)==5048
 assert set(pr.namelist())=={'META-INF/','META-INF/MANIFEST.MF','org/','org/powernukkitx/','org/powernukkitx/terra/','org/powernukkitx/terra/probe/','org/powernukkitx/terra/probe/Stage797TargetProbe.class','plugin.yml'}
 assert b'Stage797TargetProbe' in pr.read('plugin.yml')
 assert z.read(A+'797-contracts.log').decode().splitlines()==[
  'P121_STAGE797_WITNESS_HASH 4f10ee06f99cd36d1601f64d71268064b5910e7f9388d04707ed7881e1041620',
  'P121_STAGE797_GENERATED_VIBRATION_CONTRACTS_PASS actualWitness=133 types=3 otherTypes=7 authoredUnchanged=true historicalUnchanged=true noNative=true']
 assert z.read(A+'797-link.log').decode().splitlines()==['P121_STAGE679_LINK_VERIFIED '+s for s in ('org.powernukkitx.terra.delegate.PNXServerWorld','org.powernukkitx.terra.crosschunk.journal.pnx.GeneratedVibrationDefaults797','org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec')]
 bz=zchecked(base,'5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722')
 kit=zchecked(bz.read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip'),'2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8')
 core=zchecked(kit.read('powernukkitx.jar'),'89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02')
 orig=zchecked(kit.read('plugins/PNX-Terra-1.0.0.jar'),'6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0')
 cz=zchecked(comp,'5b12072c488a7188de2f5e4c8468d2e596308d30df5c1fcbd6f4a72b3c8ab18d')
 jc=zchecked(cz.read('stage794-output/PNX-Terra-Stage794-UNACCEPTED.jar'),'af2809137300b6816103136608f7ac96821d09d92da522465c4c6cbffc50348e')
 for n,h in p['coreMembers'].items():assert sha(core.read(n))==h
 r794=set(p796['changed'])|set(p796['added'])
 r712=set(p796['sparseRetained'])
 assert len(r794)==5 and len(r712)==3 and not r794&r712
 assert set(cand.namelist())==set(orig.namelist())|r794|r712|{H}
 for n in r794:
  exp=p796['changed'][n][1] if n in p796['changed'] else p796['added'][n]
  if n in p796['changed']: assert sha(orig.read(n))==p796['changed'][n][0]
  assert cand.read(n)==jc.read(n) and sha(cand.read(n))==exp
 for n in r712: assert sha(cand.read(n))==p796['sparseRetained'][n]
 retained=set(orig.namelist())-r794-r712-{T}
 assert all(cand.read(n)==orig.read(n) for n in retained)
 assert sha(cand.read(H))==p['helperSHA']=='a3d7fa6aa7aef5c914554a2ebb4fb5089dc478d94eb860ba1f236cb648914ca2'
 old=orig.read(T);new=cand.read(T)
 oc,oe,of,om=parse_class(old);nc,ne,nf,nm=parse_class(new)
 assert len(oc)+3==len(nc) and nc[:len(oc)]==oc and {k:v[0] for k,v in of.items()}=={k:v[0] for k,v in nf.items()} and om.keys()==nm.keys() and len(om)==46
 k=('captureDefaultBlockEntityIntents','(Lorg/powernukkitx/terra/delegate/PNXServerWorld$PlacementTransaction;Ljava/util/List;)V')
 assert [key for key in om if om[key][0]!=nm[key][0]]==[k]
 op,ob=om[k][1]['Code'];np,nb=nm[k][1]['Code'];ncode=struct.unpack_from('>I',ob,4)[0]
 assert ncode==169 and struct.unpack_from('>I',nb,4)[0]==169
 oi=op+8+128;ni=np+8+128
 assert old[oi-1]==new[ni-1]==0xb8 and old[oi:oi+2]==struct.pack('>H',699) and new[ni:ni+2]==struct.pack('>H',1299)
 assert len(new)-len(old)==ne-oe and ni-oi==ne-oe
 inv=new[:8]+struct.pack('>H',len(oc))+new[10:oe]+new[ne:ni]+old[oi:oi+2]+new[ni+2:]
 assert inv==old and sha(inv)==p['beforeClassSHA'] and sha(new)==p['afterClassSHA']
 assert len(retained)+len(r794)+len(r712)==p['unchangedArchiveMembers']==6340
 assert p['unchangedFullMethodInfo']==45 and not p['authoredOrReplayMethodsChanged']
 return {'outerSHA':sha(outer),'outerBytes':len(outer),'members':fileattrs(z),'stage797AdapterMembers':len(cand.namelist()),'directOrigUnchangedMembers':len(retained),'directStage794ExactMembers':len(r794),'pinnedStage712ClassMembers':len(r712),'fixtureProbeMembers':fileattrs(pr),'rawInverse':True,'unchangedFullMethods':45,'cpAdded':3,'historicalStage796WholeSHAFromActualCI':p796['combinedSHA256'],'nativeRun':False,'productionAcceptance':False}
if __name__=='__main__':print(json.dumps(audit(*(Path(s).read_bytes() for s in sys.argv[1:])),indent=2,sort_keys=True))
