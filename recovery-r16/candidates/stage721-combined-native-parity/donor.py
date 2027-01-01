"""Stage721 exact Stage717 donor classes; Stage703 kit entries untouched except one +5 helpers."""
from pathlib import Path
import hashlib,json,zipfile,subprocess
root=Path('stage717-output')
sha=lambda b:hashlib.sha256(b).hexdigest()
archive=Path('recovery-r16/evidence/stage717-stable-be-slices-exact-native-evidence.json')
assert subprocess.check_output(['git','hash-object',str(archive)],text=True).strip()=='6a540ff52c7d577c1f484244699e9ef9a415f292'
evidence=json.loads(archive.read_text())
assert evidence['runId']==53205538452 and evidence['productionAcceptance'] is False
pairs=[v for v in evidence['jobs'] if v['sortFlag']=='true']
assert {v['artifactId'] for v in pairs}=={18427804930,18427229460}
assert all(all(p['rawExpectedSorted']==12 and p['canonicalExpected']==12 and p['exactAck']==12 for p in v['phases'].values()) for v in pairs)
changed='org/powernukkitx/level/format/leveldb/LevelDBChunkSerializer.class'
expected=pairs[0]['coreProof']
assert expected['baseCore']=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
assert expected['changedClass']==changed and expected['changedClassSHA']=='b5fd7765dbe7012e82eb8882e06bab73e150de156c968fbf307e0be0d844d810'
helpers=expected['addedHelperClasses'];assert len(helpers)==5
for pair in pairs:
    assert pair['coreProof']['changedClassSHA']==expected['changedClassSHA'] and pair['coreProof']['addedHelperClasses']==helpers
    zfile=Path('stage717-download')/(str(pair['artifactId'])+'.zip')
    assert sha(zfile.read_bytes())==pair['zipSHA256']==pair['loggedZipSHA256']
    with zipfile.ZipFile(zfile) as z:
        assert z.testzip() is None
        file=Path('stage717-output/LevelDBChunkSerializer.class')
        b=z.read('stage717-output/LevelDBChunkSerializer.class');assert sha(b)==expected['changedClassSHA']
        if file.exists():assert b==file.read_bytes()
        else:file.write_bytes(b)
        for k,h in helpers.items():
            dest=Path('stage717-classes')/k;b=z.read('stage717-classes/'+k)
            assert sha(b)==h
            if dest.exists():assert b==dest.read_bytes()
            else:dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
source=Path('recovery-r16/candidates/stage717-stable-be-slices/overlay.py')
assert subprocess.check_output(['git','hash-object',str(source)],text=True).strip()=="191ab4018deb12904fb0fa8b09176f777fb90934"
subprocess.run(['python3',str(source)],check=True)
proof=json.loads((root/'core-proof.json').read_text())
assert all(proof[k]==expected[k] for k in ('baseCore','changedClass','changedClassSHA','addedHelperClasses','unchangedEntries'))
print('P121_STAGE721_DONOR',json.dumps({'donorIds':[v['artifactId'] for v in pairs], 'exactEntryBytes':True,'coreProof':proof},sort_keys=True))
