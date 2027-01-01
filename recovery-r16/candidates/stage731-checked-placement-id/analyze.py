"""Strict original Stage685 analyzer, only candidate witness + exact local typed network and stopped WAL CRC proof."""
from pathlib import Path
import subprocess,sys
source=Path('recovery-r16/candidates/stage685-cloud-native-owner-pair/analyze.py')
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=='67e16ca0b01cf8b0ac27e2dd116ea5815df53536'
s=source.read_text()
def once(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b,1)
once("SELECT=re.compile(r'P121_STAGE682_SELECTIVE n=(\\d+) materializedRows=(\\d+) avoidedRows=(\\d+) avoidedValueBytes=(\\d+) returnedRows=(\\d+) checkedBytes=(\\d+)')","SELECT=re.compile(r'P121_STAGE731_CHECKED_ID n=(\\d+) reuse=(true|false) tid=(\\d+)')")
once('errors=[];events={};raw={};persist={};prepare={};select=set()','errors=[];events={};raw={};persist={};prepare={};select=[]')
once("('Permanent chunk generation failure','generation halted','Durable target persistence failed')","('Permanent chunk generation failure','generation halted','Durable target persistence failed','Exception while unloading/saving level','STUN message send failed','stun.cloudflare.com:3478','stun.l.google.com:19302')")
once("""        if 'P121_STAGE682_SELECTIVE ' in line:
            m=SELECT.search(line)
            if not m:errors.append('malformed selective marker')
            else:select.add(tuple(map(int,m.groups())))""","""        if 'P121_STAGE731_CHECKED_ID ' in line:
            m=SELECT.fullmatch(line)
            if not m:errors.append('malformed checked ID marker')
            else:select.append((int(m[1]),m[2],int(m[3])))
        if 'P121_STAGE682_SELECTIVE ' in line or 'P121_STAGE706_PROTO ' in line:
            errors.append('unrelated candidate marker')""")
once("journal['selective']==str(arm=='on').lower(),'native owner/index/flag'","journal['reuseId']==str(arm=='on').lower(),'native owner/index/flag'")
once("        must(int(armed['cpus'])==3", """        want={'ip':'127.0.0.1','mode':'builtin','stun':'0','ice':'0','advertise':'127.0.0.1','query':'false','signaling':'27052','udp':'27052','levelThread':'false'}
        must(all(armed.get(k)==v for k,v in want.items()),'actual native local-only network')
        must(int(armed['cpus'])==3""")
once("""    if arm=='off':must(not select,'OFF must not emit selective markers')
    else:must(any(r[2]>0 and r[3]>0 for r in select),'positive native selective marker')""","""    nums=[v[0] for v in select]
    expected=list(range(1,9)) + list(range(4096,(max(nums) if nums else 0)+1,4096))
    must(sorted(nums)==expected and all(mode==str(arm=='on').lower() for n,mode,tid in select) and any(str(tid)==begin.get('ownerTid') for n,mode,tid in select),'complete positive native checked ID trace, exact branch, sampled prefix and actual owner thread')""")
once("""'selectiveObservedUniqueMarkers':len(select),'selectiveObservedAvoidedValueArraysLowerBound':sum(r[2] for r in select),
            'selectiveObservedAvoidedValueBytesLowerBound':sum(r[3] for r in select)""","""'checkedIdMarkers':len(select),'checkedIdCompleteRecordsLowerBound':max(nums) if nums else 0,
            'checkedIdReuseLowerBound':(max(nums) if nums else 0) if arm=='on' else 0""")
once("""    phases={p:read(arm,p,driver.get('seed')) for p in ('fresh','cold')}
    return""","""    phases={p:read(arm,p,driver.get('seed')) for p in ('fresh','cold')}
    for name in ('fresh','cold'):
        d=next((v for v in driver.get('phases',[]) if v.get('phase')==name),{})
        stopped=d.get('stoppedWal',{});expected={f'{x},{z}':phases[name].get('proof',{}).get(str((x,z)),{}).get('ack') for x,z in COORDS}
        if d.get('stoppedWalError') or not stopped.get('frames') or stopped.get('fixedAcks')!=expected or any(v is None for v in expected.values()):errors.append(name+' stopped CRC WAL ACK mismatch')
        phases[name]['stoppedWal']=stopped
    return""")
once("        events=dict(l.split() for l in (root/arm/'cgroup-memory-events.txt').read_text().splitlines())","""        n=json.loads((root/arm/'network-preboot.json').read_text())
        assert n['archivedPnxSha']=='133718a2d5d24bc30e10a3f0b14ba6526c35d09dd9feac6e7370d9a44f2a892a' and n['archivedServerPropertiesSha']=='14668cc1c68bc08c45235ace3072df23d96eda301104ec160cd86d81ce29c303'
        assert n['expectedLines']==['  ip: 127.0.0.1','  enableQuery: false','  signalingPort: 27052','  udpPort: 27052','  signalingMode: builtin','  ice-servers: []','  stun-servers: []','  advertise-addresses: ["127.0.0.1"]','  levelThread: false']
        assert n['fixturePnxSha']=='c24e3e0f8a9b0bf5d765690b13727cb9b09a1b0c0317159c2c9992d0426e244a'
        events=dict(l.split() for l in (root/arm/'cgroup-memory-events.txt').read_text().splitlines())""")
once("if arms['off']['driver'].get('cpuAffinity')!=arms['on']['driver'].get('cpuAffinity'):","""coreProof=json.loads((root/'core-proof.json').read_text())
assert coreProof['oldAdapter']=='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0' and coreProof['newClassSHA']=='2ee116054d0c80c474974c1885820ebd063cf628c922db73eddbd66d457f7066' and coreProof['productionAcceptance'] is False
for a in ('off','on'):
    if arms[a]['driver'].get('core')!='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02' or arms[a]['driver'].get('adapter')!=coreProof['adapter']:issues.append(a+' exact combined fixture core/adapter drift')
if arms['off']['driver'].get('cpuAffinity')!=arms['on']['driver'].get('cpuAffinity'):""")
once("st['selectiveExactLowerBounds']={a:{'arrays':arms[a][p]['selectiveObservedAvoidedValueArraysLowerBound'],'bytes':arms[a][p]['selectiveObservedAvoidedValueBytesLowerBound']} for a in ('off','on')}","st['checkedIdReuseLowerBounds']={a:{'records':arms[a][p]['checkedIdCompleteRecordsLowerBound'],'reuse':arms[a][p]['checkedIdReuseLowerBound']} for a in ('off','on')}")
once("'scope':'cloud-only exact production-shaped Stage680 core + identical Stage682 adapter OFF/ON; no player movement, no Nexuz, no release claim'","'scope':'cloud-only exact Stage703b core+same Stage731 adapter OFF/ON; actual fixed12 owner read workload, no movement/Nexuz/release claim','productionAcceptance':False")
once("root/'stage685-paired-proof.json'","root/'stage731-paired-proof.json'")
once("P121_STAGE685_RESULT","P121_STAGE731_RESULT")
exec(compile(s,str(source),'exec'),{'__name__':'stage731_native_analyze'})
