#!/usr/bin/env python3
"""Stage773 bounded raw prearm trace plus physical WAL recheck; no cross-endpoint ID."""
import collections,ctypes,gzip,hashlib,json,pathlib,re,struct,sys
def req(v,why):
    if not v:raise AssertionError(why)
def physical_wal(p,d,crc):
    """Physical stopped bytes replay, independent hardware Castagnoli CRC."""
    meta=d.get('stage743WalArchive')
    req(meta is not None and not d.get('stage743WalArchiveError'),'stopped WAL missing')
    q=p/'stage743-stopped-wal.gz'
    req(q.is_file() and q.stat().st_size==meta['gzipSize'],'exact compressed archive size')
    with q.open('rb') as f:req(hashlib.file_digest(f,'sha256').hexdigest()==meta['gzipSha256'],'exact compressed archive digest')
    raw=hashlib.sha256();n=0;seq=0;acks={};worlds=set();kinds=collections.Counter()
    with gzip.open(q,'rb') as f:
        def take(size):
            nonlocal n
            data=f.read(size);n+=len(data);raw.update(data);req(n<=134217728,'bounded stopped WAL');return data
        while hd:=take(8):
            req(len(hd)==8,'partial frame header')
            magic,size=struct.unpack('!II',hd);req(magic==0x50584a31 and 14<=size<=134217720,'frame header')
            data=take(size);tail=take(4);req(len(data)==size and len(tail)==4,'truncated frame')
            req(crc(data,len(data))==int.from_bytes(tail,'big'),'independent hardware CRC mismatch')
            seq+=1;req(data[0]==4 and int.from_bytes(data[2:10],'big',signed=True)==seq,'WAL version/order')
            kind=data[1];kinds[kind]+=1
            if kind!=4:continue
            wlen=int.from_bytes(data[10:14],'big',signed=True);req(0<=wlen<=len(data)-26,'ACK world length')
            worlds.add(data[14:14+wlen].decode('utf-8'));x,z,ln=struct.unpack_from('!iii',data,14+wlen);digest=data[26+wlen:].decode('ascii')
            req(ln==len(digest)==64 and re.fullmatch('[a-f0-9]{64}',digest),'ACK digest')
            k=f'{x},{z}';req(k not in acks or acks[k]==digest,'conflicting ACK');acks[k]=digest
    req(n==meta['rawSize'] and raw.hexdigest()==meta['rawSha256'],'exact decompressed WAL SHA/length')
    req(seq==d['walFrames'] and acks==d['acks'] and ((acks and len(worlds)==1) or (not acks and not worlds and d['state']=='CLIENT_FAILED' and not d['armed'] and not d['raw'])),'independent single-world ACK/frame map')
    return {'rawSha256':raw.hexdigest(),'gzipSha256':meta['gzipSha256'],'rawBytes':n,'frames':seq,'types':dict(kinds),
        'ackCount':len(acks),'ackMapSha256':hashlib.sha256(json.dumps(acks,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'ackWorlds':sorted(worlds)}


SERVER=re.compile(r'^P121_STAGE771_SERVER id=([12]) nano=(-?\d+) stage=(HANDLE|ADMISSION|CHAIN|CLIENT|LOGIN|FAIL) detail=([A-Z0-9_]{1,100}) mapping=unknown$')
CLIENT=re.compile(r'^P121_STAGE771_CLIENT fixture=(R16Fixture[AB]) nano=(-?\d+) stage=(SETTINGS_REQUEST|NETWORK_SETTINGS|LOGIN|PLAY_STATUS|PIPELINE_EXCEPTION|CHANNEL_INACTIVE|DISCONNECT_CALLBACK|CLIENT_FINALLY|CONNECT) detail=([A-Z0-9_]{1,100}) mapping=unknown$')
ANSI=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
ERRORS={'ASSERTION','LINKAGE','SECURITY','ARGUMENT','STATE','OTHER'}
def rows(path,kind,fixture=None):
    raw=ANSI.sub('',path.read_text(errors='replace')).splitlines();pat=SERVER if kind=='SERVER' else CLIENT;out=[]
    for i,line in enumerate(raw,1):
        if line.startswith('P121_STAGE771_'):
            m=pat.fullmatch(line);req(m,'wrong or malformed native marker: '+kind)
            a,t,stage,detail=m.groups();req(fixture is None or fixture==a,'wrong fixture ID')
            if kind=='SERVER':
                allowed={'HANDLE':{'ENTRY'},'ADMISSION':{'ADMITTED','REFUSED','QUEUED','UNKNOWN'},'CHAIN':ERRORS|{'WORK_START','WORK_DONE','CALLBACK_CONNECTED','CALLBACK_GONE','ERROR_CALLBACK_CONNECTED','ERROR_CALLBACK_GONE','EXECUTOR_ACCEPT','EXECUTOR_REJECT'},'CLIENT':ERRORS|{'WORK_START','WORK_DONE','CALLBACK_CONNECTED','CALLBACK_GONE','ERROR_CALLBACK_CONNECTED','ERROR_CALLBACK_GONE','EXECUTOR_ACCEPT','EXECUTOR_REJECT'},'LOGIN':{'SUCCESS_SEND'}}
            else:
                allowed={'SETTINGS_REQUEST':{'QUEUED_ORIGINAL_CALL_RETURNED'},'NETWORK_SETTINGS':{'RECEIVED'},'LOGIN':{'QUEUED_ORIGINAL_CALL_RETURNED'},'PIPELINE_EXCEPTION':ERRORS,'CHANNEL_INACTIVE':{'OBSERVED'},'DISCONNECT_CALLBACK':{'CLOSED','OTHER'},'CLIENT_FINALLY':{'OWN_CLOSE'},'CONNECT':{'FUTURE_SUCCESS'}}
            req(stage not in allowed or detail in allowed[stage],'unexpected exact stage/detail')
            out.append({'id':a,'nano':int(t),'stage':stage,'detail':detail,'line':i,'mapping':'unknown'})
        req('P121_STAGE763_PROFILE_' not in line,'owner profiler active unexpectedly')
    req(len(out)<=64,'native row cap exceeded')
    return raw,out
def check_arm(p,label,crc):
    d=json.loads((p/'result.json').read_text());on=label.startswith('on')
    req(d['stage773ConfiguredFlags']=={'stage771PrearmTrace':on,'ownerPhaseProfile':False,'verifyMirror':True,'behaviorChanged':False},'fixture flags')
    req(d['stage767ConfiguredFlags']=={'ownerPhaseProfile':False,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False},'owner profile off')
    req(d['localFixtureCoreSha']==__import__('os').environ['PNX_STAGE767_FIXTURE_CORE_SHA'] and d['adapterSha']==__import__('os').environ['PNX_STAGE712_ADAPTER_SHA'] and d['stage767MetricsSHA']==__import__('os').environ['PNX_STAGE767_METRICS_SHA'],'same exact candidate artifact/metrics/adapter')
    req(d['seed']==20261228 and d['arm']==label.split('-')[0] and d['cold']==label.endswith('-cold') and d['cloudPathMarkerBound'] and d['localLoopbackOnly'] and d['nativeCgroupAttached'] and d['cpus']==[0,1,2],'exact native context')
    req(set(d['names'])=={'R16FixtureA','R16FixtureB'},'two actual fixture identities')
    req(d['serverExit']==0 and not d.get('durableError') and not d.get('rawError') and not d.get('walError') and (p/'driver-exit.txt').read_text().strip()=='0','clean stopped actual evidence required')
    # Both traces are intentionally independent; no time association across processes.
    _,server=rows(p/'server.log','SERVER')
    client={};witness=[]
    for name in sorted(d['names']):
        raw,r=rows(p/(name+'.log'),'CLIENT',name);client[name]=r
        if d['state']=='CLIENT_FAILED' and not d['armed'] and d['clientExit'].get(name) not in (0,-9,None) and 'LOCAL_PLAY_STATUS LOGIN_SUCCESS' not in raw:
            # Closed alone is the old known observation, not a new cause.
            cutoff=next((x['line'] for x in r if x['stage'] in {'DISCONNECT_CALLBACK','CLIENT_FINALLY'}),10**9)
            x=[x for x in r if x['stage']=='PIPELINE_EXCEPTION' and x['line']<cutoff]
            if x:witness.append({'kind':'client-prelogin-pipeline-exception','fixture':name,'events':x,'mapping':'unknown'})
    if d['state']=='CLIENT_FAILED' and not d['armed']:
        for ident in {'1','2'}:
            rr=[x for x in server if x['id']==ident]
            cutoff=next((x['line'] for x in rr if x['stage']=='LOGIN' and x['detail']=='SUCCESS_SEND'),10**9)
            x=[x for x in rr if x['line']<cutoff and (x['stage']=='FAIL' or (x['stage'] in {'CHAIN','CLIENT'} and x['detail'] in ERRORS|{'CALLBACK_GONE','ERROR_CALLBACK_GONE','EXECUTOR_REJECT'}))]
            if x:witness.append({'kind':'server-prelogin-failure-stage','id':ident,'events':x,'mapping':'unknown'})
    req(on or (not server and not any(client.values())),'OFF native marker present')
    w=physical_wal(p,d,crc)
    return {'nativeState':d['state'],'actualArmed':d['armed'],'serverTraceCount':len(server),'clientTraceCounts':{n:len(r) for n,r in client.items()},'server':server,'client':client,'actualFailureWitness':witness,'physicalWAL':w,'mapping':'unknown','strictGateNotWaived':True}
def selftest():
    assert SERVER.fullmatch('P121_STAGE771_SERVER id=1 nano=-3 stage=CHAIN detail=WORK_START mapping=unknown')
    assert CLIENT.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureA nano=1 stage=PIPELINE_EXCEPTION detail=ARGUMENT mapping=unknown')
    assert not SERVER.fullmatch('P121_STAGE771_SERVER id=3 nano=1 stage=CHAIN detail=WORK_START mapping=unknown')
    assert not CLIENT.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureZ nano=1 stage=PIPELINE_EXCEPTION detail=ARGUMENT mapping=unknown')
    assert not SERVER.fullmatch('P121_STAGE771_SERVER id=1 nano=1 stage=CHAIN detail=raw-secret mapping=unknown')
    assert not CLIENT.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureA nano=1 stage=PIPELINE_EXCEPTION detail=ARGUMENT mapping=matched')
    print('P121_STAGE773_PARSER_CONTRACT valid=2 negative=4')
def main():
    if sys.argv[1]=='--self-test':selftest();return
    base=pathlib.Path(sys.argv[1]);lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()));crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC')
    arms={};issues=[]
    for mode in ('off','off-cold','on','on-cold'):
        try:arms[mode]=check_arm(base/mode,mode,crc)
        except Exception as e:arms[mode]={'error':type(e).__name__+': '+str(e)};issues.append(mode+': '+arms[mode]['error'])
    # An expected failed-fresh refusal of cold cannot satisfy strict native acceptance. It is not a trace cause.
    on=[a for m,a in arms.items() if m.startswith('on') and 'actualFailureWitness' in a]
    witness=[{**w,'arm':m} for m,a in arms.items() if m.startswith('on') for w in a.get('actualFailureWitness',[])]
    # Missing OFF cold or raw error cannot validate contrast. Missing ON cold after witnessed failed fresh is retained red.
    missingColdAfterFail=(arms.get('on',{}).get('nativeState')=='CLIENT_FAILED' and 'error' in arms.get('on-cold',{}))
    coreIssues=[x for x in issues if not (missingColdAfterFail and x.startswith('on-cold: FileNotFoundError:'))]
    positive=bool(witness) and not coreIssues and all(not arms[m].get('serverTraceCount',0) and not any(arms[m].get('clientTraceCounts',{}).values()) for m in ['off','off-cold'])
    report={'arms':arms,'issues':issues,'actualSpecificFailureEvent':positive,'actualFailureWitness':witness,'crossEndpointMapping':'unknown','diagnosticOnly':True,'strictPass':int((base/'strict-stage773-exit.txt').read_text())==0,'productionAcceptance':False,'selected':False}
    (base/'stage773-prearm-witness.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE773_PREARM_RESULT',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k not in ('server','client')} for m,a in arms.items()}},sort_keys=True))
    req(positive,'no newly distinct actual prearm failure event with valid contrast; inconclusive')
if __name__=='__main__':main()
