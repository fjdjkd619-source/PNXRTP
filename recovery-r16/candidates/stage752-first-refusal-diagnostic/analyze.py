#!/usr/bin/env python3
"""Stage752 exact bounded first-refusal classifier; rank hard OFF, no candidate selection."""
import importlib.util,ctypes,json,pathlib,re,os,sys,collections
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
rank=module("recovery-r16/candidates/stage751-exact-anchor-rank-native/analyze.py","stage751")
old=rank.old;req=old.req
FIELDS="id reason atMs endMs fixture size limit opportunity slot roots focus focusState connected spawned adjacent retained nearby readyRoot examined stage0 agePass defPass eligible maxAgeMs maxDef scanExamined scanEligible exactMatches expected completed accepted copy".split()
GATE_FIELDS="allowed parent name cloud local noHost focus trace rank".split()
REASONS=set("fixture_false native_queue_held list_type list_cap no_outside_budget empty_snapshot level_closing only_oldest_slot no_old_state0_outside focus_not_state5 no_adjacent_live_state8_root runtime_absent scheduler_absent runtime_level_mismatch adapter_reentrant adapter_lock_busy runtime_closed no_exact_accepted_anchor no_exact_old_state0_match physical_or_runtime_raced_first adapter_revalidation_busy runtime_closed_second exact_anchor_or_physical_raced_second would_select_rank_hard_off binding_declined".split())
COPIES=set("not-entered target_absent already_ready envelope_cap not_sparse exact_sparse".split())

def fields(line,prefix,names):
    req(line.startswith(prefix+' '),'exact line prefix')
    values=[x.split('=',1) for x in line[len(prefix)+1:].split()]
    req(all(len(x)==2 for x in values) and [x[0] for x in values]==names,'exact ordered fields')
    return dict(values)
def gate(line):
    r=fields(line,'P121_STAGE752_FIXTURE',GATE_FIELDS)
    req(all(v in ('true','false') for v in r.values()) and r['rank']=='false' and r['trace']=='true','rank hard OFF/trace actual')
    out={k:v=='true' for k,v in r.items()}
    req(out['allowed']==all(out[k] for k in ('parent','name','cloud','local','noHost','focus')),'fixture gate conjunction exact')
    return out
def row(line,g):
    r=fields(line,'P121_STAGE752_REFUSAL',FIELDS)
    req(r['reason'] in REASONS and r['copy'] in COPIES and r['fixture'] in ('true','false'),'known refusal stage')
    req((r['fixture']=='true')==g['allowed'],'same actual fixture gate')
    for k in FIELDS:
        if k not in ('reason','copy','fixture','focus'):r[k]=int(r[k])
    req(re.fullmatch(r'-?\d+,-?\d+',r['focus']),'focus coordinates')
    r['focus']=list(map(int,r['focus'].split(',')))
    req(1<=r['id']<=32 and 0<r['atMs']<=r['endMs'] and r['size']>=0 and r['roots']>=-1 and r['opportunity']>=0,'bounded sample/time')
    req(-4<=r['focusState']<=11 and all(-1<=r[k]<=3 for k in ('connected','spawned')) and all(-1<=r[k]<=8 for k in ('adjacent','retained','nearby','readyRoot')),'root/focus bounds')
    req(0<=r['eligible']<=min(1,r['stage0'])<=r['stage0']<=r['examined']<=max(0,r['size']-r['limit']) and 0<=r['agePass']<=r['stage0'] and 0<=r['defPass']<=r['stage0'],'first actual candidate scan counts')
    req(0<=r['exactMatches']<=r['scanEligible']<=r['scanExamined']<=max(0,r['size']-r['limit']) and min(r['maxAgeMs'],r['maxDef'])>=0,'exact membership scan counts')
    req((r['agePass']==0 or r['maxAgeMs']>=10000) and (r['defPass']==0 or r['maxDef']>=8) and (r['eligible']==0 or r['agePass']>0 and r['defPass']>0),'age/deferral eligibility counts')
    if r['connected']>=0:
        req(0<=r['spawned']<=r['connected'] and 0<=r['readyRoot']<=r['nearby']<=r['retained']<=r['adjacent'],'actual adjacent root filter counts')
    if r['copy']=='exact_sparse':
        req(1<=r['expected']<=128 and 0<=r['completed']<r['expected'] and 0<=r['accepted']<=r['expected']-r['completed']<=64,'exact barrier count')
    why=r['reason']
    if why=='fixture_false':req(not g['allowed'],'actual static fixture refusal')
    else:req(g['allowed'],'fixture active for subsequent gate')
    if why=='no_outside_budget':req(r['limit']<=0 or r['limit']>=r['size'],'actual prefix budget gate')
    if why=='only_oldest_slot':req(r['slot']==-1 and r['limit']==1 and (r['opportunity']&7)==7,'only fairness slot')
    if why=='no_old_state0_outside':req(r['examined']==r['size']-r['limit'] and r['eligible']==0,'whole actual outside prefix scanned')
    if why=='focus_not_state5':req(r['eligible']>0 and r['focusState']!=5,'actual old ready candidate but selected focus not state5')
    if why=='no_adjacent_live_state8_root':req(r['focusState']==5 and r['readyRoot']==0,'actual focused state5 but no eligible nearby state8 root')
    if why=='no_exact_accepted_anchor':req(r['readyRoot']>0 and r['copy']!='not-entered' and r['accepted']<=0,'actual no exact accepted anchor')
    if why=='no_exact_old_state0_match':req(r['accepted']>0 and r['scanExamined']==r['size']-r['limit'] and r['exactMatches']==0,'actual accepted sparse but no old exact match')
    if why=='would_select_rank_hard_off':req(r['accepted']>0 and r['exactMatches']>0 and r['eligible']>0 and r['focusState']==5 and r['readyRoot']>0 and 0<=r['slot']<r['limit']<r['size'] and (r['opportunity']+r['slot'])&7!=7,'would select only, rank disabled')
    return r

def arm(p,mode,crc,core,adapter):
    state=json.loads((p/'result.json').read_text())
    req(state['stage752ConfiguredFlags']=={'anchorRank':False,'anchorRankTrace':True,'refusalTrace':True,'verifyMirror':True},'exact paired flags hard OFF')
    req(state['localFixtureCoreSha']==core and state['adapterSha']==adapter and state['frozenCoreSha']=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02','pinned core/adapter')
    req(state['cold']==mode.endswith('-cold') and state['arm']==mode.split('-')[0] and set(state['names'])==old.NAMES,'same actual fixture')
    wal=old.physical_wal(p,state,crc)
    log=old.ANSI.sub('',(p/'server.log').read_text(errors='replace')).splitlines()
    gates=[l for l in log if 'P121_STAGE752_FIXTURE' in l]
    req(len(gates)==1,'exact fixture static gate trace once')
    g=gate(gates[0])
    rows=[row(l,g) for l in log if 'P121_STAGE752_REFUSAL' in l]
    req(len(rows)<=32 and all(v['id']==i+1 for i,v in enumerate(rows)),'bounded actual sample count')
    req(all(b['atMs']-a['atMs']>=1800 for a,b in zip(rows,rows[1:])),'bounded sample rate')
    windows={n:old.phase_windows((p/(n+'.log')).read_text(errors='replace')) for n in old.NAMES}
    shared={q:(max(v[q][0] for v in windows.values())+10,min(v[q][1] for v in windows.values())-10)
            for q in old.PHASES if all(q in v for v in windows.values())}
    counts=collections.Counter();phaseCounts=collections.Counter()
    for r in rows:
        counts[r['reason']]+=1
        r['phase']=next((q for q,(lo,hi) in shared.items() if lo<=r['atMs']<=r['endMs']<=hi),None)
        if r['phase']:phaseCounts[r['reason']]+=1
    baseline=[]
    for l in log:
        if 'P121_STAGE749_RANK' in l:baseline.append(rank.parse(l,False))
    issues=[]
    if not phaseCounts:issues.append('no actual first-refusal sample in shared designated grounded motion (inconclusive)')
    if any('P121_STAGE749_BIND_DECLINED' in l for l in log):issues.append('exact runtime binding declined')
    if state['state']!='CLIENT_MOTION_COMPLETE' or state['serverExit']!=0 or state['durableError'] or state['rawError'] or state['walError']:issues.append('actual native client/stop/durable red')
    return {'issues':issues,'fixtureGate':g,'samples':rows,'allReasonCounts':dict(counts),'actualSharedMotionReasonCounts':dict(phaseCounts),
        'baselineRankActionsWithoutSwap':baseline,'actualNativeState':state['state'],'physicalWAL':wal}
def selftest():
    g=gate('P121_STAGE752_FIXTURE allowed=true parent=true name=true cloud=true local=true noHost=true focus=true trace=true rank=false')
    l='P121_STAGE752_REFUSAL id=1 reason=no_old_state0_outside atMs=1000 endMs=1001 fixture=true size=10 limit=2 opportunity=0 slot=1 roots=2 focus=7,-3 focusState=-4 connected=-1 spawned=-1 adjacent=-1 retained=-1 nearby=-1 readyRoot=-1 examined=8 stage0=5 agePass=2 defPass=1 eligible=0 maxAgeMs=12001 maxDef=8 scanExamined=0 scanEligible=0 exactMatches=0 expected=-1 completed=-1 accepted=-1 copy=not-entered'
    req(row(l,g)['stage0']==5,'actual refusal shape synthetic')
    for b in [l.replace('examined=8','examined=7'),l.replace('eligible=0','eligible=1'),l.replace('fixture=true','fixture=false'),l.replace('stage0=5','stage0=9'),l.replace('id=1','id=33')]:
        try:row(b,g)
        except AssertionError:pass
        else:raise AssertionError('bad sample accepted')
    print('P121_STAGE752_CONTRACT 5 negative sample shapes and positive; synthetic only')
def main():
    if len(sys.argv)==2 and sys.argv[1]=='--self-test':selftest();return
    p=pathlib.Path(sys.argv[1]);lib=ctypes.CDLL(str(pathlib.Path(sys.argv[2]).resolve()))
    crc=lib.crc32c;crc.argtypes=[ctypes.c_char_p,ctypes.c_size_t];crc.restype=ctypes.c_uint32
    req(crc(b'123456789',9)==0xe3069283,'hardware CRC vector')
    core=os.environ['PNX_STAGE751_FIXTURE_CORE_SHA'];adapter=os.environ['PNX_STAGE712_ADAPTER_SHA'];strict=int((p/'strict-stage752-exit.txt').read_text().strip())
    arms={};issues=[];totals=collections.Counter()
    for m in old.ARMS:
        try:arms[m]=arm(p/m,m,crc,core,adapter)
        except Exception as e:arms[m]={'issues':[type(e).__name__+': '+str(e)],'actualSharedMotionReasonCounts':{}}
        issues.extend(f'{m}: {x}' for x in arms[m]['issues']);totals.update(arms[m]['actualSharedMotionReasonCounts'])
    cold={}
    try:
        a,b=[json.loads((p/m/'result.json').read_text()) for m in ('off-cold','on-cold')]
        ca=set(a['acks'])&set(b['acks']);cr=set(a['raw'])&set(b['raw']);co=ca&cr
        cold={'rawCommon':len(cr),'ackCommon':len(ca),'rawAckCommon':len(co),'rawDiff':sorted(k for k in cr if a['raw'][k]!=b['raw'][k]),'ackDiff':sorted(k for k in ca if a['acks'][k]!=b['acks'][k])}
        req(len(co)>=9 and not cold['rawDiff'] and not cold['ackDiff'] and any(a['raw'][k][0]>0 for k in co),'exact paired cold common raw/ACK mismatch or absence')
    except Exception as e:issues.append('cold cross-arm raw/ACK: '+type(e).__name__+': '+str(e))
    out={'scope':'bounded actual first-refusal diagnostic only, rank compile-time OFF and sparse mirror ON both, cloud native no host or release',
        'arms':arms,'actualSharedReasonCounts':dict(totals),'strictExit':strict,'strictPass':strict==0,'issues':issues,'coldCrossArmRawAck':cold,'selected':False,'productionAcceptance':False}
    (p/'stage752-first-refusal.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE752_RESULT',json.dumps({**out,'arms':{m:{k:v for k,v in a.items() if k not in ('samples','baselineRankActionsWithoutSwap')} for m,a in arms.items()}},sort_keys=True))
    req(not issues,'diagnostic actual gate path or original durable evidence red')
    req(strict==0,'original strict native grounded gameplay red, no selection')
if __name__=='__main__':main()
