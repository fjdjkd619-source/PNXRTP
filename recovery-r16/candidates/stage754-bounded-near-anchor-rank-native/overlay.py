#!/usr/bin/env python3
"""Stage754 overlay exact independently verified Stage753 build artifact bytes into disposable Stage749 local fixture only."""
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
BASE_PINS={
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
MANAGER="org/powernukkitx/level/generator/ChunkGenerationManager.class"
ARCHIVE="99d1c99cd7af7b842b3fd027a5e9339f9ba07f479df99a0ca952b74950d5259b"
LOG_PINS={
 "exact-input.log":"c3826626f8d5b617b4bcc696e66bfee513fb112113d8797a95aefdc46a8e1b73",
 "753-base749.log":"2304a6871bbb789ac4ff42f0ac349168cc924a01da286a9a6853000706f171d8",
 "749-adapter-bindings.log":"b315042ce5c6c12bbfd6531e04828767c6aaa5daabfabfd76f40524dc122d1d3",
 "753-base749-proof.json":"54606b8d893dfef994bfe4097d64113763c8f684dca45b9fb6c4554ca8c5929c",
 "753-source.log":"4fda41092c5e1c281852a9152493ebf67885878daacd15b302b279ab2b23d189",
 "753-overlay.log":"a88581d7892e1c7394bddbf34ba90c70cad09e93021e3c51963bac6bc000d968",
 "753-overlay-proof.json":"492441879bb0ca8c629f50592bf3ed8f98f7d5f35414bdf0bd1eba181c374ac6",
 "753-contract.log":"75f68b69560a66c64fc5a5be3bde1a1380e1ef6ead38f919578a1028b4e0b09d"}
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
assert len(sys.argv)==5
archive,before,after,proof=map(pathlib.Path,sys.argv[1:])
assert file_sha(archive)==ARCHIVE and before.is_file() and not after.exists() and not proof.exists()
with zipfile.ZipFile(archive) as a:
    expected=set(LOG_PINS)|{"753-classes/"+k for k in PINS}
    assert set(a.namelist())==expected and len(a.namelist())==len(expected)==20 and a.testzip() is None
    assert all(sha(a.read(k))==v for k,v in LOG_PINS.items())
    assert b"P121_STAGE749_RANK_CONTRACT 100000 exact permutation/fairness/budget tests" in a.read("753-contract.log")
    assert b"P121_STAGE753_GEOMETRY_CONTRACT 100000 exact near intersection/bound/rotation/age tests" in a.read("753-contract.log")
    assert b"P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.ChunkGenerationManager" in a.read("753-overlay.log")
    assert b"P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.ExactBarrierRank749" in a.read("753-overlay.log")
    p=json.loads(a.read("753-overlay-proof.json"));base=json.loads(a.read("753-base749-proof.json"))
    assert base["classes"]==BASE_PINS and base["artifactId"]==18442725010 and base["artifactSha256"]=="b9964fc7916574334b5f548b367289a8b1ad6fa442b13fffeaa5c4b226b0367f"
    assert p["baseStage749CoreSha256"]==base["localFixtureCoreSha256"] and p["stage749ManagerSHA256"]==BASE_PINS[MANAGER] and p["classes"]==PINS
    assert set(p["changed"])==set(BASE_PINS)-{MANAGER} and set(p["added"])==set(PINS)-set(BASE_PINS)
    assert not any(p[k] for k in ("nativeRun","productionAcceptance","selected"))
    changes={k:a.read("753-classes/"+k) for k in PINS}
    assert all(sha(v)==PINS[k] for k,v in changes.items())
added=set(PINS)-set(BASE_PINS)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after,"x") as b:
    names=set(a.namelist());assert len(names)==len(a.namelist())
    assert all(sha(a.read(k))==v for k,v in BASE_PINS.items()) and not added&names
    for e in a.infolist():b.writestr(e,changes[e.filename] if e.filename in changes else a.read(e))
    for k in sorted(added):b.writestr(k,changes[k],compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(before) as a,zipfile.ZipFile(after) as b:
    names=set(a.namelist());right=set(b.namelist())
    assert b.testzip() is None and len(right)==len(b.namelist()) and right-names==added and names<=right
    changed={k for k in names if sha(a.read(k))!=sha(b.read(k))}
    assert changed==set(BASE_PINS)-{MANAGER}
    assert sha(b.read(MANAGER))==BASE_PINS[MANAGER] and all(sha(b.read(k))==v for k,v in PINS.items())
result={"artifactId":18443893005,"artifactSha256":ARCHIVE,"baseStage749FixtureCoreSha256":file_sha(before),"localFixtureCoreSha256":file_sha(after),
        "stage749ManagerSHA256":BASE_PINS[MANAGER],"changed":sorted(changed),"added":sorted(added),"classes":PINS,
        "productionAcceptance":False,"selected":False}
proof.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print("P121_STAGE754_EXACT_OVERLAY",json.dumps(result,sort_keys=True))
