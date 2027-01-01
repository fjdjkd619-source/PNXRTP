"""Exact Stage695 cloud-only kit composition from already validated, checksum-pinned artifacts."""
from pathlib import Path,PurePosixPath
from contextlib import ExitStack
from collections import Counter
import copy,hashlib,io,json,os,re,shutil,stat,sys,zipfile
P=Path(__file__).resolve().parent
PIN=json.loads((P/'pins.json').read_text())
ART=PIN['artifacts']
OUT=Path('stage695-built')
D=Path('downloads')
CORE='powernukkitx.jar';ADAPTER='plugins/PNX-Terra-1.0.0.jar'
CHECK='SHA256SUMS';ENGINE='ENGINE_SHA256SUMS';PROOF='STAGE695-COMPOSITION-PROOF.json'
ARCHIVE='PNXRTP-STAGE695-CLOUD-TEST-ONLY.zip'
def need(b,why):
    if not b:raise RuntimeError(str(why))
def sha(data):return hashlib.sha256(data).hexdigest()
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def zip_names(z):
    names=z.namelist();need(len(names)==len(set(names)),'duplicate zip entry')
    for x in z.infolist():
        n=x.filename;parts=PurePosixPath(n).parts
        need(n and not n.startswith('/') and '\\' not in n and '\n' not in n and '..' not in parts,('unsafe zip entry',n))
        need(not stat.S_ISLNK(x.external_attr>>16),('symlink zip entry',n))
    return names
def zip_inventory(z,regular=False):
    names=zip_names(z);r={}
    for n in names:
        if regular and z.getinfo(n).is_dir():continue
        with z.open(n) as f:r[n]=hashlib.file_digest(f,'sha256').hexdigest()
    return r
def extract_member(z,n,path,expected):
    need(n in z.namelist(),('missing artifact member',n))
    with z.open(n) as f,path.open('xb') as g:shutil.copyfileobj(f,g)
    need(file_sha(path)==expected,('wrong artifact member SHA',n))
    return path
def read_json(z,n):return json.loads(z.read(n))
def unique_json(z,predicate,label):
    found=[]
    for n in z.namelist():
        if not n.endswith('.json') or z.getinfo(n).file_size>8*1024*1024:continue
        try:v=read_json(z,n)
        except (ValueError,UnicodeDecodeError):continue
        if isinstance(v,dict) and predicate(v):found.append((n,v))
    need(len(found)==1,(label,'ambiguous or missing evidence',[(n)for n,v in found]))
    return found[0][1]
def fixed(proof,label):
    f=proof['fixedEquivalence'];need(set(f)=={'fixedCold_off','fixedCold_on','fixedCrossArm_cold','fixedCrossArm_fresh','nativePrephysicsCrossArm'},(label,'fixed proof keys'))
    need(proof['functionalPaired'] is True and not proof['issues'] and all(x['common']==12 and x['mismatches']==[] for x in f.values()),(label,'fixed parity absent'))
    return f
def drivers(z,key,adapter_sha):
    matches=[]
    seed=ART[key]['seed']
    for n in z.namelist():
        if n.endswith('/driver.json') or n=='driver.json':
            v=read_json(z,n)
            if isinstance(v,dict) and v.get('arm') in ('off','on'):matches.append(v)
    need(len(matches)==2 and {v['arm'] for v in matches}=={'off','on'},(key,'driver pair not exact'))
    for v in matches:
        need(v['core']==PIN['base']['core'] and v['adapter']==adapter_sha and v['seed']==seed and not v['failed'],(key,'driver native pins'))
        need(v['cgroup']=={'cpu.max':'300000 100000','memory.max':'6442450944','memory.swap.max':'0'} and len(v['cpuAffinity'])==3,(key,'target cgroup'))
        need(len(v['phases'])==2 and {x['phase'] for x in v['phases']}=={'fresh','cold'} and all(x['success'] is True and x['graceful'] is True and x['exit']==0 and x['error'] is None for x in v['phases']),(key,'actual fresh/cold exit'))
        need(len(set(v['policy'].values()))==1,(key,'identity policy changed'))
    return {v['arm']:v['policy']['fresh'] for v in matches}
def donor_delta(base,donor,kind):
    expected=PIN[kind];changed=expected['changed'];added=expected['added']
    old=set(base);new=set(donor)
    need(new-old==set(added) and not old-new,(kind,'donor added/removed entries'))
    actual={n for n in old&new if base[n]!=donor[n]}
    need(actual==set(changed),(kind,'unexpected donor changed entries',actual))
    for n,(a,b) in changed.items():need(base[n]==a and donor[n]==b,(kind,'changed pin',n))
    for n,h in added.items():need(donor[n]==h,(kind,'added pin',n))
def jar_rewrite(base_path,out,changes,added,expected_old):
    with zipfile.ZipFile(base_path) as z,zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as w:
        old=zip_inventory(z);need(old==expected_old,'baseline jar inventory changed')
        need(set(changes)<=set(old) and not set(added)&set(old) and not set(changes)&set(added),'overlay collisions')
        for e in z.infolist():
            n=e.filename
            w.writestr(copy.copy(e),changes[n] if n in changes else z.read(n))
        for n,b in sorted(added.items()):w.writestr(n,b)
    with zipfile.ZipFile(out) as z:new=zip_inventory(z);need(z.testzip() is None,'composed jar CRC')
    need(set(new)-set(old)==set(added) and not set(old)-set(new),'combined jar added/removed')
    actual={n for n in old if old[n]!=new[n]}
    need(actual==set(changes),('combined jar changed',actual))
    for n,b in {**changes,**added}.items():need(new[n]==sha(b),('combined jar overlay pin',n))
    return {'oldSHA256':file_sha(base_path),'newSHA256':file_sha(out),'changed':{n:[old[n],new[n]] for n in sorted(changes)},'added':{n:new[n] for n in sorted(added)},'unchangedEntries':len(old)-len(changes)},new
def parse_checksums(data):
    names={}
    for l in data.decode('utf-8').splitlines():
        m=re.fullmatch(r'([a-f0-9]{64})  (.+)',l);need(m is not None,('bad checksum row',l[:80]))
        h,n=m.groups();need(n not in names,('duplicate checksum',n));names[n]=h
    return names
def checksum_bytes(rows):return ''.join(f'{rows[n]}  {n}\n' for n in sorted(rows)).encode()
def once(s,old,new):
    need(s.count(old)==1,('launcher/config source anchor',old[:120]));return s.replace(old,new,1)
def launcher(base):
    need(sha(base)==PIN['base']['launcher'],'wrong baseline launcher')
    s=base.decode()
    old=": \"${PNX_JAVA:?Set PNX_JAVA to the Java 25 executable}\""
    guard='''# Stage695 is cloud-test-only: an explicit path-bound local marker is required.
[[ -f .pnxterra-stage695-cloud-test && ! -L .pnxterra-stage695-cloud-test ]] || { echo "Stage695 cloud marker required; not a live-server kit" >&2;exit 2; }
cmp -s .pnxterra-stage695-cloud-test <(printf 'PNXRTP-STAGE695-CLOUD-TEST-v1\\n%s\\n' "$root") || { echo "Wrong Stage695 cloud path marker" >&2;exit 2; }
[[ -f pnx.yml && ! -L pnx.yml && -f server.properties && ! -L server.properties ]] || { echo "Cloud configuration required" >&2;exit 2; }
[[ "$(grep -Ec '^[[:space:]]*ip:' pnx.yml)" == 1 && "$(grep -Ec '^server-ip=' server.properties)" == 1 && "$(grep -Ec '^[[:space:]]*signalingMode:' pnx.yml)" == 1 && "$(grep -Ec '^[[:space:]]*stun-servers:' pnx.yml)" == 1 && "$(grep -Ec '^[[:space:]]*advertise-addresses:' pnx.yml)" == 1 ]] || { echo "Ambiguous cloud network binding" >&2;exit 2; }
grep -Fqx '  ip: 127.0.0.1' pnx.yml && grep -Fqx 'server-ip=127.0.0.1' server.properties && grep -Fqx '    signalingMode: builtin' pnx.yml && grep -Fqx '    stun-servers: []' pnx.yml && grep -Fqx '    advertise-addresses: ["127.0.0.1"]' pnx.yml || { echo "Cloud-only loopback binding required" >&2;exit 2; }
'''
    s=once(s,old,guard+old)
    old='for flag in "$full_inline" "$trace" "$near_focus"; do'
    new='''detached_rle="${PNX_STAGE695_DETACHED_RLE:-false}"
detached_shadow="${PNX_STAGE695_DETACHED_SHADOW:-false}"
header_reuse="${PNX_STAGE695_HEADER_REUSE:-false}"
actor_view_trace="${PNX_STAGE695_ACTOR_VIEW_TRACE:-false}"
for flag in "$full_inline" "$trace" "$near_focus" "$detached_rle" "$detached_shadow" "$header_reuse" "$actor_view_trace"; do'''
    s=once(s,old,new)
    s=once(s,'done\njournal=plugins/PNX-Terra/journal','''done
[[ "$detached_shadow" == false || "$detached_rle" == true ]] || { echo "Detached cache shadow requires cache enabled" >&2;exit 2; }
journal=plugins/PNX-Terra/journal''')
    s=once(s,'"-Dpnxterra.nexuz.entityTrace=$trace" -jar "$engine"','"-Dpnxterra.nexuz.entityTrace=$trace" "-Dpnxterra.detachedRleCache=$detached_rle" "-Dpnxterra.detachedRleCache.shadow=$detached_shadow" "-Dpnxterra.readback.stage689.headerReuse=$header_reuse" "-Dpnxterra.nexuz.actorLifecycleTrace=$actor_view_trace" -jar "$engine"')
    need('-Dpnxterra.fixture.' not in s and '.pnxterra-local-protocol-fixture' not in s and 'stage674.unsafe' not in s,'fixture flags in production-shaped cloud launcher')
    return s.encode()
def network(base,props):
    need(sha(base)==PIN['base']['pnxYml'] and sha(props)==PIN['base']['properties'],'wrong baseline network config')
    s=once(base.decode(),'  ip: 0.0.0.0\n','  ip: 127.0.0.1\n')
    s=once(s,'    udpPort: 27052\n','    udpPort: 27052\n    signalingMode: builtin\n    stun-servers: []\n    advertise-addresses: ["127.0.0.1"]\n')
    p=once(props.decode(),'server-ip=0.0.0.0\n','server-ip=127.0.0.1\n')
    return s.encode(),p.encode()
def main():
    OUT.mkdir(exist_ok=False)
    with ExitStack() as stack:
        z={}
        for key,p in ART.items():
            f=D/(str(p['id'])+'.zip')
            need(file_sha(f)==p['sha256'],('outer artifact SHA',key))
            z[key]=stack.enter_context(zipfile.ZipFile(f));zip_names(z[key])
        stage680=extract_member(z['680'],ART['680']['member'],OUT/'stage680.zip',ART['680']['memberSha256'])
        base=stack.enter_context(zipfile.ZipFile(stage680));old_files=zip_inventory(base,regular=True)
        checks=parse_checksums(base.read(CHECK));need(checks=={n:h for n,h in old_files.items() if n!=CHECK},'Stage680 full checksum coverage')
        engines=parse_checksums(base.read(ENGINE));need(all(old_files.get(n)==h for n,h in engines.items()),'Stage680 invariant checksums')
        need(not any(n.startswith(('engine/','plugins/PNX-Terra/journal/','keys/')) or n=='server.lock' for n in base.namelist()),'persisted inputs')
        need({n for n in old_files if n.startswith('worlds/')}=={'worlds/world/config.json'},'unexpected world files')
        need('NEXUZ-root-start.sh' not in old_files and 'start.sh' in old_files,'unexpected root launcher layout')
        basecore=extract_member(base,CORE,OUT/'base-core.jar',PIN['base']['core'])
        baseadapter=extract_member(base,ADAPTER,OUT/'base-adapter.jar',PIN['base']['adapter'])
        c0=stack.enter_context(zipfile.ZipFile(basecore));a0=stack.enter_context(zipfile.ZipFile(baseadapter))
        C=zip_inventory(c0);A=zip_inventory(a0)
        need(len(C)==PIN['base']['coreEntries'] and len(A)==PIN['base']['adapterEntries'],'baseline jar entry count')
        # Actual Stage684b client packet gate; source of selected classes is standalone production overlay only.
        actor=read_json(z['684b'],'pair-evidence/stage684-result.json')
        need(actor['passSpecificViewerLifetime'] is True and actor['productionAcceptance'] is False,'Stage684b native gate')
        need(actor['off']['actualClientActorPackets'][:5]==['add','before','lost','sent','remove'] and actor['on']['actualClientActorPackets'][:6]==['add','before','remove','add','sent','remove'],'Stage684b exact received actor order')
        need(actor['off']['acceptedStaleMoveObservations']>0 and actor['on']['retainedCleanupObservations']>0 and actor['on']['nativePhases']['removed']=={'sentA':'false','sentB':'true','retained':'true','noLoader':'true','alive':'true','viewer':'false'},'Stage684b native stale/cleanup')
        need(all(actor[k]['oomKill']==0 and actor[k]['nativeServerExit']==0 and actor[k]['clientExit']==0 for k in ('off','on')),'Stage684b exits')
        cp=PIN['core'];exclude=cp['excludedPlayerDonor'];need(C[exclude['name']]==exclude['base'],'baseline Player pin')
        overlay={n.removeprefix('overlay-on/'):z['684b'].read(n) for n in z['684b'].namelist() if n.startswith('overlay-on/') and n.endswith('.class')}
        need(set(overlay)==set(cp['changed'])|set(cp['added'])|{exclude['name']},'unexpected actor donor overlay')
        need(sha(overlay[exclude['name']])==exclude['donor'],'excluded Player donor pin')
        for n,(old,new) in cp['changed'].items():need(C[n]==old and sha(overlay[n])==new,('actor donor class pin',n))
        for n,h in cp['added'].items():need(n not in C and sha(overlay[n])==h,('actor helper pin',n))
        core_path=OUT/'powernukkitx.jar'
        core_proof,C2=jar_rewrite(basecore,core_path,{n:overlay[n]for n in cp['changed']},{n:overlay[n]for n in cp['added']},C)
        need(C2[exclude['name']]==exclude['base'] and 'org/powernukkitx/network/process/auth/OfflineSelfSignedChain.class' not in C2,'fixture/diagnostic core substitution')
        # Independent seed arms agree on every uncompressed donor entry, even though jar ZIP metadata hashes differ.
        cache_donors={};cache_evidence={}
        for key in ('688b-999','688b-20261228'):
            a=ART[key];p=extract_member(z[key],a['member'],OUT/(key+'.jar'),a['memberSha256']);j=stack.enter_context(zipfile.ZipFile(p))
            inv=zip_inventory(j);donor_delta(A,inv,'cache');cache_donors[key]=(j,inv)
            r=unique_json(z[key],lambda x:'fixedEquivalence'in x and 'cacheWitness'in x,key)
            f=fixed(r,key);w=r['cacheWitness'];need(r['productionAcceptance'] is False and w['on']['fresh']['hitsLowerBound']>0 and w['on']['fresh']['shadowCellsLowerBound']>0 and w['on']['fresh']['closeCleared'] is True and w['off']['fresh']['hitsLowerBound']==0,key+' shadow gate')
            policy=drivers(z[key],key,a['memberSha256'])
            cache_evidence[str(a['seed'])]={'fixed':f,'cacheWitness':w,'policy':policy,'adapter':a['memberSha256']}
        first,inv1=cache_donors['688b-999'];second,inv2=cache_donors['688b-20261228'];need(inv1==inv2,'cross-seed donor entry mismatch')
        h=ART['689'];hp=extract_member(z['689'],h['member'],OUT/'689.jar',h['memberSha256']);hd=stack.enter_context(zipfile.ZipFile(hp));H=zip_inventory(hd);donor_delta(A,H,'header')
        rp=PIN['header']['retainedProof'];need(A[rp['name']]==H[rp['name']]==rp['sha256'],'native nested header proof changed')
        micro=read_json(z['689'],'stage689-microbench.json');need(micro['selectForNativeTrial'] is True and micro['runtimeAcceptance'] is False and micro['allocationPass'] is True,'header microbench gate')
        header_evidence={}
        for key in ('690-999','690-20261228'):
            a=ART[key];r=unique_json(z[key],lambda x:'fixedEquivalence'in x and 'statistics'in x,key);f=fixed(r,key)
            need(r['quietOwnerMeasurementComparable'] is True,key+' quiet owner proof')
            stats=r['statistics'];need(set(stats)=={'fresh','cold'},key+' phase set')
            for phase,t in stats.items():
                need(t['eligibleCellsOff']==t['eligibleCellsOn']==a['cells'] and t['sameMeasuredSet'] is True and t['quietComparable'] is True and t['samplesOff']==t['samplesOn']==36,(key,phase,'actual same cells/samples'))
                need(t['captureAllocBytes']['meanReductionPct']>0 and t['verifyAllocBytes']['meanReductionPct']>0,(key,phase,'header allocation proof'))
            policy=drivers(z[key],key,h['memberSha256'])
            header_evidence[str(a['seed'])]={'fixed':f,'statistics':stats,'policy':policy,'eligibleCells':a['cells']}
        cd,hh=PIN['cache'],PIN['header'];need(not (set(cd['changed'])|set(cd['added']))&(set(hh['changed'])|set(hh['added'])),'adapter donors overlap')
        ac={n:first.read(n) for n in cd['changed']}|{n:hd.read(n) for n in hh['changed']}
        aa={n:first.read(n) for n in cd['added']}|{n:hd.read(n) for n in hh['added']}
        adapter_path=OUT/'PNX-Terra-1.0.0.jar'
        adapter_proof,A2=jar_rewrite(baseadapter,adapter_path,ac,aa,A)
        need(A2[rp['name']]==A[rp['name']],'combined nested proof drift')
        need(all(A2[n]==A[n] for n in A if '$' in n and (n.startswith('org/powernukkitx/terra/TerraGenerator$') or n.startswith('org/powernukkitx/terra/crosschunk/finalize/PnxDurableProjectionReadback$'))),'native nested siblings changed')
        proof={'scope':'exact cloud-only build composition; component proofs are separate; combined runtime not run','productionAcceptance':False,'liveDeploy':False,'baseArtifact':ART['680'],'artifactPins':ART,'core':core_proof,'adapter':adapter_proof,'retainedStage680PlayerSHA':C2[exclude['name']],'excludedStage684PlayerSHA':exclude['donor'],'cacheDonorEntryEquality':{'entries':len(inv1),'identical':True},'retainedNestedHeaderProof':rp,'actorComponent':actor,'cacheComponent':cache_evidence,'headerComponent':header_evidence,'headerMicrobench':{'allocationPass':micro['allocationPass'],'cpuNoRegressionPass':micro['cpuNoRegressionPass'],'selectForNativeTrial':True,'runtimeAcceptance':False},'newFlagsDefault':PIN['newFlags'],'combinedRuntimeAcceptance':False}
        proof_bytes=(json.dumps(proof,indent=2,sort_keys=True)+'\n').encode()
        (OUT/'stage695-composition-proof.json').write_bytes(proof_bytes)
        # Preserve Stage680 generation and all pack/addon/plugin inputs. Only the exact jars and cloud-only wrapper/config change.
        pnx,props=network(base.read('pnx.yml'),base.read('server.properties'))
        man=read_json(base,'MANIFEST.json');need(man['productionAcceptance'] is False and man['core']==PIN['base']['core'] and man['adapter']==PIN['base']['adapter'],'baseline manifest')
        old_network={'networkBinding':man['networkBinding'],'networkDefaults':man['networkDefaults'],'accessDefaults':man['accessDefaults']}
        man.update(core=core_proof['newSHA256'],adapter=adapter_proof['newSHA256'],technicalHead=os.environ.get('GITHUB_SHA','unpublished-cloud-composition'),candidateLabel='Stage695 exact combined cloud A/B candidate; no release or live deploy',status='cloud-test-only',productionAcceptance=False,combinedRuntimeAcceptance=False,liveDeploymentAuthorized=False,networkBinding='127.0.0.1:27052',testOnlyEngineFlagsEnabled=False)
        man['networkDelta']={'fromStage680':old_network,'toCloud':{'ip':'127.0.0.1','signalingMode':'builtin','stunServers':[],'advertiseAddresses':['127.0.0.1'],'preservedPort':27052,'authAndAllowlistUnchanged':True}}
        man['networkDefaults']={'enableQuery':False,'signalingPort':27052,'udpPort':27052,'signalingMode':'builtin','advertiseAddresses':['127.0.0.1'],'loopbackOnly':True}
        man['stage695']={'componentProof':PROOF,'actorViewerCleanupAlwaysOn':True,'excludedStage684PlayerHook':True,'newOptionalFlagsDefault':PIN['newFlags'],'excludedStages':[683,686,691,692,693],'combinedRuntimeTested':False,'explicitPathBoundCloudMarkerRequired':True,'cloudMarkerShipped':False}
        man['testEvidence']={'status':'COMPOSITION_ONLY; exact combined runtime, ordinary survival, mobile render and durable end-to-end gates pending','basis':'Stage680 native leaf guard plus exact separately validated viewer detach / detached-RLE cache / header-only allocation donors; cache and header flags default OFF. No claim cross-feature acceptance.','componentProof':PROOF,'scope':'isolated cloud test only, not for Nexuz or release; component timings mixed.'}
        manifest=(json.dumps(man,indent=2)+'\n').encode()
        launch=launcher(base.read('start-immutable-new-world.sh'))
        engines[CORE]=core_proof['newSHA256'];engines[ADAPTER]=adapter_proof['newSHA256']
        invariant=checksum_bytes(engines)
        updates={CORE:core_path,ADAPTER:adapter_path,'start-immutable-new-world.sh':launch,'pnx.yml':pnx,'server.properties':props,'MANIFEST.json':manifest,'README-START-HERE-RU.md':(P/'README-START-HERE-RU.md').read_bytes(),ENGINE:invariant,PROOF:proof_bytes}
        removed={'start.sh'}
        final={n:h for n,h in old_files.items() if n not in removed and n!=CHECK}
        for n,b in updates.items():final[n]=file_sha(b) if isinstance(b,Path) else sha(b)
        updates[CHECK]=checksum_bytes(final);final[CHECK]=sha(updates[CHECK])
        archive=OUT/ARCHIVE
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as out:
            for e in base.infolist():
                n=e.filename
                if n in removed:continue
                if n in updates:
                    b=updates[n]
                    if isinstance(b,Path):
                        with b.open('rb') as f,out.open(copy.copy(e),'w',force_zip64=True) as w:shutil.copyfileobj(f,w)
                    else:out.writestr(copy.copy(e),b)
                elif e.is_dir():out.writestr(copy.copy(e),b'')
                else:
                    with base.open(n) as f,out.open(copy.copy(e),'w') as w:shutil.copyfileobj(f,w)
            out.writestr(PROOF,proof_bytes)
        with zipfile.ZipFile(archive) as out:
            actual=zip_inventory(out,regular=True);need(actual==final,'final package entry inventory')
            need(out.testzip() is None,'package CRC')
            need(parse_checksums(out.read(CHECK))=={n:h for n,h in actual.items() if n!=CHECK},'final full checksums')
            need(all(actual.get(n)==h for n,h in parse_checksums(out.read(ENGINE)).items()),'final invariant checksums')
            need({n for n in actual if n.startswith('worlds/')}=={'worlds/world/config.json'},'world state packaged')
            need(not any(n in actual for n in ('start.sh','NEXUZ-root-start.sh','.pnxterra-stage695-cloud-test','server.lock')) and not any(n.startswith(('engine/','keys/','plugins/PNX-Terra/journal/')) for n in actual),'live launcher, marker or world state packaged')
        delta={n:[old_files[n],actual[n]] for n in old_files.keys()&actual.keys() if old_files[n]!=actual[n]}
        expected=set(updates)-{PROOF};need(set(delta)==expected and set(actual)-set(old_files)=={PROOF} and set(old_files)-set(actual)==removed,('package delta mismatch',set(delta),expected))
        need(all(actual[n]==old_files[n] for n in old_files if n.startswith(('plugins/PNX-Terra/packs/','plugins/PNX-Terra/addons/','worlds/','resource_packs/'))),'generation/config/resource inputs changed')
        pkgproof={'scope':'cloud-only exact package delta; no server launch','archive':ARCHIVE,'archiveSHA256':file_sha(archive),'archiveBytes':archive.stat().st_size,'changed':delta,'added':{PROOF:actual[PROOF]},'removed':{n:old_files[n] for n in removed},'unchangedRegularEntries':len(old_files)-len(delta)-len(removed),'productionAcceptance':False,'combinedRuntimeTested':False}
        (OUT/'stage695-package-delta.json').write_text(json.dumps(pkgproof,indent=2,sort_keys=True)+'\n')
        (OUT/(ARCHIVE+'.sha256')).write_text(f"{pkgproof['archiveSHA256']}  {ARCHIVE}\n")
        print('P121_STAGE695_COMPOSITION',json.dumps({'core':core_proof,'adapter':adapter_proof,'cacheEntryEquality':len(inv1),'newFlags':PIN['newFlags'],'combinedRuntimeAcceptance':False},sort_keys=True))
        print('P121_STAGE695_PACKAGE',json.dumps(pkgproof,sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--pins':
        for p in ART.values():print(p['id'],p['sha256'])
    else:
        need(len(sys.argv)==1,'usage: assemble.py [--pins]')
        main()
