#!/usr/bin/env python3
"""Independent Stage774 actual hosted archive replay; only byte/archive and stub checks."""
import hashlib,io,json,os,subprocess,sys,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
OUTER_SHA='66924cbf47cf3d970ea8ac175430f26171a14e36bd93288bc12dfdec643fcde5'
OUTER_SIZE=122471273
INNER_NAME='PNXRTP-STAGE774-OFFLINE-COLD-BENCHMARK-ONLY.zip'
INNER_SHA='9e2d65b5eabb565d1078ca093d3c8a45199afbc372ef527be4f95a7dc06aa46d'
INNER_SIZE=122465438
CAND_SHA='8df7ca52b60e7bbffee0952d6f8b0155db3c18864a5e427f7180ce2d40c351e0'
PLUGIN_SHA='2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941'
PLUGIN='plugins/PNXRTP-1.2.0-P121.jar'
WRAPPER='start-offline-prewarm-bench.sh'
LAUNCHER='start-immutable-new-world.sh'
LOG=b'STAGE774_WRAPPER_CONTRACT_PASS freshColdOnRejected=true resumeExplicitOnly=true baseOverlapBoth=true inheritedOverridesRejected=true isolatedPath=true noJava=true\n'
def gitblob(b):return hashlib.sha1(('blob %s\0'%len(b)).encode()+b).hexdigest()
def audit(actual,base,candidate,verify_src,local_src,wrapper_src):
    assert gitblob(verify_src)== '36e81ad6907c855cb7db3e1e13f2d40d4ee72c33'
    assert gitblob(local_src)== '407a85db71f7d5090fa7201eb2021b55e79554bd'
    assert gitblob(wrapper_src)== 'b4551c6d7f18ec74d2520f11b0cfc2f4ff1157fa'
    assert len(actual)==OUTER_SIZE and H(actual)==OUTER_SHA
    assert len(candidate)==55688 and H(candidate)==CAND_SHA
    verify_ns={'__name__':'notmain'}
    exec(compile(verify_src,'verify.py','exec'),verify_ns)
    local=json.loads(local_src)
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        names=z.namelist()
        assert len(names)==len(set(names))==5 and z.testzip() is None
        assert set(names)=={INNER_NAME,INNER_NAME+'.sha256','verification.json','independent-overlay-proof.json','wrapper-contract.log'}
        entry_hashes={n:{'sha256':H(z.read(n)),'bytes':len(z.read(n))} for n in names}
        a=z.read(INNER_NAME)
        assert len(a)==INNER_SIZE and H(a)==INNER_SHA
        assert z.read(INNER_NAME+'.sha256')==(INNER_SHA+'  '+INNER_NAME+'\n').encode()
        assert z.read('wrapper-contract.log')==LOG
        issued=json.loads(z.read('verification.json'));provided=json.loads(z.read('independent-overlay-proof.json'))
        assert issued==local
    replay=verify_ns['inspect'](base,a,local,issued)
    assert replay==provided and replay['sameLocalFullZip']
    with zipfile.ZipFile(io.BytesIO(candidate)) as c,zipfile.ZipFile(io.BytesIO(a)) as n,zipfile.ZipFile(io.BytesIO(verify_ns['inner'](base))) as b:
        assert c.testzip() is None and n.testzip() is None and b.testzip() is None
        newjar=c.read('stage762-output/PNXRTP-Stage762-OFFLINE-UNACCEPTED.jar')
        assert len(newjar)==51235 and H(newjar)==PLUGIN_SHA and n.read(PLUGIN)==newjar
        assert len(c.namelist())==len(set(c.namelist()))==9
        with zipfile.ZipFile(io.BytesIO(newjar)) as j,zipfile.ZipFile(io.BytesIO(b.read(PLUGIN))) as old:
            assert j.testzip() is None and old.testzip() is None and len(j.namelist())==28 and len(old.namelist())==27
            common=set(j.namelist())&set(old.namelist())
            added=set(j.namelist())-set(old.namelist());removed=set(old.namelist())-set(j.namelist())
            changed={k for k in common if j.read(k)!=old.read(k)}
            assert len(common-changed)==23 and not removed
            assert added=={'ru/leshaxarisha/pnxrtp/Stage762BatchPipeline.class'}
            assert changed=={'ru/leshaxarisha/pnxrtp/PNXRTP$1.class','ru/leshaxarisha/pnxrtp/PNXRTP$SavedPoint.class','ru/leshaxarisha/pnxrtp/PNXRTP$WorldIndex.class','ru/leshaxarisha/pnxrtp/PNXRTP.class'}
            assert j.read('plugin.yml')==old.read('plugin.yml')
        assert n.read(WRAPPER)==wrapper_src and b.read(WRAPPER)!=wrapper_src
        assert n.read(LAUNCHER)==b.read(LAUNCHER)
        assert H(n.read(LAUNCHER))=='3d153b86f22f052c82106d7b9d75dda91a5950214584fe48a91f48a09e5bbd24'
        exact_config={k:H(n.read(k)) for k in ('pnx.yml','server.properties','worlds/world/config.json',LAUNCHER,'powernukkitx.jar','plugins/PNX-Terra-1.0.0.jar','STAGE757-OFFLINE-BENCHMARK-RU.md')}
        assert all(H(b.read(k))==v for k,v in exact_config.items())
        m=json.loads(n.read('MANIFEST.json'));bm=json.loads(b.read('MANIFEST.json'))
        assert m['priorStage757OfflineBenchmark']==bm['offlineBenchmark']
        assert m['offlineBenchmark']['property']=='pnxrtp.stage762.offlinePersistedBatchPipeline'
        assert m['offlineBenchmark']['baseProperty']=='pnxrtp.stage738.offlineProbePipeline'
        assert m['offlineBenchmark']['manualSpawnOnly'] and m['offlineBenchmark']['noPlayers'] and m['offlineBenchmark']['explicitResumeOnly'] and m['offlineBenchmark']['freshColdOnRejected']
        assert not m['offlineBenchmark']['defaultEnabled'] and not m['offlineBenchmark']['release'] and not m['offlineBenchmark']['deploymentAuthorized'] and not m['productionAcceptance']
        assert m['accessDefaults']==bm['accessDefaults'] and m['networkDefaults']==bm['networkDefaults']
    w=wrapper_src.decode()
    assert '^nexuz-bench-stage774-' in w and 'pnx.fix' in w and '! -L .pnxterra-nexuz-bench' in w and 'cmp -s .pnxterra-nexuz-bench' in w
    assert w.count('export JDK_JAVA_OPTIONS=')==1 and w.count('exec bash "$root/start-immutable-new-world.sh" "$1"')==1
    # Actual archived wrapper tail executed exactly, no filesystem/runtime entry. Full
    # path/marker shell stub already ran on hosted runner as exact LOG above.
    tail=w[w.index('[[ $# == 3'):]
    tail='set -euo pipefail\nroot="/fixture"\nfunction exec(){ printf "CALL %s %s\\n" "$*" "$JDK_JAVA_OPTIONS"; }\n'+tail
    env={k:v for k,v in os.environ.items() if k not in ('JAVA_TOOL_OPTIONS','_JAVA_OPTIONS','JDK_JAVA_OPTIONS')}
    for ph,arm in [('fresh','cold-off'),('resume','cold-off'),('resume','cold-on')]:
        p=subprocess.run(['bash','-c',tail,'stub',ph,arm,'offline-only-no-players'],env=env,capture_output=True,text=True)
        assert p.returncode==0 and f'CALL bash /fixture/start-immutable-new-world.sh {ph} -Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline={str(arm=="cold-on").lower()}' in p.stdout
    bad=[[],['fresh'],['resume','cold-on'],['auto','cold-on','offline-only-no-players'],['fresh','cold-on','offline-only-no-players'],['fresh','on','offline-only-no-players'],['fresh','off','offline-only-no-players'],['resume','on','offline-only-no-players'],['resume','cold-on','arbitrary'],['resume','cold-on','offline-only-no-players','extra'],['resume','offline-only-no-players']]
    for argv in bad:
        p=subprocess.run(['bash','-c',tail,'stub',*argv],env=env,capture_output=True,text=True)
        assert p.returncode!=0 and 'CALL' not in p.stdout
    for k in ('JAVA_TOOL_OPTIONS','_JAVA_OPTIONS','JDK_JAVA_OPTIONS'):
        p=subprocess.run(['bash','-c',tail,'stub','resume','cold-on','offline-only-no-players'],env={**env,k:'-Dpnxrtp.stage762.offlinePersistedBatchPipeline=true'},capture_output=True,text=True)
        assert p.returncode!=0 and 'CALL' not in p.stdout
    return {'scope':'Actual hosted Stage774 build-only independent archived ZIP replay; no runtime, delivery, Nexuz, or release','run':53275191999,'job':164984895828,'artifact':18455893523,'sourceHead':'a2e64edfb3eafa6aec57291b6a7ca6bf6158a521','outerSha256':OUTER_SHA,'outerBytes':OUTER_SIZE,'outerMemberHashes':entry_hashes,'outerAndInnerAndCandidateZipCRC':True,'exactHostedVsLocalWholeZip':True,'recomputedHostedOverlayProof':replay,'exactCandidateJarBytes':True,'candidateJarUnchangedMembers':23,'candidateJarChangedMembers':sorted(changed),'candidateJarAddedMembers':sorted(added),'launcherConfigPinsExact':exact_config,'wrapperGitBlob':gitblob(wrapper_src),'actualFullHostedStubLog':LOG.decode().strip(),'archivedWrapperTailPositive':3,'archivedWrapperTailNegative':14,'actualHostAccessed':False,'runtimeExecuted':False,'productionAcceptance':False}
if __name__=='__main__':
    assert len(sys.argv)==7
    print(json.dumps(audit(*(Path(p).read_bytes() for p in sys.argv[1:])),indent=2,sort_keys=True))
