from pathlib import Path
import hashlib,json,subprocess,zipfile
OUT=Path('stage711-output')
A=OUT/'PNX-Terra-Stage711b-CLOUD-TEST-ONLY.jar'
N=OUT/'Terra-config-noise-function-Stage711-TEST.jar'
P=Path('stage725-classes/merged')
C='com/dfsek/paralithic/util/DynamicClassLoader.class'
H='com/dfsek/paralithic/util/ExpressionScratch711'
helpers={H+x+'.class' for x in ('','$Ticket','$Gate','$Eval','$Frames')}
actual={p.relative_to(P).as_posix():p.read_bytes() for p in P.rglob('*.class')}
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(A.read_bytes())=='2c4e62fb0a5560b2c52032ec3fc07c6ebb9b7714fdeac11396445f821fe09ce0'
assert sha(N.read_bytes())=='e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181'
assert set(actual)=={C}|helpers
B=OUT/'PNX-Terra-Stage725-CLOUD-TEST-ONLY.jar'
with zipfile.ZipFile(A) as old,zipfile.ZipFile(B,'w') as new:
    assert len(set(old.namelist()))==len(old.namelist()) and not helpers&set(old.namelist())
    assert sha(old.read(C))=='9f12360ca7302a7aefcce36cde7b74df74b46292c3d3ba96f0351b7017923adb'
    for e in old.infolist():new.writestr(e,actual[e.filename] if e.filename==C else old.read(e))
    for n in sorted(helpers):
        e=zipfile.ZipInfo(n,(1980,1,1,0,0,0));e.compress_type=zipfile.ZIP_DEFLATED;new.writestr(e,actual[n])
with zipfile.ZipFile(A) as old,zipfile.ZipFile(B) as new:
    assert {n for n in old.namelist() if old.read(n)!=new.read(n)}=={C}
    assert set(new.namelist())-set(old.namelist())==helpers and not set(old.namelist())-set(new.namelist())
    assert all(new.read(n)==actual[n] for n in actual)
    cert='org/powernukkitx/terra/crosschunk/bounds/P121ReachCertificate.class'
    certHelper='org/powernukkitx/terra/crosschunk/bounds/Stage711bAddonIdentity.class'
    assert sha(old.read(cert))=='d5154135122e9f378215ebcf8d12d3c33165eee9ba4f1b03a66c269a4bf098af'
    assert all(old.read(n)==new.read(n) for n in (cert,certHelper))
    report={'sourceAdapter':sha(A.read_bytes()),'newAdapter':sha(B.read_bytes()),'unchangedNoiseAddon':sha(N.read_bytes()),
      'modifiedClasses':[C],'newHelpers':{n:sha(actual[n]) for n in sorted(helpers)},'originalLoader':sha(old.read(C)),
      'newLoader':sha(new.read(C)),'certificate':sha(new.read(cert)),'certificateHelper':sha(new.read(certHelper)),
      'scope':'exact parent adapter loader method and relocated strict helper only; isolated Stage711b certificate unchanged'}
(OUT/'stage725-overlay-proof.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
(OUT/'stage725-adapter.sha').write_text(report['newAdapter']+'\n')
print('P121_STAGE725_OVERLAY',json.dumps(report,sort_keys=True))
