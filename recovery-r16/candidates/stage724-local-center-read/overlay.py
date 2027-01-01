#!/usr/bin/env python3
"""Fixture-only exact addon composition, not production kit."""
import hashlib,sys,zipfile,json,pathlib
p=pathlib.Path
old,root,out=map(p,sys.argv[1:4])
PREFIX='com/dfsek/terra/addons/chunkgenerator/generation/math/interpolation/'
C=PREFIX+'ChunkInterpolator.class'
ADDED={PREFIX+'CenterRead724.class',PREFIX+'CenterRead724$1.class'}
assert hashlib.sha256(old.read_bytes()).hexdigest()=='da2e27d591c0bbfd7edd27aee42a15e1ef244f6034c36c600041bc61974faadd'
actual={x.relative_to(root).as_posix() for x in root.rglob('*.class')}
assert actual==ADDED|{C},actual
with zipfile.ZipFile(old) as z,zipfile.ZipFile(out,'w') as w:
    assert z.testzip() is None
    names=set(z.namelist());assert len(names)==len(z.infolist()) and C in names and not (ADDED&names)
    for info in z.infolist():
        b=(root/C).read_bytes() if info.filename==C else z.read(info)
        w.writestr(info,b)
    for n in sorted(ADDED):
        w.writestr(n,(root/n).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(old) as z,zipfile.ZipFile(out) as w:
    assert w.testzip() is None
    assert set(w.namelist())==names|ADDED
    changed={n for n in names if z.read(n)!=w.read(n)};assert changed=={C},changed
    result={'frozenAddon':hashlib.sha256(old.read_bytes()).hexdigest(),'candidateAddon':hashlib.sha256(out.read_bytes()).hexdigest(),'unchangedEntries':len(names)-1,'changed':{C:hashlib.sha256(w.read(C)).hexdigest()},'added':{n:hashlib.sha256(w.read(n)).hexdigest() for n in sorted(ADDED)},'productionAcceptance':False}
print('P121_STAGE724_EXACT_ADDON',json.dumps(result,sort_keys=True))
(out.parent/'overlay-proof.json').write_text(json.dumps(result,indent=2)+'\n')
