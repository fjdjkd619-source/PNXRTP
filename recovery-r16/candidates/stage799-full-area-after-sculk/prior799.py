#!/usr/bin/env python3
"""Read only pinned Stage796 stopped artifact, compare exact prior 1405 and 3143 maps."""
import gzip,io,json,pathlib,sys,zipfile
import authority_target as a
import proof
import target_support as t
OUTER='5183c9b3cae3629dec5eb23498507937deb3916ab07f3076ba234e444b005c5d'
RAW='24e322decf9de95bcaa962d87c0018f5b03fb0209d36c18d18a1e5665dfa4a7d'
ACK='23ed9ef5b8808dcbad2f7c9fd34bfee4e79199d6b197d3fef0eac79e4f4ff5a0'
POLICY='59ee95512445d156b60b6ac899702988a82d8ec104342ff5e04cad773fa94c7b'
P='saved-evidence/off/'
def strip_target(physical):
    return {k:v for k,v in physical.items() if k!='targetWitnesses'}
def extract(archive,earlier,hardware):
    assert len(archive)==41996817 and a.sha(archive)==OUTER
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        assert len(z.namelist())==len(set(z.namelist()))==143 and z.testzip() is None
        assert not any(n.startswith('saved-evidence/off-cold/') for n in z.namelist())
        q=json.loads(z.read(P+'pregen-result.json'))
        assert q['seed']==999 and q['state']=='STARTUP_TIMEOUT' and q['error']=='AssertionError: native durable failure'
        assert q['serverExit']==0 and not q['pass'] and z.read(P+'driver-exit.txt')==b'1\n'
        assert q['pins']['plugins/PNX-Terra-1.0.0.jar']=='079b54e6a621eba19896df845ecde2bb245c002d08564990abaf3e6b0f89a6f4'
        meta=json.loads(z.read(P+'stage796-authority-archives.json'));assert meta['marker'] is None
        cp=z.read(P+a.CHECK_ARCHIVE);tail=z.read(P+a.TAIL_ARCHIVE)
        for key,data in [('checkpoint',cp),('tail',tail)]:
            assert len(data)==meta[key]['gzipSize'] and a.sha(data)==meta[key]['gzipSha256']
        with gzip.open(io.BytesIO(cp),'rb') as c,gzip.open(io.BytesIO(tail),'rb') as w:
            phys=a.authority(c,w,hardware)
        for key in ('checkpoint','tail'):
            assert phys[key]['bytes']==meta[key]['rawSize'] and phys[key]['sha256']==meta[key]['rawSha256']
        assert phys['checkpoint']['watermark']==450021 and phys['tail']['frames']==429087 and phys['frames']==879108
        pol=z.read(P+a.POLICY);lines=pol.decode('ascii').splitlines()
        assert a.sha(pol)==POLICY==meta['policySHA256']==q['policyBefore']==q['policyAfter']
        assert len(lines)==7 and lines[:6]==earlier['policyLines'][:6]
        expected=a.sha(('immutable-base-v1\0'+q['pins']['engine/powernukkitx.jar']+'\0'+q['pins']['plugins/PNX-Terra-1.0.0.jar']).encode())
        assert lines[-1]==expected
        phys['policySHA256']=POLICY
        assert strip_target(phys)==q['physical']
        log=z.read(P+'server.log').decode('utf-8','strict')
        raw=proof.raw(log);ack=phys['acks']
        assert raw==q['raw'] and ack==q['acks'] and raw.keys()==ack.keys()
        assert len(raw)==3143 and a.maphash(raw)==RAW and a.maphash(ack)==ACK
        assert sum(v[0] for v in raw.values())==3415773
        assert all(tuple(map(int,k.split(','))) in proof.DISK for k in raw)
        assert len(earlier['raw'])==len(earlier['acks'])==1405
        assert earlier['raw'].keys()==earlier['acks'].keys()
        assert all(raw.get(k)==v for k,v in earlier['raw'].items()) and all(ack.get(k)==v for k,v in earlier['acks'].items())
        assert t.TARGET not in raw and t.TARGET not in ack
        witness=t.witness(phys,'old');assert witness['seq']==775664
        assert all(m in log for m in t.OLD_MARKS)
        inv=z.read(P+'stopped-world-inputs.json')
        assert len(json.loads(inv))==18344 and a.sha(inv)==q['checkpointProof']['stoppedStateSha256']
        snap=json.loads(inv)
        for suffix,pin in [('.wal',phys['tail']),('.wal.checkpoint',phys['checkpoint']),('.wal.generation-policy',{'bytes':len(pol),'sha256':POLICY})]:
            rows=[v for k,v in snap.items() if k.startswith('plugins/PNX-Terra/journal/') and k.endswith(suffix)]
            assert rows==[{'kind':'file','size':pin['bytes'],'sha256':pin['sha256']}]
        assert not any(k.startswith('plugins/PNX-Terra/journal/') and k.endswith('.compact') for k in snap)
        return {'raw':raw,'acks':ack,'oldWitness':witness,'checkpoint':phys['checkpoint'],'tail':phys['tail'],
                'logicalEvents':phys['frames'],'logicalSHA256':phys['logicalSHA256'],'uniqueLogicalIdentities':phys['uniqueLogicalIdentities'],
                'rawMapSHA256':RAW,'ackMapSHA256':ACK,'policyLines':lines,'policySHA256':POLICY,
                'priorArchiveSHA256':OUTER,'earlier1405Exact':True,'oldTargetAbsent':True,'sourceOnlyNoLevelDBTransplant':True}
if __name__=='__main__':
    assert len(sys.argv)==5
    p,earlier,out=map(pathlib.Path,sys.argv[1:4]);assert not out.exists()
    d=extract(p.read_bytes(),json.loads(earlier.read_text()),sys.argv[4])
    out.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
    print('P121_STAGE799_PRIOR_3143_EXACT',len(d['raw']),d['rawMapSHA256'],d['ackMapSHA256'],'oldTargetAbsent=true earlier1405=true')
