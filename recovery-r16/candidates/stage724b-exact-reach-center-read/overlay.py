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
pins={C:'6e836781d62c06cf56ac97948de6284d1465ae15e824fd2e0e213d31d9b3ceaa',PREFIX+'CenterRead724$1.class':'f1fbd0facd9e655c2684149afacf586da0f645a48f460e3401876bf70e00482c',PREFIX+'CenterRead724.class':'5e9a6ed6ec7ee4a39fc978d267e0d88a699e6f2a9b0f4306d1400aa93e202fb8'}
assert all(hashlib.sha256((root/n).read_bytes()).hexdigest()==h for n,h in pins.items()),'original Stage724 class payload differs'
with zipfile.ZipFile(old) as z,zipfile.ZipFile(out,'w',compression=zipfile.ZIP_STORED,allowZip64=False) as w:
    assert z.testzip() is None
    names=set(z.namelist());assert len(names)==len(z.infolist())==48 and C in names and not (ADDED&names)
    for n in sorted(names|ADDED,key=lambda x:x.encode()):
        info=zipfile.ZipInfo(n,(1980,1,1,0,0,0))
        info.create_system=3;info.create_version=20;info.extract_version=20;info.compress_type=zipfile.ZIP_STORED
        info.external_attr=((0o40755 if n.endswith('/') else 0o100644)<<16)|(0x10 if n.endswith('/') else 0)
        info.internal_attr=0;info.flag_bits=0;info.extra=b'';info.comment=b''
        w.writestr(info,(root/n).read_bytes() if n in ADDED|{C} else z.read(n))
assert len(out.read_bytes())==109987 and hashlib.sha256(out.read_bytes()).hexdigest()=='099d78028c03b593c031c281812f397336ecd68f5653d6bcdbdd2fa02ac21a06','canonical addon bytes differ'
with zipfile.ZipFile(old) as z,zipfile.ZipFile(out) as w:
    assert w.testzip() is None
    assert set(w.namelist())==names|ADDED
    changed={n for n in names if z.read(n)!=w.read(n)};assert changed=={C},changed
    result={'frozenAddon':hashlib.sha256(old.read_bytes()).hexdigest(),'candidateAddon':hashlib.sha256(out.read_bytes()).hexdigest(),'unchangedEntries':len(names)-1,'changed':{C:hashlib.sha256(w.read(C)).hexdigest()},'added':{n:hashlib.sha256(w.read(n)).hexdigest() for n in sorted(ADDED)},'productionAcceptance':False}
print('P121_STAGE724B_CANONICAL_ADDON',json.dumps(result,sort_keys=True))
(out.parent/'overlay-proof.json').write_text(json.dumps(result,indent=2)+'\n')
