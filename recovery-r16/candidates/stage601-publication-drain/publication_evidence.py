"""Correlate actual per-coordinate native held flags against native/adapter timestamps."""
import re
from collections import Counter, defaultdict

EVENT=re.compile(r'P121_PUBLICATION_EVENT n=(\d+) kind=([A-Z_]+) x=(-?\d+) z=(-?\d+) at=(\d+) detail=(\d+)')
SAMPLE=re.compile(r'P121_NEAR_PUBLICATION name=(\S+) begin=(\d+) end=(\d+) cells=\[(.*?)\]')
CELL=re.compile(r'(-?\d+),(-?\d+):([01]{4})')
FULL=('STORAGE','SCHEDULE','PERSIST_START','DIGEST_START','DIGEST_END','NATIVE_SAVE','INTENTS_END','ACK_DURABLE','OWNER_CLEAR','PERSIST_END','CONFIRM','AVAILABLE')
REUSED=('STORAGE','SCHEDULE','PERSIST_START','DIGEST_START','DIGEST_END','ACK_REUSED','OWNER_CLEAR','PERSIST_END','CONFIRM','AVAILABLE')
FAST=('STORAGE','CONFIRM','AVAILABLE')  # no new runtime schedule; not proven newly persisted

def summarize(log,clients=None):
    rows=[(int(n),k,(int(x),int(z)),int(t),int(detail)) for n,k,x,z,t,detail in EVENT.findall(log)]
    bad=0
    seq=sorted(r[0] for r in rows)
    if seq!=list(range(1,len(seq)+1)) or log.count('P121_PUBLICATION_EVENT ')!=len(rows):bad+=1
    dropped=log.count('P121_PUBLICATION_TRACE_DROPPED')
    positions=defaultdict(list)
    for n,k,pos,t,detail in sorted(rows,key=lambda r:(r[3],r[0])):
        positions[pos].append((k,t,detail,n))
    chains=defaultdict(list)
    complete=Counter(); timings=defaultdict(list); partial=0; invalid=0; orphans=Counter()
    for pos,events in positions.items():
        current=None
        for e in events:
            if e[0]=='STORAGE':
                if current is not None:partial+=1
                current=[e];chains[pos].append(current)
            elif current is not None:
                current.append(e)
                if e[0]=='AVAILABLE':
                    kinds=tuple(v[0] for v in current)
                    if kinds==FULL:label='freshDurable'
                    elif kinds==REUSED:label='ackReused'
                    elif kinds==FAST:label='noNewSchedule'
                    else:label='invalidComplete';invalid+=1
                    complete[label]+=1
                    if label=='freshDurable':
                        tt={k:t for k,t,_,_ in current}
                        for label,a,b in [('storageHold','STORAGE','AVAILABLE'),('scheduleDelay','SCHEDULE','PERSIST_START'),('digest','DIGEST_START','DIGEST_END'),('save','DIGEST_END','NATIVE_SAVE'),('intent','NATIVE_SAVE','INTENTS_END'),('ack','INTENTS_END','ACK_DURABLE'),('ownerRelease','ACK_DURABLE','PERSIST_END'),('coreExpose','PERSIST_END','AVAILABLE')]:
                            timings[label].append((tt[b]-tt[a])/1e6)
                    current=None
            elif e[0] in ('SCHEDULE','PERSIST_START','ACK_DURABLE'):
                orphans[e[0]]+=1
        if current is not None:partial+=1
    bounds={}
    if clients:
        for name,logtxt in clients.items():
            starts={m:int(t) for m,t in re.findall(r'LOCAL_MOTION_PHASE_START mode=(\S+) [^\n]* startNanos=(\d+)',logtxt)}
            ends={m:int(t) for m,t in re.findall(r'LOCAL_MOTION_PHASE_END mode=(\S+) [^\n]* endNanos=(\d+)',logtxt)}
            bounds[name]=[(starts[m],ends[m]) for m in starts if m in ends]
    samples=Counter(); observed=Counter(); examples=[]; held_positions=set()
    sr=SAMPLE.findall(log)
    if log.count('P121_NEAR_PUBLICATION ')!=len(sr):bad+=1
    for name,beg,end,cells in sr:
        beg=int(beg);end=int(end)
        parsed=CELL.findall(cells)
        if end<beg or len(parsed)!=9 or len(set((x,z) for x,z,_ in parsed))!=9:
            bad+=1;continue
        samples['all']+=1
        motion=any(a<=beg<=b for a,b in bounds.get(name,[]))
        if motion:samples['motion']+=1
        for x,z,flags in parsed:
            if flags[0]!='1' or flags[3]!='1':continue
            category='motion' if motion else 'other'
            observed[category+'Held']+=1
            if motion:held_positions.add((int(x),int(z)))
            candidates=[chain for chain in chains[(int(x),int(z))] if chain[0][1]<=end]
            if not candidates:
                observed[category+'BoundaryOrUnlinked']+=1;continue
            chain=candidates[-1]
            # A stage transition within the sample is not a definite observation of queue state.
            latest=[e for e in chain if e[1]<=beg]
            if not latest or any(beg<e[1]<=end for e in chain):
                observed[category+'BoundaryOrUnlinked']+=1;continue
            stage=latest[-1][0]
            if stage in ('CONFIRM','AVAILABLE'):
                observed[category+'BoundaryOrUnlinked']+=1;continue
            observed[category+'Linked']+=1;observed[category+'At_'+stage]+=1
            if motion and len(examples)<12:
                examples.append({'x':int(x),'z':int(z),'name':name,'stage':stage,'ageMs':round((beg-chain[0][1])/1e6,3),'flags':flags})
    def quant(vals):
        vals=sorted(vals)
        return {'n':len(vals),'p50':round(vals[len(vals)//2],3),'p95':round(vals[min(len(vals)-1,int(.95*len(vals)))],3),'max':round(vals[-1],3)} if vals else {'n':0}
    return {'events':len(rows),'kinds':dict(Counter(r[1] for r in rows)),'dropped':dropped,'malformed':bad,'completeChains':dict(complete),'invalidChains':invalid,'partialChains':partial,'orphanAuthorityEvents':dict(orphans),'samples':dict(samples),'held':dict(observed),'distinctMotionHeldCoords':len(held_positions),'timingMs':{k:quant(v) for k,v in timings.items()},'examples':examples,'motionStatus':('positive' if observed['motionLinked'] else ('observed-unlinked' if observed['motionHeld'] else 'no-hold-witness'))}

def contracts():
    rows=[]
    for n,k in enumerate(FULL,1):
        rows.append(f'P121_PUBLICATION_EVENT n={n} kind={k} x=-1 z=2 at={100*n} detail=0')
    cells='-1,2:1101, '+', '.join(f'{x},3:1110' for x in range(8))
    rows.append(f'P121_NEAR_PUBLICATION name=R16FixtureA begin=250 end=260 cells=[{cells}]')
    client={'R16FixtureA':'LOCAL_MOTION_PHASE_START mode=slow-flight sample startNanos=200\nLOCAL_MOTION_PHASE_END mode=slow-flight sample endNanos=900'}
    r=summarize('\n'.join(rows),client)
    assert r['completeChains']=={'freshDurable':1} and r['held']['motionAt_SCHEDULE']==1 and r['motionStatus']=='positive' and not r['malformed']
    assert summarize('\n'.join(rows[:-1]),client)['motionStatus']=='no-hold-witness'
    assert summarize('\n'.join(rows[1:]),client)['malformed']
    assert summarize('\n'.join(rows)+'\nP121_PUBLICATION_TRACE_DROPPED',client)['dropped']==1
    print('P121_PUBLICATION_TRACE_PARSER_CONTRACT_PASS')
if __name__=='__main__':contracts()
