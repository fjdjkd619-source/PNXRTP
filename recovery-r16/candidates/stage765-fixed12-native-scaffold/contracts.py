#!/usr/bin/env python3
# Pure in-memory verifier contracts, no filesystem writes or native launch.
from stage765_verify import verify_wal,verify_raw
import gzip,hashlib,struct
from types import SimpleNamespace
import io
class Fake:
    def __init__(self,dir=None,content=None,name='root',symlink=False):
        self.dir=dir;self.content=content;self.name=name;self.sym=symlink
    @property
    def suffix(self):return '.'+self.name.rsplit('.',1)[-1] if '.' in self.name else ''
    def is_file(self):return self.content is not None
    def is_dir(self):return self.dir is not None
    def is_symlink(self):return self.sym
    def stat(self):return SimpleNamespace(st_size=len(self.content))
    def open(self,mode):assert mode=='rb';return io.BytesIO(self.content)
    def read_bytes(self):return self.content
    def iterdir(self):return iter(self.dir.values())
    def __truediv__(self,key):return self.dir[key]
def fake_file(name,b):return Fake(content=b,name=name)
def rejected(f,why):
    try:f()
    except (AssertionError,ValueError,KeyError,OSError):return
    raise AssertionError('malformed passed: '+why)
def control_crc(data):
    c=0xffffffff
    for b in data:
        c^=b
        for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
    return c^0xffffffff
coords={(x,z) for x in range(4,8) for z in range(11,14)}; world=b'world|999|dimension=0'; wal=[];acks={}
for seq,(x,z) in enumerate(sorted(coords),1):
    h=hashlib.sha256(f'{x},{z}'.encode()).hexdigest();acks[f'{x},{z}']=h
    data=struct.pack('!BBqi',4,4,seq,len(world))+world+struct.pack('!iii',x,z,64)+h.encode()
    wal.append(struct.pack('!II',0x50584a31,len(data))+data+struct.pack('!I',control_crc(data)))
raw=b''.join(wal);gz=gzip.compress(raw,mtime=0); meta={'gzipSize':len(gz),'gzipSha256':hashlib.sha256(gz).hexdigest(),'rawSize':len(raw),'rawSha256':hashlib.sha256(raw).hexdigest(),'frames':len(coords),'totalAcks':len(coords),'allAcks':acks,'fixedAcks':acks}
# gzip.open receives a file-like object, make fake archive stream mimic pathlib for test below.
class Archive(io.BytesIO):
    def is_file(self):return True
    def is_symlink(self):return False
    def stat(self):return SimpleNamespace(st_size=len(self.getvalue()))
    def open(self,mode):return io.BytesIO(self.getvalue())
a=Archive(gz);assert verify_wal(a,meta,999)['allAcks']==acks
bad=bytearray(raw);bad[30]^=1; bad=bytes(bad);gbad=gzip.compress(bad,mtime=0);mbad=dict(meta,rawSha256=hashlib.sha256(bad).hexdigest(),gzipSha256=hashlib.sha256(gbad).hexdigest(),gzipSize=len(gbad))
rejected(lambda:verify_wal(Archive(gbad),mbad,999),'CRC')
rejected(lambda:verify_wal(Archive(gz),dict(meta,frames=11),999),'frame count')
rejected(lambda:verify_wal(Archive(gz),dict(meta,rawSha256='0'*64),999),'raw SHA')
rejected(lambda:verify_wal(Archive(gz),meta,20261228),'world')
def H(i,n):return struct.pack('!ii',i,n)
proof={};directories={}
for x,z in coords:
    key=f'{x}_{z}'; keys={}
    m=hashlib.sha256()
    for y in range(-4,20):
        data=b'actual bytes' if y==-4 else None;name=f'section_{y}'+('.absent' if data is None else '.bin')
        keys[name]=fake_file(name,data or b'');m.update(H(y,-1 if data is None else len(data)))
        if data is not None:m.update(data)
    row={'raw':m.hexdigest(),'sections':1}
    for k,d in [('biome',b'actual biome'),('blockEntities',b''),('extra',None)]:
        name=k+('.absent' if d is None else '.bin');keys[name]=fake_file(name,d or b'');row[k]=hashlib.sha256(H(0,-1 if d is None else len(d))+(d or b'')).hexdigest()
    proof[str((x,z))]=row;directories[key]=Fake(dir=keys,name=key)
root=Fake(dir=directories);assert len(verify_raw(root,proof,coords))==12
d=directories['4_11'].dir;v=d.pop('section_-3.absent')
rejected(lambda:verify_raw(root,proof,coords),'missing key');d['section_-3.absent']=v
v.content=b'bad';rejected(lambda:verify_raw(root,proof,coords),'false absent');v.content=b''
d['section_-4.bin'].content=b'wrong'
rejected(lambda:verify_raw(root,proof,coords),'changed raw bytes');d['section_-4.bin'].content=b'actual bytes'
d['extra.absent'].sym=True;rejected(lambda:verify_raw(root,proof,coords),'symlink')
print('P121_STAGE765_VERIFIER_CONTRACT physical=12 ACK negative=4 raw=12 coords negative=4')
