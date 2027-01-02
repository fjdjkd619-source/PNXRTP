#!/usr/bin/env python3
"""Synthetic parser controls only, never actual native evidence."""
import copy,importlib.util,pathlib
p=pathlib.Path(__file__).with_name('analyze.py');spec=importlib.util.spec_from_file_location('a741',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
F='1'*64
D={'frozenCoreSha':m.CORE,'localFixtureCoreSha':F,'cold':False,'arm':'off','seed':999,'cloudPathMarkerBound':True,'localLoopbackOnly':True,
   'names':['R16FixtureA','R16FixtureB'],'state':'CLIENT_MOTION_COMPLETE','error':None,'armed':True,'serverExit':0,
   'clientExit':{'R16FixtureA':0,'R16FixtureB':0},'durableError':False,'rawError':False,'walError':False,'policyBefore':'x','policyAfter':'x',
   'phases':{'R16FixtureA':[{'mode':'survival-walk','wallStartMs':100500,'wallEndMs':132500},{'mode':'survival-sprint','wallStartMs':132510,'wallEndMs':164510}],
             'R16FixtureB':[{'mode':'survival-walk','wallStartMs':100600,'wallEndMs':132600},{'mode':'survival-sprint','wallStartMs':132610,'wallEndMs':164610}]}}
R=[('startup',1000,0,21000),('before-motion',100000,0,100100),('walk-start',100700,100600,101000),
   ('walk-end',132700,132500,133000),('sprint-start',132700,132610,133000),('sprint-end',164700,164510,165000),
   ('post-motion',165500,164510,165600)]
req=[f'{k} {a} {b}' for k,a,b,_ in R]
def native_rows(entries=(),fast=True,wrong=None,miss=None,late=False):
    log=[m.ACTUAL]
    if fast:log.append('P121_STAGE740_PRIVATE_ACCESS levelIdentity=55 entry=false atMs=16000 tid=3')
    wrote=False
    for k,a,b,t in R:
        if miss==k:continue
        if entries and entries[0]<=t and not wrote:
            log.append(f'P121_STAGE740_PRIVATE_ACCESS levelIdentity=55 entry=true atMs={entries[0]} tid=3');wrote=True
        t=t+1000 if late and k=='before-motion' else t
        marked='true' if wrote else 'false';identity=99 if wrong==k else 55
        log.append(f'P121_STAGE741_ENDPOINT phase=fresh label={k} requestMs={a} boundaryMs={b} atMs={t} levelIdentity={identity} initialized=true marked={marked} bypass={str(fast).lower()} entry={marked} connected={0 if k in ("startup","post-motion") else 2} wrongLevels=0 owner=true')
    return log
def invoke(d=D,r=req,l=None,f=F):
    return m.audit('off','fresh',d,r,native_rows() if l is None else l,f)
assert invoke()['eligibleDuringObservedMotion']
def bad(label,fn):
    try:fn()
    except (AssertionError,KeyError):print('P121_STAGE741_SYNTHETIC_NEGATIVE_PASS',label)
    else:raise AssertionError('unexpected acceptance '+label)
bad('no-native-bypass',lambda:invoke(l=native_rows(fast=False)))
bad('entry-before-motion',lambda:invoke(l=native_rows(entries=(99000,))))
bad('entry-during-motion',lambda:invoke(l=native_rows(entries=(130000,))))
bad('missing-post',lambda:invoke(l=native_rows(miss='post-motion')))
bad('foreign-level',lambda:invoke(l=native_rows(wrong='walk-end')))
bad('late-pre-motion',lambda:invoke(l=native_rows(late=True)))
bad('wrong-core',lambda:invoke(f='2'*64))
changed=list(req);changed[3]=changed[3].replace('132500','132501')
bad('wrong-boundary',lambda:invoke(r=changed))
d=copy.deepcopy(D);d['durableError']=True
bad('native-durable-red',lambda:invoke(d=d))
bad('duplicated-native-trace',lambda:invoke(l=native_rows()+[native_rows()[1]]))
bad('malformed-native-trace',lambda:invoke(l=native_rows()+['P121_STAGE740_PRIVATE_ACCESS truncated']))
print('P121_STAGE741_SYNTHETIC_CONTRACT_PASS not actual native eligibility')
