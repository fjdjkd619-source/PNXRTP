"""Only exact baseline and independently transformed pinned donor sources. No overlapping edits."""
from pathlib import Path
import hashlib,difflib,sys
base,rle,memo,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=[p.read_bytes() for p in (base,rle,memo)]
assert list(map(sha,raw))==['16837cdb4d292dc4a61d56fb76f7ec62851a55797072f263204b47c3cd7c7baa','3addfd802b502ff798924d468f42b41da5e15f8024d81ee5b8848097a0fb17d2','f11c9055789204557a6e4b477f81d946ea913ee3ac97c0094b183c9a52f66de3']
a=raw[0].decode().splitlines(keepends=True)
def edits(donor):
    b=donor.decode().splitlines(keepends=True)
    return [(i,j,b[k:l]) for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if tag!='equal']
x,y=edits(raw[1]),edits(raw[2])
assert [(i,j) for i,j,_ in x]==[(776,776),(798,798),(805,805)]
assert [(i,j) for i,j,_ in y]==[(68,68),(149,149),(581,581),(612,613),(632,633),(804,805)]
assert not set((i,j) for i,j,_ in x)&set((i,j) for i,j,_ in y)
def apply(hunks):
    at=0;result=[]
    for i,j,h in sorted(hunks,key=lambda v:(v[0],v[1])):
        assert i>=at,('overlapping donor source hunks',i,j,at)
        result+=a[at:i]+h;at=j
    return ''.join(result+a[at:]).encode()
assert apply(x)==raw[1] and apply(y)==raw[2]
combined=apply(x+y)
assert sha(combined)=='4ca1b9d386bd2629f0185fd5cc0665ce6a58ba6d3f977c7279aa30b0b21e93eb'
out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(combined)
print('P121_STAGE699_EXACT_SOURCE_DISJOINT',sha(combined),'RLE',[(i,j) for i,j,_ in x],'COLUMN',[(i,j) for i,j,_ in y])
