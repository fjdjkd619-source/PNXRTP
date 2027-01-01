"""Independent actual native helper completed-prefix census; not wall/CPU or full counter census."""
import json,re
from pathlib import Path
from collections import defaultdict

MARK='P121_SCHEDULE_READ_CAS '
PAT=re.compile(r'^P121_SCHEDULE_READ_CAS enabled=(true|false) thread=(\d+) calls=(\d+) avoided=(\d+) attempted=(\d+) wins=(\d+)$')

def read(lines,mode):
    by=defaultdict(list)
    for line in lines:
        if MARK not in line:continue
        row=PAT.fullmatch(line.strip())
        assert row,('malformed actual native CAS marker',line)
        enabled,thread,*counts=row.groups()
        assert enabled==('true' if mode=='on' else 'false'),('actual arm mismatch',line)
        thread=int(thread);calls,avoided,attempted,wins=map(int,counts)
        assert calls>0 and avoided+attempted==calls and 0<=wins<=attempted
        assert mode=='on' or avoided==0
        assert calls<=8 or calls%4096==0
        if by[thread]:
            old=by[thread][-1]
            assert calls>old[0] and all(x>=y for x,y in zip((calls,avoided,attempted,wins),old)),('nonmonotonic native prefix',thread)
        by[thread].append((calls,avoided,attempted,wins))
    return by

def summarize(by,motion=False):
    totals=[0]*4
    samples=0
    threads={}
    for t,rows in by.items():
        samples+=len(rows)
        first=rows[0] if motion else (0,0,0,0)
        last=rows[-1]
        delta=[a-b for a,b in zip(last,first)]
        assert delta[0]==delta[1]+delta[2] and 0<=delta[3]<=delta[2]
        totals=[a+b for a,b in zip(totals,delta)]
        threads[str(t)]={'sampleCount':len(rows),'first':first,'last':last,'completedDelta':delta}
    return {'samples':samples,'threads':threads,'completedPrefix':dict(zip(('calls','avoided','attempted','wins'),totals)),'fraction':totals[1]/totals[0] if totals[0] else None}

out={}
for mode in ('off','on'):
    root=Path('pair-evidence')/mode
    log=root.joinpath('server.log').read_text(errors='replace').splitlines()
    cold=root.joinpath('cold-server.log').read_text(errors='replace').splitlines()
    result=json.loads(root.joinpath('result.json').read_text())
    motion=result['scheduleCASMotionLines']
    assert all(row in log for row in motion)
    out[mode]={k:summarize(read(lines,mode),k=='motion') for k,lines in (('fresh',log),('cold',cold),('motion',motion))}
    out[mode]['strictMotionGate']=result['strictMotionGate']
    for section in ('fresh','motion'):
        row=out[mode][section]['completedPrefix']
        assert row['calls']>0 and row['wins']>0,(mode,section,'actual native acquisition absent')
    assert out[mode]['cold']['completedPrefix']['calls']>0,(mode,'cold path absent')
out['caveat']='Counter rows are per-thread completed sampled prefixes; fresh/cold totals are lower bounds, motion between sampled snapshots only. CAS attempt reduction, not elapsed time or CPU claim. No scheduler wake is suppressed.'
Path('pair-evidence/native-schedule-read-cas.json').write_text(json.dumps(out,indent=2))
print('P121_STAGE650_NATIVE_CAS_ACTUAL',json.dumps(out,indent=2))
assert out['on']['fresh']['completedPrefix']['avoided']>0 and out['on']['motion']['completedPrefix']['avoided']>0,'candidate avoided CAS not observed in actual native motion'
