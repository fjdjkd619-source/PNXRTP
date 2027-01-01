#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,zipfile
old=Path(sys.argv[1]);candidate=Path(sys.argv[2]);out=Path(sys.argv[3])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(old.read_bytes())=='0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74'
pkg='org/powernukkitx/terra/'
changed={pkg+'TerraGenerator.class',pkg+'TerraGenerator$TerrainStage.class'}
new={pkg+'OriginalColumnMemo'+suffix+'.class' for suffix in ('','$Counts','$MemoColumn','$Key','$Group','$Store')}
files={p.relative_to(candidate).as_posix() for p in candidate.rglob('*.class')}
assert changed|new <= files
assert {p for p in files if p.startswith(pkg+'OriginalColumnMemo')}==new
with zipfile.ZipFile(old) as src,zipfile.ZipFile(out,'w') as dst:
    assert len(src.namelist())==len(set(src.namelist())) and changed<=set(src.namelist()) and not(new&set(src.namelist()))
    for e in src.infolist():dst.writestr(e,(candidate/e.filename).read_bytes() if e.filename in changed else src.read(e))
    for n in sorted(new):dst.writestr(n,(candidate/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(old) as src,zipfile.ZipFile(out) as dst:
    assert dst.namelist()[:len(src.namelist())]==src.namelist()
    assert set(dst.namelist())-set(src.namelist())==new
    assert {n for n in src.namelist() if src.read(n)!=dst.read(n)}==changed
    proof={'sourceAdapter':sha(old.read_bytes()),'candidateAdapter':sha(out.read_bytes()),'changed':{n:{'before':sha(src.read(n)),'after':sha(dst.read(n))} for n in changed},
           'added':{n:sha(dst.read(n)) for n in sorted(new)},'allOtherOriginalNestedBytesRetained':True,'productionAcceptance':False}
(out.parent/'stage692-overlay-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print('P121_STAGE692_OVERLAY_EXACT',json.dumps(proof,sort_keys=True))
