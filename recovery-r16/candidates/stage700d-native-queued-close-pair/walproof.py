"""Read actual stopped native WAL v4; never substitute trigger or log digests."""
import hashlib,re,struct,io
SH=r'[a-f0-9]{64}'
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
TABLE=[]
for i in range(256):
    c=i
    for _ in range(8):c=(c>>1)^(0x82f63b78 if c&1 else 0)
    TABLE.append(c)
def crc(data):
    c=0xffffffff
    for byte in data:c=TABLE[(c^byte)&255]^(c>>8)
    return c^0xffffffff
def parse_wal(f):
    acks={};frames=0
    while h:=f.read(8):
        assert len(h)==8,'partial frame header'
        magic,size=struct.unpack('>II',h);assert magic==0x50584a31 and size>=14,'wrong frame magic/length'
        data=f.read(size);tail=f.read(4);assert len(data)==size and len(tail)==4,'truncated frame'
        assert crc(data)==struct.unpack('>I',tail)[0],'CRC32C mismatch'
        ver,k,seq=struct.unpack_from('>BBq',data);frames+=1
        assert ver==4 and seq==frames,'wrong WAL format/sequence'
        if k!=4:continue
        worldlen=struct.unpack_from('>i',data,10)[0];assert worldlen>=0,'negative world key length'
        pos=14+worldlen;x,z,n=struct.unpack_from('>iii',data,pos)
        assert n>0 and pos+12+n==len(data),'wrong ACK payload length'
        digest=data[pos+12:].decode();assert re.fullmatch(SH,digest),'invalid native ACK digest'
        coord=f'{x},{z}';assert coord not in acks or acks[coord]==digest,'conflicting stopped native ACK digest'
        acks[coord]=digest
    return {'acks':acks,'walFrames':frames}
def read_wal(path):
    assert path.is_file() and not path.is_symlink(),'missing actual stopped WAL file'
    with path.open('rb') as f:return parse_wal(f)
def read_raw(text):
    raw={}
    for x,z,n,digest in re.findall(r'DURABLE_PREPHYSICS_PROJECTION_PASS ChunkPos\[x=(-?\d+), z=(-?\d+)\] cells=(\d+) sha256=([a-f0-9]{64})',text):
        coord=f'{x},{z}';row=[int(n),digest];assert coord not in raw or raw[coord]==row,'conflicting actual native raw proof'
        raw[coord]=row
    return raw
def selftest():
    # Basic in-memory parser contract only. This is not native evidence.
    assert crc(b'123456789')==0xe3069283
    def frame(seq,digest):
        world=b'world|20261228|dimension=0'
        payload=struct.pack('>BBqi',4,4,seq,len(world))+world+struct.pack('>iii',7,-5,len(digest))+digest
        return struct.pack('>II',0x50584a31,len(payload))+payload+struct.pack('>I',crc(payload))
    a=frame(1,b'a'*64);b=frame(2,b'a'*64)
    assert parse_wal(io.BytesIO(a+b))=={'acks':{'7,-5':'a'*64},'walFrames':2}
    for bad in (a[:-1],a[:-1]+bytes([a[-1]^1]),frame(2,b'a'*64),a+frame(2,b'b'*64)):
        try:parse_wal(io.BytesIO(bad))
        except (AssertionError,struct.error):pass
        else:raise AssertionError('unsafe parser acceptance')
    print('P121_STAGE700D_PARSER_CONTRACT only synthetic parser tests pass; no native ACK evidence')
if __name__=='__main__':selftest()
