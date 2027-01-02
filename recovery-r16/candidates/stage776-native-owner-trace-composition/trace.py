#!/usr/bin/env python3
"""Positive actual Stage771 successful prearm trace required in BOTH native owner diagnostic arms."""
import collections,json,re,pathlib,sys
NAMES=('R16FixtureA','R16FixtureB')
MODES=('off','off-cold','on','on-cold')
S=re.compile(r'^P121_STAGE771_SERVER id=([12]) nano=(-?\d+) stage=(HANDLE|ADMISSION|CHAIN|CLIENT|LOGIN|FAIL) detail=([A-Z0-9_]{1,100}) mapping=unknown$')
C=re.compile(r'^P121_STAGE771_CLIENT fixture=(R16Fixture[AB]) nano=(-?\d+) stage=(SETTINGS_REQUEST|NETWORK_SETTINGS|LOGIN|PLAY_STATUS|PIPELINE_EXCEPTION|CHANNEL_INACTIVE|DISCONNECT_CALLBACK|CLIENT_FINALLY|CONNECT) detail=([A-Z0-9_]{1,100}) mapping=unknown$')
ANSI=re.compile(r'\x1b\[[0-?]*[ -/]*[@-~]')
EXPECT_S=collections.Counter([('HANDLE','ENTRY'),('ADMISSION','ADMITTED'),('CHAIN','EXECUTOR_ACCEPT'),('CHAIN','WORK_START'),('CHAIN','WORK_DONE'),('CHAIN','CALLBACK_CONNECTED'),('CLIENT','EXECUTOR_ACCEPT'),('CLIENT','WORK_START'),('CLIENT','WORK_DONE'),('CLIENT','CALLBACK_CONNECTED'),('LOGIN','SUCCESS_SEND')])
EXPECT_C=collections.Counter([('CONNECT','FUTURE_SUCCESS'),('SETTINGS_REQUEST','QUEUED_ORIGINAL_CALL_RETURNED'),('NETWORK_SETTINGS','RECEIVED'),('LOGIN','QUEUED_ORIGINAL_CALL_RETURNED'),('PLAY_STATUS','LOGIN_SUCCESS'),('PLAY_STATUS','PLAYER_SPAWN'),('CLIENT_FINALLY','OWN_CLOSE'),('DISCONNECT_CALLBACK','OTHER')])
def records(path,pat,prefix):
 raw=ANSI.sub('',path.read_text(errors='replace'));out=[]
 for i,line in enumerate(raw.splitlines(),1):
  if not line.startswith(prefix):continue
  q=pat.fullmatch(line)
  if not q:raise AssertionError('malformed actual bounded trace '+prefix)
  ident,n,stage,detail=q.groups();out.append({'id':ident,'monoNano':int(n),'stage':stage,'detail':detail,'line':i,'mapping':'unknown'})
 if len(out)>64:raise AssertionError('actual native row cap')
 return raw,out
def counters(rows):return collections.Counter((v['stage'],v['detail']) for v in rows)
def successful_s(rows):
 if counters(rows)!=EXPECT_S:return False
 idx={(r['stage'],r['detail']):r['line'] for r in rows}
 # Executor acceptance/work start may interleave, but both must precede observed login success.
 seq=[('HANDLE','ENTRY'),('ADMISSION','ADMITTED'),('CHAIN','WORK_DONE'),('CHAIN','CALLBACK_CONNECTED'),('CLIENT','WORK_DONE'),('CLIENT','CALLBACK_CONNECTED'),('LOGIN','SUCCESS_SEND')]
 return [idx[k] for k in seq]==sorted(idx[k] for k in seq)
def successful_c(raw,rows,name):
 if counters(rows)!=EXPECT_C or any(v['id']!=name for v in rows):return False
 idx={(r['stage'],r['detail']):r for r in rows}
 seq=[('NETWORK_SETTINGS','RECEIVED'),('LOGIN','QUEUED_ORIGINAL_CALL_RETURNED'),('PLAY_STATUS','LOGIN_SUCCESS'),('PLAY_STATUS','PLAYER_SPAWN'),('CLIENT_FINALLY','OWN_CLOSE'),('DISCONNECT_CALLBACK','OTHER')]
 if [idx[k]['line'] for k in seq]!=sorted(idx[k]['line'] for k in seq):return False
 ends=[int(q) for q in re.findall(r'^LOCAL_MOTION_PHASE_END mode=\S+.*?endNanos=(\d+) wallMs=\d+$',raw,re.M)]
 return len(ends)==2 and idx[('CLIENT_FINALLY','OWN_CLOSE')]['monoNano']>max(ends) and 'LOCAL_PLAY_STATUS LOGIN_SUCCESS' in raw and 'LOCAL_PLAY_STATUS PLAYER_SPAWN' in raw
def arm(p,mode):
 d=json.loads((p/'result.json').read_text())
 _,server=records(p/'server.log',S,'P121_STAGE771_SERVER ')
 client={};ok=True
 for n in NAMES:
  raw,rs=records(p/(n+'.log'),C,'P121_STAGE771_CLIENT ');client[n]=rs
  ok=ok and successful_c(raw,rs,n)
 ids={x['id'] for x in server}
 ok=ok and len(server)==22 and ids=={'1','2'} and all(successful_s([q for q in server if q['id']==i]) for i in ids)
 ok=ok and d['state']=='CLIENT_MOTION_COMPLETE' and d['armed'] and d['serverExit']==0 and all(d['clientExit'].get(n)==0 for n in NAMES) and d['dualIdentityWitness'] and d['fixtureIdentityRows']==d['expectedFixtureIdentity'] and all(d['fixtureIndexWitness'].get(n) is True for n in NAMES)
 ok=ok and d['stage776ConfiguredFlags']=={'stage771PrearmTrace':True,'ownerPhaseProfile':mode.startswith('on'),'verifyMirror':True,'behaviorChanged':False}
 return {'exactSuccessfulTrace':bool(ok),'nativeState':d['state'],'actualArmed':d['armed'],'serverRows':server,'clientRows':client,'mapping':'unknown'}
def selftest():
 assert S.fullmatch('P121_STAGE771_SERVER id=1 nano=-2 stage=HANDLE detail=ENTRY mapping=unknown')
 assert C.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureA nano=1 stage=LOGIN detail=QUEUED_ORIGINAL_CALL_RETURNED mapping=unknown')
 assert not S.fullmatch('P121_STAGE771_SERVER id=3 nano=1 stage=HANDLE detail=ENTRY mapping=unknown')
 assert not C.fullmatch('P121_STAGE771_CLIENT fixture=R16FixtureA nano=1 stage=LOGIN detail=QUEUED_ORIGINAL_CALL_RETURNED mapping=matched')
 assert not successful_s([])
 print('P121_STAGE776_TRACE_CONTRACT valid=2 negative=3 noNativeRun=true')
def main():
 if sys.argv[1]=='--self-test':selftest();return
 base=pathlib.Path(sys.argv[1]);arms={}
 for mode in MODES:
  try:arms[mode]=arm(base/mode,mode)
  except Exception as e:arms[mode]={'exactSuccessfulTrace':False,'error':type(e).__name__+': '+str(e)}
 allok=all(v['exactSuccessfulTrace'] for v in arms.values())
 report={'arms':arms,'allActualPrearmSuccess':allok,'mapping':'unknown','priorDisconnectAssumedFixed':False,'nativeOwnerAttributionHere':False}
 (base/'stage776-prearm-trace.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print('P121_STAGE776_PREARM_TRACE',json.dumps({**report,'arms':{m:{k:v for k,v in a.items() if k not in ('serverRows','clientRows')} for m,a in arms.items()}},sort_keys=True))
 assert allok,'actual trace success contrast absent/inconclusive; no retry-to-pass'
if __name__=='__main__':main()
