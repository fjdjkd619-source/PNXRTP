#!/usr/bin/env python3
"""Exact Stage782 heartbeat parser adaptation: request versus actual ordinal-zero owner, no coverage/strict relaxation."""
import hashlib,pathlib,sys
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
R=[
  [
    "ARM='P121_STAGE778_HEARTBEAT_ARM ordinalStart=0 stride=32 expected=32 owner=shared-primary'",
    "REQUEST=re.compile(r'^P121_STAGE782B_HEARTBEAT_REQUEST serverTick=(-?\\d+) ordinalStart=0 stride=32 expected=32 owner=shared-primary$')\nARM=re.compile(r'^P121_STAGE782B_HEARTBEAT_ARM requestTick=(-?\\d+) actualTick=(-?\\d+) priorOwnerSamples=0 ordinalStart=0 stride=32 expected=32 owner=shared-primary$')"
  ],
  [
    " marks=[];rows=[];arms=[];covers=[]\n for i,s in enumerate(lines,1):\n  if not s.startswith('P121_STAGE778_HEARTBEAT_'):continue\n  marks.append(i)\n  if s==ARM:arms.append(i)\n  elif s==COVER:covers.append(i)",
    " marks=[];rows=[];requests=[];arms=[];covers=[]\n for i,s in enumerate(lines,1):\n  if not s.startswith(('P121_STAGE778_HEARTBEAT_','P121_STAGE782B_HEARTBEAT_')):continue\n  marks.append(i)\n  if q:=REQUEST.fullmatch(s):requests.append({'line':i,'tick':int(q[1])})\n  elif q:=ARM.fullmatch(s):arms.append({'line':i,'requestTick':int(q[1]),'actualTick':int(q[2])})\n  elif s==COVER:covers.append(i)"
  ],
  [
    " need(len(arms)==len(covers)==1 and len(rows)==32,'exact positive arm/coverage/32 samples')\n need(arms[0]<rows[0]['line']<rows[-1]['line']<covers[0],'heartbeat marker order')\n need(owner['readyCount']==1 and len(owner['arm'])==1 and owner['arm'][0]['line']<arms[0],'same actual shared owner profiler armed first')\n windows=owner['profileRows'];need(windows and arms[0]<windows[0]['line'],'owner phase windows present after arm')",
    " need(len(requests)==len(arms)==len(covers)==1 and len(rows)==32,'exact positive request/actual arm/coverage/32 samples')\n request=requests[0];activation=arms[0]\n need(request['line']<activation['line']<rows[0]['line']<rows[-1]['line']<covers[0],'heartbeat marker order')\n need(owner['readyCount']==1 and len(owner['arm'])==1 and owner['arm'][0]['line']<request['line'],'same actual shared owner profiler armed first')\n need(owner['arm'][0]['serverTick']==request['tick']==activation['requestTick'],'exact original profiler/request tick')\n windows=owner['profileRows'];need(windows and request['line']<windows[0]['line']<activation['line'],'actual activation transport after first native profile window')\n first=windows[0]\n need(not any(s.startswith('P121_TICK_SAMPLE ') for s in lines[first['line']:activation['line']-1]),'actual activation emitted in first coarse callback')\n need(first['firstServerTick']==request['tick'] and first['firstServerTick']<=activation['actualTick']<first['endServerTick'] and rows[0]['tick']==activation['actualTick'],'ordinal zero actual first owner tick, no rebucketing')"
  ],
  [
    "return {'exact32ActualOrdinals':True,'actualOwnerSamples':cum,",
    "return {'exact32ActualOrdinals':True,'actualOwnerActivation':activation,'actualOwnerRequest':request,'actualOwnerSamples':cum,"
  ],
  [
    " lines=['P121_STAGE763_PROFILE_READY','P121_STAGE763_PROFILE_ARM',ARM];windows=[]",
    " lines=['P121_STAGE763_PROFILE_READY','P121_STAGE763_PROFILE_ARM','P121_STAGE782B_HEARTBEAT_REQUEST serverTick=0 ordinalStart=0 stride=32 expected=32 owner=shared-primary'];windows=[]"
  ],
  [
    "'sharedPhase':PHASES[i>=25]};windows.append(w)\n  while",
    "'sharedPhase':PHASES[i>=25]};windows.append(w)\n  if i==0:lines.append('P121_STAGE782B_HEARTBEAT_ARM requestTick=0 actualTick=0 priorOwnerSamples=0 ordinalStart=0 stride=32 expected=32 owner=shared-primary')\n  while"
  ],
  [
    "owner={'readyCount':1,'arm':[{'line':2}],'profileRows':windows}",
    "owner={'readyCount':1,'arm':[{'line':2,'serverTick':0}],'profileRows':windows}"
  ],
  [
    "[s.replace('cpuNs=-1','cpuNs=1') for s in lines]):",
    "[s.replace('cpuNs=-1','cpuNs=1') for s in lines],[s.replace('requestTick=0','requestTick=1') for s in lines],[s.replace('actualTick=0','actualTick=1') for s in lines],[s.replace('priorOwnerSamples=0','priorOwnerSamples=1') for s in lines]):"
  ],
  [
    "P121_STAGE782_HEARTBEAT_PARSER_CONTRACT valid=3 negative=7",
    "P121_STAGE782B_HEARTBEAT_PARSER_CONTRACT valid=3 negative=10"
  ],
  [
    "stage776-prearm-trace.json",
    "stage782b-prearm-trace.json"
  ],
  [
    "stage782-heartbeat-witness.json",
    "stage782b-heartbeat-witness.json"
  ],
  [
    "P121_STAGE782_HEARTBEAT_RESULT",
    "P121_STAGE782B_HEARTBEAT_RESULT"
  ]
]
src,out=map(pathlib.Path,sys.argv[1:]);original=src.read_text();assert H(original)=='f611d8f75d560c833c920e9c9edf1dd95de73d6a088bc16a285837542174f531'
s=original
for a,b in R:
 assert s.count(a)==1,a;s=s.replace(a,b,1)
inverse=s
for a,b in reversed(R):
 assert inverse.count(b)==1,b;inverse=inverse.replace(b,a,1)
assert inverse==original
with out.open('x') as f:f.write(s)
print('P121_STAGE782B_HEARTBEAT_SOURCE exactInverse=true source='+H(s)+' nativeRun=false')
