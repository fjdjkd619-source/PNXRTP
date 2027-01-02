#!/usr/bin/env python3
"""Stage769 exact Stage766 derivative, counterbalanced seed/prior scope only."""
import ast,copy,hashlib,json,re,subprocess
from pathlib import Path
CHANGES=json.loads("[[\"seed=int(sys.argv[5]);assert seed==999\",\"seed=int(sys.argv[5]);assert seed==20261228\"],[\"order=(False,True)\",\"order=(True,False)\"],[\"# Representative slower seed999; reverse Stage748 order. No archived DB exists.\",\"# Second seed; reverse Stage766 order. No archived DB exists.\"],[\"Stage766 may run only\",\"Stage769 may run only\"],[\"assert prior_report_path.is_file() and sha(prior_report_path)=='48d735ffb6cb4d731481d3da744442eea1d4ef2d8888bffa5bfd79400755fee4'\",\"assert prior_report_path.is_file() and sha(prior_report_path)=='7e591c2099c314bf010bf88afe93846245b84da7ba969a12b87758fff394073b'\"],[\"assert prior['seed']==999 and prior['exactFreshRawAckCommon']==441 and not prior['productionAcceptance']\",\"assert prior['seed']==20261228 and prior['exactFreshRawAckCommon']==113 and not prior['productionAcceptance']\"],[\"PRIORS=circle(192)\\nassert len(PRIORS)==441 and set(prior_durable['acks'])==set(prior_durable['raw'])==PRIORS and MIXED_CURSOR<PRIORS\",\"PRIORS=EXPECTED_CURSOR\\nassert len(PRIORS)==113 and set(prior_durable['acks'])==set(prior_durable['raw'])==PRIORS and PRIORS<MIXED_CURSOR\\nassert prior_durable['receiptSha256']=='268e1c46d2f1355de56b3f9f00ce29e494b0cbeee01543f821a08e9c34888d58' and prior_durable['ackWorlds']==[world]\\nassert hashlib.sha256(json.dumps({k:[world,v] for k,v in prior_durable['acks'].items()},sort_keys=True,separators=(',',':')).encode()).hexdigest()=='ff3621f1dd51cd8b1e0465175b80524c7c32c56289ff166253ccc7b35350154f'\\nassert hashlib.sha256(json.dumps(prior_durable['raw'],sort_keys=True,separators=(',',':')).encode()).hexdigest()=='9009d7997a29d3975dcd10c6ef99cc268eb2da419410f1af4afc0123ecd2a85f'\\nassert sum(v[0] for v in prior_durable['raw'].values())==133406\\n\\ndef prior_exact(actual, prior, expected, expected_raw):\\n    assert actual['receiptSha256']==prior['receiptSha256'] and actual['ackWorlds']==prior['ackWorlds']\\n    assert set(actual['acks'])==expected and set(actual['raw'])==expected_raw\\n    assert set(prior['acks'])==set(prior['raw'])==PRIORS\\n    old_ack=expected&PRIORS; old_raw=expected_raw&PRIORS\\n    assert {k:actual['acks'][k] for k in old_ack}=={k:prior['acks'][k] for k in old_ack}\\n    assert {k:actual['raw'][k] for k in old_raw}=={k:prior['raw'][k] for k in old_raw}\\n    return len(old_ack),len(old_raw)\"],[\"assert group.parent==CGROOT and group.name.startswith('pnx-r16-stage766-')\",\"assert group.parent==CGROOT and group.name.startswith('pnx-r16-stage769-')\"],[\"assert seed==999 and type(pipeline) is bool\",\"assert seed==20261228 and type(pipeline) is bool\"],[\"group=CGROOT/f\\\"pnx-r16-stage766-\",\"group=CGROOT/f\\\"pnx-r16-stage769-\"],[\"assert cold['priorStage748NewRawExact']==0 and cold['priorStage748AckExact']==len(b['acks'])\",\"assert cold['priorStage747NewRawExact']==0 and cold['priorStage747AckExact']==len(PRIORS)\"],[\"nexuz-bench-stage766-\",\"nexuz-bench-stage769-\"],[\"echo P121_STAGE766_CGROUP_ATTACHED\",\"echo P121_STAGE769_CGROUP_ATTACHED\"],[\"rows.count('P121_STAGE766_CGROUP_ATTACHED')\",\"rows.count('P121_STAGE769_CGROUP_ATTACHED')\"],[\"            assert actual['receiptSha256']==prior_durable['receiptSha256'] and actual['ackWorlds']==prior_durable['ackWorlds']\\n            assert actual['raw']=={k:prior_durable['raw'][k] for k in expected_raw}\\n            assert actual['acks']=={k:prior_durable['acks'][k] for k in expected}\\n            record['priorStage748AckExact']=len(expected)\\n            record['priorStage748NewRawExact']=len(expected_raw)\",\"            old_ack,old_raw=prior_exact(actual,prior_durable,expected,expected_raw)\\n            record['priorStage747AckExact']=old_ack\\n            record['priorStage747NewRawExact']=old_raw\"],[\"assert combined=={k:prior_durable['raw'][k] for k in MIXED_CURSOR}\",\"assert set(combined)==MIXED_CURSOR and {k:combined[k] for k in PRIORS}==prior_durable['raw']\"],[\"Representative same-runner seed999, exact Stage762b candidate both arms and base Stage738 overlap ON both; radius96 fresh/cold then radius112 mixed/cold on same unchanged world identity; no saved Stage748 DB copied; actual capped no players, not Nexuz or release\",\"Counterbalanced second seed20261228 ON/OFF same-runner, exact Stage762b candidate and base Stage738 ON both; radius96 fresh/cold then radius112 mixed/cold on same unchanged world identity; Stage747 prior113 exact, new mixed36 cross-arm exact only; no saved DB copied; actual capped no players, not Nexuz or release\"],[\"'exactFreshRawAckCommon':113,'exactMixedCombinedRawAckCommon':149,'mixedNewRawAckCommon':36,\",\"'exactFreshRawAckCommon':113,'exactMixedCombinedRawAckCommon':149,'mixedNewRawAckCommon':36,'priorStage747RawAckExact':113,'priorMixedNewReferenceCount':0,\"],[\"paired-stage766.json\",\"paired-stage769.json\"],[\"P121_STAGE766_OFFLINE_PAIR\",\"P121_STAGE769_OFFLINE_PAIR\"]]")
AUDIT_CHANGES=json.loads("[[\"WORLD='world|999|dimension=0'\",\"WORLD='world|20261228|dimension=0'\"],[\"with archive(source,'a437dabd50b9ee823930a9d3fa8265cde7dd1a1161a9acae38289123ec938775',31404732) as z:\",\"with archive(source,'b96e63f50f3f38038855a10eed835915733838d96d7b6db866b95338eb5b46e5',13303205) as z:\"],[\"body=z.read('paired-stage748.json')\",\"body=z.read('paired-stage747.json')\"],[\"assert sha(body)=='48d735ffb6cb4d731481d3da744442eea1d4ef2d8888bffa5bfd79400755fee4'\",\"assert sha(body)=='7e591c2099c314bf010bf88afe93846245b84da7ba969a12b87758fff394073b'\"],[\"report=json.loads(body);assert report['seed']==999 and report['exactFreshRawAckCommon']==441\",\"report=json.loads(body);assert report['seed']==20261228 and report['exactFreshRawAckCommon']==113\"],[\"assert p==prior_policy and ack=={k:prior_ack[k] for k in wanted} and m=={k:prior_raw[k] for k in wanted_raw}\",\"assert p==prior_policy and {k:ack[k] for k in wanted&OLD}=={k:prior_ack[k] for k in wanted&OLD} and {k:m[k] for k in wanted_raw&OLD}=={k:prior_raw[k] for k in wanted_raw&OLD}\\n  assert rep['priorStage747AckExact']==len(wanted&OLD) and rep['priorStage747NewRawExact']==len(wanted_raw&OLD)\"],[\"P121_STAGE766_CGROUP_ATTACHED\",\"P121_STAGE769_CGROUP_ATTACHED\"],[\"report=json.loads(z.read('paired-stage766.json'));assert report['seed']==999 and not report['productionAcceptance'] and report['order']==['off','on']\",\"report=json.loads(z.read('paired-stage769.json'));assert report['seed']==20261228 and not report['productionAcceptance'] and report['order']==['on','off']\"],[\"assert report['exactFreshRawAckCommon']==113 and report['exactMixedCombinedRawAckCommon']==149 and report['mixedNewRawAckCommon']==36\",\"assert report['exactFreshRawAckCommon']==113 and report['exactMixedCombinedRawAckCommon']==149 and report['mixedNewRawAckCommon']==36 and report['priorStage747RawAckExact']==113 and report['priorMixedNewReferenceCount']==0\"],[\"assert combined==arm['mixedCombinedRaw']=={k:prior_raw[k] for k in EXPANDED}\",\"assert combined==arm['mixedCombinedRaw'] and set(combined)==EXPANDED and {k:combined[k] for k in OLD}==prior_raw\"],[\"Independent exact Stage766 physical archive replay; no real Nexuz, copy of Stage748 DB, client or production acceptance\",\"Independent exact Stage769 physical archive replay; Stage747 prior113 only; mixed-new36 exact cross-arm only; no real Nexuz, copied DB, client or production acceptance\"],[\"priorStage748AdditionalReplayedFrames\",\"priorStage747AdditionalReplayedFrames\"],[\"priorStage748AdditionalReplayedBytes\",\"priorStage747AdditionalReplayedBytes\"],[\"'exactFreshRawAckCommon':113,'exactMixedCombinedRawAckCommon':149,'mixedNewRawAckCommon':36,\",\"'exactFreshRawAckCommon':113,'exactMixedCombinedRawAckCommon':149,'mixedNewRawAckCommon':36,'priorStage747RawAckExact':113,'priorMixedNewReferenceCount':0,\"],[\"priorStage748.zip\",\"priorStage747.zip\"],[\"    for arm in ('off','on'):\\n      w,p,seq,types,ack,m,_=direct(z,arm,'fresh',report['arms'][arm]['fresh'])\\n      assert set(ack)==set(m)==circle(12) and types[4]==441\\n      ret.append((ack,m,p,seq,len(w)))\\n    assert ret[0][:3]==ret[1][:3]\\n    ack,m,p,_,_=ret[0]\\n    return ack,m,p,sum(v[3] for v in ret),sum(v[4] for v in ret)\",\"    for arm in ('off','on'):\\n      w,p,seq,types,ack,m,_=direct(z,arm,'fresh',report['arms'][arm]['fresh'])\\n      cw,cp,cseq,ctypes,cack,cm,_=direct(z,arm,'resume',report['arms'][arm]['resume'])\\n      assert set(ack)==set(m)==OLD and types[4]==113\\n      assert w==cw and p==cp and seq==cseq and types==ctypes and ack==cack and not cm\\n      assert report['arms'][arm]['resume']['requests']==report['arms'][arm]['resume']['wrappers']==report['arms'][arm]['resume']['complete']==0\\n      ret.append((ack,m,p,seq+cseq,len(w)+len(cw)))\\n    assert ret[0][:3]==ret[1][:3]\\n    ack,m,p,_,_=ret[0]\\n    assert sha(p)=='268e1c46d2f1355de56b3f9f00ce29e494b0cbeee01543f821a08e9c34888d58'\\n    assert maphash(ack)=='ff3621f1dd51cd8b1e0465175b80524c7c32c56289ff166253ccc7b35350154f'\\n    assert maphash(m)=='9009d7997a29d3975dcd10c6ef99cc268eb2da419410f1af4afc0123ecd2a85f' and sum(v[0] for v in m.values())==133406\\n    assert sum(v[3] for v in ret)==306936 and sum(v[4] for v in ret)==137633052\\n    return ack,m,p,sum(v[3] for v in ret),sum(v[4] for v in ret)\"]]")
def gitblob(s):
    b=s.encode()
    return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
def exact(source,base,changes):
    derived=base
    for a,b in changes:
        assert derived.count(a)==1,a
        derived=derived.replace(a,b,1)
    assert source==derived
    reverse=source
    for a,b in reversed(changes):
        assert reverse.count(b)==1,b
        reverse=reverse.replace(b,a,1)
    assert reverse==base
def verify(source,base,audit,baseaudit):
    assert gitblob(base)=='519844a4588d789242d52a77ddbc83f48cf4b9e7'
    assert gitblob(baseaudit)=='e82ac612703e35477f96c99f43975bcae67de81c'
    exact(source,base,CHANGES);exact(audit,baseaudit,AUDIT_CHANGES)
    a,b=ast.parse(base),ast.parse(source)
    def funcs(tree):
        return {n.name:ast.dump(n,include_attributes=False) for n in tree.body if isinstance(n,ast.FunctionDef)}
    x,y=funcs(a),funcs(b)
    for name in ('sha','exact_replace','crc','stopped_native','status_summary','cgroup_limits','group_snapshot','stopped_group_proof','actual_java_membership','speculative_markers'):
        assert x[name]==y[name],name
    assert x['cgroup_read'].replace('pnx-r16-stage766-','pnx-r16-stage769-')==y['cgroup_read']
    shell=[n.value for n in ast.walk(b) if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'P121_STAGE769_CGROUP_ATTACHED; shift' in n.value]
    assert len(shell)==1;subprocess.run(['bash','-n','-c',shell[0]],check=True)
    env={}
    fs=[n for n in b.body if isinstance(n,ast.FunctionDef) and n.name in ('circle','prior_exact','cold_equal')]
    exec(compile(ast.Module(body=fs,type_ignores=[]),'<Stage769 contracts>','exec'),env)
    old=env['circle'](96);mixed=env['circle'](112);new=mixed-old
    assert len(old)==113 and len(mixed)==149 and len(new)==36 and old<mixed
    env['PRIORS']=old
    p=env['prior_exact']
    prior={'receiptSha256':'policy','ackWorlds':['world'],'acks':{k:'ack'+k for k in old},'raw':{k:[1,'raw'+k] for k in old}}
    fresh=copy.deepcopy(prior)
    cold={**fresh,'raw':{}}
    expanded={**fresh,'acks':{**fresh['acks'],**{k:'ack'+k for k in new}},'raw':{k:[1,'raw'+k] for k in new}}
    expanded_cold={**expanded,'raw':{}}
    assert p(fresh,prior,old,old)==(113,113)
    assert p(cold,prior,old,set())==(113,0)
    assert p(expanded,prior,mixed,new)==(113,0)
    assert p(expanded_cold,prior,mixed,set())==(113,0)
    def rejects(f):
        try:f()
        except AssertionError:pass
        else:raise AssertionError('unsafe prior accepted')
    for key,value in [('receiptSha256','changed'),('ackWorlds',['different']),('acks',{}),('raw',{})]:
        bad=copy.deepcopy(fresh);bad[key]=value
        rejects(lambda:p(bad,prior,old,old))
    oldkey=next(iter(old));newkey=next(iter(new))
    bad=copy.deepcopy(expanded);bad['acks'][oldkey]='changed'
    rejects(lambda:p(bad,prior,mixed,new))
    bad=copy.deepcopy(fresh);bad['raw'][oldkey]=[2,'changed']
    rejects(lambda:p(bad,prior,old,old))
    bad=copy.deepcopy(expanded);del bad['raw'][newkey]
    rejects(lambda:p(bad,prior,mixed,new))
    wrongprior=copy.deepcopy(prior);wrongprior['acks'][newkey]='invented'
    rejects(lambda:p(expanded,wrongprior,mixed,new))
    bad=copy.deepcopy(expanded);bad['acks'][newkey]='different'
    # New keys have no independent Stage747 reference. This helper must not invent one;
    # caller's unchanged exact cross-arm/within-arm maps reject actual new key drift.
    assert p(bad,prior,mixed,new)==(113,0)
    c=env['cold_equal']
    f={'radiusBlocks':112,'nativeDurability':{**expanded,'walFrames':149,'walSha256':'WAL'}}
    cold_record={'radiusBlocks':112,'nativeDurability':{**expanded_cold,'walFrames':149,'walSha256':'WAL'},'wrappers':0,'requests':0,'complete':0,'deferredBeforeEntry':0,'errors':0,'pending':0,'priorStage747NewRawExact':0,'priorStage747AckExact':113}
    c(f,cold_record)
    for key,value in [('priorStage747AckExact',149),('priorStage747NewRawExact',36),('wrappers',1),('requests',1)]:
        bad=copy.deepcopy(cold_record);bad[key]=value
        rejects(lambda:c(f,bad))
    for key,value in [('walSha256','changed'),('receiptSha256','changed'),('raw',{'unexpected':[2,'raw']}),('acks',{})]:
        bad=copy.deepcopy(cold_record);bad['nativeDurability'][key]=value
        rejects(lambda:c(f,bad))
    compile(audit,'audit.py','exec')
    print('P121_STAGE769_FIXTURE_DELTA_CONTRACT_PASS exactInverse=true prior113=true mixed36CrossArmOnly=true priorNegatives=8 coldNegatives=8 unchangedWalParser=true unchangedQuotaGuard=true nativeNotRun=true')
if __name__=='__main__':
    here=Path(__file__).resolve().parent
    old=here.parent/'stage766-cold-persisted-batch-native'
    verify((here/'offline-native.py').read_text(),(old/'offline-native.py').read_text(),(here/'audit.py').read_text(),(old/'audit.py').read_text())
