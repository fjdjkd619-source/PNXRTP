#!/usr/bin/env python3
"""Stage755 build-only fixture mechanism helper overlay; exact Stage749 manager bytecode and all other entries unchanged."""
import hashlib,json,pathlib,sys,zipfile
PINS={
  "org/powernukkitx/level/generator/ExactBarrierRank749$1.class": "0f0e033e22f4a47894a56fcc29a36ee737ae851ea9169c2012b7a113c8c5fd9d",
  "org/powernukkitx/level/generator/ExactBarrierRank749$2.class": "a499ef84eff2d75314424bb98adc3c3fec8bbdf164463f92f506c47b24fb0948",
  "org/powernukkitx/level/generator/ExactBarrierRank749$AdapterFields.class": "fe6991a606afd8f29aed23d35a7d9e41ebcdeb40794bb4003722f35dba608d79",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Answer.class": "0e6a82532078b4ac14b6cffc421f1e50699f54d39b8ac8a39724deac633ea10f",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Decision.class": "06b76f233a62e4ccf65739823dd466e4867a47dac1b2f6f697610555859a2b69",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Discovery.class": "dfe8bcbd9b0ccdeeb0b48ee0b79e0ccf6a2812d0719fb1358902c41c48d93899",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Eligible.class": "95c9a79b4fd0a86d3472cc71b29dad08fe5bbae4581d7d65a6e8ebaac73621dd",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Fields.class": "79ec6db34d3c9d5d7ad02f10faa5ab4ca469d0aa85f6bb681b97d0c2bb4ba814",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Match.class": "19872c5d26a8a4d11929d21a352eb33ba6799372544ff9503f1c96a989805a81",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Root.class": "9c4b589953bfe7d232ebdef12fb473cea16abdd0bf5584635b252d4730d511aa",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Target.class": "8a090d515eef1fc8458c90a05936f5c196a5ad4590f7647fd2cb18e37f8a2f3d",
  "org/powernukkitx/level/generator/ExactBarrierRank749.class": "86d4d1cc7b22e1e18bce407c065968bc69ed958d8079f8538a43d176122f6dbe"
}
PREFIX="org/powernukkitx/level/generator/ExactBarrierRank749"
MANAGER="org/powernukkitx/level/generator/ChunkGenerationManager.class"
MANAGER_SHA="e36230ed81f75046c1ece48645125061ee47bb9365ccf0528ec2c35b960f8720"
ADDED=PREFIX+"$ControlArm.class"
assert len(sys.argv)==5
before,classes,after,proof=map(pathlib.Path,sys.argv[1:])
assert before.is_file() and classes.is_dir() and not after.exists() and not proof.exists()
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
changes={p.relative_to(classes).as_posix():p.read_bytes() for p in classes.rglob("*.class")}
assert set(changes)==set(PINS)|{ADDED}
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,"x") as b:
    names=set(a.namelist());assert len(names)==len(a.namelist())
    assert all(sha(a.read(k))==v for k,v in PINS.items()) and ADDED not in names and sha(a.read(MANAGER))==MANAGER_SHA
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    b.writestr(ADDED,changes[ADDED],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
    names=set(a.namelist());right=set(b.namelist())
    assert b.testzip() is None and len(right)==len(b.namelist()) and right-names=={ADDED} and names<=right
    changed={k for k in names if sha(a.read(k))!=sha(b.read(k))}
    assert PREFIX+".class" in changed and changed<=set(PINS)
    assert sha(b.read(MANAGER))==MANAGER_SHA
    assert all(b.read(k)==v for k,v in changes.items())
    result={"scope":"Stage755 build-only fixture-controlled mechanism", "baseStage753CoreSha256":file_sha(before),"stage755TestCoreSha256":file_sha(after),
      "stage749ManagerSHA256":sha(b.read(MANAGER)),"changed":sorted(changed),"added":[ADDED],"classes":{k:sha(v) for k,v in changes.items()},
      "nativeRun":False,"generalRankHardOff":True,"productionAcceptance":False,"selected":False}
proof.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print("P121_STAGE755_OVERLAY",json.dumps(result,sort_keys=True))
