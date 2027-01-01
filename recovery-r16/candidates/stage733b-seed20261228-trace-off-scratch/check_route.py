#!/usr/bin/env python3
"""Stage733b single seed route prerequisite; rerun the exact Stage732 pure pair gate."""
from pathlib import Path
import ast,json,sys,hashlib
root=Path(sys.argv[1])/'pair-evidence';out=Path(sys.argv[2]);seed=int(sys.argv[3])
assert seed==20261228,'exploratory subset excludes seed999 (cold route red)'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=root/'paired-stage732.json'
assert sha(p)=='3e5d52b1c83804349515276891c6608a05cf1531e2c73f65b88d057c6a20a37c'
report=json.loads(p.read_text())
assert not report['productionAcceptance'] and report['routeStartComparable'] and not report['issues']
# Cold summary intentionally omits coTravel; use the exact raw cold driver and
# original pure pairPass instead of inferring success from a transport marker.
source=Path('recovery-r16/candidates/stage732-native-cooperative-route/analyze.py')
assert sha(source)=='fef21d1d068afd107a521d5f4e5b0775a81625606658efb646d6ff27393012e6'
tree=ast.parse(source.read_text())
fn=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pairPass'];assert len(fn)==1
scope={'PHASES':('survival-walk','survival-sprint')}
exec(compile(ast.Module(body=fn,type_ignores=[]),str(source),'exec'),scope)
pairPass=scope['pairPass']
pins={('fresh','off'):'374d81efb279d00acbacee2c89c440aa1f5d79188368dc406f3d741fc18f45c8',
('fresh','on'):'0ed6db9a2c68d5860aebd9ac31ce1df551998a53135b5927b0b27c5d8ac5939b',
('cold','off'):'b47d6a017c8d1079430d971e81f866442214a62306b062359fe785f92c1da235',
('cold','on'):'fd5721e792409b3f59dc23db1aa47e78ed1b755bff6adc64333a4db1bf6f6991'}
rows={}
for phase,key in [('fresh','motion'),('cold','coldMotion')]:
    rows[phase]={}
    for arm in ('off','on'):
        m=report[key][arm]
        assert m['routeProtocolComplete'] and m['coTravelPass'],(seed,phase,arm,'actual Stage732 co-travel route not ready')
        directory=root/(arm if phase=='fresh' else arm+'-cold');raw=directory/'result.json'
        assert sha(raw)==pins[phase,arm]
        d=json.loads(raw.read_text())
        assert d['seed']==seed and d['arm']==arm and d['cold']==(phase=='cold') and d['state']=='CLIENT_MOTION_COMPLETE' and not d['error']
        assert d['serverExit']==0 and d['clientExit']=={'R16FixtureA':0,'R16FixtureB':0} and (directory/'driver-exit.txt').read_text().strip()=='0'
        assert d['cooperativeWitness']==m['cooperativeWitness'] and d['finalDrainHealth']==m['finalDrainHealth'] and d['phases']==m['phases']
        if phase=='fresh':assert d['coTravel']==m['coTravel']
        assert pairPass(d),'exact original Stage732 route/pair gate must pass raw driver'
        assert set(d['phases'])=={'R16FixtureA','R16FixtureB'}
        for name in d['names']:
            assert [v['mode'] for v in d['phases'][name]]==['survival-walk','survival-sprint']
            assert all(v['allSurvivalNonflight'] and v['minHealth']>0 for v in d['phases'][name])
        rows[phase][arm]={'routeProtocolComplete':True,'coTravelPass':True,'originalPairPassReexecuted':True,'sourceStrictNearMotion':m['strictNearMotion'],'driverSha':sha(raw),'coTravel':d['coTravel']}
result={'priorRun':53211493446,'artifactId':18430887194,'seed':seed,'routeReportSha':sha(p),'actualRouteReady':True,'rows':rows,
        'scope':'route validity/co-travel only; no prior full speed acceptance required; exploratory seed20261228 only, seed999 cold still red'}
out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('P121_STAGE733B_PRIOR_ROUTE',json.dumps(result,sort_keys=True))
