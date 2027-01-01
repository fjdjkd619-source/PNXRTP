from pathlib import Path
import zipfile,sys
jar=Path(sys.argv[1]); classes=Path(sys.argv[2])
paths=['org/powernukkitx/level/format/'+n+'.class' for n in ('Chunk','UnsafeChunk','Stage673NativeWriteTrace')]
replacements={n:(classes/n).read_bytes() for n in paths}
out=jar.with_suffix('.stage673.jar')
with zipfile.ZipFile(jar) as src,zipfile.ZipFile(out,'w') as dst:
    assert len(set(src.namelist()))==len(src.namelist())
    for z in src.infolist():
        dst.writestr(z,replacements.pop(z.filename) if z.filename in replacements else src.read(z))
    assert set(replacements)=={paths[-1]},replacements.keys()
    for path,b in replacements.items(): dst.writestr(path,b,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:
    assert all(z.read(p)==(classes/p).read_bytes() for p in paths)
out.replace(jar)
