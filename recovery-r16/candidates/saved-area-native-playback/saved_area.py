"""Disposable exact Stage776 saved-world driver addition, no production use."""
import gzip, hashlib, json, os, pathlib, re, shutil, time
from fixture_config import sha,snapshot,canonical
import proof
PLUGIN='058eefcd837c17d57c656e9e15e0634566c61f9a4a2348dad625b3dc3eab3e14'
MARK='PNXRTP: requested spawn area has verified persisted finalization records.'
COUNTS=r'Обёртки запросов: (\d+); входов в ядро: (\d+); отложено до входа: (\d+); COMPLETE\+lighting без hold: (\d+); ошибок/отмен: (\d+)'
PERSIST=r'Подтверждённые записи DONE в LevelDB \(наблюдения, не уникальный итог мира\): (\d+); готовые в памяти: (\d+)'
PENDING=r'Незавершённые собственные запросы: (\d+)/'
BAD=('Permanent chunk generation failure','Durable prephysics projected-cell hash mismatch','generation halted','GENERATION_IDENTITY_REFUSED','Durable target persistence failed','Exception while unloading/saving level','failure circuit opened')
def pins(root):
    paths=['powernukkitx.jar','engine/powernukkitx.jar','plugins/PNX-Terra-1.0.0.jar','plugins/NetworkReadinessProbe.jar','plugins/PNXRTP-1.2.0-P121.jar']
    for rel in ('plugins/PNX-Terra/packs','plugins/PNX-Terra/addons'):
        paths.extend(p.relative_to(root).as_posix() for p in (root/rel).rglob('*') if p.is_file())
    out={p:sha(root/p) for p in sorted(paths)}
    assert out['plugins/PNXRTP-1.2.0-P121.jar']==PLUGIN
    return out
def issue(server,cmd):
    assert server.poll() is None
    server.stdin.write((cmd+'\n').encode());server.stdin.flush()
def tail(path,offset):
    with path.open('rb') as f:f.seek(offset);return f.read().decode(errors='replace')
def wait_response(server,path,offset,fn,seconds=20):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        log=tail(path,offset)
        assert not any(b in log for b in BAD), 'durable failure'
        if fn(log):return log
        assert server.poll() is None
        time.sleep(.25)
    raise RuntimeError('missing native command response')
def command(server,path,cmd,fn):
    off=path.stat().st_size;issue(server,cmd);return wait_response(server,path,off,fn)
def status(server,path):
    s=command(server,path,'rtpgen status',lambda t:re.search(PENDING,t))
    c=re.findall(COUNTS,s);p=re.findall(PERSIST,s);q=re.findall(PENDING,s)
    assert len(c)==len(p)==len(q)==1,s
    return {'wrappers':int(c[0][0]),'requests':int(c[0][1]),'deferred':int(c[0][2]),'complete':int(c[0][3]),'errors':int(c[0][4]),'persisted':int(p[0][0]),'readySkips':int(p[0][1]),'pending':int(q[0]),'rawStatus':s}
def offline(server,e,sample):
    p=e/'server.log'
    issue(server,'rtpgen world world');time.sleep(.5)
    issue(server,'rtpgen mode spawn');time.sleep(.5)
    command(server,p,'rtpgen radius 512',lambda t:'Радиус генерации: 512 блоков.' in t)
    command(server,p,'rtpgen speed 4',lambda t:'Скорость генератора установлена: 4.' in t)
    offset=p.stat().st_size;issue(server,'rtpgen start')
    begin=time.monotonic();last=begin;buf=''
    # 145 min native pregen, 35 min for setup, physical replay, stop and play.
    while time.monotonic()-begin<8700:
        assert server.poll() is None
        with p.open('rb') as f:f.seek(offset);data=f.read();offset=f.tell()
        buf=(buf+data.decode(errors='replace'))[-65536:]
        assert not any(b in buf for b in BAD),'native durable failure'
        if MARK in buf:break
        if time.monotonic()-last>=15:
            issue(server,'rtpgen status');sample();last=time.monotonic()
        time.sleep(.25)
    else:raise RuntimeError('offline 145 minute cutoff; graceful stop required')
    time.sleep(1)
    r=status(server,p)
    assert r['wrappers']==r['requests']+r['deferred'] and r['errors']==r['pending']==0 and r['requests']==r['complete']>0 and r['persisted']>=len(proof.DISK),r
    assert 'radius=512' in r['rawStatus'],r
    markers=[tuple(map(int,m)) for m in re.findall(r'P121_STAGE738_PIPELINE_READ tick=(\d+) pending=(\d+) cap=(\d+) candidates=(\d+) memory=(\d+)',p.read_text(errors='replace'))]
    assert markers and all(a==1 and b==2 and 1<=c<=24 and 0<=d<65 for _,a,b,c,d in markers)
    assert len({m[0] for m in markers})==len(markers)
    r.update(verifiedCursorSeconds=time.monotonic()-begin,pipelineMarkers=len(markers))
    (e/'pregen-status.json').write_text(json.dumps(r,indent=2))
    return r
def idle(server,e):
    p=e/'server.log'
    issue(server,'rtpgen stop');time.sleep(1)
    r=status(server,p)
    # ANSI removed by original --disable-ansi; allow separately stripped section colors.
    plain=re.sub(r'§.','',r['rawStatus'])
    assert 'Статус: Остановлен' in plain and all(r[k]==0 for k in ('wrappers','requests','deferred','complete','errors','pending')),r
    assert 'P121_STAGE738_PIPELINE_READ ' not in p.read_text(errors='replace')
    (e/'pregen-idle.json').write_text(json.dumps(r,indent=2))
def restore_pregenerated(root,e,arm):
    fresh=e.parent/arm
    f=json.loads((fresh/'pregen-result.json').read_text())
    assert f['state']=='OFFLINE_PREGEN_COMPLETE' and f['pass'] and f['serverExit']==0 and not f['error']
    assert f['policyBefore']==f['policyAfter'] and f['policyAfter'] and f['pins']==pins(root)
    assert (fresh/'driver-exit.txt').read_text().strip()=='0'
    q=f['checkpointProof'];p=fresh/'stopped-world-inputs.json';original=fresh/'preboot-pnx.yml'
    assert sha(p)==q['stoppedStateSha256'] and sha(original)==q['prebootPnxSha256']
    before=canonical(snapshot(root));assert before==p.read_bytes()
    target=root/'pnx.yml';assert sha(target)==q['postPnxSha256']
    old=original.read_bytes()
    assert all(x in old for x in (b'  ip: 127.0.0.1\n',b'    signalingMode: builtin\n',b'    stun-servers: []\n',b'    ice-servers: []\n',b'    advertise-addresses: ["127.0.0.1"]\n'))
    (e/'preboot-pnx.yml').write_bytes(old);target.write_bytes(old)
    after=canonical(snapshot(root));assert target.read_bytes()==old and after==before
    # Keep old runtime logs in the actual evidence; no mutation to any world/journal input.
    assert (root/'logs').is_dir() and not (root/'logs').is_symlink()
    shutil.move(str(root/'logs'),str(fresh/'native-root-logs'))
    assert canonical(snapshot(root))==before
    return {'freshStoppedStateSha256':q['stoppedStateSha256'],'actualBeforeRestoreSha256':hashlib.sha256(before).hexdigest(),'actualAfterRestoreSha256':hashlib.sha256(after).hexdigest(),'beforePnxSha256':q['postPnxSha256'],'restoredPnxSha256':sha(target),'freshPrebootPnxSha256':q['prebootPnxSha256'],'entries':q['entries'],'onlyRootPnxRestored':True}
def physical(root,e,pregen,arm):
    wals=list((root/'plugins/PNX-Terra/journal').rglob('*.wal'))
    assert len(wals)==1 and wals[0].is_file() and not wals[0].is_symlink()
    p=wals[0];w=proof.wal(p,os.environ['PNX_SAVED_CRC'])
    assert 0<w['bytes']<=8*1024**3
    previous=None if pregen else json.loads((e.parent/arm/'pregen-result.json').read_text())['physical']
    if previous is None or previous['sha256']!=w['sha256']:
        out=e/'stage743-stopped-wal.gz'
        with p.open('rb') as f,out.open('xb') as z:
            with gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0,compresslevel=1) as g:shutil.copyfileobj(f,g,1024*1024)
        assert sha(p)==w['sha256']
        archive={'rawSize':w['bytes'],'rawSha256':w['sha256'],'gzipSize':out.stat().st_size,'gzipSha256':sha(out)}
    else:archive={'rawSize':w['bytes'],'rawSha256':w['sha256'],'exactSamePriorArchive':True}
    receipts=list((root/'plugins/PNX-Terra/journal').rglob('*.wal.generation-policy'))
    assert len(receipts)==1 and not receipts[0].is_symlink()
    shutil.copyfile(receipts[0],e/'stopped-native.generation-policy')
    return w,archive
def pregen_finish(root,e,record,physical,log,raw_log):
    record['pins']=pins(root)
    record['physical']=physical
    record['pass']=False
    try:
        assert record['state']=='OFFLINE_PREGEN_COMPLETE' and not record['error'] and record['serverExit']==0
        assert not record['durableError'] and not record['walError'] and not record['rawError']
        assert record['checkpointProof'] and record['policyBefore']==record['policyAfter'] and record['policyAfter']
        assert not record['clientExit'] and not record['spawnSeconds'] and not record['armed']
        assert not re.search(r'P121_LOCAL_IDENTITY name=|LOCAL_TERRA_SPAWN_PACKET_PASS',log)
        assert len([l for l in log.splitlines() if 'IMMUTABLE_BASE_V1_RUNTIME_OPEN ' in l and 'world='+proof.WORLD+' ' in l])==1
        assert all(g['seed']==999 for g in json.loads((root/'worlds/world/config.json').read_text())['generators'].values())
        record['persistenceProof']=proof.persisted_proof(record,physical)
        assert (e/'pregen-status.json').is_file()
        record['pass']=True
    finally:
        (e/'pregen-result.json').write_text(json.dumps(record,indent=2))
    return record['pass']
