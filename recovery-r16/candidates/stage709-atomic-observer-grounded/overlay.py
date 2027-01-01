"""Read exact Stage703 adapter; emit local diagnostic-only jar, never touch production package."""
import json,hashlib,copy,pathlib,zipfile,sys
root=pathlib.Path('build709')
base=pathlib.Path('stage703/plugins/PNX-Terra-1.0.0.jar')
out=root/'observer-adapter.jar'
entry='org/powernukkitx/terra/RleDetachedCache.class'
oldSha='6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0'
oldClass='5181dd5c78646a5e93010b8d7139bfaab7ef40830ccf0ce7e20d09c8359c6f2f'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(base.read_bytes())==oldSha
changed=(root/'RleDetachedCache.class').read_bytes()
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out,'x') as w:
    assert len(z.namelist())==len(set(z.namelist()))==6337
    assert sha(z.read(entry))==oldClass and sha(changed)!=oldClass
    for e in z.infolist():w.writestr(copy.copy(e),changed if e.filename==entry else z.read(e))
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out) as w:
    assert z.namelist()==w.namelist() and w.testzip() is None
    diff={n for n in z.namelist() if sha(z.read(n))!=sha(w.read(n))}
    assert diff=={entry}
    assert sha(w.read(entry))==sha(changed)
    assert sha(w.read('org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.class'))=='b00e63edfae06e3437b807639e68540a04c614557bfd3d3da7b658abed3e0d94'
assert sha(base.read_bytes())==oldSha
proof={'scope':'local fixture observer only; not production adapter/kit; no release','baseAdapter':oldSha,'baseClass':oldClass,'overlayClass':sha(changed),'observerAdapter':sha(out.read_bytes()),'changedClasses':[entry],'unchangedEntries':6336,'exactInverseMethodProof':'P121_STAGE709_EXACT_METHOD_INVERSE RLE','productionAcceptance':False}
(root/'observer-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE709_OBSERVER_OVERLAY',json.dumps(proof,sort_keys=True))
