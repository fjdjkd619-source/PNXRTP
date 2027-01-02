#!/usr/bin/env python3
"""Stage saved-area design: no runner or host actions; independent evidence gates."""
import collections, hashlib, json, math, pathlib, re, struct

RADIUS=512
R=RADIUS//16
WORLD='world|999|dimension=0'
NAMES=('R16FixtureA','R16FixtureB')
DISK=frozenset((x,z) for x in range(-R,R+1) for z in range(-R,R+1) if x*x+z*z<=R*R)
VIEW=frozenset((x,z) for x in range(-12,13) for z in range(-12,13)
    if max(0,abs(x)-6)**2+max(0,abs(z)-6)**2 < (6.5+1.7320508)**2)
HALO=frozenset((x+dx,z+dz) for x,z in VIEW for dx in range(-3,4) for dz in range(-3,4))
assert (len(DISK),len(VIEW),len(HALO))==(3209,621,957)
SAFE=frozenset((x,z) for x,z in DISK if all((x+dx,z+dz) in DISK for dx,dz in HALO))
def coord(x,z): return math.floor(float(x)/16),math.floor(float(z)/16)
def key(x,z): return f'{x},{z}'
def sha(p):
    with pathlib.Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def wal(p, hardware=None):
    """Physical CRC32C, version, sequence and world identity; exact ACK map."""
    crc_table=[]
    for i in range(256):
        c=i
        for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
        crc_table.append(c)
    def crc(data):
        c=0xffffffff
        for b in data:c=crc_table[(c^b)&255]^(c>>8)
        return c^0xffffffff
    if hardware:
        import ctypes
        c_lib=ctypes.CDLL(str(pathlib.Path(hardware).resolve()))
        c_lib.crc32c.argtypes=[ctypes.c_char_p,ctypes.c_size_t];c_lib.crc32c.restype=ctypes.c_uint32
        assert c_lib.crc32c(b'123456789',9)==crc(b'123456789')==0xe3069283
        crc=lambda data:c_lib.crc32c(data,len(data))
    frames=0; acks={}; kinds=collections.Counter()
    with pathlib.Path(p).open('rb') as f:
        while h:=f.read(8):
            assert len(h)==8
            magic,n=struct.unpack('>II',h)
            assert magic==0x50584a31 and 14<=n<=256*1024*1024
            d=f.read(n);t=f.read(4)
            assert len(d)==n and len(t)==4 and crc(d)==struct.unpack('>I',t)[0]
            ver,k,seq=struct.unpack_from('>BBq',d);frames+=1
            assert ver==4 and seq==frames
            kinds[k]+=1
            if k!=4:continue
            wlen=struct.unpack_from('>i',d,10)[0]
            assert wlen>0 and 14+wlen+12<=len(d)
            assert d[14:14+wlen].decode()==WORLD
            x,z,l=struct.unpack_from('>iii',d,14+wlen)
            start=26+wlen
            assert l==64 and start+l==len(d)
            digest=d[start:].decode();assert re.fullmatch('[a-f0-9]{64}',digest)
            c=key(x,z);assert c not in acks or acks[c]==digest
            acks[c]=digest
    return {'sha256':sha(p),'bytes':pathlib.Path(p).stat().st_size,'frames':frames,'kinds':dict(kinds),'acks':acks}
def raw(log):
    out={}
    for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',log):
        k=key(int(x),int(z));row=[int(n),digest];assert row[0]>=0
        assert k not in out or out[k]==row;out[k]=row
    return out
def persisted_proof(pregen,physical):
    expected={key(*c) for c in DISK}
    a=physical['acks'];r=pregen['raw']
    assert expected<=a.keys() and expected<=r.keys()
    assert a==pregen['acks'] and physical['frames']==pregen['walFrames']
    assert a.keys()==r.keys() and any(v[0]>0 for v in r.values())
    # Raw prephysics projection and ACK digest are distinct contracts, not assumed equal.
    return {'diskTargets':len(expected),'rawExtra':sorted(r.keys()-expected),'ackExtra':sorted(a.keys()-expected),
            'walSha256':physical['sha256'],'safeCenters':len(SAFE)}
def playback_boundary(serverlog,clientlogs,before_acks):
    """Actual observed coordinates only; never infer that unseen ticks stayed inside."""
    received={};positions={};missing=[];outside=[];unparsed=[]
    for n in NAMES:
        received[n]=[];positions[n]=[]
        for line in clientlogs[n].splitlines():
            if 'LOCAL_RECEIVED_COORD ' in line:
                m=re.search(r'LOCAL_RECEIVED_COORD (-?\d+) (-?\d+) bytes=(\d+) atNanos=(\d+)',line)
                if not m:unparsed.append((n,line));continue
                x,z,b,t=map(int,m.groups());assert b>0
                received[n].append((x,z,t))
                if key(x,z) not in before_acks:missing.append((n,x,z))
            if 'LOCAL_SERVER_POSITION ' in line:
                m=re.search(r'LOCAL_SERVER_POSITION x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) mode=\S+',line)
                if not m:unparsed.append((n,line));continue
                c=coord(m[1],m[3]);positions[n].append(c)
                if c not in SAFE:outside.append((n,'client-correction',*c))
        for line in serverlog.splitlines():
            if 'P121_SURVIVAL_STATE name='+n+' ' in line:
                m=re.search(r'P121_SURVIVAL_STATE name='+n+r' x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) ',line)
                if not m:unparsed.append((n,line));continue
                c=coord(m[1],m[3]);positions[n].append(c)
                if c not in SAFE:outside.append((n,'server-state',*c))
    return {'receivedCounts':{n:len(v) for n,v in received.items()},
            'positionCounts':{n:len(v) for n,v in positions.items()},
            'allObservedCentersInConservativeEnvelope':not outside and not unparsed and all(positions.values()),
            'allReceivedPreviouslyAcknowledged':not missing and not unparsed and all(received.values()),
            'outside':outside,'receivedWithoutPriorAck':missing,'unparsed':unparsed,
            'coverageLimit':'observed position samples and actual received coordinates; no continuous path claim'}
def play_persistence(before,after,play_log,known_raw):
    prior=before['acks'];later=after['acks'];observed=raw(play_log)
    extras=sorted(later.keys()-prior.keys())
    changed=sorted(k for k in prior if later.get(k)!=prior[k])
    new_raw=sorted(k for k in observed if k not in known_raw)
    raw_changed=sorted(k for k,v in observed.items() if k in known_raw and known_raw[k]!=v)
    markers=collections.Counter()
    for line in play_log.splitlines():
        # Marker existence is supplementary; no marker alone proves a new native generation.
        for marker in ('terra_populate','Cross-chunk target persisted','DURABLE_PREPHYSICS_PROJECTION_PASS','Permanent chunk generation failure'):
            if marker in line:markers[marker]+=1
    return {'newAcks':extras,'changedPriorAcks':changed,'newRaw':new_raw,'changedPriorRaw':raw_changed,
            'walByteIdentical':before['sha256']==after['sha256'],
            'walFrameDelta':after['frames']-before['frames'],'generationMarkers':dict(markers),
            'savedOnlyEvidencePass':not (extras or changed or new_raw or raw_changed or observed or markers)
                and before['sha256']==after['sha256']}
if __name__=='__main__':
    assert len(SAFE)>0
    assert (13,0) in SAFE and (14,0) not in SAFE
    assert (12,11) in VIEW and (13,0) not in VIEW
    assert all((x+dx,z+dz) in DISK for x,z in SAFE for dx,dz in HALO)
    print(json.dumps({'disk':len(DISK),'view':len(VIEW),'halo':len(HALO),'safeCenters':len(SAFE),
                      'safeAxis':max(x for x,z in SAFE if z==0)}))
