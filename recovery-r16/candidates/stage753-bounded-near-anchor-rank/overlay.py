#!/usr/bin/env python3
"""Stage753 build-only helper overlay, preserving exact Stage749 manager/class images outside helper."""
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
PREFIX="org/powernukkitx/level/generator/ExactBarrierRank749"
MANAGER="org/powernukkitx/level/generator/ChunkGenerationManager.class"
ADDED={PREFIX+"$Target.class",PREFIX+"$Discovery.class",PREFIX+"$Match.class"}
assert len(sys.argv)==5
before,classes,after,proof=map(pathlib.Path,sys.argv[1:])
assert before.is_file() and classes.is_dir() and not after.exists() and not proof.exists()
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob("*.class")}
assert set(changes)==(set(PINS)-{MANAGER})|ADDED
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,"x") as b:
    names=set(a.namelist());assert len(names)==len(a.namelist())
    assert all(sha(a.read(k))==v for k,v in PINS.items()) and not ADDED&names
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for k in sorted(ADDED):b.writestr(k,changes[k],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
    names=set(a.namelist());right=set(b.namelist())
    assert b.testzip() is None and len(right)==len(b.namelist()) and right-names==ADDED and names<=right
    changed={k for k in names if sha(a.read(k))!=sha(b.read(k))}
    assert PREFIX+".class" in changed and changed<=set(PINS)-{MANAGER}
    assert sha(b.read(MANAGER))==PINS[MANAGER]
    assert all(b.read(k)==v for k,v in changes.items())
    result={"scope":"Stage753 build-only exact all-near helper", "baseStage749CoreSha256":file_sha(before),"stage753TestCoreSha256":file_sha(after),
      "stage749ManagerSHA256":sha(b.read(MANAGER)),"changed":sorted(changed),"added":sorted(ADDED),"classes":{k:sha(v) for k,v in changes.items()},
      "nativeRun":False,"productionAcceptance":False,"selected":False}
proof.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print("P121_STAGE753_OVERLAY",json.dumps(result,sort_keys=True))
