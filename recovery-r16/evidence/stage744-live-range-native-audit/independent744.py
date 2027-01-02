#!/usr/bin/env python3
"""Independent Stage744 actual cloud evidence audit. No production acceptance."""
import hashlib,json,pathlib,re,sys,zipfile,collections,io,tempfile,subprocess
ROOT=pathlib.Path(sys.argv[1])
SPECS={
 '999':(18441451891,'ebef873130abafc136adbe42ae8f75e52b863ab4d7a8b58c1035f9283e0dad25'),
 '20261228':(18441856078,'13a44246950d3697ca41f177367cadadff91951ba643837d37fada412308d9ee')}
ADDON='112e1e4b569ba473a673739c5e01aff893047398741d5eddc8c5944eebf18eec'
OLD='8b99c0ed889fee1156603e5911553a94acca14ed7c01813e5722b33969a34dc6'
TREE='7fc896884cd7245282ee4aa64e32bf6f965e8d9cf1fe99bde29c474a36afdea2'
BASE='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
CORE='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
sha=lambda b:hashlib.sha256(b).hexdigest()
rawjson=lambda z,n:json.loads(z.read(n))
ROW=re.compile(r'^P121_STAGE744_RANGE thread=(ComputeThreadPool-thread-[01]) stage=(startup|moving) sample=(\d+) ord=(\d+) atMs=(\d+) y=(-?\d+) count=(\d+) active=(\d+) min=(-?\d+) max=(-?\d+) bounds=([-0-9,;]+) same=(true|false)$',re.M)
H='com/dfsek/terra/addons/biome/extrusion/'
BO='org/powernukkitx/terra/crosschunk/bounds/'
ADDON_CLASSES={
 H+'BiomeExtrusionProvider.class':'dda50e2c646c3dcdf1c32b869255798015cf79750e134d7d4c8f51a72f2ab5db',
 H+'RangeEnvelope744.class':'c2a68439f3ed27ccd432ab0e1e45511ea4acd3fec84098bc2e60607893d5c503',
 H+'RangeEnvelope744$State.class':'592d857fc42d49282530d216c267024063243a03f754524d61dd0f1ac0e294fe',
 H+'RangeEnvelope744$Sample.class':'128ec067c339b60b349e7e26dcbbecd8d18e6cc31e0949eae3b033358318b7d7'}
ADAPTER_CLASSES={
 BO+'P121ReachCertificate.class':'0701570af6523702f03fc464a7b662e1fa6fa3e022e6c954af1ed1bc9d422518',
 BO+'Stage724bAddonIdentity.class':'d4ee0045285ca5439561ba5e8a10b301dc37fabb10449ed5f81d66b8557380d2',
 BO+'P121SparseReach.class':'181e10b7c5f3990fe1783d37e9fbacf2e3497b3a0779dab948b230c43f9881ce',
 BO+'SparseVerifyMirror712.class':'bb3a80abd886a7e90a5ad50bfc94e9cf7aa5654151c1388d9bdf146b89091fc1',
 BO+'SparseVerifyMirror712$Entry.class':'59fc8cedc7b3d7f8b322fce9259a9ce9d3778af7c55d1c807cb1117056215ee3'}
def entry_digest(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        return sha(b''.join(n.encode()+b'\0'+hashlib.sha256(z.read(n)).digest() for n in sorted(z.namelist())))
def delta(old,new,pins):
    with zipfile.ZipFile(io.BytesIO(old)) as a,zipfile.ZipFile(io.BytesIO(new)) as b:
        x,y=set(a.namelist()),set(b.namelist())
        assert len(x)==len(a.namelist()) and len(y)==len(b.namelist()) and a.testzip() is None and b.testzip() is None
        changed={n for n in x&y if a.read(n)!=b.read(n)};added=y-x
        assert not x-y and changed|added==set(pins)
        assert all(sha(b.read(n))==h for n,h in pins.items())
        return {'changed':sorted(changed),'added':sorted(added),'removed':[],'classPins':pins}
def samples(log):
    lines=[x for x in log.splitlines() if x.startswith('P121_STAGE744_RANGE ')]
    refused=[x for x in log.splitlines() if x.startswith('P121_STAGE744_REFUSE ')]
    matches=ROW.findall(log);assert len(matches)==len(lines) and not refused
    rows=[]; states=collections.defaultdict(list)
    for worker,stage,i,o,ms,y,count,active,lo,hi,shape,same in matches:
        i,o,ms,y,count,active,lo,hi=map(int,(i,o,ms,y,count,active,lo,hi))
        bounds=tuple(tuple(map(int,v.split(','))) for v in shape.split(';'))
        assert count==len(bounds)==12 and (lo,hi)==(-64,62)
        assert (lo,hi)==(min(a for a,b in bounds),max(b for a,b in bounds))
        assert active==sum(a<=y<b for a,b in bounds)
        assert active!=0 or same=='true'
        outside=y<lo or y>=hi
        assert outside==(active==0) # observed actual ordered intervals have no gaps
        r={'worker':worker,'stage':stage,'sample':i,'ordinal':o,'atMs':ms,'y':y,'active':active,'same':same=='true','outside':outside}
        rows.append((r,bounds));states[worker].append(r)
    shape={b for _,b in rows};assert len(shape)==1
    assert set(states)=={'ComputeThreadPool-thread-0','ComputeThreadPool-thread-1'}
    byworker={}
    for w,rs in states.items():
        startup=[r for r in rs if r['stage']=='startup'];moving=[r for r in rs if r['stage']=='moving']
        assert rs==startup+moving and len(startup)==8 and 0<len(moving)<512
        assert [r['sample'] for r in startup]==list(range(1,9)) and [r['sample'] for r in moving]==list(range(1,len(moving)+1))
        ords=[r['ordinal'] for r in rs];assert ords==sorted(set(ords)) and all((o-1)%4096==0 for o in ords)
        assert [r['atMs'] for r in rs]==sorted(r['atMs'] for r in rs)
        assert [r['ordinal'] for r in startup]==[1+i*4096 for i in range(8)]
        byworker[w]={'startup':len(startup),'moving':len(moving),'firstMovingOrdinal':moving[0]['ordinal'],'lastMovingOrdinal':moving[-1]['ordinal'],'movingSpanMs':moving[-1]['atMs']-moving[0]['atMs'],'minMovingWallDeltaMs':min((b['atMs']-a['atMs'] for a,b in zip(moving,moving[1:])),default=None)}
    return [r for r,b in rows],next(iter(shape)),byworker,len(refused)
def counts(rows):
    n=len(rows);outside=sum(r['outside'] and r['same'] for r in rows);inactive=sum(r['active']==0 and r['same'] for r in rows)
    assert outside==inactive
    return {'samples':n,'outsideSame':outside,'observedRatio':outside/n if n else None,'active':n-outside,'yMin':min((r['y'] for r in rows),default=None),'yMax':max((r['y'] for r in rows),default=None)}
def merge(ds):
    n=sum(d['samples'] for d in ds);k=sum(d['outsideSame'] for d in ds)
    return {'samples':n,'outsideSame':k,'observedRatio':k/n}
def assert_matches(a,b):
    assert (a['samples'],a['outsideSame'],a['active'],a['yMin'],a['yMax'])==(b['samples'],b['outsideCurrentUnionAndOriginalSame'],b['someActive'],b['yMin'],b['yMax'])
def main():
    frozen=(ROOT/'frozen-inner.zip').read_bytes();assert sha(frozen)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
    with zipfile.ZipFile(ROOT/'frozen-inner.zip') as fz:
        assert fz.testzip() is None
        addonname='plugins/PNX-Terra/addons/Terra-biome-provider-extrusion-1.0.0-BETA+016961c19-all.jar'
        oldaddon=fz.read(addonname);oldadapter=fz.read('plugins/PNX-Terra-1.0.0.jar')
        assert sha(oldaddon)==OLD and sha(oldadapter)==BASE
        oldtree={n.removeprefix('plugins/PNX-Terra/addons/'):sha(fz.read(n)) for n in fz.namelist() if n.startswith('plugins/PNX-Terra/addons/') and n.endswith('.jar')}
        assert len(oldtree)==37
    report={'scope':'independent exact Stage744 native hosted synthetic Bedrock fixture evidence; bounded diagnostic only; not Nexuz, phone, speed, selection or production acceptance','run':53237820942,'head':'7a3bc8442d676b037adfcb908774aba8bb085f94','productionAcceptance':False,'selected':False,'seeds':{}}
    for seed,(aid,digest) in SPECS.items():
        archive=ROOT/(seed+'.zip');assert sha(archive.read_bytes())==digest
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
            build='build705/744-overlay/'; E='pair-evidence/'
            proof=rawjson(z,build+'stage744-build-proof.json');addon=z.read(build+'addon744.jar');adapter=z.read(build+'adapter744.jar')
            assert sha(addon)==ADDON==proof['addonSha'] and sha(adapter)==proof['adapterSha']==z.read('build705/744-adapter-sha.txt').decode().strip()
            assert proof['baseAdapterSha']==z.read('build705/712-adapter-sha.txt').decode().strip()
            newtree=oldtree|{addonname.removeprefix('plugins/PNX-Terra/addons/'):ADDON}
            agg=lambda d:sha(b''.join(k.encode()+b'\0'+bytes.fromhex(v) for k,v in sorted(d.items())))
            assert oldtree==proof['oldFiles'] and newtree==proof['newFiles'] and agg(newtree)==TREE==proof['newTree']
            assert agg(oldtree)==proof['oldTree']=='2c776e2ab8c34f9e705e8647a50122aec8bd31da0b991e726b1deda62480a57e'
            certlog=z.read('build705/744-certificate.log').decode();assert certlog.count('P121_STAGE724B_CERTIFICATE_CONTRACT old=true new=true repacked=false unknown=false')==2
            assert 'P121_STAGE744_INVERSE_CODE_EXACT' in z.read('build705/744-inverse.log').decode()
            with tempfile.TemporaryDirectory() as td:
                ap=pathlib.Path(td)/'actual-adapter.jar';ap.write_bytes(adapter)
                for reject in ('eb05adb47c8ba77993a36bb8dc488a22f0eea9ccf96ab0f5f1c85306afd542e4','964efcd4b74ffdbffbde4b345896f906ad270004e9bac0083ccf9b459fe5a062'):
                    cert=subprocess.check_output(['java','-Xverify:all','-cp',str(ap),'org.powernukkitx.terra.crosschunk.bounds.Stage724bAddonIdentity',reject],text=True)
                    assert cert.strip()=='P121_STAGE724B_CERTIFICATE_CONTRACT old=true new=true repacked=false unknown=false'
            orig=rawjson(z,E+'paired-stage735.json');diag=rawjson(z,E+'stage744-range-observations.json')
            strict=int(z.read(E+'original-stage735-exit.txt'));assert strict==diag['originalStrictStage735Exit']==1 and not orig['productionAcceptance'] and not diag['productionAcceptance'] and diag['diagnosticAllArmsPositive']
            aout={}; results={}
            for arm in ('off','on','off-cold','on-cold'):
                prefix=E+arm+'/';r=rawjson(z,prefix+'result.json');results[arm]=r
                assert int(z.read(prefix+'driver-exit.txt'))==0 and r['serverExit']==0 and not any((r['rawError'],r['walError'],r['durableError'],r['error']))
                assert r['diagnosticAddonSha']==ADDON and r['adapterSha']==sha(adapter) and r['frozenCoreSha']==CORE
                assert r['state']=='CLIENT_MOTION_COMPLETE' and all(v==0 for v in r['clientExit'].values()) and r['seed']==int(seed)
                assert r['nativeCgroupAttached'] and r['localLoopbackOnly'] and r['cloudPathMarkerBound'] and len(r['cpus'])==3
                assert set(r['names'])=={'R16FixtureA','R16FixtureB'} and r['dualIdentityWitness'] and all(r['fixtureIndexWitness'].values())
                assert set(r['raw'])<=set(r['acks']) and all(v[0]>0 for v in r['raw'].values())
                mem=dict(x.split() for x in z.read(prefix+'cgroup-memory-events.txt').decode().splitlines());assert int(mem['oom'])==int(mem['oom_kill'])==0
                rows,bounds,workers,refused=samples(z.read(prefix+'server.log').decode(errors='replace'))
                d=diag['arms'][arm];assert not d['issues'] and d['diagnosticPositive'] and not d['speedAccepted'] and not d['refused']
                allobs=counts(rows);startupobs=counts([x for x in rows if x['stage']=='startup']);movingobs=counts([x for x in rows if x['stage']=='moving'])
                for a,b in ((allobs,d['allObserved']),(startupobs,d['startupObserved']),(movingobs,d['movingObserved'])):assert_matches(a,b)
                motion={}
                for phase in ('survival-walk','survival-sprint'):
                    vals=[next(x for x in r['phases'][n] if x['mode']==phase) for n in r['names']]
                    assert all(x['allSurvivalNonflight'] for x in vals)
                    t0=max(x['wallStartMs'] for x in vals)+100;t1=min(x['wallEndMs'] for x in vals)-100
                    assert t0<t1
                    obs=counts([x for x in rows if x['stage']=='moving' and t0<=x['atMs']<=t1])
                    assert_matches(obs,d['moving'][phase]);assert obs['samples']>=4 and obs['outsideSame']>0
                    mot={name:{k:x[k] for k in ('receivedPerSecond','rollingBelow1','rolling6sWindows','radialBlocks','nearReadyMin','nearUsedMin','minHealth')}|{'minGlobalTPS':x['resources']['minGlobalTPS']} for name,x in zip(r['names'],vals)}
                    motion[phase]=obs|{'scope':'strict real native co-travel phase wall overlap with 100ms margin','clientMotion':mot}
                aout[arm]={'all':allobs,'startup':startupobs,'moving':movingobs,'byworker':workers,'orderedBounds':bounds,'refusals':refused,'phaseOverlap':motion,'raw':len(r['raw']),'ack':len(r['acks']),'walFrames':r['walFrames'],'startupSeconds':r['startupSeconds'],'spawnSeconds':r['spawnSeconds'],'serverExit':r['serverExit'],'state':r['state'],'oomKill':int(mem['oom_kill'])}
            off,on=results['off'],results['on']
            rawcommon=set(off['raw'])&set(on['raw']);ackcommon=set(off['acks'])&set(on['acks'])
            rawdiff=[k for k in rawcommon if off['raw'][k]!=on['raw'][k]];ackdiff=[k for k in ackcommon if off['acks'][k]!=on['acks'][k]]
            both=rawcommon&ackcommon;assert not rawdiff and not ackdiff and len(both)==orig['rawAckCommon']==orig['rawCommon']==orig['ackCommon']==orig['rawNonemptyCommon']
            cold={}
            for arm in ('off','on'):
                fresh,c=results[arm],results[arm+'-cold'];common=set(fresh['raw'])&set(c['raw']);prior=set(fresh['acks'])
                assert prior<=set(c['acks']) and all(fresh['acks'][k]==c['acks'][k] for k in prior)
                rp,cp=c['restoreProof'],fresh['checkpointProof'];assert rp['freshStoppedStateSha256']==rp['actualBeforeRestoreSha256']==rp['actualAfterRestoreSha256']==cp['stoppedStateSha256'] and rp['onlyRootPnxRestored']
                assert rp['restoredPnxSha256']==rp['freshPrebootPnxSha256']==cp['prebootPnxSha256'] and rp['entries']==cp['entries']
                assert all(fresh['raw'][k]==c['raw'][k] for k in common)
                cold[arm]={'priorAckRetainedAndEqual':len(prior),'newAck':len(set(c['acks'])-prior),'commonNativeRawObserved':len(common),'stoppedStateEntries':rp['entries'],'stoppedStateSha256':cp['stoppedStateSha256'],'physicalRawReplayProven':False}
            report['seeds'][seed]={'artifactId':aid,'archiveSha256':digest,'nativeAdapterSha256':sha(adapter),'nativeAdapterEntryDigest':entry_digest(adapter),'addonSha256':sha(addon),'nativeAddonEntryDigest':entry_digest(addon),'addonTree':TREE,'addonDelta':delta(oldaddon,addon,ADDON_CLASSES),'adapterDelta':delta(oldadapter,adapter,ADAPTER_CLASSES),'actualCertOldNewOnly':True,'originalStrictExit':strict,'originalStrictMotionIssues':orig['motionIssues'],'strictNonMotionIssues':orig['issues'],'positiveNaturalCloseWitnessEitherArm':orig['positiveNaturalCloseWitnessEitherArm'],'freshRawAckCommonExact':len(both),'rawDifferences':len(rawdiff),'ackDifferences':len(ackdiff),'cold':cold,'arms':aout,'aggregate':{typ:merge([r[typ] for r in aout.values()]) for typ in ('all','startup','moving')}|{mode:merge([r['phaseOverlap'][mode] for r in aout.values()]) for mode in ('survival-walk','survival-sprint')}}
    assert len({d['nativeAdapterEntryDigest'] for d in report['seeds'].values()})==1 and len({d['nativeAddonEntryDigest'] for d in report['seeds'].values()})==1
    report['crossSeedExactAllEntryBytes']=True
    arms=[a for se in report['seeds'].values() for a in se['arms'].values()]
    report['aggregate']={typ:merge([r[typ] for r in arms]) for typ in ('all','startup','moving')}|{mode:merge([r['phaseOverlap'][mode] for r in arms]) for mode in ('survival-walk','survival-sprint')}|{'bothMotionPhases':merge([r['phaseOverlap'][mode] for r in arms for mode in ('survival-walk','survival-sprint')]),'refusals':sum(a['refusals'] for a in arms)}
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()

