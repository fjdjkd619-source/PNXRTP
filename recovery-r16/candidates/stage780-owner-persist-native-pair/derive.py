#!/usr/bin/env python3
"""Stage780 exact source adaptation; both original owner profile and login trace ON, only guarded persistence flag differs."""
import hashlib,pathlib,shutil,json
R={
  "run": [
    [
      "'-Dpnxterra.stage763.ownerPhaseProfile='+str(ARM=='on').lower(),'-Dpnxterra.stage771.prearmTrace=true',",
      "'-Dpnxterra.stage763.ownerPhaseProfile=true','-Dpnxterra.stage771.prearmTrace=true','-Dpnxterra.stage779.ownerPersistProfile='+str(ARM=='on').lower(),"
    ],
    [
      "nativeMarker=ROOT/'.pnxterra-stage763-owner-phase'",
      "persistMarker=ROOT/'.pnxterra-stage779-owner-persist'\nassert persistMarker.is_file() and not persistMarker.is_symlink() and persistMarker.read_text()=='PNXRTP-STAGE779B-OWNER-PERSIST-v1\\n'+str(ROOT)+'\\n42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e\\n2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a\\n'\nnativeMarker=ROOT/'.pnxterra-stage763-owner-phase'"
    ],
    [
      "Stage776 exact owner phase diagnostic under shared Stage771 trace, Stage703 local fixture and Stage712 verify-only mirror, native hosted loopback",
      "Stage780 exact owner persistence diagnostic under shared Stage775b owner probe and Stage771 trace; guarded Stage779b adapter, native hosted loopback"
    ],
    [
      "result['stage767ConfiguredFlags']={'ownerPhaseProfile':ARM=='on','verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}",
      "result['stage767ConfiguredFlags']={'ownerPhaseProfile':True,'verifyMirror':True,'nativeCoreOrAdapterBehaviorChanged':False}"
    ],
    [
      "result['stage776ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':ARM=='on','verifyMirror':True,'behaviorChanged':False}",
      "result['stage780ConfiguredFlags']={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'ownerPersistProfile':ARM=='on','verifyMirror':True,'behaviorChanged':False}"
    ]
  ],
  "strict": [
    [
      "owner phase diagnostic with both Stage771 prearm traces enabled",
      "guarded owner persistence phase diagnostic with Stage775b owner profile and Stage771 prearm trace ON both"
    ],
    [
      "Only Stage763 bounded native owner phase profiler flag differs",
      "Only Stage779 bounded native owner persistence profile flag differs"
    ],
    [
      "paired-stage776-strict.json",
      "paired-stage780-strict.json"
    ],
    [
      "P121_STAGE776_STRICT_PAIR",
      "P121_STAGE780_STRICT_PAIR"
    ]
  ],
  "owner": [
    [
      "state=json.loads((p/'result.json').read_text());on=mode.startswith('on')",
      "state=json.loads((p/'result.json').read_text());on=True"
    ],
    [
      "stage776-prearm-trace.json",
      "stage780-prearm-trace.json"
    ],
    [
      "req(state['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':on,'verifyMirror':True,'behaviorChanged':False},'same prearm trace both arms, only owner flag differs')",
      "req(state['stage780ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'ownerPersistProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False},'same owner profile and prearm trace both arms, only persistence flag differs')"
    ],
    [
      "strict-stage776-exit.txt",
      "strict-stage780-exit.txt"
    ],
    [
      "stage776-owner-phase-witness.json",
      "stage780-owner-phase-witness.json"
    ],
    [
      "P121_STAGE776_PROFILE_RESULT",
      "P121_STAGE780_PROFILE_RESULT"
    ],
    [
      "actual cloud native existing Level profiler with both Stage771 prearm traces positively observed; no behavior or cadence change, bounded owner windows and strict native movement; no performance/phone/Nexuz/release claim",
      "actual cloud native existing Level profiler ON both arms, both Stage771 prearm traces positively observed; guarded persistence contrast only, bounded owner windows and strict native movement; no performance/phone/Nexuz/release claim"
    ]
  ],
  "trace": [
    [
      "d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}",
      "d['stage780ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':True,'ownerPersistProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}"
    ],
    [
      "stage776-prearm-trace.json",
      "stage780-prearm-trace.json"
    ],
    [
      "P121_STAGE776_PREARM_TRACE",
      "P121_STAGE780_PREARM_TRACE"
    ],
    [
      "P121_STAGE776_TRACE_CONTRACT",
      "P121_STAGE780_TRACE_CONTRACT"
    ]
  ]
}
H={
  "run": [
    "993b58c18c5d713a4a093ef22a0aa294a8b1bc895b71075fc90440c865446c02",
    "c69ce20caee7abae47a66e6cc629fbec6fcb9b3557d647622d9e1e8004b2fb76"
  ],
  "strict": [
    "f631fe90b88eeca88f2ad60cb173cef9010686ccbe75d2310f94dcbfe6b81107",
    "1fbe1efa8e65535760864de4b902ccc782ec157884e32435a242e02003c5ce7b"
  ],
  "owner": [
    "a9294a47d8d6b518e8a07b0f71df7f21f5777ea70ab5aad403abacb1fbe0ee96",
    "e189172db0e63ae55f7ead77b2b588b20010658d7b32dfe8ee7ace80d352dfd4"
  ],
  "trace": [
    "4f6a7791bff5f9d34bb297c480bf988499f6b1151934826a2f0dc1b55fdf4135",
    "700dc12f9dff407e8ffa874368128badd86f4c674b809c6df79032bca959baaf"
  ]
}
h=lambda s:hashlib.sha256(s.encode()).hexdigest()
base=pathlib.Path("build705/stage776-driver");out=pathlib.Path("build705/stage780-driver");out.mkdir(exist_ok=False)
paths={'run':base/'run.py','strict':base/'strict.py','owner':base/'analyze.py','trace':pathlib.Path("recovery-r16/candidates/stage776-native-owner-trace-composition/trace.py")}
for k,p in paths.items():
 s=p.read_text();before=s;assert h(s)==H[k][0]
 for a,b in R[k]:
  assert s.count(a)==1,a;s=s.replace(a,b,1)
 back=s
 for a,b in reversed(R[k]):
  assert back.count(b)==1,b;back=back.replace(b,a,1)
 assert back==before and h(s)==H[k][1]
 compile(s,k+'.py','exec');(out/('analyze.py' if k=='owner' else k+'.py')).write_text(s)
shutil.copyfile(base/'fixture_config.py',out/'fixture_config.py')
print("P121_STAGE780_DERIVE "+json.dumps({"pins":H,"inverse":True,"strictThresholdsChanged":False,"ownerAndTraceAlwaysOn":True},sort_keys=True))
