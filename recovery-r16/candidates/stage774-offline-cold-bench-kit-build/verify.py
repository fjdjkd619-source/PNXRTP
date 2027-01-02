#!/usr/bin/env python3
"""Independent Stage774 inner ZIP member overlay verification against exact archived Stage757."""
import hashlib,io,json,re,stat,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
CHANGED={'ENGINE_SHA256SUMS','MANIFEST.json','SHA256SUMS','plugins/PNXRTP-1.2.0-P121.jar','start-offline-prewarm-bench.sh'}
ADDED={'STAGE774-OFFLINE-COLD-BENCHMARK-RU.md'}
def inner(outer):
    assert len(outer)==122467375 and H(outer)=='aeef2bea5704859e33e3d558d211b767147b1ee429f48bc517038d1933177fd3'
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        assert z.testzip() is None
        b=z.read('stage757-output/PNXRTP-STAGE757-OFFLINE-BENCHMARK-ONLY.zip')
    assert len(b)==122460623 and H(b)=='ab790a2ee602877c0da5045cca849f6945a3fc67899b595e0d8f92b53dba809c'
    return b
def inspect(outer,archive,local,actual):
    with zipfile.ZipFile(io.BytesIO(inner(outer))) as z,zipfile.ZipFile(io.BytesIO(archive)) as r:
        old={i.filename:i for i in z.infolist()}
        new={i.filename:i for i in r.infolist()}
        assert len(old)==len(z.infolist())==1990 and len(new)==len(r.infolist())==1991
        assert z.testzip() is None and r.testzip() is None
        assert set(new)==set(old)|ADDED and set(new)-set(old)==ADDED
        bodydelta=set()
        oldhash={};newhash={}
        for n,i in old.items():
            j=new[n];assert i.external_attr==j.external_attr and i.create_system==j.create_system
            assert i.is_dir()==j.is_dir()
            a,b=z.read(n),r.read(n)
            if a!=b:bodydelta.add(n)
            if not i.is_dir():oldhash[n]=H(a);newhash[n]=H(b)
        for n in ADDED:
            assert stat.S_IFMT(new[n].external_attr>>16)==stat.S_IFREG and (new[n].external_attr>>16)&0o777==0o644
            newhash[n]=H(r.read(n))
        assert bodydelta==CHANGED and len(oldhash)==1987 and len(newhash)==1988
        delta={n:[oldhash[n],newhash[n]] for n in sorted(CHANGED)}
        added={n:newhash[n] for n in ADDED}
        assert actual['changedOldNewSha256']==local['changedOldNewSha256']==delta
        assert actual['addedSha256']==local['addedSha256']==added
        def table(z,name,m,complete=False):
            rows=[l.split('  ',1) for l in z.read(name).decode().splitlines()]
            assert all(len(row)==2 and re.fullmatch('[a-f0-9]{64}',row[0]) and row[1] in m and m[row[1]]==row[0] for row in rows)
            paths=[row[1] for row in rows];assert len(paths)==len(set(paths))
            if complete:assert set(paths)==set(m)-{'SHA256SUMS'}
            return rows
        e0=table(z,'ENGINE_SHA256SUMS',oldhash);e1=table(r,'ENGINE_SHA256SUMS',newhash)
        assert len(e0)==len(e1)==1935 and [x[1] for x in e0]==[x[1] for x in e1]
        assert [x[1] for x,y in zip(e0,e1) if x!=y]==['plugins/PNXRTP-1.2.0-P121.jar']
        a0=table(z,'SHA256SUMS',oldhash,True);a1=table(r,'SHA256SUMS',newhash,True)
        assert len(a0)==1986 and len(a1)==1987 and [x[1] for x in a1]==[x[1] for x in a0]+sorted(ADDED)
        m0,m1=[json.loads(s.read('MANIFEST.json')) for s in (z,r)]
        assert m1['priorStage757OfflineBenchmark']==m0['offlineBenchmark']
        assert all(m1[n]==v for n,v in m0.items() if n not in {'offlineBenchmark','status','candidateLabel','pregenPlugin'})
        m=m1['offlineBenchmark'];assert not m['defaultEnabled'] and m['freshColdOnRejected'] and m['explicitResumeOnly'] and m['baseOverlapEnabledInBothArms'] and not m['release'] and not m['deploymentAuthorized']
        assert m1['productionAcceptance'] is False and m1['strictStoppedPhysicalGate'].startswith('RED 60;')
        assert {'worlds/world/config.json'}=={n for n in newhash if n.startswith('worlds/')}
        assert newhash['plugins/PNXRTP-1.2.0-P121.jar']=='2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941'
        assert actual['archiveSha256']==H(archive) and actual['archiveBytes']==len(archive)
        assert actual['twoIndependentSerializationsEqual'] is True
        assert all(actual[x] is False for x in ('productionAcceptance','realHostAccessed','runtimeExecuted','foregroundEquivalenceClaim','currentSourceRebuilt'))
        return {'scope':'Separate optional Stage774 build-only audit, no runtime or deployment','baseSha256':H(inner(outer)),'archiveSha256':H(archive),'archiveBytes':len(archive),'localArchiveSha256':local['archiveSha256'],'sameLocalFullZip':H(archive)==local['archiveSha256'],'allBodyDeltasExactAgainstLocal':True,'unchangedFiles':1982,'allExistingModesAndCreateSystemExact':True,'oldEntries':len(old),'newEntries':len(new),'engineHashRows':len(e1),'archiveHashRows':len(a1),'changedOldNewSha256':delta,'addedSha256':added,'productionAcceptance':False}
if __name__=='__main__':
    assert len(sys.argv)==5
    b,a,l,p=map(Path,sys.argv[1:])
    print(json.dumps(inspect(b.read_bytes(),a.read_bytes(),json.loads(l.read_text()),json.loads(p.read_text())),indent=2,sort_keys=True))
