#!/usr/bin/env python3
"""Reproduce the exact historical Stage712 ZIP donor from its byte-identical class overlay.

Only the two new source overlay entry DOS timestamp pairs are reconstituted;
the old workflow used ZipFile.writestr(str,...), which writes current time.
No world, policy, content, or class bytes are edited. Exact known whole historical
SHA is required, not just class hashes, or this build remains red.
"""
import datetime
import hashlib
import io
import itertools
import json
import pathlib
import struct
import sys
import zipfile

EXPECTED = '71ced499faa95736c24f6a2b294101da31c0e41f55bc3932aa06ac1c66308b2f'
PREFIX = 'org/powernukkitx/terra/crosschunk/bounds/SparseVerifyMirror712'
NAMES = (PREFIX+'$Entry.class', PREFIX+'.class')
PINNED = {NAMES[0]:'59fc8cedc7b3d7f8b322fce9259a9ce9d3778af7c55d1c807cb1117056215ee3',
          NAMES[1]:'bb3a80abd886a7e90a5ad50bfc94e9cf7aa5654151c1388d9bdf146b89091fc1'}
def sha(b): return hashlib.sha256(b).hexdigest()
def dos(dt):
    return struct.pack('<HH',(dt.hour<<11)|(dt.minute<<5)|(dt.second//2),
                       ((dt.year-1980)<<9)|(dt.month<<5)|dt.day)

def main(inp,out,proof):
    src=pathlib.Path(inp).read_bytes()
    with zipfile.ZipFile(io.BytesIO(src)) as z:
        assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
        assert all(sha(z.read(n))==v for n,v in PINNED.items())
        offsets={}
        pos=z.start_dir
        for ent in z.infolist():
            assert src[pos:pos+4]==b'PK\x01\x02'
            n,x,c=struct.unpack_from('<HHH',src,pos+28)
            assert src[pos+46:pos+46+n].decode('utf-8')==ent.filename
            if ent.filename in PINNED:
                loc=ent.header_offset
                assert src[loc:loc+4]==b'PK\x03\x04'
                assert src[loc+10:loc+14]==src[pos+12:pos+16]
                offsets[ent.filename]=(loc+10,pos+12)
            pos+=46+n+x+c
        assert set(offsets)==set(NAMES)
    # Exact actual job log: method overlay step began16:22:24.075 and
    # P121_STAGE712_ADAPTER_OVERLAY printed16:22:32.288 UTC.
    # Include adjoining whole DOS timestamp values, no unbounded hash search.
    stamps=[(dt.isoformat(),dos(dt)) for sec in range(24,36,2)
            for dt in [datetime.datetime(2027,1,2,16,22,sec,tzinfo=datetime.timezone.utc)]]
    matches=[];b=bytearray(src)
    for stamps2 in itertools.product(stamps,repeat=2):
        for name,(_,encoded) in zip(NAMES,stamps2):
            for pos in offsets[name]: b[pos:pos+4]=encoded
        if sha(b)==EXPECTED:matches.append((stamps2,bytes(b)))
    assert len(matches)==1,('exact old donor not reproduced',len(matches),sha(src))
    stamps2,target=matches[0]
    with zipfile.ZipFile(io.BytesIO(src)) as a,zipfile.ZipFile(io.BytesIO(target)) as b:
        assert b.testzip() is None and a.namelist()==b.namelist()
        assert all(a.read(n)==b.read(n) for n in a.namelist())
        assert all(a.getinfo(n).date_time==b.getinfo(n).date_time for n in a.namelist() if n not in PINNED)
    restore=bytearray(target)
    allowed=set()
    for offsets2 in offsets.values():
        for pos in offsets2:
            restore[pos:pos+4]=src[pos:pos+4];allowed.update(range(pos,pos+4))
    assert bytes(restore)==src and all(i in allowed for i,(l,r) in enumerate(zip(src,target)) if l!=r)
    result={'currentSparseSHA':sha(src),'exactHistoricalSparseSHA':sha(target),'timestampNames':dict(zip(NAMES,[v[0] for v in stamps2])),
            'localAndCentralOnly':True,'exactAllMembers':True,'rawInverse':True}
    out=pathlib.Path(out);proof=pathlib.Path(proof);assert not out.exists() and not proof.exists()
    out.write_bytes(target);proof.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:])
