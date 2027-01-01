#!/usr/bin/env python3
"""Reconstruct only the exact Stage680 TerraGenerator from its three reviewed patch sets."""
from pathlib import Path
import hashlib,re,sys
root=Path(sys.argv[1]);out=Path(sys.argv[2])
name='PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java'
s=(root/name).read_bytes().decode()
for path in ('recovery-r16/candidates/stage285-adaptive-reach/adaptive64-128.patch','recovery-r16/candidates/stage286-shipwreck-height/shipwreck-target-local.patch','recovery-r16/candidates/stage291-sparse-runtime/sparse-closure.patch'):
    parts=[x for x in re.split(r'(?m)^--- ',(root/path).read_bytes().decode()) if x.startswith('a/'+name+'\n')]
    assert len(parts)==1,path
    lines=parts[0].splitlines(keepends=True)
    hunks=[]; cur=None
    for line in lines[2:]:
        if line.startswith('@@'):
            m=re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',line)
            assert m,line
            cur=[int(m[1]),int(m[2] or 1),int(m[3]),int(m[4] or 1),[],[]];hunks.append(cur)
        elif line.startswith((' ','-','+')):
            assert cur is not None
            if line[0] in (' ','-'):cur[4].append(line[1:])
            if line[0] in (' ','+'):cur[5].append(line[1:])
        elif line.startswith('\\ No newline'):raise AssertionError(line)
    for oldLine,oldCount,newLine,newCount,old,new in hunks:
        assert len(old)==oldCount and len(new)==newCount,(path,oldLine)
        old=''.join(old);new=''.join(new)
        assert s.count(old)==1,(path,oldLine)
        s=s.replace(old,new)
raw=s.encode()
assert hashlib.sha256(raw).hexdigest()=='16837cdb4d292dc4a61d56fb76f7ec62851a55797072f263204b47c3cd7c7baa'
out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw)
print('P121_STAGE688_STAGE680_SOURCE_PIN',hashlib.sha256(raw).hexdigest())
