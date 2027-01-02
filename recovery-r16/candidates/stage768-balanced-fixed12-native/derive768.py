#!/usr/bin/env python3
"""Stage768 exact fixture-only runner delta; no core/adapter/probe change."""
import ast,hashlib,json,re
from pathlib import Path
src=Path('build765-derived/run.py')
assert src.is_file() and not src.is_symlink()
raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='403e828246aa83f68c2b58496f0029387bff856afd7791a80de94ab1b27bfe60'
s=raw.decode();history=[]
replacements=json.loads("[[\"import argparse,gzip,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time\",\"import argparse,gzip,hashlib,json,os,re,shutil,signal,struct,subprocess,sys,time\\nfrom stage768_host import host_snapshot\"],[\"def __init__(self,path):\\n        self.path=path;self.offset=0;self.left=b'';self.native=False;self.armed=False;self.done=False;self.error=None\",\"def __init__(self,path,cg,cpus):\\n        self.path=path;self.offset=0;self.left=b'';self.native=False;self.armed=False;self.done=False;self.error=None\\n        self.cg=cg;self.cpus=cpus;self.boundaries={}\"],[\"            if 'Done (' in s:self.native=True\",\"            m=re.fullmatch(r'P121_STAGE765_PROBE PHASE_WINDOW phase=(fresh|cold) boundary=(start|end) wallMs=(\\\\d+)',s)\\n            if m:\\n                assert m[2] not in self.boundaries\\n                self.boundaries[m[2]]={'phase':m[1],'markerMs':int(m[3]),**host_snapshot(self.cg,self.cpus)}\\n            if 'Done (' in s:self.native=True\"],[\"'-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Djava.awt.headless=true',\",\"'-XX:+UseG1GC','-XX:ActiveProcessorCount=3','-Xlog:gc=info','-Djava.awt.headless=true',\"],[\"watch=Watch(path)\",\"watch=Watch(path,cg,cpus)\"],[\"            status['wallSeconds']=round(time.monotonic()-start,3)\",\"            status['hostBoundaries']=watch.boundaries\\n            status['wallSeconds']=round(time.monotonic()-start,3)\"],[\"TRACE=a.trace\",\"TRACE=a.trace\\n    assert TRACE=='false','timed Stage768 requires candidate trace OFF'\"]]")
for a,b in replacements:
    assert s.count(a)==1,a
    pos=s.index(a);s=s[:pos]+b+s[pos+len(a):];history.append((pos,a,b))
inv=s
for pos,a,b in reversed(history):
    assert inv[pos:pos+len(b)]==b
    inv=inv[:pos]+a+inv[pos+len(b):]
assert inv.encode()==raw
out=s.encode();ast.parse(s)
assert len(out)==17984 and hashlib.sha256(out).hexdigest()=='2bdd50f159d4593db0e164394ce10b4e5ab12a26a460e4216d04f66cf11cb6a2'
dest=Path('build765-derived/run768.py')
with dest.open('xb') as f:f.write(out)
print('P121_STAGE768_EXACT_RUNNER_INVERSE_PASS original Stage765 probe and analyzer unchanged; trace OFF enforced; common GC log and bounded host snapshots only')
