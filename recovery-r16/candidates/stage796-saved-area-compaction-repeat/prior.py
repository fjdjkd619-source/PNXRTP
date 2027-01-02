#!/usr/bin/env python3
"""Read only exact prior failed r512 audit artifact. No world/DB transplant."""
import hashlib,io,json,pathlib,re,sys,zipfile
import authority,proof
OUTER='28769c1a30a08f4e00b2464571ff82961b16f487c25c484f55e5bfcd5953a3e7'
RAW='63baa9ee63793161c6adb935e0cc3415067084019bded53750623781600ae9c9'
ACK='1cd406f20e3635ee39fc06bcedb1d108a55df89ff1a60f9b8eff1a023bb18567'
POLICY='fe12bb22923b896d2d2bc6bb66d42d81068fef17570cbc16e0be9112ef9369bf'
PREFIX='saved-evidence/off/'

def extract(b):
    assert len(b)==27562878 and authority.sha(b)==OUTER
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert len(z.namelist())==len(set(z.namelist()))==131 and z.testzip() is None
        a=json.loads(z.read(PREFIX+'pregen-result.json'))
        assert a['seed']==999 and a['state']=='STARTUP_TIMEOUT' and not a['pass'] and a['serverExit']==0
        assert a['error']=='RuntimeError: offline 145 minute cutoff; graceful stop required'
        assert a['raw'].keys()==a['acks'].keys()==a['physical']['acks'].keys()
        assert a['acks']==a['physical']['acks'] and len(a['raw'])==1405
        assert a['raw']==proof.raw(z.read(PREFIX+'server.log').decode('utf-8','strict'))
        assert authority.maphash(a['raw'])==RAW
        assert authority.maphash({k:[proof.WORLD,v] for k,v in a['acks'].items()})==ACK
        assert sum(v[0] for v in a['raw'].values())==1492231
        assert all(tuple(map(int,k.split(','))) in proof.DISK for k in a['raw'])
        policy=z.read(PREFIX+'stopped-native.generation-policy')
        assert authority.sha(policy)==POLICY==a['policyBefore']==a['policyAfter']
        lines=policy.decode('ascii').splitlines();assert len(lines)==7
        assert lines[:2]==['pnxterra-generation-policy-v1','immutable-base-v1']
        return {'raw':a['raw'],'acks':a['acks'],'rawMapSHA256':RAW,'ackMapSHA256':ACK,
                'policyLines':lines,'priorArchiveSHA256':OUTER,'priorRun':53301204717,
                'priorStrictRedRetained':True,'priorPhysicalCRCVerifiedInIndependentArchive':True,
                'sourceOnlyNoLevelDB':True}

if __name__=='__main__':
    a,b=map(pathlib.Path,sys.argv[1:]);assert not b.exists()
    d=extract(a.read_bytes());b.write_text(json.dumps(d,indent=2))
    print('P121_STAGE796_PRIOR_MAP_EXACT',len(d['raw']),d['rawMapSHA256'],d['ackMapSHA256'])
