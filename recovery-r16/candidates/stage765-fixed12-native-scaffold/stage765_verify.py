#!/usr/bin/env python3
"""Read-only replay of physical stopped fixture WAL and exact checksummed LevelDB value captures.
Does not read or modify worlds. Captures already read by native probe after fixed12 timing.
"""
import collections,gzip,hashlib,re,struct

CAP=134217728
VALUE_CAP=16777216

def require(ok,why):
    if not ok: raise AssertionError(why)
def digest_file(p):
    require(p.is_file() and not p.is_symlink(),'regular evidence file')
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def crc_table():
    # Normal polynomial bit-order table then reverse byte/word; independent shape from driver.
    table=[]
    for i in range(256):
        c=i<<24
        for _ in range(8):c=((c<<1)^(0x1edc6f41 if c&0x80000000 else 0))&0xffffffff
        table.append(c)
    reverse8=bytes(int(f'{i:08b}'[::-1],2) for i in range(256))
    def crc(data):
        c=0xffffffff
        for v in data:c=((c<<8)&0xffffffff)^table[(c>>24)^reverse8[v]]
        return int(f'{c^0xffffffff:032b}'[::-1],2)
    require(crc(b'123456789')==0xe3069283 and crc(b'')==0,'independent CRC32C self test')
    return crc

def verify_wal(p,meta,seed):
    require(p.is_file() and not p.is_symlink() and p.stat().st_size==meta['gzipSize'],'physical archive exact regular size')
    require(0<meta['rawSize']<=CAP and 0<meta['gzipSize']<=CAP+1048576,'physical archive cap')
    require(digest_file(p)==meta['gzipSha256'],'physical gzip SHA')
    crc=crc_table();raw=hashlib.sha256();size=0;seq=0;acks={};kinds=collections.Counter()
    with gzip.open(p,'rb') as f:
        def take(n):
            nonlocal size
            require(0<=n<=CAP and size+n<=CAP+8,'physical frame cap')
            data=f.read(n);size+=len(data);raw.update(data)
            require(size<=CAP,'physical decompressed cap')
            return data
        while h:=take(8):
            require(len(h)==8,'partial frame header')
            magic,n=struct.unpack('!II',h)
            require(magic==0x50584a31 and 14<=n<=CAP-12,'frame header')
            data=take(n);tail=take(4)
            require(len(data)==n and len(tail)==4,'truncated physical frame')
            require(crc(data)==int.from_bytes(tail,'big'),'independent physical CRC32C')
            seq+=1;version,kind,actual=struct.unpack_from('!BBq',data)
            require(version==4 and kind in (1,2,3,4) and actual==seq,'physical WAL version/sequence/type')
            kinds[kind]+=1
            if kind!=4:continue
            wlen=struct.unpack_from('!i',data,10)[0]
            require(0<=wlen<=len(data)-26,'ACK world length')
            require(data[14:14+wlen].decode()==f'world|{seed}|dimension=0','ACK exact world')
            x,z,dlen=struct.unpack_from('!iii',data,14+wlen);dg=data[26+wlen:].decode()
            require(dlen==64 and re.fullmatch('[a-f0-9]{64}',dg),'ACK digest')
            key=f'{x},{z}';require(key not in acks or acks[key]==dg,'conflicting ACK');acks[key]=dg
    require(size==meta['rawSize'] and raw.hexdigest()==meta['rawSha256'],'physical raw SHA/length')
    require(seq==meta['frames'] and len(acks)==meta['totalAcks'] and acks==meta['allAcks'],'exact physical frame/ACK map')
    require(all(acks.get(k)==v for k,v in meta['fixedAcks'].items()) and len(meta['fixedAcks'])==12,'fixed physical ACK map')
    return {'frames':seq,'types':dict(kinds),'rawSize':size,'rawSha256':raw.hexdigest(),'allAcks':acks}

def verify_raw(root,proof,coords):
    require(root.is_dir() and not root.is_symlink() and len(coords)==12,'exact raw capture root/coordinates')
    require({p.name for p in root.iterdir()}=={f'{x}_{z}' for x,z in coords},'raw capture fixed coordinates')
    out={};total=0
    expected=[f'section_{y}' for y in range(-4,20)]+['biome','blockEntities','extra']
    def hdr(index,n):return struct.pack('!ii',index,n)
    for x,z in sorted(coords):
        d=root/f'{x}_{z}';require(d.is_dir() and not d.is_symlink(),'exact coordinate directory')
        entries={p.name for p in d.iterdir()};require(len(entries)==len(expected),'exact captured key count')
        values={}
        for key in expected:
            poss={key+'.bin',key+'.absent'}&entries
            require(len(poss)==1,'missing or duplicate key '+key)
            p=d/next(iter(poss));require(p.is_file() and not p.is_symlink() and p.stat().st_size<=VALUE_CAP,'bounded raw file')
            value=p.read_bytes()
            if p.suffix=='.absent':require(not value,'invalid absent capture');value=None
            else:total+=len(value)
            require(total<=CAP,'raw capture phase cap')
            values[key]=value
        m=hashlib.sha256();count=0
        record={}
        for y in range(-4,20):
            value=values[f'section_{y}'];m.update(hdr(y,-1 if value is None else len(value)))
            if value is not None:count+=1;m.update(value)
        actual=proof[str((x,z))]
        require(count==actual['sections'] and count>0 and m.hexdigest()==actual['raw'],'actual section hash/absence/count')
        require(values['biome'] is not None and len(values['biome'])>0,'actual biome required')
        for key in ('biome','blockEntities','extra'):
            value=values[key];m=hashlib.sha256(hdr(0,-1 if value is None else len(value)))
            if value is not None:m.update(value)
            require(m.hexdigest()==actual[key],'actual '+key+' hash')
        for key,value in values.items():
            record[key]={'len':-1 if value is None else len(value),'sha256':None if value is None else hashlib.sha256(value).hexdigest()}
        out[str((x,z))]=record
    return out
