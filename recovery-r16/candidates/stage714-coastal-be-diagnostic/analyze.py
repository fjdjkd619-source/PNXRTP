"""Coastal fixed BE diagnosis. Exact Stage706 checker retained; no coverage waiver."""
import hashlib,json,re,struct,subprocess,sys
from pathlib import Path
from nbt import decode,canonical_bytes,compare
root=Path(sys.argv[1]);modeB=sys.argv[2];assert modeB in ('off','on')
source=Path('recovery-r16/candidates/stage706-native-proto-dry-pair/analyze.py')
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=='7f771aee00813027eed1022cd459a4e855df9f75'
s=source.read_text().split("arms={a:load_arm(a) for a in ('off','on')};issues=[];equivalence={}",1)[0]
def once(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b,1)
once('def read_phase(arm,phase,seed):','def read_phase(arm,phase,seed,label):')
once("    path=root/arm/(phase+'-server.log')","    path=root/label/(phase+'-server.log')")
once('def load_arm(arm):','def load_arm(label):')
once("    path=root/arm/'driver.json'","    path=root/label/'driver.json'")
once("    driver=json.loads(path.read_text());errors=[]","    driver=json.loads(path.read_text());errors=[];arm=driver['arm']")
# Remaining load_arm paths are label directories; logical flag remains driver arm.
s=s.replace("root/arm/'exit.txt'","root/label/'exit.txt'").replace("root/arm/'network-preboot.json'","root/label/'network-preboot.json'").replace("root/arm/'cgroup-memory-events.txt'","root/label/'cgroup-memory-events.txt'").replace("root/arm/'cgroup-memory-peak.txt'","root/label/'cgroup-memory-peak.txt'")
once("phases={p:read_phase(arm,p,driver.get('seed')) for p in ('fresh','cold')}","phases={p:read_phase(arm,p,driver.get('seed'),label) for p in ('fresh','cold')}")
ns={'__name__':'stage706_checker'};exec(compile(s,str(source),'exec'),ns)
load_arm=ns['load_arm'];coords=ns['coordinates'](7664610908521684819);PROOF_KEYS=ns['PROOF_KEYS']
arms={a:load_arm(a) for a in ('a','b')}
originalIssues=[];diagnosticIssues=[];coverageIssues=[];equivalence={}
def classify(label,e):
    originalIssues.append(label+': '+e)
    if e=='actual water-rich fixed target coverage absent':coverageIssues.append(label+': '+e)
    else:diagnosticIssues.append(label+': '+e)
for a,r in arms.items():
    expected='off' if a=='a' else modeB
    if r.get('driver',{}).get('arm')!=expected or r.get('driver',{}).get('seed')!=7664610908521684819 or r.get('driver',{}).get('adapter')!='1ec1f6ebd9d01c8e641e695fed9ab00c985d842944c8dd98330d1ff211af8d37':classify(a,'exact diagnostic input mismatch')
    for e in r.get('errors',[]):classify(a,e)
    for p in ('fresh','cold'):
        for e in r.get(p,{'errors':['missing']})['errors']:classify(a+'/'+p,e)
for k in ('seed','core','adapter','cpuAffinity'):
    if arms['a'].get('driver',{}).get(k)!=arms['b'].get('driver',{}).get(k):classify('pair','exact input differs '+k)
if arms['a'].get('driver',{}).get('policy',{}).get('preparation')!=arms['b'].get('driver',{}).get('policy',{}).get('preparation'):classify('pair','generation receipt differs')
contractArms=[arms[a].get(p,{}).get('nativeContracts') for a in ('a','b') for p in ('fresh','cold')]
if not contractArms[0] or any(v!=contractArms[0] for v in contractArms):classify('pair','native registry outputs differ')
def exact(label,x,y,keys):
    mismatches=[]
    if len(x)!=12 or len(y)!=12 or set(x)!=set(y):mismatches.append('missing fixed coordinates')
    for c in sorted(set(x)&set(y)):
        for k in keys:
            if x[c].get(k)!=y[c].get(k):mismatches.append([c,k,x[c].get(k),y[c].get(k)])
    equivalence[label]={'common':len(set(x)&set(y)),'mismatches':mismatches}
    for v in mismatches:
        originalIssues.append(label+' mismatch '+str(v))
        # BE byte differences are precisely the diagnostic under investigation; never mark original functional pass.
        if not (label.startswith('cross_') and isinstance(v,list) and v[1]=='blockEntities'):diagnosticIssues.append(label+' mismatch '+str(v))
for p in ('fresh','cold'):exact('cross_'+p,arms['a'].get(p,{}).get('proof',{}),arms['b'].get(p,{}).get('proof',{}),PROOF_KEYS)
for a in ('a','b'):exact('cold_'+a,arms[a].get('fresh',{}).get('proof',{}),arms[a].get('cold',{}).get('proof',{}),PROOF_KEYS)
exact('nativePrephysicsCrossArm',arms['a'].get('fresh',{}).get('nativePrephysics',{}),arms['b'].get('fresh',{}).get('nativePrephysics',{}),('cells','sha256'))
# Exact archived raw key capture and strict independent typed decoder.
mark=re.compile(r'P121_STAGE714_BE_KEY phase=(fresh|cold) x=(-?\d+) z=(-?\d+) len=(-?\d+) sha=([0-9a-f]{64}) nativeCount=(\d+)')
decoded={};captureWitness={}
for label in ('a','b'):
    decoded[label]={};captureWitness[label]={}
    for phase in ('fresh','cold'):
        decoded[label][phase]={};captureWitness[label][phase]={};path=root/label/'be-raw'/phase
        try:
            records={}
            for line in (root/label/(phase+'-server.log')).read_text(errors='replace').splitlines():
                if 'P121_STAGE714_BE_KEY ' not in line:continue
                m=mark.fullmatch(line)
                if not m:raise ValueError('malformed BE marker '+line)
                ph,x,z,n,h,count=m.groups();coord=(int(x),int(z))
                if ph!=phase or coord in records or coord not in coords:raise ValueError('duplicate/outside BE marker')
                records[coord]=(int(n),h,int(count))
            if set(records)!=coords:raise ValueError('missing exact12 BE markers')
            expectedFiles=set()
            for (x,z),(n,h,count) in sorted(records.items()):
                stem=f'{x}_{z}';presence='absent' if n==-1 else 'present';ext='.absent' if n==-1 else '.nbt'
                if n<-1 or n>16777216:raise ValueError('invalid BE length')
                name=stem+ext;expectedFiles.add(name);f=path/name
                if not f.is_file() or f.is_symlink():raise ValueError('missing or symlink raw BE capture')
                data=f.read_bytes()
                if len(data)!=(0 if n==-1 else n):raise ValueError('raw capture length')
                actual=hashlib.sha256(struct.pack('>ii',0,n)+data).hexdigest()
                key=str((x,z));expected=arms[label][phase]['proof'][key]['blockEntities']
                if actual!=h or actual!=expected:raise ValueError('raw BE key hash mismatch '+key)
                canonical,order,ranges=decode(data,x,z)
                if count!=len(canonical):raise ValueError('native independent decoder count mismatch')
                semantic={'presence':presence,'entities':canonical}
                canonicalSHA=hashlib.sha256(canonical_bytes(presence,canonical)).hexdigest()
                out=root/label/'be-canonical'/phase;out.mkdir(parents=True,exist_ok=True)
                (out/(stem+'.json')).write_text(json.dumps({'canonical':semantic,'originalEntityOrder':order,'rawRanges':ranges,'rawSHA256':actual,'canonicalSHA256':canonicalSHA},indent=2,ensure_ascii=True)+'\n')
                decoded[label][phase][key]=semantic
                captureWitness[label][phase][key]={'file':name,'length':n,'rawDigest':actual,'nativeCount':count,'canonicalDigest':canonicalSHA,'originalOrder':order,'entityRawRanges':[{'coords':v['coords'],'range':v['rawRange']} for v in ranges]}
            if {p.name for p in path.iterdir()}!=expectedFiles:raise ValueError('unexpected BE evidence files')
        except Exception as e:classify(label+'/'+phase,'BE capture/decode error: '+type(e).__name__+': '+str(e))
semanticComparisons={}
def semantic(label,l,p,r,q):
    a=decoded[l][p];b=decoded[r][q];details={}
    for c in sorted(set(a)&set(b)):
        x=captureWitness[l][p][c];y=captureWitness[r][q][c]
        details[c]={'rawEqual':x['rawDigest']==y['rawDigest'],'canonicalEqual':x['canonicalDigest']==y['canonicalDigest'],'topLevelOrderEqual':x['originalOrder']==y['originalOrder'],'semanticDiff':compare(a[c],b[c])}
    semanticComparisons[label]={'common':len(details),'details':details}
    if len(details)!=12:diagnosticIssues.append(label+' incomplete canonical comparisons')
for p in ('fresh','cold'):semantic('cross_'+p,'a',p,'b',p)
for a in ('a','b'):semantic('cold_'+a,a,'fresh',a,'cold')
report={'scope':'coastal diagnostic exact native Stage706 adapter; original coverage remains red, no production or speed claim','modeA':'off','modeB':modeB,'seed':'7664610908521684819','productionAcceptance':False,'originalFunctionalPaired':not originalIssues,'originalIssues':originalIssues,'waterCoverageIssues':coverageIssues,'diagnosticComparable':not diagnosticIssues,'diagnosticIssues':diagnosticIssues,'fixedEquivalence':equivalence,'semanticComparisons':semanticComparisons,'captureWitness':captureWitness,'nativeRegistryContractsExact':bool(contractArms[0]) and all(v==contractArms[0] for v in contractArms),'arms':arms}
(root/'stage714-diagnostic-proof.json').write_text(json.dumps(report,indent=2,ensure_ascii=True)+'\n')
print('P121_STAGE714_DIAGNOSTIC',json.dumps({k:v for k,v in report.items() if k not in ('arms','captureWitness')},sort_keys=True))
assert not diagnosticIssues,'coastal diagnostic evidence invalid'
assert not originalIssues,'original coastal water/BE acceptance stays red; diagnostic is not release'
