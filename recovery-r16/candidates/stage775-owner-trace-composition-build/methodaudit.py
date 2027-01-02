#!/usr/bin/env python3
"""Exact raw CP/control-flow/handler/stackmap comparison using verified Stage773b independent parser."""
import importlib.util,json,pathlib,sys,zipfile
parser,old,new,proof=map(pathlib.Path,sys.argv[1:])
spec=importlib.util.spec_from_file_location('rawexact',parser);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
p='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as b:
 x=m.CF(a.read(p));y=m.CF(b.read(p))
changed=[];same=[]
for k in sorted(set(x.methods)|set(y.methods)):
 l=m.method(x,k,x.methods[k])[0] if k in x.methods else None
 r=m.method(y,k,y.methods[k])[0] if k in y.methods else None
 if l==r:same.append(k[0]+k[1])
 else:
  assert k[0] in {'create','validLayout','validTraceImage'},k
  changed.append(k[0]+k[1])
assert {v.split('(')[0] for v in changed}=={'create','validLayout','validTraceImage'}
assert all(any(v.startswith(n+'(') for v in same) for n in ['observe','sameOwner','eligible','arm','validWindow','refuse','close','marker','digest','regular','availableForContract'])
report={'sameMethods':same,'guardChangedMethods':changed,'unchangedOwnerObservationAndWindowSemantics':True,'actualWrongOwnerRuntimeTested':False,'nativeRun':False}
proof.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print('P121_STAGE775_RAW_METHOD_PROOF',json.dumps(report,sort_keys=True))
