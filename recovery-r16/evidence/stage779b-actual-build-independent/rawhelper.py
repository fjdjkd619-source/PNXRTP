#!/usr/bin/env python3
import importlib.util,sys,pathlib,zipfile,io,json,hashlib
parser=pathlib.Path("recovery-r16/evidence/stage773b-independent-raw-bytecode-proof/rawcomp.py")
# Exact prior raw method parser; compare actual compiled bytes, not source.
assert hashlib.sha256(parser.read_bytes()).hexdigest()=='cfb6acc32dc93ec9f488ae8e414053b6beed3a4aaf161de837a5a2ca9b10cea1'
spec=importlib.util.spec_from_file_location('rawexact',parser);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
oldraw=pathlib.Path(sys.argv[1]).read_bytes();newraw=pathlib.Path(sys.argv[2]).read_bytes()
assert m.h(oldraw)=='42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e' and m.h(newraw)=='c71984495f4f34253d1bcfb2858c163ba4988067cd4ad8bf6612e7eb72513f48'
p='classes/org/powernukkitx/terra/crosschunk/finalize/'
with zipfile.ZipFile(io.BytesIO(oldraw)) as a,zipfile.ZipFile(io.BytesIO(newraw)) as b:
 x=m.CF(a.read(p+'OwnerPersistence779.class'));y=m.CF(b.read(p+'OwnerPersistence779.class'))
 assert x.methods.keys()==y.methods.keys()
 same=[];changed=[]
 for k in sorted(x.methods):
  l=m.method(x,k,x.methods[k])[0];r=m.method(y,k,y.methods[k])[0]
  (same if l==r else changed).append(k[0]+k[1])
 assert len(changed)==1 and changed[0].startswith('scheduled(')
 assert all(a.read(p+'OwnerPersistence779$'+n+'.class')==b.read(p+'OwnerPersistence779$'+n+'.class') for n in ('State','Sample'))
 print(json.dumps({'sameMethods':same,'changed':changed,'nestedByteExact':True,'nativeRun':False},indent=2))
