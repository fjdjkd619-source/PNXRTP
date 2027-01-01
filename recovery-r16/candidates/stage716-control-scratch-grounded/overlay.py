"""Read exact Stage713 validated adapter; emit local diagnostic-only jar, never touch production package."""
import json,hashlib,copy,pathlib,zipfile,sys
root=pathlib.Path('build709')
base=root/'stage713-donor.jar'
out=root/'observer-adapter.jar'
entry='org/powernukkitx/terra/RleDetachedCache.class'
oldSha='7f70a68cc6dbdebde2ec78c36d08d76d281524c6cd6efb4bf35eac5f43d294a6'
oldClass='5181dd5c78646a5e93010b8d7139bfaab7ef40830ccf0ce7e20d09c8359c6f2f'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(base.read_bytes())==oldSha
changed=(root/'RleDetachedCache.class').read_bytes()
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out,'x') as w:
    assert len(z.namelist())==len(set(z.namelist()))==6339
    assert sha(z.read(entry))==oldClass and sha(changed)=='383dd48c7818ab043890af1741c98ece5af428a02b612d22ed8d572a1541bd01'
    for e in z.infolist():w.writestr(copy.copy(e),changed if e.filename==entry else z.read(e))
with zipfile.ZipFile(base) as z,zipfile.ZipFile(out) as w:
    assert z.namelist()==w.namelist() and w.testzip() is None
    diff={n for n in z.namelist() if sha(z.read(n))!=sha(w.read(n))}
    assert diff=={entry}
    assert sha(w.read(entry))==sha(changed)
    assert sha(w.read('org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.class'))=='c9be371d0245ca353258e081b1a9d8991a711408759eeccee30fbc6897eb8bd1'
    assert sha(w.read('org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.class'))=='b00e63edfae06e3437b807639e68540a04c614557bfd3d3da7b658abed3e0d94'
assert sha(base.read_bytes())==oldSha
proof={'scope':'local fixture observer only; not production adapter/kit; no release','baseAdapter':oldSha,'baseClass':oldClass,'overlayClass':sha(changed),'observerAdapter':sha(out.read_bytes()),'changedClasses':[entry],'unchangedEntries':6338,'exactInverseMethodProof':'P121_STAGE709_EXACT_METHOD_INVERSE RLE','productionAcceptance':False}
(root/'observer-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE716_OBSERVER_OVERLAY',json.dumps(proof,sort_keys=True))
