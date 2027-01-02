#!/usr/bin/env python3
"""Stage796 independent stopped authority verifier: v2 checkpoint + v4 WAL tail.
Only read already stopped disposable fixture authority. No game/DB writes."""
import collections, ctypes, gzip, hashlib, io, json, math, os, pathlib, re, shutil, struct, zlib
import proof

WORLD=proof.WORLD
NAME='3dc527de56b0b5c2f3e7925c5edd5de85fdf79ff931a36ce64f256ed2be90c84.pnxterra.wal'
MAX_LOGICAL=2*1024**3
MAX_CHECKPOINT=256*1024**2
MAX_WAL=8*1024**3
MAX_FRAME=64*1024**2
MAX_EVENTS=5_000_000
ORIGINAL=1111490560
FIXED=64*1024**2
TAIL_ARCHIVE='stage743-stopped-wal.gz'
CHECK_ARCHIVE='stage796-stopped-checkpoint.gz'
POLICY='stopped-native.generation-policy'
MARKER_ARCHIVE='stage796-stopped-compaction-marker.gz'

def maphash(m):
    return hashlib.sha256(json.dumps(m,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def filehash(p):
    with pathlib.Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def sha(data):return hashlib.sha256(data).hexdigest()

def readn(f,n):
    b=f.read(n)
    assert len(b)==n,(len(b),n)
    return b

def crc_fn(hardware=None):
    if hardware is not None:
        lib=ctypes.CDLL(str(pathlib.Path(hardware).resolve()))
        func=lib.crc32c
        func.argtypes=[ctypes.c_char_p,ctypes.c_size_t];func.restype=ctypes.c_uint32
        assert func(b'123456789',9)==0xe3069283 and func(b'',0)==0
        return lambda b:func(b,len(b))
    def crc(data):
        c=0xffffffff
        for b in data:
            c^=b
            for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
        return c^0xffffffff
    return crc

class Reader:
    """Bounded sequential logical reader, no whole checkpoint materialization."""
    def __init__(self,chunks):
        self.chunks=iter(chunks);self.buf=b'';self.i=0;self.n=0
    def fill(self):
        if self.i<len(self.buf):return True
        self.i=0
        for b in self.chunks:
            if b:self.buf=b;return True
        self.buf=b'';return False
    def take(self,n):
        assert 0<=n<=MAX_FRAME
        if n==0:return b''
        self.n+=n
        assert self.fill(),'logical stream truncated'
        end=self.i+n
        if end<=len(self.buf):
            b=self.buf[self.i:end];self.i=end;return b
        chunks=[];left=n
        while left:
            assert self.fill(),'logical stream truncated'
            k=min(left,len(self.buf)-self.i)
            chunks.append(self.buf[self.i:self.i+k]);self.i+=k;left-=k
        return b''.join(chunks)
    def unpack(self,fmt):
        return struct.unpack(fmt,self.take(struct.calcsize(fmt)))
    def count(self,maxn):
        n,=self.unpack('>i');assert 0<=n<=maxn;return n
    def data(self,maxn,empty=False):
        n,=self.unpack('>i')
        assert (0 if empty else 1)<=n<=maxn
        return self.take(n)
    def string(self,maxn=1048576):
        return self.data(maxn,True).decode('utf-8','strict')
    def end(self):
        assert not self.fill(),'unexpected trailing logical bytes'

class History:
    def __init__(self):
        self.seq=0;self.kinds=collections.Counter();self.ids={n:set() for n in range(1,5)}
        self.acks={};self.logical=hashlib.sha256();self.logical_bytes=0
        self.max_event=0
    def add_logical(self,data):
        self.logical.update(data);self.logical_bytes+=len(data)
    def event(self,r):
        start=r.n
        t,s=r.unpack('>Bq');assert t in self.ids and s==self.seq+1 and s<=2**63-1,(t,s,self.seq)
        self.seq=s;self.kinds[str(t)]+=1
        assert self.seq<=MAX_EVENTS
        world=r.string(256);assert world==WORLD
        if t==1:
            seed,x,z=r.unpack('>qii');feature,structure=r.string(),r.string()
            ox,oy,oz,rot,ordinal=r.unpack('>iiiiq')
            assert seed==999 and feature.strip() and structure.strip() and 0<=rot<=3 and ordinal>=0
            assert all('\x1f' not in a for a in (world,feature,structure))
            identity=hashlib.sha256('\x1f'.join(map(str,(world,seed,x,z,feature,structure,ox,oy,oz,rot,ordinal))).encode()).digest()
            writes=r.count(2_000_000)
            for _ in range(writes):
                b=r.take(13);assert b[-1] in (0,1)
                r.data(65536)
            bes=r.count(65536);seen=set()
            for _ in range(bes):
                pos=r.unpack('>iii');assert pos not in seen;seen.add(pos)
                name=r.string();assert name.strip() and len(name.encode('utf-16-le'))<=512
                r.data(1048576)
            physics=r.count(2_000_000)
            for low in range(0,physics,8192):
                b=r.take(13*min(8192,physics-low));assert all(v in (0,1) for v in b[12::13])
            entities=r.count(65536);seen=set()
            for _ in range(entities):
                ident=r.take(16);assert ident not in seen;seen.add(ident)
                name=r.string();assert len(name)<=256 and re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_./-]+',name)
                pos=r.unpack('>dddff')
                assert all(math.isfinite(v) for v in pos) and all(-2**31<=v<=2**31-1 for v in pos[:3])
                r.data(1048576,True)
            assert writes+bes+physics+entities>0
        else:
            x,z=r.unpack('>ii');identity=(world,x,z)
            if t==4:
                digest=r.string()
                assert re.fullmatch(r'[a-f0-9]{64}',digest)
                c=proof.key(x,z);assert c not in self.acks
                self.acks[c]=digest
        assert identity not in self.ids[t],('duplicate logical identity',t,s)
        self.ids[t].add(identity)
        size=r.n-start;assert 0<size<=MAX_FRAME
        self.max_event=max(self.max_event,size)
        return t,s

def checkpoint(f,hist):
    """Native v2 only (canonical compressed immutable path); verify published SHA.
    Canonical history has no gaps/dedup and includes all prior ordered events."""
    assert hist.seq==0
    header=readn(f,12);magic,version,size=struct.unpack('>III',header)
    assert magic==0x50584350 and version==2 and 0<size<=MAX_CHECKPOINT
    publish=hashlib.sha256(header);physical=hashlib.sha256(header)
    logical=hashlib.sha256();produced=0;dec=zlib.decompressobj()
    def chunks():
        nonlocal produced
        left=size
        def account(out):
            nonlocal produced
            if out:
                previous=produced;produced+=len(out)
                assert produced<=MAX_LOGICAL
                event_bytes=out[max(0,12-previous):]
                logical.update(event_bytes);hist.add_logical(event_bytes)
            return out
        while left:
            b=readn(f,min(left,65536));left-=len(b);publish.update(b);physical.update(b)
            while b:
                old=len(b);out=dec.decompress(b,65536);b=dec.unconsumed_tail
                assert not dec.unused_data and (len(b)<old or out)
                if out:yield account(out)
        assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
        rem=dec.flush(65536)
        if rem:yield account(rem)
        expected=readn(f,32);assert publish.digest()==expected and not f.read(1)
        physical.update(expected)
    r=Reader(chunks());watermark,count=r.unpack('>qi')
    assert 0<watermark==count<=MAX_EVENTS
    for _ in range(count):hist.event(r)
    r.end();assert hist.seq==watermark and r.n==produced
    return {'version':version,'watermark':watermark,'events':count,'bytes':size+44,
            'sha256':physical.hexdigest(),'logicalBytes':produced-12,'logicalSHA256':logical.hexdigest(),
            'maximumLogicalEventBytes':hist.max_event}

def wal_tail(f,hist,crc):
    """Original physical v4 CRC and exact complete logical event; starts after checkpoint."""
    digest=hashlib.sha256();frames=0;total=0;first=hist.seq+1
    while head:=f.read(8):
        assert len(head)==8
        magic,n=struct.unpack('>II',head)
        assert magic==0x50584a31 and 14<=n<=MAX_FRAME
        data=readn(f,n);tr=readn(f,4)
        assert crc(data)==struct.unpack('>I',tr)[0] and data[0]==4
        digest.update(head);digest.update(data);digest.update(tr)
        x=Reader((data[1:],));hist.event(x);x.end()
        hist.add_logical(data[1:])
        total+=12+n;frames+=1;assert total<=MAX_WAL
    assert hist.seq==first+frames-1
    return {'bytes':total,'sha256':digest.hexdigest(),'frames':frames,
            'firstSequence':first if frames else None,'lastSequence':hist.seq if frames else None}

def authority(checkpoint_file,tail_file,hardware=None):
    hist=History();cp=checkpoint(checkpoint_file,hist) if checkpoint_file is not None else None
    tail=wal_tail(tail_file,hist,crc_fn(hardware))
    assert hist.seq>0 and hist.seq==sum(hist.kinds.values()) and len(hist.acks)==hist.kinds.get('4',0)
    manifest={'checkpoint':cp,'tail':tail}
    return {'sha256':maphash(manifest),'bytes':tail['bytes']+(cp['bytes'] if cp else 0),
            'frames':hist.seq,'kinds':dict(hist.kinds),'acks':hist.acks,
            'checkpoint':cp,'tail':tail,'logicalBytes':hist.logical_bytes,
            'logicalSHA256':hist.logical.hexdigest(),'maximumLogicalEventBytes':hist.max_event,
            'uniqueLogicalIdentities':{str(k):len(v) for k,v in hist.ids.items()}}

def archive_file(p,out,limit):
    assert p.is_file() and not p.is_symlink() and p.stat().st_size<=limit
    size=p.stat().st_size;before=filehash(p)
    with p.open('rb') as f,out.open('xb') as z:
        with gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0,compresslevel=1) as g:shutil.copyfileobj(f,g,1024*1024)
        assert f.tell()==size
    assert p.stat().st_size==size and filehash(p)==before
    return {'rawSize':size,'rawSha256':before,'gzipSize':out.stat().st_size,'gzipSha256':filehash(out)}

def capture(root,e,pregen,arm):
    """Write forensic archives first even if verification subsequently fails."""
    journal=root/'plugins/PNX-Terra/journal'
    assert journal.is_dir() and not journal.is_symlink()
    wals=list(journal.rglob('*.wal'))
    assert len(wals)==1 and wals[0].name==NAME
    p=wals[0]
    cp=p.with_name(NAME+'.checkpoint');marker=p.with_name(NAME+'.compact');policy=p.with_name(NAME+'.generation-policy')
    assert policy.is_file() and not policy.is_symlink()
    tail_meta=archive_file(p,e/TAIL_ARCHIVE,MAX_WAL)
    cp_meta=archive_file(cp,e/CHECK_ARCHIVE,MAX_CHECKPOINT+44) if cp.exists() or cp.is_symlink() else None
    marker_meta=archive_file(marker,e/MARKER_ARCHIVE,64) if marker.exists() or marker.is_symlink() else None
    shutil.copyfile(policy,e/POLICY)
    meta={'tail':tail_meta,'checkpoint':cp_meta,'marker':marker_meta,'policySHA256':filehash(policy)}
    (e/'stage796-authority-archives.json').write_text(json.dumps(meta,indent=2))
    assert marker_meta is None,'unresolved compaction marker; authority is not accepted'
    result=replay_archives(e,os.environ['PNX_SAVED_CRC'])
    return result,tail_meta

def replay_archives(e,hardware):
    meta=json.loads((e/'stage796-authority-archives.json').read_text())
    assert meta['marker'] is None and not (e/MARKER_ARCHIVE).exists()
    assert filehash(e/POLICY)==meta['policySHA256']
    def archived(name,m):
        p=e/name
        assert p.is_file() and not p.is_symlink() and p.stat().st_size==m['gzipSize']
        assert filehash(p)==m['gzipSha256']
        return gzip.open(p,'rb')
    with archived(TAIL_ARCHIVE,meta['tail']) as tail:
        if meta['checkpoint'] is not None:
            with archived(CHECK_ARCHIVE,meta['checkpoint']) as cp:result=authority(cp,tail,hardware)
        else:
            assert not (e/CHECK_ARCHIVE).exists()
            result=authority(None,tail,hardware)
    for k in ('tail','checkpoint'):
        row=meta[k]
        if row is not None:
            assert result[k]['sha256']==row['rawSha256'] and result[k]['bytes']==row['rawSize']
    result['policySHA256']=meta['policySHA256']
    return result

def compactions(log):
    """Pair actual candidate admission and original canonical publish, in log order."""
    rows=[];pending=None
    for line in log.splitlines():
        if 'P121_STAGE794_CANONICAL_ADMITTED' in line:
            m=re.search(r'P121_STAGE794_CANONICAL_ADMITTED events=([\d,]+) maximum=([\d,]+) heapBytes=([\d,]+)',line);assert m,line
            assert pending is None
            event,maxn,heap=(int(v.replace(',','')) for v in m.groups())
            assert 0<maxn<=MAX_FRAME and event>=450000
            assert heap==min(ORIGINAL,FIXED+64*maxn),(event,maxn,heap)
            pending={'events':event,'maximum':maxn,'reservedBytes':heap,'admittedLine':line}
        if 'Canonical ordered history checkpoint published without external sort at watermark' in line:
            m=re.search(r'watermark ([\d,]+)',line);assert m and pending is not None,line
            water=int(m[1].replace(',',''))
            assert water==pending['events'] and water>=(rows[-1]['watermark']+450000 if rows else 450000)
            pending.update(watermark=water,publishedLine=line)
            def second(l):
                m=re.search(r'(?:^|\s)(\d{2}):(\d{2}):(\d{2})(?:\s|$)',l)
                return sum(v*k for v,k in zip(map(int,m.groups()),(3600,60,1))) if m else None
            first,last=second(pending['admittedLine']),second(line)
            pending['approximateLogElapsedSeconds']=None if first is None or last is None else (last-first)%86400
            rows.append(pending);pending=None
    assert pending is None,'admitted compaction never published'
    assert 'P121_STAGE794_LEGACY_ADMITTED' not in log
    assert not any(s in log for s in ('Process-wide journal heap admission denied','Automatic journal compaction is paused','Terra population failed'))
    return rows

def verify_policy(e,record,prior):
    p=(e/POLICY).read_bytes();assert sha(p)==record['policyBefore']==record['policyAfter']
    lines=p.decode('ascii').splitlines();old=prior['policyLines']
    assert len(lines)==len(old)==7 and lines[:6]==old[:6]
    assert all(re.fullmatch('[a-f0-9]{64}',v) for v in lines[2:])
    pins=record.get('pins',record.get('savedAreaPins'))
    expected=sha(('immutable-base-v1\0'+pins['engine/powernukkitx.jar']+'\0'+pins['plugins/PNX-Terra-1.0.0.jar']).encode())
    assert lines[-1]==expected
    return {'policySHA256':sha(p),'unchangedWorldPackAddonsConfig':True,'actualCandidateEngineIdentity':expected,
            'priorEngineIdentity':old[-1]}

def verify_prior(record,physical,prior):
    a=physical['acks'];r=record['raw']
    assert len(prior['acks'])==len(prior['raw'])==1405
    assert prior['acks'].keys()==prior['raw'].keys()
    assert all(a.get(k)==v for k,v in prior['acks'].items())
    assert all(r.get(k)==v for k,v in prior['raw'].items())
    return {'exactCommonPriorRawAck':1405,'rawMapSHA256':prior['rawMapSHA256'],'ackMapSHA256':prior['ackMapSHA256']}

def verify_snapshot(e,physical,record):
    p=e/'stopped-world-inputs.json';assert filehash(p)==record['checkpointProof']['stoppedStateSha256']
    snap=json.loads(p.read_text());prefix='plugins/PNX-Terra/journal/'
    def match(n,row):
        found=[v for k,v in snap.items() if k.startswith(prefix) and pathlib.PurePosixPath(k).name==n]
        assert len(found)==1 and found[0]==row,(n,found,row)
    match(NAME,{'kind':'file','size':physical['tail']['bytes'],'sha256':physical['tail']['sha256']})
    if physical['checkpoint']:
        x=physical['checkpoint'];match(NAME+'.checkpoint',{'kind':'file','size':x['bytes'],'sha256':x['sha256']})
    match(NAME+'.generation-policy',{'kind':'file','size':(e/POLICY).stat().st_size,'sha256':physical['policySHA256']})
    assert not any(k.startswith(prefix) and pathlib.PurePosixPath(k).name==NAME+'.compact' for k in snap)

def pregen_checks(e,record,physical,log,raw_log):
    prior=json.loads(pathlib.Path(os.environ['PNX_STAGE796_PRIOR']).read_text())
    pair=compactions(log)
    assert pair and physical['checkpoint'] and physical['checkpoint']['watermark']==pair[-1]['watermark']
    assert physical['checkpoint']['maximumLogicalEventBytes']==pair[-1]['maximum']
    assert any(v['reservedBytes']<ORIGINAL for v in pair)
    assert physical['acks']==record['acks'] and proof.raw(raw_log)==record['raw']
    verify_snapshot(e,physical,record)
    return {'compactions':pair,'prior':verify_prior(record,physical,prior),'policy':verify_policy(e,record,prior),
            'actualCheckpointPlusTail':True,'strictMotionNotYetRun':True}
