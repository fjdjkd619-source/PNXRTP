#!/usr/bin/env python3
"""Deterministic fixture-only addon overlay; exact original member contents except CellularSampler."""
from pathlib import Path
import copy,hashlib,json,sys,zipfile,zlib
C='com/dfsek/terra/addons/noise/samplers/noise/CellularSampler.class'
H='com/dfsek/terra/addons/noise/samplers/noise/Stage772Permit.class'
SHA='fcca49d956185af70a9cb59494f2b94bb6f76868799a5821274cfca0c7445402'
def sha(b):return hashlib.sha256(b).hexdigest()
original,classes,dest,proof=map(Path,sys.argv[1:])
assert sha(original.read_bytes())==SHA
repl={n:(classes/n).read_bytes() for n in (C,H)}
assert set(p.relative_to(classes).as_posix() for p in classes.rglob('*.class'))=={C,H}
with zipfile.ZipFile(original) as a,zipfile.ZipFile(dest,'x') as out:
    assert a.testzip() is None and len(a.namelist())==len(set(a.namelist())) and C in a.namelist() and H not in a.namelist()
    assert sha(a.read(C))=='26ac315095d14eacbc73fd8b091847c39bba1f7c618eaa4703bc905e7d884b2a'
    out.comment=a.comment
    for i in a.infolist():out.writestr(copy.copy(i),repl[C] if i.filename==C else a.read(i))
    h=zipfile.ZipInfo(H,(1980,1,1,0,0,0));h.create_system=3;h.external_attr=0o100644<<16;h.compress_type=zipfile.ZIP_DEFLATED
    out.writestr(h,repl[H],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
with zipfile.ZipFile(original) as a,zipfile.ZipFile(dest) as b:
    assert b.testzip() is None and set(b.namelist())==set(a.namelist())|{H}
    assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==[C]
    assert all(b.read(k)==v for k,v in repl.items())
    obj={'originalSHA':SHA,'candidateSHA':sha(dest.read_bytes()),'changed':[C],'added':[H],'classSHA':{k:sha(v) for k,v in repl.items()},'originalMembers':len(a.namelist()),'candidateMembers':len(b.namelist()),'zlib':zlib.ZLIB_RUNTIME_VERSION,'unchangedEntriesExact':True,'productionAcceptance':False}
proof.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
print(json.dumps(obj,sort_keys=True))
