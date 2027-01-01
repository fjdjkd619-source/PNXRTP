"""Stage659: independent exact cold mount proof, no-new-seal branch only.
Do not treat absence of a log marker as success by itself. A changed cold tail
without actual compact mountable metadata remains inconclusive/red.
"""
import re
EMPTY_SHA='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
def mount_proof(r):
 fresh=r.get('freshMountableBytes',[])
 cold=r.get('coldMountableBytes',[])
 # The original compact flags and marker presence are retained.
 # Historical condition was compact flags and presence. Preserve it visibly.
 old=bool(r.get('freshCompactMode')=='true' and fresh and cold and all(x[3]=='true' for x in fresh+cold))
 if r.get('coldMountableMarkerGate')!=old:raise AssertionError('reported original marker gate mismatch')
 if old:return {'historicalMarkerGate':True,'noNewSealGate':False,'pass':True,'case':'actual cold mountable compact marker'}
 if cold:return {'historicalMarkerGate':False,'noNewSealGate':False,'pass':False,'case':'cold marker present but not compact'}
 c=r.get('coldReconnect') or {}; a=r.get('freshStoppedAudit') or {}; b=c.get('stoppedAudit') or {}
 # A cold stationary reopen is exact only if the entire independently audited WAL
 # authority, selected active tail, generation-policy bytes and prior raw receipt
 # bytes are unchanged, and the actual native mount opens the last fresh seal.
 pre=bool(r.get('freshCompactMode')=='true' and fresh and all(x[3]=='true' for x in fresh)
          and c.get('ownedByteMapIdentical') is True and c.get('priorRawAndReceiptUnchanged') is True
          and c.get('pass') is True and c.get('inventoryGate') is True and c.get('coldRolls')==[]
          and a and a==b and a.get('deferrals')==[] and a.get('sealedDerived')==[])
 if not pre:return {'historicalMarkerGate':False,'noNewSealGate':False,'pass':False,'case':'no cold marker and authority changed or incomplete'}
 active=a.get('active',{}); wal=a.get('wal',{})
 if len(active)!=1 or not wal:return {'historicalMarkerGate':False,'noNewSealGate':False,'pass':False,'case':'ambiguous active authority'}
 key,tail=next(iter(active.items()))
 if wal.get(key)!=tail or tail.get('kind')!='ACTIVE' or tail.get('bytes')!=0 or tail.get('sha')!=EMPTY_SHA or tail['first']!=tail['last']+1:
  return {'historicalMarkerGate':False,'noNewSealGate':False,'pass':False,'case':'nonempty or malformed active tail'}
 sealed=sorted((v for k,v in wal.items() if k!=key),key=lambda v:v['first'])
 expected=1
 for row in sealed:
  if row['kind']!='SEALED' or row['first']!=expected or row['last']<row['first'] or row['bytes']<=0 or not re.fullmatch('[0-9a-f]{64}',row['sha']):
   return {'historicalMarkerGate':False,'noNewSealGate':False,'pass':False,'case':'incomplete prefix'}
  expected=row['last']+1
 rolls=r.get('freshRolls',[]); opens=c.get('coldOpens',[])
 if not sealed or not rolls or len(opens)!=1:
  return {'historicalMarkerGate':False,'noNewSealGate':False,'pass':False,'case':'no exact native fresh roll or cold open'}
 epoch,last,_,_=rolls[-1]; coldEpoch,coldSealed,coldTotal,coldMs=opens[0]
 exact=bool(len(sealed)==epoch==coldEpoch and last==coldSealed==coldTotal==expected-1==tail['last'] and tail['first']==expected and coldMs>=0)
 return {'historicalMarkerGate':False,'noNewSealGate':exact,'pass':exact,'case':'exact no-new-seal stationary cold mount' if exact else 'cold open not exact last fresh seal','epoch':epoch,'sealedThrough':last,'coldOpen':opens[0],'activeTailBytes':tail['bytes']}
def contracts():
 import copy
 audit={'active':{'b':{'kind':'ACTIVE','first':3,'last':2,'bytes':0,'sha':EMPTY_SHA}},
        'wal':{'a':{'kind':'SEALED','first':1,'last':2,'bytes':23,'sha':'a'*64},'b':{'kind':'ACTIVE','first':3,'last':2,'bytes':0,'sha':EMPTY_SHA}},'deferrals':[],'sealedDerived':[]}
 r={'freshMountableBytes':[['1','2','3','true']],'coldMountableBytes':[],'freshCompactMode':'true','coldMountableMarkerGate':False,'freshStoppedAudit':audit,'freshRolls':[[1,2,23,2.0]],'coldReconnect':{'ownedByteMapIdentical':True,'priorRawAndReceiptUnchanged':True,'pass':True,'inventoryGate':True,'coldRolls':[],'stoppedAudit':copy.deepcopy(audit),'coldOpens':[[1,2,2,1.0]]}}
 assert mount_proof(r)['noNewSealGate']
 for field,bad in [('ownedByteMapIdentical',False),('coldRolls',[[2,3,7,1.0]]),('coldOpens',[[1,2,3,1.0]])]:
  v=copy.deepcopy(r);v['coldReconnect'][field]=bad;assert not mount_proof(v)['pass']
 v=copy.deepcopy(r);v['coldReconnect']['stoppedAudit']['wal']['a']['sha']='b'*64;assert not mount_proof(v)['pass']
 v=copy.deepcopy(r);v['coldMountableBytes']=[['1','2','3','false']];assert not mount_proof(v)['pass']
 v=copy.deepcopy(r);v['coldMountableBytes']=[['1','2','3','true']];v['coldMountableMarkerGate']=True;assert mount_proof(v)['historicalMarkerGate']
 print('P121_STAGE665_COLD_MOUNT_CONTRACT exactUnchanged=true rejectChangedTail=true rejectWrongEpoch=true historicalMarkerRetained=true')
if __name__=='__main__':
 import sys,json
 from pathlib import Path
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':contracts()
 else:
  out={}
  for mode in ('off','on'):
   p=Path(sys.argv[1])/mode/'result.json'
   if not p.is_file():continue
   r=json.loads(p.read_text());out[mode]={'nativeMountProof':mount_proof(r),'survivalMotionGate':r.get('survivalMotionGate'),'nativeArmDiagnostic':r.get('nativeArmDiagnostic'),'state':r.get('state'),'error':r.get('error'), 'coTravel':r.get('nativeCoTravelProof'), 'players':{name:[{k:x.get(k) for k in ('mode','packetRate','actualForwardBlocks','actualNetBlocks','sampledPathBlocks','minNear3x3','minNativeReady','minNativeUsed','groundedSamples','sampleCount','route','routeNavigation','edgeMotion','minNativeHealth','nativeYRange','window6sBelowSix')} for x in v['phases']] for name,v in r.get('players',{}).items()}}
  print('P121_STAGE665_ACTUAL '+json.dumps(out,sort_keys=True))
