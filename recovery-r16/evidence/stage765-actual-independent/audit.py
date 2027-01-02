#!/usr/bin/env python3
"""Independent Stage765 archive audit, no writes. Input two downloaded ZIP files."""
import collections,ctypes,ctypes.util,gzip,hashlib,io,json,re,struct,sys,zipfile
def sha(x):return hashlib.sha256(x).hexdigest()
def pairs(s):return dict(re.findall(r'(\w+)=([^\s]+)',s))
lib=ctypes.CDLL(ctypes.util.find_library('absl_crc32c'))
crc=lib._ZN4absl7debian713ComputeCrc32cENS0_11string_viewE
crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
assert crc(b'123456789',9)==0xe3069283 and crc(b'',0)==0
PINS={'20261228':'c98559c8a1184bfd0b91599f524147b3ade4b4397a2db8946fef6059d537915c','999':'03c1d08bf39d1a60435609491ca83f24d8263ef860372c994b19c85059f415b4'}
coords={(x,z) for x in range(4,8) for z in range(11,14)}
keys=[f'section_{y}' for y in range(-4,20)]+['biome','blockEntities','extra']
def framed(y,val):
    return struct.pack('>ii',y,-1 if val is None else len(val))+(b'' if val is None else val)
def audit(b):
    z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
    proof=json.loads(z.read('pair-evidence/stage765-paired-proof.json'))
    results={};states={};projections={}
    for arm in ('off','on'):
        pre=f'pair-evidence/{arm}/'
        d=json.loads(z.read(pre+'driver.json'));seed=str(d['seed']);assert sha(b)==PINS[seed]
        assert d['arm']==arm and d['trace']=='true' and d['cgroup']=={'memory.max':'6442450944','memory.swap.max':'0','cpu.max':'300000 100000'}
        assert d['cpuAffinity']==[0,1,2] and not d['failed']
        assert d['core']=='fc031af29818ca5f8e73592765f7073a99c9a02abddb9922fa08f3e99e08eee4' and d['adapter']=='5e2cf27740396f3d9b7ef477b2fd9fcf6214153215eabe3410b5b98d610646bb'
        for phase in ('fresh','cold'):
            p=next(x for x in d['phases'] if x['phase']==phase)
            a=proof['arms'][arm][phase]
            assert p['success'] and p['exit']==0 and p['graceful'] and p['actualJavaMembership']['cpus']==[0,1,2]
            log=z.read(pre+phase+'-server.log').decode()
            rawproof={};ready={};request={};window={};trace=[];projection={}
            for line in log.splitlines():
                line=re.sub(r'\x1b\[[0-9;]*m','',line)
                if line.startswith('P121_STAGE765_PROBE '):
                    m=line.split()[1];k=pairs(line)
                    assert k['phase']==phase
                    if m in ('READY','REQUEST','PROOF'):
                        c=(int(k['x']),int(k['z']))
                        target={'READY':ready,'REQUEST':request,'PROOF':rawproof}[m]
                        assert c not in target;target[c]=k
                    elif m=='PHASE_WINDOW':
                        assert k['boundary'] not in window;window[k['boundary']]=int(k['wallMs'])
                elif line.startswith('P121_STAGE764_COORDINATE_LOOKUP '):
                    k=pairs(line);trace.append((int(k['worker']),k['hit'],int(k['wallMs'])))
                elif (m:=re.fullmatch(r'INFO: DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',line)):
                    c=(int(m[1]),int(m[2]));assert c not in projection;projection[c]=(int(m[3]),m[4])
            assert set(ready)==set(request)==set(rawproof)==coords and window['start']<window['end']
            assert all(x['exact']==x['lighting']==x['available']=='true' and x['pending']=='false' for x in ready.values())
            assert all(x['preReady']=='false' for x in request.values())
            if phase=='fresh' and arm=='on':
                assert {(w,h) for w,h,t in trace}=={(w,h) for w in (0,1) for h in ('true','false')} and len(trace)==4
                assert all(window['start']<=t<=window['end'] for w,h,t in trace)
            else:assert not trace
            assert (coords<=set(projection) if phase=='fresh' else not projection)
            if phase=='fresh':projections[arm]={c:projection[c] for c in coords}
            wallet=z.read(pre+phase+'-stopped-wal.gz');physical=gzip.decompress(wallet)
            wal=p['stoppedWal'];assert len(wallet)==wal['gzipSize'] and sha(wallet)==wal['gzipSha256']
            assert len(physical)==wal['rawSize'] and sha(physical)==wal['rawSha256']
            pos=seq=0;counts=collections.Counter();acks={}
            while pos<len(physical):
                magic,n=struct.unpack_from('>II',physical,pos);assert magic==0x50584a31 and n>=14
                data=physical[pos+8:pos+8+n];expected=struct.unpack_from('>I',physical,pos+8+n)[0]
                assert crc(data,len(data))==expected; pos+=12+n;seq+=1
                version,kind,actual=struct.unpack_from('>BBq',data);assert version==4 and kind in (1,2,3,4) and actual==seq;counts[kind]+=1
                if kind==4:
                    length=struct.unpack_from('>i',data,10)[0];assert 0<=length<=len(data)-26 and data[14:14+length].decode()==f'world|{seed}|dimension=0'
                    x,y,dl=struct.unpack_from('>iii',data,14+length);dg=data[26+length:].decode()
                    assert dl==64 and re.fullmatch('[a-f0-9]{64}',dg)
                    assert f'{x},{y}' not in acks or acks[f'{x},{y}']==dg
                    acks[f'{x},{y}']=dg
            assert pos==len(physical) and seq==wal['frames'] and acks==wal['allAcks'] and len(acks)==wal['totalAcks']
            state={};present=absent=body_bytes=0;water=[0,0,0];headers=collections.Counter()
            for c in sorted(coords):
                x,y=c; rr=rawproof[c]; path=pre+phase+f'-raw/{x}_{y}/';values={}
                assert rr['digest']==rr['ack']==acks[f'{x},{y}']
                files=[k for k in z.namelist() if k.startswith(path)];assert len(files)==27
                for k in keys:
                    hits=[f for f in (path+k+'.bin',path+k+'.absent') if f in files];assert len(hits)==1
                    val=z.read(hits[0]);isabs=hits[0].endswith('.absent')
                    if isabs: assert not val;absent+=1;values[k]=None
                    else:present+=1;body_bytes+=len(val);values[k]=val
                    if k.startswith('section_') and not isabs: headers[tuple(val[:2])]+=1
                    rep=a['independentRaw'][str(c)][k];assert rep=={'len':-1 if isabs else len(val),'sha256':None if isabs else sha(val)}
                assert values['biome'] and sum(values[f'section_{i}'] is not None for i in range(-4,20))==int(rr['sections'])
                assert sha(b''.join(framed(i,values[f'section_{i}']) for i in range(-4,20)))==rr['raw']
                for k in keys[-3:]: assert sha(framed(0,values[k]))==rr[k]
                for i,k in enumerate(('water0','water1','waterColumns')):water[i]+=int(rr[k])
                state[c]=(values,{k:rr[k] for k in ('digest','ack','sections','raw','biome','blockEntities','extra','records','water0','water1','waterColumns')})
            assert water[0]>0 and water[1]>0 and water[0]+water[1]==a['waterCoverage']['waterCells'] and water[2]==a['waterCoverage']['waterColumns']
            states[arm,phase]=(state,acks,physical)
            results[f'{arm}/{phase}']={'frames':seq,'types':dict(counts),'rawWalBytes':len(physical),'rawWalSHA':sha(physical),'ackCount':len(acks),'rawPresent':present,'rawAbsent':absent,'rawCapturedBytes':body_bytes,'water0':water[0],'water1':water[1],'waterColumns':water[2],'readyRows':len(ready),'prephysicsRows':len(projection),'trace':trace,'window':window,'sectionHeaderCounts':{str(k):v for k,v in headers.items()}}
    for arm in ('off','on'):
        assert states[arm,'fresh']==states[arm,'cold']
    assert projections['off']==projections['on']
    assert states['off','fresh'][:2]==states['on','fresh'][:2]
    return seed,{'archiveBytes':len(b),'archiveSHA':sha(b),'zipMembers':len(z.namelist()),'phases':results,'sameWorldWalAndMatricesExact':True,'crossArmRawAndAcksExact':True,'fixedPrephysicsExact':True,'crossArmPrephysicsCells':sum(v[0] for v in projections['on'].values())}
if __name__=='__main__':
    out=dict(audit(open(f,'rb').read()) for f in sys.argv[1:])
    assert set(out)==set(PINS)
    print(json.dumps(out,indent=2,sort_keys=True))
