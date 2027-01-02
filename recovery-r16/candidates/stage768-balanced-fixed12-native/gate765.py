#!/usr/bin/env python3
"""Pin both actual Stage765 mechanism archives before any timed run."""
import hashlib,json,sys,zipfile
from pathlib import Path
PINS={
 999:(18453678276,6455101,'03c1d08bf39d1a60435609491ca83f24d8263ef860372c994b19c85059f415b4'),
 20261228:(18454016075,7244882,'c98559c8a1184bfd0b91599f524147b3ade4b4397a2db8946fef6059d537915c'),
}
BASE=Path('recovery-r16/candidates/stage765-fixed12-native-scaffold')
expected=json.loads((BASE/'final-artifact-pins.json').read_text())
for seed,(artifact,size,digest) in PINS.items():
    p=Path(sys.argv[1])/f'mechanism-{seed}.zip'
    assert p.is_file() and not p.is_symlink() and p.stat().st_size==size
    with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
    with zipfile.ZipFile(p) as z:
        names=z.namelist();assert len(names)==len(set(names)) and z.testzip() is None
        report=json.loads(z.read('pair-evidence/stage765-paired-proof.json'))
        assert report['functionalPaired'] and report['specificFreshProcessPositive'] and report['specificFixedWindowPositive']
        assert not report['issues'] and not report['productionAcceptance'] and not report['selected']
        assert all(v['common']==12 and not v['mismatches'] for v in report['fixedEquivalence'].values())
        for arm in ('off','on'):
            r=report['arms'][arm];d=r['driver']
            assert d['seed']==seed and d['trace']=='true' and d['artifactPins']==expected and not d['failed']
            for phase in ('fresh','cold'):
                x=r[phase]
                marks=x['nativeWorkerTraceInsideFixedWindow']
                if phase=='fresh' and arm=='on':
                    assert {(v['worker'],v['hit']) for v in marks}=={(0,False),(0,True),(1,False),(1,True)}
                else: assert not marks and not x['nativeWorkerTrace']
                assert len(x['independentRaw'])==12 and len(x['independentWAL']['allAcks'])>=12
    print(f'P121_STAGE768_MECHANISM_PIN seed={seed} artifact={artifact} sha256={digest} physicalProof=True bothWorkers=True')
