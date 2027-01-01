"""Strict independent real native spawn proof. Native helper records actual Player state."""
import sys,json,re,math
from pathlib import Path
ROW=re.compile(r'P121_STAGE677_(READY|COMMIT|FIRST) player=(R16Fixture[AB]) atMs=(\d+) x=([-\d.]+) y=([-\d.]+) z=([-\d.]+) verified=(true|false) health=([-\d.]+) played=(true|false) spawned=(true|false) sent=(\d+) threshold=(\d+)\s*$')
def parse(log):
    out=[]
    for line in log.splitlines():
        if 'P121_STAGE677_' not in line:continue
        m=ROW.search(line)
        if not m:raise ValueError('malformed native witness: '+line[:400])
        kind,player,ms,x,y,z,verified,health,played,spawned,sent,threshold=m.groups()
        out.append(dict(kind=kind,player=player,ms=int(ms),xyz=[float(x),float(y),float(z)],
                        verified=verified=='true',health=float(health),played=played=='true',
                        spawned=spawned=='true',sent=int(sent),threshold=int(threshold)))
    return out
def player(rows):
    issues=[]
    commits=[r for r in rows if r['kind']=='COMMIT']
    first=[r for r in rows if r['kind']=='FIRST']
    if len(commits)!=1 or len(first)!=1:return dict(pass_=False,issues=['nonunique/missing actual COMMIT or FIRST'],rows=rows)
    c,f=commits[0],first[0]
    ri=[r for r in rows[:rows.index(c)] if r['kind']=='READY']
    if not ri:return dict(pass_=False,issues=['missing prior actual READY'],rows=rows)
    r=ri[-1]
    if not (rows.index(r)<rows.index(c)<rows.index(f) and r['ms']<=c['ms']<=f['ms']):issues.append('wrong native order')
    if not all(q['verified'] and q['health']>0 and all(math.isfinite(x) for x in q['xyz']) for q in (r,c,f)):issues.append('unverified or dead actual position')
    if r['spawned'] or c['spawned'] or not f['spawned']:issues.append('wrong spawned flag')
    if c['sent']<c['threshold'] or c['threshold']<=0:issues.append('native sent threshold not met')
    if not all(abs(v-w)<1e-4 for v,w in zip(r['xyz'],c['xyz'])):issues.append('READY position differs from COMMIT')
    if not all(abs(v-w)<1e-4 for v,w in zip(c['xyz'],f['xyz'])):issues.append('COMMIT differs from actual post-first-spawn player')
    return dict(pass_=not issues,issues=issues,ready=r,commit=c,actual=f)
def run(root):
    issues=[]; arms={}
    for mode in ('off','on'):
        d=root/mode; phases={};arms[mode]=phases
        try:
            r=json.loads((d/'result.json').read_text())
            expected=['R16FixtureA','R16FixtureB'] if r['dual'] else ['R16FixtureA']
        except Exception as e:
            issues.append(mode+': missing/invalid result '+str(e));continue
        for phase,name in [('fresh','server.log'),('cold','cold-server.log')]:
            try:
                rows=parse((d/name).read_text(errors='replace'))
                if {row['player'] for row in rows}!=set(expected):raise ValueError('actual native player set mismatch')
                players={name:player([row for row in rows if row['player']==name]) for name in expected}
                phases[phase]=players
                for n,p in players.items():
                    if not p['pass_']:issues.append(mode+'/'+phase+'/'+n+': '+str(p['issues']))
            except Exception as e:issues.append(mode+'/'+phase+': '+str(e))
    report={'pass':not issues,'issues':issues,'arms':arms}
    root.mkdir(exist_ok=True,parents=True)
    (root/'spawn-safe-actual.json').write_text(json.dumps(report,indent=2))
    print('P121_STAGE677_ACTUAL',json.dumps(report,separators=(',',':')))
    return report['pass']
def selftest():
    line=lambda kind,spawned,sent,y=70,v='true':f'P121_STAGE677_{kind} player=R16FixtureA atMs=12 x=0.5 y={y}.0 z=0.5 verified={v} health=20.0 played=false spawned={spawned} sent={sent} threshold=56'
    good=[line('READY','false',1),line('COMMIT','false',56),line('FIRST','true',56)]
    assert player(parse('\n'.join(good)))['pass_']
    for changed in [good[1:],good[:2],good[:2]+[line('FIRST','true',56,-65,'false')],good[:1]+[line('COMMIT','false',55)]+good[2:]]:
        assert not player(parse('\n'.join(changed)))['pass_']
    try:parse(good[0][:-5])
    except ValueError:pass
    else:raise AssertionError('malformed witness accepted')
    print('P121_STAGE677_ANALYZER_CONTRACT_PASS')
if __name__=='__main__':
    if sys.argv[1]=='--selftest':selftest()
    else:sys.exit(0 if run(Path(sys.argv[1])) else 1)
