#!/usr/bin/env python3
"""Stage765 independently validate final Stage764 build artifact and rebuilt whole JARs.
No native launches or provider changes. All final proof inputs must be committed after review.
"""
import hashlib,json,re,stat,sys,zipfile,zlib
from pathlib import Path,PurePosixPath

BASE=Path('recovery-r16/candidates/stage765-fixed12-native-scaffold')
PIN=BASE/'final-artifact-pins.json'
PROOF=BASE/'final-build-archive-proof.json'
BM='org/powernukkitx/level/generator/object/BlockManager.class'
TR='org/powernukkitx/level/generator/object/Stage764CoordinateTrace.class'
SW='org/powernukkitx/terra/delegate/PNXServerWorld.class'
PM='org/powernukkitx/terra/delegate/Stage764CoordinatePermit.class'
SCOPE={
 'core':{'source':'89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02','changed':{BM},'added':{TR},'retained':44352,'old':{BM:'7dbec424aab149e0a2e80baa1849e7dcef7aa0376c624817f82ac4210fbf9d11'}},
 'adapter':{'source':'6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0','changed':{SW},'added':{PM},'retained':6336,'old':{SW:'72d2dd58fa110bdc113c79365889af05d99c81001f3ee7d48ba93ef2206a4732'}},
}
def req(ok,why):
    if not ok:raise AssertionError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def sha_file(p):
    req(p.is_file() and not p.is_symlink(),'regular file '+str(p))
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):
    req(p.is_file() and not p.is_symlink(),'regular JSON '+str(p))
    return json.loads(p.read_bytes())
def pins_and_proof():
    p=load(PIN);q=load(PROOF)
    req(set(p)=={'buildRun','buildHead','artifactId','artifactSHA256','coreSHA256','adapterSHA256'},'final pin schema')
    req(type(p['buildRun']) is int and p['buildRun']>0 and type(p['artifactId']) is int and p['artifactId']>0,'final build numeric IDs')
    req(re.fullmatch('[a-f0-9]{40}',p['buildHead']) and all(re.fullmatch('[a-f0-9]{64}',p[k]) for k in ('artifactSHA256','coreSHA256','adapterSHA256')),'final pin digests')
    req(q['pins']==p and 0<q['artifactSize']<=16777216 and re.fullmatch('[a-f0-9]{40}',q['overlaySourceGitBlob']),'independent reviewed final proof')
    req(q['classSHA256'].keys()=={'core','adapter'},'exact class witness scope')
    for s,scope in SCOPE.items():
        req(set(q['classSHA256'][s])==scope['changed']|scope['added'],'exact approved class set')
        req(all(re.fullmatch('[a-f0-9]{64}',v) for v in q['classSHA256'][s].values()),'class digest')
    req(len(q['entrySHA256'])==16 and all(re.fullmatch('[a-f0-9]{64}',v) for v in q['entrySHA256'].values()),'artifact exact entry pins')
    req(all(n in q['entrySHA256'] for n in ('overlay-proof.json','transform.log','source-proof.log','core-link.log','off-contract.log','invalid-on-contract.log','active-contract.log')),'exact required build contracts')
    req(q['determinismWitnessEntry']=='deterministic-overlay.log' and q['determinismWitnessLine']=='P121_STAGE764_DETERMINISTIC_OVERLAY_PASS two complete jars byte-identical; exact prior four class pins unchanged' and all(n in q['entrySHA256'] for n in ('deterministic-overlay.log','overlay-repeat.log','overlay-repeat-proof.json')),'exact final deterministic overlay witness pin')
    return p,q
def verify_proof(p,q,proof):
    req(proof['productionAcceptance'] is False and proof['nativeRun'] is False and proof['selected'] is False and proof['defaultOFF'] is True and proof['rankOrAuthorityChange'] is False,'build only proof')
    req(proof['deterministicAddedZipMetadata'] is True and isinstance(proof['zlibRuntimeVersion'],str) and proof['zlibRuntimeVersion'],'actual deterministic final overlay build metadata')
    for key,scope in SCOPE.items():
        d=proof[key]
        req(d['addedMetadata']=={'dateTime':[1980,1,1,0,0,0],'createSystem':3,'unixMode':'100644','compression':'DEFLATED','compressionLevel':6},'exact deterministic helper metadata')
        req(d['sourceSHA256']==scope['source'] and d['fixtureSHA256']==p[key+'SHA256'],'exact source/full rebuilt candidate hash')
        req(set(d['changed'])==scope['changed'] and set(d['added'])==scope['added'] and d['classSHA256']==q['classSHA256'][key] and d['retained']==scope['retained'],'exact narrow candidate scope')
    return proof
def read_archive(path,runfile,artifactfile,dest):
    p,q=pins_and_proof()
    run=load(runfile);meta=load(artifactfile)
    req(run['id']==p['buildRun'] and run['head_sha']==p['buildHead'] and run['status']=='completed' and run['conclusion']=='success','actual exact successful final build')
    req(meta['name']==q['artifactName']=='stage764-primitive-coordinate-build-only' and meta['id']==p['artifactId'] and meta['workflow_run']['id']==p['buildRun'] and meta['workflow_run']['head_sha']==p['buildHead'] and meta['expired'] is False,'actual exact final artifact origin')
    req(meta['digest']=='sha256:'+p['artifactSHA256'] and meta['size_in_bytes']==q['artifactSize'],'GitHub actual artifact digest/size')
    req(path.stat().st_size==q['artifactSize'] and sha_file(path)==p['artifactSHA256'],'actual archive exact bytes')
    req(not dest.exists() and not dest.is_symlink(),'new extraction root only')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        req(len(names)==len(set(names)) and set(names)==set(q['entrySHA256']) and z.testzip() is None,'exact outer ZIP unique entries/CRC')
        req(sum(i.file_size for i in z.infolist())<=16777216,'build artifact decompressed cap')
        for i in z.infolist():
            n=i.filename;pp=PurePosixPath(n)
            req(not pp.is_absolute() and '..' not in pp.parts and '\\' not in n and not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16),'safe exact build member')
            req(sha(z.read(i))==q['entrySHA256'][n],'exact build member SHA '+n)
        proof=verify_proof(p,q,json.loads(z.read('overlay-proof.json')))
        req(z.read('overlay-repeat-proof.json')==z.read('overlay-proof.json'),'actual repeated complete overlay proof byte equality')
        # Different compressor runtime versions may still emit byte-identical JARs. The
        # recheck below requires complete exact JAR SHA equality regardless of version.
        for s,scope in SCOPE.items():
            for n in scope['changed']|scope['added']:req(sha(z.read(s+'-classes/'+n))==q['classSHA256'][s][n],'exact candidate member '+n)
        inv='P121_STAGE764_EXACT_INVERSE_PASS changedOriginalCore=0 addedCore=1 changedOriginalAdapter=3 addedAdapter=2 redirectedCalls=4 cloneInverse=true'
        req(z.read('transform.log').decode().splitlines().count(inv)==1,'actual exact native transform inverse witness')
        rows=[l[len('P121_STAGE764_NATIVE_SOURCE_PROOF '):] for l in z.read('source-proof.log').decode().splitlines() if l.startswith('P121_STAGE764_NATIVE_SOURCE_PROOF ')]
        req(len(rows)==1,'actual unique frozen source proof');actual=json.loads(rows[0]);req(actual['classEntries']==51151 and actual['jars']==42 and actual['noStateLookupChange'] is True and len(actual['ownershipRows'])==7 and actual['containsCodeSHA']=='c739511314b705ebc65017830cd4cc733aa2b9aabbe0f87ffac5d5649507110d','actual frozen source witness')
        req(set(z.read('core-link.log').decode().splitlines())=={'P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.object.BlockManager','P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.object.Stage764CoordinateTrace'},'actual exact Java25 candidate linkage')
        for name,active in [('off',False),('invalid-on',False),('active',True)]:
            lines=z.read(name+'-contract.log').decode().splitlines()
            flag=str(active).lower()
            for row in ('P121_STAGE764_GUARD_CONTRACT_PASS','P121_STAGE764_NATIVE_MAP_CONTRACT checks=60000 subtypeFallback=2',f'P121_STAGE764_NATIVE_WORLD_CONTRACT enabled={flag} nativeServer=false stableCases=12',f'P121_STAGE764_LINK_CONTRACT_PASS enabled={flag} nativeServer=false'):
                req(lines.count(row)==1,'exact successful prior build contract '+name+' '+row)
            trace=[x for x in lines if x.startswith('P121_STAGE764_COORDINATE_LOOKUP ')]
            req((active and len(trace)==2 and {m[1] for l in trace if (m:=re.fullmatch(r'P121_STAGE764_COORDINATE_LOOKUP hit=(true|false) worker=0 wallMs=\d+',l))}=={'true','false'}) or (not active and not trace),'actual build synthetic trace contract (not runtime)')
        req(q['determinismWitnessLine'] in z.read(q['determinismWitnessEntry']).decode().splitlines(),'exact final deterministic rebuild witness')
        dest.mkdir()
        for i in z.infolist():
            out=dest.joinpath(*PurePosixPath(i.filename).parts);out.parent.mkdir(parents=True,exist_ok=True)
            with out.open('xb') as f:f.write(z.read(i))
    print('P121_STAGE765_FINAL_BUILD_ARCHIVE_PASS artifact='+str(p['artifactId'])+' sha='+p['artifactSHA256']+' entries='+str(len(names)))
def recheck_assembled(template,extracted,core,adapter,rebuildProof):
    p,q=pins_and_proof()
    prior=verify_proof(p,q,load(extracted/'overlay-proof.json'));after=verify_proof(p,q,load(rebuildProof))
    req(after['zlibRuntimeVersion']==zlib.ZLIB_RUNTIME_VERSION,'actual reconstruction runtime version')
    req({k:v for k,v in after.items() if k!='zlibRuntimeVersion'}=={k:v for k,v in prior.items() if k!='zlibRuntimeVersion'},'reconstructed proof differs beyond observed compressor runtime version; full JAR SHA must still match')
    result={}
    for key,src,dst in [('core',template/'powernukkitx.jar',core),('adapter',template/'plugins/PNX-Terra-1.0.0.jar',adapter)]:
        scope=SCOPE[key]
        req(sha_file(src)==scope['source'] and sha_file(dst)==p[key+'SHA256'],'exact original/reconstructed whole JAR pins')
        with zipfile.ZipFile(src) as a,zipfile.ZipFile(dst) as b:
            old=a.namelist();new=b.namelist()
            req(len(old)==len(set(old)) and len(new)==len(set(new)) and set(new)==set(old)|scope['added'] and a.testzip() is None and b.testzip() is None,'complete independent JAR CRC/entry-set replay')
            req(scope['changed']<=set(old) and not scope['added']&set(old),'exact changed/added placement')
            changed=set()
            for n in old:
                before=a.read(n);candidate=b.read(n)
                if before!=candidate:changed.add(n)
            req(changed==scope['changed'] and len(old)-len(changed)==scope['retained'],'all non-target entries byte-equal')
            for n in scope['changed']:req(sha(a.read(n))==scope['old'][n],'actual frozen method class preimage')
            for n in scope['changed']|scope['added']:
                req(sha(b.read(n))==q['classSHA256'][key][n] and b.read(n)==(extracted/(key+'-classes')/n).read_bytes(),'exact final reconstructed class bytes')
            for n in scope['added']:
                info=b.getinfo(n);req(info.date_time==(1980,1,1,0,0,0) and info.create_system==3 and info.external_attr>>16==0o100644 and info.compress_type==zipfile.ZIP_DEFLATED,'independent deterministic helper metadata')
            result[key]={'source':scope['source'],'fixture':p[key+'SHA256'],'retained':scope['retained'],'changes':sorted(changed),'added':sorted(scope['added']),'addedMetadata':{n:{'datetime':list(b.getinfo(n).date_time),'compress_type':b.getinfo(n).compress_type,'create_system':b.getinfo(n).create_system,'external_attr':b.getinfo(n).external_attr} for n in scope['added']}}
    print('P121_STAGE765_INDEPENDENT_FULL_OVERLAY_PASS '+json.dumps({'jars':result,'archivedZlib':prior['zlibRuntimeVersion'],'actualRebuildZlib':after['zlibRuntimeVersion']},sort_keys=True))
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='extract' and len(sys.argv)==6:read_archive(*map(Path,sys.argv[2:]))
    elif mode=='recheck' and len(sys.argv)==7:recheck_assembled(*map(Path,sys.argv[2:]))
    else:raise SystemExit('extract outer run-json artifact-json output OR recheck template extracted core adapter overlay-proof')
