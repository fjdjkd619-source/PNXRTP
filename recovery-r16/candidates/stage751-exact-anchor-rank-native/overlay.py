#!/usr/bin/env python3
"""Overlay independently verified exact Stage749 artifact bytes into disposable local fixture core only."""
import hashlib,json,pathlib,sys,zipfile
PINS={
  "org/powernukkitx/level/generator/ExactBarrierRank749$Answer.class": "407e73f1f1054852545ec9eff680b526e7a74565d742330e72410b1517854352",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Root.class": "d220f187f43a84ad23d3a5d694aa974ecdd6fa746feaeae60defb5e9b24e54b2",
  "org/powernukkitx/level/generator/ExactBarrierRank749.class": "986c5e66eda3ba11a1f145e97aedc244e320c05fbfb4f551ee745bb46d64a3c0",
  "org/powernukkitx/level/generator/ExactBarrierRank749$2.class": "fc3e0c0dd0e7bb5716cfc0210c86f30414ffb28beb52faf55a160527f56c0a37",
  "org/powernukkitx/level/generator/ExactBarrierRank749$AdapterFields.class": "f099fdc7d8a09469ebd1bba5c07a9ba2133021a9e3847ebc6f0c70c6be0df1c1",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Eligible.class": "9320ee56237a45e1db5918b7eda8345820558313c86e4a1c07482b506c4dd21a",
  "org/powernukkitx/level/generator/ChunkGenerationManager.class": "e36230ed81f75046c1ece48645125061ee47bb9365ccf0528ec2c35b960f8720",
  "org/powernukkitx/level/generator/ExactBarrierRank749$1.class": "4cd9ba261f725a0f87a06b09d5c0e970afc8f06e45ce90c1b70de228b8c20c3b",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Decision.class": "84b0d4d97e9dba2a0dd9abde437366386d544f7cd25cd3c12b3a74dc250336ca",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Fields.class": "25a60ac8cdade16c116c71f7048d2e5db5231c5e1079fdfe7c25fa1a703e7aa1"
}
SOURCE_CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02"
ORIGINAL_MANAGER="af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35"
MANAGER="org/powernukkitx/level/generator/ChunkGenerationManager.class"
ARCHIVE="b9964fc7916574334b5f548b367289a8b1ad6fa442b13fffeaa5c4b226b0367f"
LOG_PINS={
 "exact-input.log":"c3826626f8d5b617b4bcc696e66bfee513fb112113d8797a95aefdc46a8e1b73",
 "749-adapter-bindings.log":"b315042ce5c6c12bbfd6531e04828767c6aaa5daabfabfd76f40524dc122d1d3",
 "749-transform.log":"90b08a64dfffa91c2ad8856def76ed45e267e5c4586e0c5eb0d10735e691ace8",
 "749-contract.log":"6f7932347c2f90f9dc1c81c08902fcc6a2d6da52feb16cceb22d72ba01131e1c",
 "749-overlay.log":"c400509c361a011cbb6af874427b6159ab22939547247887e5bb2167c7b17849",
 "749-overlay-proof.json":"0c74228f41682f0f2754c16468759bc826d3e06e87cdecafdcd9880f2584e23d"}
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
assert len(sys.argv)==5
archive,before,after,proof=map(pathlib.Path,sys.argv[1:])
assert file_sha(archive)==ARCHIVE and before.is_file() and not after.exists() and not proof.exists()
with zipfile.ZipFile(archive) as a:
    expected=set(LOG_PINS)|{"749-classes/"+k for k in PINS}
    assert set(a.namelist())==expected and len(a.namelist())==len(expected)==16 and a.testzip() is None
    assert all(sha(a.read(k))==v for k,v in LOG_PINS.items())
    assert b"changes=[refill()V] counts=[1, 1, 1, 1, 1] callers=[runScheduler()V]" in a.read("749-transform.log")
    assert b"P121_STAGE749_RANK_CONTRACT 100000 exact permutation/fairness/budget tests" in a.read("749-contract.log")
    assert b"P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.ChunkGenerationManager" in a.read("749-overlay.log")
    assert b"P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.ExactBarrierRank749" in a.read("749-overlay.log")
    p=json.loads(a.read("749-overlay-proof.json"))
    assert p["sourceCoreSha256"]==SOURCE_CORE and p["classes"]==PINS and p["changed"]==[MANAGER]
    assert set(p["added"])==set(PINS)-{MANAGER} and not any(p[k] for k in ("nativeRun","productionAcceptance","selected"))
    changes={k:a.read("749-classes/"+k) for k in PINS}
    assert all(sha(v)==PINS[k] for k,v in changes.items())
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,"x") as b:
    names=set(a.namelist());assert len(names)==len(a.namelist())
    assert sha(a.read(MANAGER))==ORIGINAL_MANAGER and not (set(PINS)-{MANAGER})&names
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for k in sorted(set(changes)-names):b.writestr(k,changes[k],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
    names=set(a.namelist());after_names=set(b.namelist())
    assert names<=after_names and len(after_names)==len(b.namelist()) and b.testzip() is None
    assert {k for k in names if sha(a.read(k))!=sha(b.read(k))}=={MANAGER}
    assert after_names-names==set(PINS)-{MANAGER}
    assert all(sha(b.read(k))==v for k,v in PINS.items())
result={"artifactId":18442725010,"artifactSha256":ARCHIVE,"baseFixtureCoreSha256":file_sha(before),"localFixtureCoreSha256":file_sha(after),
        "changed":[MANAGER],"added":sorted(set(PINS)-{MANAGER}),"classes":PINS,"productionAcceptance":False,"selected":False}
proof.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print("P121_STAGE751_EXACT_OVERLAY",json.dumps(result,sort_keys=True))
