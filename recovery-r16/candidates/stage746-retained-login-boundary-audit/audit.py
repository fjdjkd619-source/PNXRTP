#!/usr/bin/env python3
"""Stage746 read-only login boundary attribution. Four immutable GitHub CI artifact ZIPs only."""
import io,hashlib,zipfile,subprocess,re,json,os,sys,math,pathlib
SPECS=[
 ('stage680',18418112975,125555532,'b03ae20b138e819a5f92b81c27d0a6f0a8e7cb245d9e7466a45b954fa5a7aab0'),
 ('stage703',18424709368,122477164,'5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'),
 ('seed999',18436670281,31031123,'c821a2ae8602d14c512bcafc26fbdb7aa4b813e6758d2f3712fb865bcd9e1aa8'),
 ('seed20261228',18435783968,23343655,'9c48a29edff96933ab885e28ae6c0f314278b4e47f9df2820eb56745093b3306')]
KIT={
 'stage680':('PNXRTP-NEXUZ-STAGE680-HARDWARE-TEST.zip',125537436,'b7eae2f52df5f183d3d6bc16b9eeceead913d95bca960e61f088b74a17010b72','4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569','d89d44a5ad01eb88cc119e3a091350bb34193d440f83c3980d03a02ff535b626','41e06b202c294307deff4a667ba3d1c3e3772e39ddca773af2660e5108a5c3b3'),
 'stage703':('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip',122465325,'2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8','89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02','3f5539749918d335f8b98bf68f59584cae50c230241ca431745dcd5d3525668c','133718a2d5d24bc30e10a3f0b14ba6526c35d09dd9feac6e7370d9a44f2a892a')}
CLASSES={
 'org/powernukkitx/Player.class':'5f774cb0e0d84a5efac930c6a80db70b7dac5befbcb6040ee33d93630ab621c8',
 'org/powernukkitx/SafeInitialSpawn.class':'2fa4f24f8545ecba38fadcabc4cf42e814967d8b994400d012a6e0a937289051',
 'org/powernukkitx/level/Level.class':'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01',
 'org/powernukkitx/network/process/handler/LoginHandler.class':'28bf97ff26b25ab0198f1a7f76c1e1b4d9ec6e47a766de10463a5539e0b69fdb',
 'org/powernukkitx/Server.class':'8fe96ae9141c2b6139c0a417d5b3af79aa4c6ab387c80b8462f000fec01efc3b',
 'org/powernukkitx/ItemRegistryDependency.class':'3165954ab6f5a03a8dcf78050c289d4d29f1343c08ed4f8db2c93f3155fc9d36',
 'org/powernukkitx/network/process/PlayerSessionHolder.class':'de38d564dbb415ec00bc21c6a21a65457ea01c9ac96e126f5db4263fcd47b6b3',
 'org/powernukkitx/network/process/LoginService.class':'494c4616398359b62494d8443ec946b862f3adc4af15d9f7467bcc2d610f3b4d',
 'org/powernukkitx/network/process/handler/ResourcePackClientResponseHandler.class':'2d882cccb3e134c50c9c104d5ebfb804451ffe8653885b44e1e1c66377d3db81',
 'org/powernukkitx/network/process/handler/RequestChunkRadiusHandler.class':'9f0f1917c286b04fbd79bccda35549dd420008971a18995a6cf9a36fc6a478ac'}
PCM='org/powernukkitx/level/PlayerChunkManager.class'
def sha(b):return hashlib.sha256(b).hexdigest()
def zipped(b):
    z=zipfile.ZipFile(io.BytesIO(b))
    assert len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None
    return z
def methods(core,n):
    # Anonymous in-memory fd, no world/server or archive writes. javap standalone parser,
    # not Java execution of PNX classes. Linux JDK21 jdk.jdeps parses major69 class files.
    f=os.memfd_create('core.jar',0)
    try:
        # os.write may be partial for arbitrary OS; assert actual bytes accounted.
        offset=0
        while offset<len(core):offset+=os.write(f,core[offset:])
        p=subprocess.run(['java','--module','jdk.jdeps/com.sun.tools.javap.Main','-p','-c',
                        f'jar:file:/proc/{os.getpid()}/fd/{f}!/'+n],capture_output=True,text=True,check=True)
    finally:os.close(f)
    assert not p.stderr
    lines=p.stdout.splitlines()
    ends=[i for i,l in enumerate(lines) if l.startswith('  ') and not l.startswith('    ') and '(' in l]+[len(lines)]
    result={lines[i].strip():lines[i:j] for i,j in zip(ends,ends[1:])}
    assert len(result)==len(ends)-1
    return result
def byname(m,name):
    x=[v for k,v in m.items() if name+'(' in k]
    assert len(x)==1,(name,len(x))
    return '\n'.join(x[0])
def has(m,name,tokens):
    s=byname(m,name)
    assert all(t in s for t in tokens),(name,tokens)
    return sha(s.encode())
def kit_proof(z,key):
    name,size,ih,ch,pcmh,cfg=KIT[key]
    b=z.read(name);assert len(b)==size and sha(b)==ih
    k=zipped(b);c=k.read('powernukkitx.jar');assert sha(c)==ch
    p=k.read('pnx.yml');assert sha(p)==cfg
    assert b'  forceResources: true\n' in p
    j=zipped(c);h={n:sha(j.read(n)) for n in CLASSES|{PCM:pcmh}}
    assert h==CLASSES|{PCM:pcmh}
    return {'innerBytes':len(b),'innerSHA256':ih,'coreSHA256':ch,'coreCRC':True,
            'coreZipEntries':len(j.namelist()),'classSHA256':h,'pnxConfigSHA256':cfg,
            'frozenConfigForceResources':True},c
SURVIVAL=re.compile(r'^P121_SURVIVAL_STATE name=(R16Fixture[AB]) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) survival=(true|false) flying=(true|false) grounded=(true|false) sprint=(true|false) nearReady=(\d+) nearUsed=(\d+) atMs=(\d+) health=([-\d.]+)$')
NEAR=re.compile(r'^P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[.*\]$')
READINESS=re.compile(r'^R16_NETWORK_READINESS center=(-?\d+),(-?\d+) view=(\d+) visible=(\d+) physical=(\d+) states=(\{[^}]*\}) physicalStates=(\{[^}]*\}) complete=(\d+) light=(\d+) available=(\d+) publicationPending=(\d+) ready=(\d+) sendQueue=(\d+) readyQueue=(\d+) loading=(\d+) inFlight=(\d+) sentSet=(\d+) sent=(\d+) threshold=(\d+) chunkLoadCount=(\d+) respawnReady=(true|false) spawned=(true|false)$')
FIELDS=['cx','cz','view','visible','physical','states','physicalStates','complete','light','available','publicationPending','ready','sendQueue','readyQueue','loading','inFlight','sentSet','sent','threshold','chunkLoadCount','respawnReady','spawned']
COORD=re.compile(r'^LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)$')
NAMES=('R16FixtureA','R16FixtureB')
def parse_arm(z,seed,arm):
    path=f'pair-evidence/{arm}/'
    lines=z.read(path+'server.log').decode(errors='replace').splitlines()
    driver=json.loads(z.read(path+'result.json'))
    assert driver['seed']==seed and driver['cold']==arm.endswith('cold') and driver['state']=='CLIENT_MOTION_COMPLETE' and driver['serverExit']==0 and driver['durableError'] is False
    assert driver['localLoopbackOnly'] and driver['cloudPathMarkerBound']
    # Owner observation has no name/wall; associate ONLY within same contiguous sampler
    # after exact survival+near lines. Both centers, ready/used/demand must be well typed;
    # explicitly retain malformed/unassociated row count and line identifiers.
    rows={n:[] for n in NAMES};last=None;bad=[];seen=0
    for i,l in enumerate(lines):
        m=SURVIVAL.fullmatch(l)
        if m:last=(i,m)
        if not l.startswith('R16_NETWORK_READINESS '):continue
        seen+=1
        m=READINESS.fullmatch(l)
        if not m or last is None or i-last[0] not in (2,3):
            bad.append({'line':i+1,'cause':'malformed/unassociated readiness'});continue
        near=[NEAR.fullmatch(x) for x in lines[last[0]+1:i]]
        near=[x for x in near if x]
        if len(near)!=1 or near[0].groups()[:2]!=m.groups()[:2] or near[0].groups()[2:4]!=(last[1][9],last[1][10]):
            bad.append({'line':i+1,'cause':'no exact same-center associated near state'});continue
        n=last[1][1]
        x=dict(zip(FIELDS,m.groups()))
        x.update({k:int(v) for k,v in x.items() if k not in ('states','physicalStates','respawnReady','spawned')})
        x.update(atMs=int(last[1][11]),line=i+1,sourceLine=last[0]+1)
        assert x['threshold']==56,x
        rows[n].append(x)
    assert sum(map(len,rows.values()))+len(bad)==seen
    out=[]
    for n,a in rows.items():
        assert all(y['atMs']>=x['atMs'] for x,y in zip(a,a[1:]))
        cl=z.read(path+n+'.log').decode(errors='replace').splitlines()
        assert cl.count('LOCAL_PLAY_STATUS PLAYER_SPAWN')==1
        pidx=cl.index('LOCAL_PLAY_STATUS PLAYER_SPAWN')
        r=[list(map(int,m.groups())) for line in cl[:pidx] if (m:=COORD.fullmatch(line))]
        assert len(set((x[0],x[1]) for x in r))==len(r) and all(b[3]>=a[3] for a,b in zip(r,r[1:])) and r
        assert all(x[2]>0 for x in r)
        pre=[x for x in a if x['spawned']=='false'];post=[x for x in a if x['spawned']=='true']
        rr=[x for x in pre if x['respawnReady']=='true']
        assert pre and post and rr and all(x['respawnReady']=='true' for x in pre[pre.index(rr[0]):])
        assert pre[-1]['atMs']<post[0]['atMs'] and pre[-1]['chunkLoadCount']<56<=post[0]['chunkLoadCount']
        out.append(dict(seed=seed,arm=arm,name=n,ownerRows=len(a),
                        driverSpawnSeconds=driver['spawnSeconds'][n],clientCountBeforePlayerSpawn=len(r),
                        clientFirstPreSpawnReceipt=r[0],clientLastPreSpawnReceipt=r[-1],
                        clientFirstLastSpanSec=(r[-1][3]-r[0][3])/1e9,
                        firstReady=next((x for x in pre if x['ready']>0),None),
                        firstRespawnReady=rr[0],lastPre=pre[-1],firstPost=post[0],preRows=pre))
    return {'seed':seed,'arm':arm,'ownerReadinessRows':seen,'invalidRows':bad,'players':out}
def classify(arr):
    return {'n':len(arr),'completeDeficit':sum(q['complete']<q['threshold'] for q in arr),
            'completeThresholdButReadyDeficit':sum(q['complete']>=q['threshold']>q['ready'] for q in arr),
            'completeThresholdButLightDeficit':sum(q['complete']>=q['threshold']>q['light'] for q in arr),
            'completeThresholdButAvailableDeficit':sum(q['complete']>=q['threshold']>q['available'] for q in arr),
            'nativeReadyThresholdButAcceptedDeficit':sum(q['ready']>=q['threshold']>q['chunkLoadCount'] for q in arr),
            'acceptedDeficit':sum(q['chunkLoadCount']<q['threshold'] for q in arr),
            'positivePublicationPending':sum(q['publicationPending']>0 for q in arr),
            'maxCompleteMinusReady':max(q['complete']-q['ready'] for q in arr),
            'maxReadyMinusAccepted':max(q['ready']-q['chunkLoadCount'] for q in arr)}
def main(blobs):
    assert len(blobs)==4
    az={};archives=[]
    for (key,aid,size,want),b in zip(SPECS,blobs):
        assert len(b)==size and sha(b)==want
        z=zipped(b);az[key]=z
        archives.append(dict(name=key,artifactId=aid,bytes=len(b),sha256=want,ZIPCRC=True,entries=len(z.namelist())))
    proofs={};cores={}
    for key in ('stage680','stage703'):proofs[key],cores[key]=kit_proof(az[key],key)
    # Exact first-login class bytes identical; PCM disassembly only one unrelated unload method differs.
    x=methods(cores['stage680'],PCM);y=methods(cores['stage703'],PCM)
    assert x.keys()==y.keys()
    delta=[k for k in x if x[k]!=y[k]]
    assert delta==['private void unloadChunkForPlayer(long);'],delta
    p=methods(cores['stage703'],'org/powernukkitx/Player.class')
    s=methods(cores['stage703'],'org/powernukkitx/SafeInitialSpawn.class')
    # No semantics are changed: auditable calls and original checks retained.
    holder=methods(cores['stage703'],'org/powernukkitx/network/process/PlayerSessionHolder.class')
    server=methods(cores['stage703'],'org/powernukkitx/Server.class')
    registry=methods(cores['stage703'],'org/powernukkitx/ItemRegistryDependency.class')
    publicGate=[v for k,v in registry.items() if k.startswith('public static ') and ' gate(' in k]
    publicCont=[v for k,v in registry.items() if k.startswith('public static ') and ' continuation(' in k]
    assert len(publicGate)==len(publicCont)==1
    gateText='\n'.join(publicGate[0]);contText='\n'.join(publicCont[0])
    assert '2: iconst_1' in gateText and 'enabled=true prerequisites=3' in gateText
    assert '4: iconst_1' in contText and '5: iconst_1' in contText
    pinned={
      'PlayerSessionHolder.beginSpawn':has(holder,'beginSpawn',['resolveXuid','beginPlayerDataPreload','schedulePreload']),
      'PlayerSessionHolder.preloadAndSchedule':has(holder,'preloadAndSchedule',['preloadPlayerData','scheduleDelayedTask','getChunkAsync','CompletableFuture.thenRun']),
      'PlayerSessionHolder.scheduleSpawn':has(holder,'scheduleSpawn',['Level.isClosing','Server.getLevel','Level.getScheduler','scheduleTask']),
      'PlayerSessionHolder.spawnWithinBudget':has(holder,'spawnWithinBudget',['Level.getTick','Server.getNanosPerTick','scheduleDelayedTask']),
      'PlayerSessionHolder.completeSpawn':has(holder,'completeSpawn',['isPreloadCurrent','schedulePreload','holdOutbound','sendBeforeSpawn','releaseOutbound','drainSpawnBacklog']),
      'Server.startRegistries':has(server,'startRegistries',['Registries.BLOCK','Registries.POTION','Registries.EFFECT','ItemRegistryDependency.gate','ItemRegistryDependency.continuation']),
      'ItemRegistryDependency.publicGate':sha(gateText.encode()),
      'ItemRegistryDependency.publicContinuation':sha(contText.encode()),
      'Player.initEntity':has(p,'initEntity',['SafeInitialSpawn.loginAnchor']),
      'Player.processLogin':has(p,'processLogin',['SafeInitialSpawn.loginAnchor']),
      'Player.checkNetwork':has(p,'checkNetwork',['long 50l','PlayerChunkManager.tick','isInitialRespawnAreaReady','sendInitialRespawnReady','isInitialSpawnReady','doFirstSpawn']),
      'Player.isInitialSpawnReady':has(p,'isInitialSpawnReady',['SafeInitialSpawn.isReady']),
      'Player.sendChunk':has(p,'sendChunk',['sendPacketAccepted','Field chunkLoadCount:I','onLevelChunkSent']),
      'Player.doFirstSpawn':has(p,'doFirstSpawn',['SafeInitialSpawn.commitGuard','PlayStatus.PLAYER_SPAWN','resolveInitialRespawnPosition','SafeInitialSpawn.firstReturned']),
      'SafeInitialSpawn.ready':has(s,'ready',['isStorageResolved','isInitiated','isGenerationComplete','isGenerationPublicationPending','isLightingReady','isAvailable','isDiscarded']),
      'SafeInitialSpawn.delivered':has(s,'delivered',['getUsedChunks','getPhysicalChunkIfLoaded','Method ready:']),
      'SafeInitialSpawn.find':has(s,'find',['Method delivered:','Method valid:','getHeightMap','spawnRadius']),
      'SafeInitialSpawn.valid':has(s,'valid',['Method delivered:','Method ready:','Level.standable']),
      'SafeInitialSpawn.resolve':has(s,'resolve',['initialRespawnPosition','Method valid:','Method find:','initialRespawnReady']),
      'SafeInitialSpawn.areaReady':has(s,'areaReady',['Method resolve:']),
      'SafeInitialSpawn.sendReady':has(s,'sendReady',['Method resolve:','READY_TO_SPAWN','sendPacketImmediately','initialRespawnReady']),
      'SafeInitialSpawn.isReady':has(s,'isReady',['loggedIn','spawned','initialRespawnReady','chunkLoadCount','spawnThreshold','Method verified:']),
      'SafeInitialSpawn.commitGuard':has(s,'commitGuard',['Method isReady:']),
      'SafeInitialSpawn.verified':has(s,'verified',['Method valid:','initialRespawnPosition','initialRespawnReady'])}
    arms=[parse_arm(az[f'seed{seed}'],seed,arm) for seed in (999,20261228) for arm in ('off','on','off-cold','on-cold')]
    groups=[]
    for seed in (999,20261228):
      for cold in (False,True):
        ps=[p for a in arms for p in a['players'] if p['seed']==seed and p['arm'].endswith('cold')==cold]
        pre=[q for p in ps for q in p['preRows']]
        after=[q for q in pre if q['respawnReady']=='true']
        groups.append({'seed':seed,'cold':cold,'preSpawn':classify(pre),'preSpawnRespawnReady':classify(after),
                       'positivePublicationTailRows':[q for q in after if q['complete']>=q['threshold']>q['ready']],
                       'firstObservedReadyToLastPreSec':[(p['lastPre']['atMs']-p['firstRespawnReady']['atMs'])/1000 for p in ps]})
    assert [(g['preSpawnRespawnReady']['n'],g['preSpawnRespawnReady']['completeDeficit'],g['preSpawnRespawnReady']['completeThresholdButReadyDeficit']) for g in groups]==[(26,26,0),(6,6,0),(53,51,2),(6,6,0)]
    assert sum(g['preSpawnRespawnReady']['nativeReadyThresholdButAcceptedDeficit'] for g in groups)==0
    assert sum(len(a['invalidRows']) for a in arms)==6
    return {'scope':'Retained real hosted loopback traces and exact native frozen bytecode; no new native run, no host/phone or renderer/cause claim, no production acceptance',
            'originalStrictMovementRedRetained':True,'archives':archives,'kitProof':proofs,
            'nativePCMDeclaredMemberDisassemblyCount':len(x),'nativePCMChangedMethods':delta,
            'nativeLoginMethodDisassemblySHA256':pinned,
            'disassemblyHashScope':'Derived with installed JDK21 javap module; class hashes authoritative; hashes not a portability gate across javap versions.',
            'groups':groups,'arms':arms}
if __name__=='__main__':
    assert len(sys.argv)==5,'usage: audit.py stage680.zip stage703.zip stage737-seed999.zip stage737-seed20261228.zip'
    print(json.dumps(main([pathlib.Path(x).read_bytes() for x in sys.argv[1:]]),indent=2,sort_keys=True))
