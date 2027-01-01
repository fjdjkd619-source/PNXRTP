from pathlib import Path
import zipfile,hashlib
a=Path('stage706-template/plugins/PNX-Terra-1.0.0.jar')
b=Path('stage706-output/PNX-Terra-Stage706-PROTO-TEST.jar')
entry='org/powernukkitx/terra/delegate/PNXProtoChunk.class'
candidate=(Path('stage706-classes/candidate')/entry).read_bytes()
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b,'w') as new:
 assert len(old.namelist())==len(set(old.namelist()))
 for e in old.infolist():new.writestr(e,candidate if e.filename==entry else old.read(e))
with zipfile.ZipFile(a) as old,zipfile.ZipFile(b) as new:
 assert old.namelist()==new.namelist()
 assert {n for n in old.namelist() if old.read(n)!=new.read(n)}=={entry}
digest=hashlib.sha256(b.read_bytes()).hexdigest()
Path('stage706-output/adapter.sha').write_text(digest+'\n')
print('P121_STAGE706_ADAPTER_EXACT_SINGLE_CLASS',digest)
