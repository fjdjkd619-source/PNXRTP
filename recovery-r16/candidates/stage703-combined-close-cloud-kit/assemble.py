"""Exact Stage703 build-only exact Stage695 kit plus Stage696 journal runtime donor."""
from pathlib import Path,PurePosixPath
from contextlib import ExitStack
from collections import Counter
import copy,hashlib,io,json,os,re,shutil,stat,sys,zipfile
P=Path(__file__).resolve().parent
PIN=json.loads((P/'pins.json').read_text())
ART=PIN['artifacts']
OUT=Path('stage703-built')
D=Path('downloads')
CORE='powernukkitx.jar';ADAPTER='plugins/PNX-Terra-1.0.0.jar'
CHECK='SHA256SUMS';ENGINE='ENGINE_SHA256SUMS';PROOF='STAGE703-COMPOSITION-PROOF.json'
ARCHIVE='PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip'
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
def launcher(b):
    s=b.decode()
    old='for flag in "$full_inline" "$trace" "$near_focus" "$detached_rle" "$detached_shadow" "$header_reuse" "$actor_view_trace"; do'
    new='close_scheduled="${PNX_STAGE703_CLOSE_SCHEDULED:-false}"\nfor flag in "$full_inline" "$trace" "$near_focus" "$detached_rle" "$detached_shadow" "$header_reuse" "$actor_view_trace" "$close_scheduled"; do'
    s=once(s,old,new)
    s=once(s,'"-Dpnxterra.nexuz.actorLifecycleTrace=$actor_view_trace" -jar "$engine"','"-Dpnxterra.nexuz.actorLifecycleTrace=$actor_view_trace" "-Dpnxterra.stage696.closeScheduled=$close_scheduled" -jar "$engine"')
    need('.pnxterra-stage695-cloud-test' in s and '.pnxterra-nexuz-bench' in s and 'Cloud-only loopback binding required' in s,'lost inherited cloud guards')
    need('-Dpnxterra.fixture.' not in s and '.pnxterra-local-protocol-fixture' not in s,'fixture flags')
    return s.encode()
def native_evidence(z,key):
    p=read_json(z,'pair-evidence/paired-stage696.json')
    expected=key=='positive'
    need(p['productionAcceptance'] is False and p['allNativeDurableClean'] is True and p['specificShutdownOwnershipProofPass'] is expected and p['issues']==[],(key,'native stage696 result'))
    need(p['rawAckCommon']==(110 if expected else 118) and p['rawNonemptyCommon']==p['rawAckCommon'] and not p['rawDifferences'] and not p['ackDifferences'],(key,'raw ACK equality'))
    need(p['motionIssues'] and all(not p['motion'][arm]['strictNearMotion'] for arm in ('off','on')),(key,'strict motion status'))
    witness=p['shutdownOwnershipWitness']
    targets=sorted(PIN['positiveTargets']) if expected else []
    need(set(witness)=={'off','on'},(key,'arm witness keys'))
    for arm in ('off','on'):
        w=witness[arm]
        exp=targets if arm=='on' else []
        need(w=={'scheduledCloseTargets':exp,'confirmedCallbackRawAckTargets':exp,'shutdownFallbackTargets':[],'duplicateMissingTargets':[],'durableError':False},(key,arm,'native witness'))
        r=read_json(z,f'pair-evidence/{arm}/result.json')
        need(r['adapterSha']==PIN['donor']['jarSHA256'] and r['frozenCoreSha']==PIN['donor']['coreSHA256'] and r['seed']==20261228 and r['arm']==arm,(key,arm,'native driver input'))
        need(r['state']=='CLIENT_MOTION_COMPLETE' and r['serverExit']==0 and r['clientExit']=={'R16FixtureA':0} and r['nativeCgroupAttached'] and len(r['cpus'])==3 and r['policyBefore']==r['policyAfter'],(key,arm,'native completion'))
        need(not r['durableError'] and r['walError'] is None and r['rawError'] is None and r['cacheModes']==[['false','false']],(key,arm,'actual durable/cache'))
        if arm=='on' and expected:
            for n,x in PIN['positiveTargets'].items():need(r['raw'][n]==x['raw'] and r['acks'][n]==x['ack'],(key,n,'exact native target proof'))
            log=z.read('pair-evidence/on/server.log').decode(errors='replace')
            for n in targets:
                x,y=n.split(',')
                need(log.count(f'P121_STAGE696_SCHEDULED_CLOSE_OWNER chunk=ChunkPos[x={x}, z={y}]')==1,(key,n,'actual scheduled close owner marker'))
    compiled=z.read('stage696-output/compiled-proof.log').decode()
    need('P121_STAGE696_EXACT_PREIMAGE_AND_4_METHOD_SCOPE' in compiled and all(s in compiled for s in ('<clinit>()V','deferPreparedTargetDuringClose(','scheduleTargetPersistence(','persistPreparedTargetDuringClose(','close()V')),key+' bytecode scope')
    for arm,mode,old,fallback in [('frozen','false','true','false'),('off','false','true','false'),('on','true','false','true')]:
        expect=f'P121_STAGE696_NATIVE_OWNERSHIP_CONTRACT mode={mode} expectedOldRace={old} exactOwnership=true rejectedEnqueueFallback={fallback}'
        need(z.read(f'stage696-output/ownership-{arm}.log').decode().strip()==expect,(key,arm,'actual direct ownership contract'))
    return {'nativeWitness':witness,'specificPositive':expected,'rawAckCommon':p['rawAckCommon'],'strictMotionRed':True,'actualOwnershipContract':True,'positiveRawAckTargets':PIN['positiveTargets'] if expected else {}}
def main():
    OUT.mkdir(exist_ok=False);donor=PIN['donor'];basepin=PIN['base']
    with ExitStack() as stack:
        z={}
        for key,p in ART.items():
            f=D/(str(p['id'])+'.zip')
            need(file_sha(f)==p['sha256'],('outer artifact SHA',key))
            z[key]=stack.enter_context(zipfile.ZipFile(f));zip_names(z[key])
        kit=extract_member(z['base'],ART['base']['member'],OUT/'base.zip',ART['base']['memberSha256'])
        base=stack.enter_context(zipfile.ZipFile(kit));old=zip_inventory(base,regular=True)
        checks=parse_checksums(base.read(CHECK));need(checks=={n:h for n,h in old.items() if n!=CHECK},'base full checksum coverage')
        engines=parse_checksums(base.read(ENGINE));need(all(old.get(n)==h for n,h in engines.items()),'base invariant checksums')
        need({n for n in old if n.startswith('worlds/')}=={'worlds/world/config.json'},'world state packaged')
        need(not any(n in old for n in ('start.sh','NEXUZ-root-start.sh','.pnxterra-stage695-cloud-test','server.lock')) and not any(n.startswith(('engine/','keys/','plugins/PNX-Terra/journal/')) for n in old),'live launcher or saved world/marker in base')
        # Stage695 shipped the 22-byte static benchmark sentinel, not the separate path-bound cloud authorization marker.
        need(old.get('.pnxterra-nexuz-bench')=='a04fc0a6d758afbec9967a3b5c698c6ec27d74ae30fced76facfbc4867cb7db9' and base.read('.pnxterra-nexuz-bench')==b'PNXRTP-NEXUZ-BENCH-v1\n','unexpected static inherited benchmark sentinel')
        baseproof=read_json(base,'STAGE695-COMPOSITION-PROOF.json')
        need(old['STAGE695-COMPOSITION-PROOF.json']==basepin['stage695Proof'] and baseproof['actorComponent']['passSpecificViewerLifetime'] is True and baseproof['cacheDonorEntryEquality']['identical'] is True and baseproof['productionAcceptance'] is False,'base composition proof')
        core=extract_member(base,CORE,OUT/'powernukkitx.jar',basepin['core'])
        adapter=extract_member(base,ADAPTER,OUT/'base-adapter.jar',basepin['adapter'])
        c0=stack.enter_context(zipfile.ZipFile(core));a0=stack.enter_context(zipfile.ZipFile(adapter))
        C=zip_inventory(c0);A=zip_inventory(a0)
        need(len(C)==basepin['coreEntries'] and len(A)==basepin['adapterEntries'],'base core/adapter entry count')
        need('org/powernukkitx/network/process/auth/OfflineSelfSignedChain.class' not in C and C['org/powernukkitx/Player.class']==baseproof['retainedStage680PlayerSHA'],'base production core is exact')
        donors={};evidence={}
        for key in ('positive','inconclusive'):
            p=extract_member(z[key],donor['member'],OUT/(key+'.jar'),donor['jarSHA256'])
            j=stack.enter_context(zipfile.ZipFile(p));inv=zip_inventory(j)
            need(set(inv)==set(A),'Stage696 unexpected entries')
            need({n for n in A if A[n]!=inv[n]}=={donor['runtime'],donor['excludedHeader']},'unexpected donor delta from Stage695')
            need(A[donor['runtime']]==donor['runtimeBefore'] and inv[donor['runtime']]==donor['runtimeAfter'],'runtime class exact pin')
            need(A[donor['excludedHeader']]==donor['headerBefore'] and inv[donor['excludedHeader']]==donor['headerDonor'],'excluded donor header pin')
            donors[key]=(j,inv);evidence[key]=native_evidence(z[key],key)
        j,inv=donors['positive'];need(inv==donors['inconclusive'][1],'two donor JARs not identical')
        path=OUT/'PNX-Terra-1.0.0.jar'
        proof,A2=jar_rewrite(adapter,path,{donor['runtime']:j.read(donor['runtime'])},{},A)
        need(A2[donor['excludedHeader']]==A[donor['excludedHeader']],'Stage695 header overwritten')
        need(all(A2[n]==A[n] for n in A if n.startswith(donor['runtime'].removesuffix('.class')+'$')),'nested runtime classes changed')
        result={'scope':'exact Stage703 build-only composition; Stage696 natural specific positive plus separate no-witness clean arm; controlled Stage700 contrast pending, no runtime claim','productionAcceptance':False,'combinedRuntimeTested':False,'liveDeploy':False,'artifactPins':ART,'retainedCoreSHA256':file_sha(core),'retainedStage695ProofSHA256':old['STAGE695-COMPOSITION-PROOF.json'],'adapter':proof,'donorJarSHA256':donor['jarSHA256'],'donorByteEquality':True,'donorEntryEqualityCount':len(inv),'retainedStage695HeaderSHA256':A2[donor['excludedHeader']],'runtimeNewSHA256':A2[donor['runtime']],'nativeCloseEvidence':evidence,'newFlagDefault':PIN['newFlag'],'excluded':PIN['notIncluded']}
        proof_bytes=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
        (OUT/'stage703-composition-proof.json').write_bytes(proof_bytes)
        man=read_json(base,'MANIFEST.json')
        need(man['status']=='cloud-test-only' and man['core']==basepin['core'] and man['adapter']==basepin['adapter'] and man['liveDeploymentAuthorized'] is False and man['productionAcceptance'] is False and man['networkBinding']=='127.0.0.1:27052','exact base manifest')
        man.update(adapter=proof['newSHA256'],technicalHead=os.environ.get('GITHUB_SHA','unpublished-cloud-composition'),candidateLabel='Stage703 exact Stage695 + exclusive close owner, cloud only; no release or deployment',combinedRuntimeAcceptance=False,productionAcceptance=False,liveDeploymentAuthorized=False)
        man['stage703']={'componentProof':PROOF,'retainedStage695Proof':'STAGE695-COMPOSITION-PROOF.json','closeFlagDefault':PIN['newFlag'],'combinedRuntimeTested':False,'controlledStage700ContrastPending':True,'noLiveDeploy':True,'sameStage695CloudMarkerRequired':True}
        man['testEvidence']={'status':'COMPOSITION_ONLY; Stage698 strict movement red; Stage696 specific positive natural close witness alone does not establish combined runtime acceptance; controlled Stage700 contrast pending','basis':'Stage695 exact combined core+adapter and one Stage696 runtime class; all controls opt-in as before with new close flag default OFF','componentProof':PROOF,'scope':'isolated cloud test only, not for Nexuz or release; no speed claim'}
        engines[ADAPTER]=proof['newSHA256']
        updates={ADAPTER:path,'start-immutable-new-world.sh':launcher(base.read('start-immutable-new-world.sh')),'MANIFEST.json':(json.dumps(man,indent=2)+'\n').encode(),'README-START-HERE-RU.md':(P/'README-START-HERE-RU.md').read_bytes(),ENGINE:checksum_bytes(engines),PROOF:proof_bytes}
        final={n:h for n,h in old.items() if n!=CHECK}
        for n,b in updates.items():final[n]=file_sha(b) if isinstance(b,Path) else sha(b)
        updates[CHECK]=checksum_bytes(final);final[CHECK]=sha(updates[CHECK])
        archive=OUT/ARCHIVE
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as w:
            for e in base.infolist():
                n=e.filename
                if n in updates:
                    b=updates[n]
                    if isinstance(b,Path):
                        with b.open('rb') as f,w.open(copy.copy(e),'w',force_zip64=True) as g:shutil.copyfileobj(f,g)
                    else:w.writestr(copy.copy(e),b)
                elif e.is_dir():w.writestr(copy.copy(e),b'')
                else:
                    with base.open(n) as f,w.open(copy.copy(e),'w') as g:shutil.copyfileobj(f,g)
            w.writestr(PROOF,proof_bytes)
        with zipfile.ZipFile(archive) as w:
            actual=zip_inventory(w,regular=True);need(actual==final and w.testzip() is None,'final archive CRC/inventory')
            need(parse_checksums(w.read(CHECK))=={n:h for n,h in actual.items() if n!=CHECK},'final full checksums')
            need(all(actual.get(n)==h for n,h in parse_checksums(w.read(ENGINE)).items()),'final invariant checksums')
            need({n for n in actual if n.startswith('worlds/')}=={'worlds/world/config.json'},'unexpected world files')
        delta={n:[old[n],actual[n]] for n in old.keys()&actual.keys() if old[n]!=actual[n]}
        need(set(delta)==set(updates)-{PROOF} and set(actual)-set(old)=={PROOF} and not set(old)-set(actual),'unexpected package changes')
        need(all(actual[n]==old[n] for n in old if n.startswith(('plugins/PNX-Terra/packs/','plugins/PNX-Terra/addons/','worlds/','resource_packs/')) or n in (CORE,'pnx.yml','server.properties','STAGE695-COMPOSITION-PROOF.json')),'core/generation/network/base proof changed')
        pkg={'scope':'build only; artifact exact delta','archive':ARCHIVE,'archiveSHA256':file_sha(archive),'archiveBytes':archive.stat().st_size,'changed':delta,'added':{PROOF:actual[PROOF]},'unchangedRegularEntries':len(old)-len(delta),'productionAcceptance':False,'combinedRuntimeTested':False}
        (OUT/'stage703-package-delta.json').write_text(json.dumps(pkg,indent=2,sort_keys=True)+'\n')
        (OUT/(ARCHIVE+'.sha256')).write_text(f"{pkg['archiveSHA256']}  {ARCHIVE}\n")
        print('P121_STAGE703_COMPOSITION',json.dumps(result,sort_keys=True))
        print('P121_STAGE703_PACKAGE',json.dumps(pkg,sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1]=='--pins':
        for p in ART.values():print(p['id'],p['sha256'])
    else:
        need(len(sys.argv)==1,'usage: assemble.py [--pins]')
        main()
