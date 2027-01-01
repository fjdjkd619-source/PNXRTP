from pathlib import Path
import re,sys,json
root=Path(sys.argv[1])
def read(mode):
    p=root/mode/'server.log'
    if not p.exists():return {}
    s=p.read_text(errors='replace');rows=[]
    for line in s.splitlines():
        p=re.search(r'(P121_STAGE674_(?:INJECT|LEAF))\s+(.+)',line)
        if p:rows.append((p[1],dict(re.findall(r'(\w+)=([^\s]+)',p[2])),line))
    a=[(r,l) for k,r,l in rows if k.endswith('INJECT') and r.get('phase')=='before']
    b=[(r,l) for k,r,l in rows if k.endswith('INJECT') and r.get('phase')=='after']
    if len(a)!=1 or len(b)!=1:return {'missingOrAmbiguous':len(a)+len(b)}
    before,line=a[0];after,other=b[0];target=before['target'];leaf=before['leaf']
    x,z=target.split(',')
    if after.get('target')!=target or after.get('leaf')!=leaf:return {'identityMismatch':True}
    marks=[(r,l) for k,r,l in rows if k.endswith('LEAF') and r.get('target')==target and r.get('leaf')==leaf]
    de=[(r,l) for r,l in marks if r['phase']=='defer' and r['pending']=='true' and r['available']=='false']
    replay=[(r,l) for r,l in marks if r['phase']=='replay' and r['pending']=='false' and r['available']=='true']
    ack=[l for l in s.splitlines() if f'P121_REFINED_ACK_PROOF x={x} z={z} ' in l]
    raw=[l for l in s.splitlines() if f'P121_REFINED_RAW_PROOF x={x} z={z} ' in l]
    corresponding=[(r,l) for r,l in replay if any(r['seq']==d['seq'] for d,_ in de)]
    order=bool(raw and ack and corresponding and s.index(other)<s.index(raw[0])<s.index(ack[0])<s.index(corresponding[0][1]))
    return dict(before=before,after=after,defer=[r for r,l in de],replay=[r for r,l in corresponding],raw=len(raw),ack=len(ack),proofReplayOrder=order,
                mismatch=bool(re.search(r'projected-cell hash mismatch.*ChunkPos\[x='+re.escape(x)+r', z='+re.escape(z)+r'\]',s)),halt='HALTED' in s)
d={mode:read(mode) for mode in ('off','on')}
a,b=d['off'],d['on']
d['actualTargetGuardPass']=bool(a.get('after',{}).get('update')=='true' and a.get('after',{}).get('exact')=='false' and a.get('mismatch') and a.get('halt') and a.get('ack')==0 and b.get('after',{}).get('update')=='false' and b.get('after',{}).get('exact')=='true' and b.get('proofReplayOrder'))
(root/'stage674-leaf-exact-guard.json').write_text(json.dumps(d,indent=2))
print('P121_STAGE674_EXACT',json.dumps(d,indent=2))
assert d['actualTargetGuardPass'],'No exact actual native guard/ACK/replay witness; inconclusive and not release'
