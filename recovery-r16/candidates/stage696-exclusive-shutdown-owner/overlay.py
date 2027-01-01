from pathlib import Path
import zipfile,hashlib
a=Path('rle694/stage688-built/PNX-Terra-Stage688-RLE-TEST.jar')
b=Path('stage696-output/PNX-Terra-Stage696-CLOSE-TEST.jar')
entry='org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.class'
candidate=(Path('stage696-classes/candidate')/entry).read_bytes()
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b,'w') as new:
 assert len(old.namelist())==len(set(old.namelist()))
 for e in old.infolist():new.writestr(e,candidate if e.filename==entry else old.read(e))
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b) as new:
 assert old.namelist()==new.namelist()
 assert {n for n in old.namelist() if old.read(n)!=new.read(n)}=={entry}
digest=hashlib.sha256(b.read_bytes()).hexdigest()
Path('stage696-output/stage696-adapter.sha').write_text(digest+'\n')
print('P121_STAGE696_ADAPTER_EXACT_SINGLE_RUNTIME_CLASS',digest)
