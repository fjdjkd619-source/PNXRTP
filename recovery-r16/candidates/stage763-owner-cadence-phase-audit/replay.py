#!/usr/bin/env python3
"""Independent Stage761 retrospective owner cadence vs native near readiness.

Run: python3 replay.py /local/exact-stage761-artifact.zip > result.json
This analyzes actual native server samples, NOT client rendering or causation.
No network, no modification, no resimulation. Time adjacency is not atomic.
"""
import sys, zipfile, io, hashlib, json, re, statistics, collections
from pathlib import Path
EXPECTED_SHA = '5098c863c944d44d88495df8a06b4370eae3ea700ef1ec5a8dda61250f1ed5a2'
PLAYERS={'R16FixtureA','R16FixtureB'}
ARMS=('off','on','off-cold','on-cold')
PREFIXES=('P121_TICK_SAMPLE ', 'P121_ACTUAL_LEVEL_CADENCE ', 'P121_SURVIVAL_STATE ', 'P121_NEAR_SAMPLE ')
def fields(line):
    return dict(re.findall(r'(\w+)=([^\s]+)',line))
def near(line, surv):
    m=re.fullmatch(r'P121_NEAR_SAMPLE center=(-?\d+),(-?\d+) ready=(\d+) sent=(\d+) demand=(\d+) holes=\[(.*?)\]', line)
    assert m, line
    cx,cz,ready,sent,demand=map(int,m.groups()[:5])
    assert ready==int(surv['nearReady']) and sent==int(surv['nearUsed'])
    assert cx==int(float(surv['x'])//16) and cz==int(float(surv['z'])//16)
    holes=[]
    pat=r'(-?\d+),(-?\d+):(\w+)/r(-?\d+)/d([01])/s([01])/q(\w+)/queued(true|false)/drive(-?\d+)/wait(.*?)/age(\d+)'
    payload=m.group(6)
    if payload:
        found=list(re.finditer(pat,payload))
        assert ', '.join(x.group() for x in found)==payload, payload
        for row in found:
            dx,dz,state,ceiling,d,s,req,queued,drive,wait,age=row.groups()
            dx,dz=int(dx),int(dz)
            assert abs(dx)<=1 and abs(dz)<=1
            holes.append({'root':[cx+dx,cz+dz], 'nativeState':state, 'ceiling':int(ceiling),'sent':int(s),'request':req,'queued':queued=='true','driven':int(drive),'wait':wait,'ageMs':int(age)})
    assert len(set(tuple(x['root']) for x in holes))==len(holes)
    assert len(holes)>=max(9-ready,9-sent)
    return holes
def shared_phase(d,t,states):
    # conservative phase boundaries for both client phase stamps
    for j,m in enumerate(('survival-walk','survival-sprint')):
        stamp=[t]+[int(s['atMs']) for s in states.values()]
        if all(v[j]['mode']==m and v[j]['wallStartMs']+100<=min(stamp) and max(stamp)<=v[j]['wallEndMs']-100 for v in d['phases'].values()):
            if all(s['survival']=='true' and s['flying']=='false' and (s['sprint']=='true')==(m=='survival-sprint') for s in states.values()):
                return m
    return None
def sample_groups(txt):
    group=None
    for l in txt.splitlines():
        # Require exactly the unprefixed native probe records; other async/interleaved logs ignored.
        pre=next((x for x in PREFIXES if l.startswith(x)),None)
        if pre is None:continue
        if pre==PREFIXES[0]:
            if group is not None:yield group
            group={'tick':fields(l),'survs':{},'near':{}}
        elif group is not None:
            if pre==PREFIXES[1]:
                assert 'cad' not in group
                group['cad']=fields(l)
            elif pre==PREFIXES[2]:
                f=fields(l)
                assert f['name'] in PLAYERS and f['name'] not in group['survs'] and 'last' not in group
                group['survs'][f['name']]=f
                group['last']=f['name']
            else:
                assert 'last' in group
                name=group.pop('last')
                assert name not in group['near']
                group['near'][name]=l
    if group is not None:yield group
def summarize(rs):
    return {'samples':len(rs),'nearPhysicalMissing':sum(r['physical']<9 for r in rs),
      'nearUsedMissing':sum(r['used']<9 for r in rs),'bothGrounded':sum(r['bothGrounded'] for r in rs),
      'rateGt1':sum(r['rate']>1 for r in rs),'rateRange':[min(r['rate'] for r in rs),max(r['rate'] for r in rs)] if rs else [],
      'levelLt18':sum(r['levelTPS']<18 for r in rs),'globalLt18':sum(r['globalTPS']<18 for r in rs),
      'activeLt2':sum(r['active']<2 for r in rs),'queuedPos':sum(r['queued']>0 for r in rs),
      'lastOwnerGt50':sum(r['lastOwnerTickMs']>=50 for r in rs),'lastOwnerMaxMs':max((r['lastOwnerTickMs'] for r in rs),default=0),
      'exactState5NeighborRows':sum(bool(r['state5Neighbor']) for r in rs),
      'exactState5NeighborPlayerRoots':sum(len(r['state5Neighbor']) for r in rs)}
def main(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==EXPECTED_SHA
    z=zipfile.ZipFile(io.BytesIO(raw))
    assert len(z.namelist())==len(set(z.namelist()))==60 and z.testzip() is None
    data={}
    for lab in ARMS:
        base='pair-evidence/'+lab+'/'
        result=json.loads(z.read(base+'result.json'))
        assert result['state']=='CLIENT_MOTION_COMPLETE' and result['serverExit']==0 and set(result['names'])==PLAYERS
        assert result['seed']==20261228 and result['stage761ConfiguredFlags']=={'earlyEvent':True,'verifyMirror':True,'nativeLayout':True,'rankOrAuthorityChange':False}
        assert result['localFixtureCoreSha']=='f7929303ecab41429aaab447e662071d0f473b3734f9561da2233bf83d109765' and result['adapterSha']=='37f426af95b0dea1543492027434aae55c95453e59d2496383e2a7fad310ab5f'
        assert z.read(base+'driver-exit.txt').strip()==b'0'
        txt=z.read(base+'server.log').decode()
        rows=[]
        for g in sample_groups(txt):
            if 'cad' not in g or set(g['survs'])!=PLAYERS or set(g['near'])!=PLAYERS:continue
            t=int(g['tick']['atMs']);c=g['cad'];s=g['survs']
            if max([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])-min([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])>200:continue
            phase=shared_phase(result,t,s)
            if phase is None:continue
            assert c['auto']=='true' and c['threaded']=='false' and c['base']=='1' and c['limit']=='20' and g['tick']['compute']=='2'
            hs={n:near(g['near'][n],s[n]) for n in sorted(PLAYERS)}
            exact=[]
            for n,holes in hs.items():
                for h in holes:
                    m=re.fullmatch(r'(-?\d+),(-?\d+)@5/8',h['wait'])
                    if h['nativeState']=='NEEDS_LIGHTING' and h['ceiling']==11 and m:
                        nx,nz=map(int,m.groups());assert abs(nx-h['root'][0])<=1 and abs(nz-h['root'][1])<=1
                        exact.append({'player':n,'root':h['root'],'neighbor':[nx,nz]})
            rows.append({'atMs':t,'sampleSpanMs':max([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()])-min([t,int(c['atMs'])]+[int(x['atMs']) for x in s.values()]),'phase':phase,'bothGrounded':all(x['grounded']=='true' for x in s.values()),'rate':int(c['rate']),'rateCounter':int(c['counter']),'lastOwnerTickMs':float(c['lastMs']),'levelTPS':float(c['levelTps']),'globalTPS':float(g['tick']['tps']),'active':int(g['tick']['active']),'queued':int(g['tick']['queued']),'physical':min(int(x['nearReady']) for x in s.values()),'used':min(int(x['nearUsed']) for x in s.values()),'state5Neighbor':exact})
        assert len({r['atMs'] for r in rows})==len(rows)
        data[lab]={'all':summarize(rows),'hole':summarize([r for r in rows if r['physical']<9]),'noHole':summarize([r for r in rows if r['physical']==9]),'rateGt1':summarize([r for r in rows if r['rate']>1]),'walk':summarize([r for r in rows if r['phase']=='survival-walk']),'sprint':summarize([r for r in rows if r['phase']=='survival-sprint']),'rows':rows}
    out=[r for d in data.values() for r in d['rows']]
    result={'scope':'native retrospective sample adjacency only; no causal timing, mobile rendering, scheduling efficacy, or release claim','sourceArtifact':18450295998,'outerSHA256':EXPECTED_SHA,'zipCRC':True,'all':summarize(out),'hole':summarize([r for r in out if r['physical']<9]),'rateGt1':summarize([r for r in out if r['rate']>1]),'maxSampleSpanMs':max(r['sampleSpanMs'] for r in out),'arms':data,'productionAcceptance':False}
    print(json.dumps(result,sort_keys=True,separators=(',',':')))
if __name__=='__main__':main(sys.argv[1])
