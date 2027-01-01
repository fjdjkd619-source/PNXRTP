from pathlib import Path
import zipfile,hashlib
a=Path('stage711-template/plugins/PNX-Terra/addons/Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar')
b=Path('stage711-output/Terra-config-noise-function-Stage711-TEST.jar')
root=Path('stage711-classes/candidate')
changes={'com/dfsek/terra/addons/noise/samplers/noise/ExpressionFunction.class','com/dfsek/paralithic/util/DynamicClassLoader.class'}
prefix='com/dfsek/paralithic/util/ExpressionScratch711'
added={prefix+n+'.class' for n in ('','$Ticket','$Gate','$Eval','$Frames')}
actual={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*.class')}
assert set(actual)==changes|added
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b,'w') as new:
 assert len(old.namelist())==len(set(old.namelist())) and changes<=set(old.namelist()) and not added&set(old.namelist())
 for e in old.infolist():new.writestr(e,actual[e.filename] if e.filename in changes else old.read(e))
 for n in sorted(added):
    info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;new.writestr(info,actual[n])
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b) as new:
 assert {n for n in old.namelist() if old.read(n)!=new.read(n)}==changes
 assert set(new.namelist())-set(old.namelist())==added and not set(old.namelist())-set(new.namelist())
digest=hashlib.sha256(b.read_bytes()).hexdigest();Path('stage711-output/addon.sha').write_text(digest+'\n')
print('P121_STAGE711_ADDON_EXACT',digest,'modified',sorted(changes),'added',sorted(added))
