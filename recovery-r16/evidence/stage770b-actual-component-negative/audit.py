#!/usr/bin/env python3
"""Independent Stage770b actual component proof replay, no native execution or selection."""
import hashlib,io,json,re,sys,zipfile
from pathlib import Path
H=lambda x:hashlib.sha256(x).hexdigest()
def open_exact(arg,size,sha):
 b=Path(arg).read_bytes(); assert len(b)==size and H(b)==sha
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==17==len(set(z.namelist()))
 return z
old=open_exact(sys.argv[1],43324,'1d247b2cdc6599e7c984982f8aa29deb01dcc6f2539e76bc2bd81c8800fbb1c1')
new=open_exact(sys.argv[2],43755,'a370d94688e2fbe8ef5e833dc5323f265eb20fcec4040965560996fd7f1d1241')
def txt(z,n):return z.read(n).decode()
same=[n for n in old.namelist() if n in new.namelist() and old.read(n)==new.read(n)]
for n in ('Files.javap','LinuxFileSystemProvider.javap','UnixConstants.javap','UnixException.javap','UnixFileSystemProvider.javap','UnixNativeDispatcher.javap','UnixPath.javap','jdk-surface.log','libnio-access0.objdump','libnio.sha256','java-version.txt','exact-input.log'):
 assert n in same,n
surface=json.loads(txt(new,'jdk-surface.log').removeprefix('P121_STAGE770_JDK_SURFACE_PASS '))
assert surface['selected'] is False and surface['productionAcceptance'] is False
assert all(H(new.read(n))==d for n,d in surface['classDisassemblySHA256'].items())
assert H(new.read('libnio-access0.objdump'))==surface['libnioDisassemblySHA256']
# Prior exact independent Java25 provider CFG/ELF audit applies to byte-identical disassemblies.
assert '174: bipush        20' in txt(new,'UnixFileSystemProvider.javap')
assert '179: iconst_2' in txt(new,'UnixFileSystemProvider.javap')
assert '176: if_icmpne     182' in txt(new,'UnixFileSystemProvider.javap')
assert '180: istore        9' in txt(new,'UnixFileSystemProvider.javap')
assert '<access@plt>' in txt(new,'libnio-access0.objdump')
prev=txt(old,'native-component.log').splitlines();log=txt(new,'native-component.log').splitlines()
assert len(prev)==10 and log[:len(prev)]==prev
assert all('ROOT_SCREEN' not in x and 'NATIVE_CONTRACT_PASS' not in x for x in prev)
assert log[10]=='P121_STAGE770_ENOTDIR_REFERENCE rawErrno=20 fastMissing=false referenceMissing=true candidateMissing=true mappedNoSuchFileException=true'
assert log[11]=='P121_STAGE770_NATIVE_CONTRACT_PASS dynamicTransitions=6 followSymlink=true noFollowFallback=true permissionError=true notDirReferenceTrue=true nativeFastFalse=true crossThreadTriples=40000 narrowRootOnly=true nonAsciiFallback=true providerFallback=true noCachedAbsence=true'
assert log[12]=='P121_STAGE770_ROOT_SCREEN limitMissing=true limitRc=-1 limitErrno=2 currentMissing=true currentRc=-1 currentErrno=2 compared=true'
assert 'P121_STAGE770_PROVIDER_PASS feature=25 defaultUnix=true exactRootAscii=true realConstants=true frozenJna=true' in prev
assert 'P121_STAGE770_CGROUP_PASS actualJavaMembership=true cpu=3 memory=6442450944 swap=0' in prev
assert 'P121_STAGE770_NATIVE_BIND library=<process> file=null function=access' in prev
rx=re.compile(r'^P121_STAGE770_ROOT_PAIR index=(\d+) arm=(off|on) pairs=(\d+) positives=(\d+) wallNs=(\d+) cpuNs=(\d+) allocationBytes=(\d+)$')
rows=[]
assert len(log)==18
for i,line in enumerate(log[13:17]):
 m=rx.fullmatch(line);assert m
 idx,arm,pairs,positives,wall,cpu,allocation=m.groups()
 idx,pairs,positives,wall,cpu,allocation=map(int,(idx,pairs,positives,wall,cpu,allocation))
 assert idx==i and arm==('off','on','on','off')[i] and pairs==positives==40000 and min(wall,cpu,allocation)>0
 rows.append({'index':idx,'arm':arm,'pairs':pairs,'positivePairs':positives,'wallNs':wall,'cpuNs':cpu,'allocationBytes':allocation,'bytesPerPair':allocation/pairs})
comparison=[]
for off,on,label in [(rows[0],rows[1],'AB'),(rows[3],rows[2],'BA')]:
 d={k:{'off':off[k],'on':on[k],'reductionPercent':100*(off[k]-on[k])/off[k],
       'passesStrict10Percent':100*on[k]<90*off[k]} for k in ('wallNs','cpuNs','allocationBytes')}
 comparison.append({'direction':label,'comparison':d,'passesDirection':all(x['passesStrict10Percent'] for x in d.values())})
positive=all(d['passesDirection'] for d in comparison)
assert comparison[0]['passesDirection'] and not comparison[1]['passesDirection'] and not positive
assert log[-1]=='P121_STAGE770_SCREEN_RESULT positive=false reason=actual_component_pair_only selected=false nativeServer=false'
def stat(z,n): return {a:int(b) for a,b in (s.split() for s in txt(z,n).splitlines())}
events=stat(new,'memory.events');cpu=stat(new,'cpu.stat');peak=int(txt(new,'memory.peak').strip())
assert events['oom']==events['oom_kill']==0 and peak<6442450944 and cpu['nr_throttled']==cpu['throttled_usec']==0
print(json.dumps({'scope':'exact archived Java25 component contract/ABBA only; no native generator/server, no Nexuz, no selected optimization','originalRun':53273053841,'originalArtifact':18455626610,'run':53273550243,'job':164979587856,'head':'0caf0ee31bccf5d27118eccaccc54c5f518f32fa','artifact':18455382423,'bytes':43755,'sha256':'a370d94688e2fbe8ef5e833dc5323f265eb20fcec4040965560996fd7f1d1241','zipCRCEntries':len(new.namelist()),'memberSHA256':{n:H(new.read(n)) for n in new.namelist()},'byteEqualOriginalArtifacts':same,'oldFunctionalRedRetained':True,'actualJava25ProviderAndJna':True,'actualEnotdirFallbackWitness':True,'actualFunctionalPass':True,'actualBothRootENOENT':True,'actualConcurrentTriples':40000,'actualRootRows':rows,'directionalComparisons':comparison,'positive':positive,'selected':False,'nativeServer':False,'intactArchivedProviderAndElfProof':True,'actualLoadedLibnioMapCaptured':False,'memoryPeak':peak,'memoryEvents':events,'cpuStat':cpu},indent=2,sort_keys=True))
