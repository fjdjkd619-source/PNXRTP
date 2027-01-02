#!/usr/bin/env python3
"""Stage782B exact Stage778B metrics helper source derivation; request versus actual activation witness."""
import hashlib,json,pathlib,sys
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
src,pinsFile,out=map(pathlib.Path,sys.argv[1:]);original=src.read_text();pins=json.loads(pinsFile.read_text())
assert H(original)=='194ad61adcad777603e51dfd9455cc323a59ae1e3a6baf80e08a1751774e80d1'
assert set(pins)=={'stage778/HeartbeatProbe.class','stage778/HeartbeatProbe$Session.class'}
assert all(len(h)==64 and all(c in '0123456789abcdef' for c in h) for h in pins.values())
R=[
 ('a6c1de33c758b6b5829e95b255ba5f90aa569ce6173f6260dcc1cebace372c08',pins['stage778/HeartbeatProbe.class']),
 ('259c2bfc7f72a7ee02269209753b48adc46fc709e915a0f9c3067b4616b444c5',pins['stage778/HeartbeatProbe$Session.class']),
 ('private boolean done,heartbeatArmed;','private boolean done,heartbeatArmed,heartbeatActivationReported;'),
 ('        long[][] rows=HeartbeatProbe.snapshot();',
 '''        long[] activation=HeartbeatProbe.activationWitness();
        if(activation.length!=4||activation[0]!=2||activation[3]!=0||activation[2]<activation[1])return false;
        if(!heartbeatActivationReported){
            heartbeatActivationReported=true;
            System.out.println("P121_STAGE782B_HEARTBEAT_ARM requestTick="+activation[1]+" actualTick="+activation[2]+" priorOwnerSamples="+activation[3]+" ordinalStart=0 stride=32 expected=32 owner=shared-primary");
        }
        long[][] rows=HeartbeatProbe.snapshot();'''),
 ('if(r.length!=10||r[9]!=heartbeatRows*32L||r[1]<0',
 'if(r.length!=10||r[9]!=heartbeatRows*32L||(heartbeatRows==0&&r[0]!=activation[2])||r[1]<0'),
 ('System.out.println("P121_STAGE778_HEARTBEAT_ARM ordinalStart=0 stride=32 expected=32 owner=shared-primary");',
 'System.out.println("P121_STAGE782B_HEARTBEAT_REQUEST serverTick="+tick+" ordinalStart=0 stride=32 expected=32 owner=shared-primary");')
]
s=original
for a,b in R:
 assert s.count(a)==1,a;s=s.replace(a,b,1)
inverse=s
for a,b in reversed(R):
 assert inverse.count(b)==1,b;inverse=inverse.replace(b,a,1)
assert inverse==original
with out.open('x') as f:f.write(s)
print('P121_STAGE782B_METRICS_SOURCE exactInverse=true source='+H(s)+' nativeRun=false')
