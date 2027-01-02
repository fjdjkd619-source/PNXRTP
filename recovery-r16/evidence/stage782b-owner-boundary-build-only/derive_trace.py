#!/usr/bin/env python3
"""Correct only the experiment flag binding; all actual event/identity/clean-motion checks unchanged."""
import hashlib,pathlib,sys
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
R=[
  [
    "ok=ok and d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}",
    "ok=ok and d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'verifyMirror':True,'behaviorChanged':False} and d['stage782ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'heartbeatProbe':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}"
  ],
  [
    "stage776-prearm-trace.json",
    "stage782b-prearm-trace.json"
  ],
  [
    "P121_STAGE776_PREARM_TRACE",
    "P121_STAGE782B_PREARM_TRACE"
  ]
]
src,out=map(pathlib.Path,sys.argv[1:]);original=src.read_text();assert H(original)=='4f6a7791bff5f9d34bb297c480bf988499f6b1151934826a2f0dc1b55fdf4135'
s=original
for a,b in R:
 assert s.count(a)==1,a;s=s.replace(a,b,1)
inverse=s
for a,b in reversed(R):
 assert inverse.count(b)==1,b;inverse=inverse.replace(b,a,1)
assert inverse==original
with out.open('x') as f:f.write(s)
print('P121_STAGE782B_TRACE_SOURCE exactInverse=true source='+H(s)+' nativeRun=false')
