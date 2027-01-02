#!/usr/bin/env python3
"""Stage756 overlay exact independently verified Stage755 build artifact bytes into disposable Stage753 local fixture only."""
import hashlib,json,pathlib,sys,zipfile
PINS={
  "org/powernukkitx/level/generator/ExactBarrierRank749$1.class": "a64d8045d11ef8470d1c0a9a4f3116c51254ddf9f342f475907c9b7d9e8c5735",
  "org/powernukkitx/level/generator/ExactBarrierRank749$2.class": "7d783a979afb095cbdf78f9b45f38800cb2230fcb918013118b88fddd2f8d999",
  "org/powernukkitx/level/generator/ExactBarrierRank749$AdapterFields.class": "ebc85479c1dd037b011426bbeb687f9f66ea9b6c36e8bbc365e9695d2cea3eb0",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Answer.class": "b672ab87065a7ed2cf3a9b26f4dea5677e592e9b7dcc68380de0d96cc46f2111",
  "org/powernukkitx/level/generator/ExactBarrierRank749$ControlArm.class": "acb8d1f593028ba0e0a562d61cfdb6adbcd92633210b98e74392b337b0c334e5",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Decision.class": "a5bc6a88aa331fc52e1a419b297bb3128a50517d0e95207b53d5e3ad35625059",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Discovery.class": "e4eb84bd4536ab9812cd522b033b7b73eef92b0b5bb6953663624a22b91484b0",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Eligible.class": "83789823f00145bb1d593f54038bbc9b4f12f9668dda2d9a083e846ba295b723",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Fields.class": "0534289abb5a3798fe0e26456c89543c4f8f9caf01e348eb5d3fdf1c6943423b",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Match.class": "59c99685f339a87a513f488f79a6a76818432f3b715915540b6ac5875cc40b25",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Root.class": "2fefe4bcf1ed8350f4c87d1653d8c5cbc6a6ee2fc5656b7de02e4d3fa90662ee",
  "org/powernukkitx/level/generator/ExactBarrierRank749$Target.class": "f78355614b75fc55a64040ac90c7a8b8332ee055027fe913cf0578fb073bd4fd",
  "org/powernukkitx/level/generator/ExactBarrierRank749.class": "56e4a3fc50b9593a3e6ca3a8e740001379f544615ec5e12e1746cdd3164af5d5"
}
BASE_PINS={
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
  "org/powernukkitx/level/generator/ExactBarrierRank749.class": "86d4d1cc7b22e1e18bce407c065968bc69ed958d8079f8538a43d176122f6dbe",
  "org/powernukkitx/level/generator/ChunkGenerationManager.class": "e36230ed81f75046c1ece48645125061ee47bb9365ccf0528ec2c35b960f8720"
}
MANAGER="org/powernukkitx/level/generator/ChunkGenerationManager.class"
ARCHIVE="7520654789b39ffbb4459a179d4a736d88145a8fc1259b35b39860a57f126211"
LOG_PINS={
  "749-adapter-bindings.log": "b315042ce5c6c12bbfd6531e04828767c6aaa5daabfabfd76f40524dc122d1d3",
  "755-base749-proof.json": "1deeba5b5fb8cae2242296ccb94fbb5ce0dcd18000e282edbb8c878bc3d299f1",
  "exact-input.log": "c3826626f8d5b617b4bcc696e66bfee513fb112113d8797a95aefdc46a8e1b73",
  "755-base749.log": "1e7b1804d68437d9ec8a12b848da6f66acea98129545821d07583af54ac22ed2",
  "755-base753.log": "158e6db68fad4b3b82b00b3db839be0fc21344d3fa6f62a191701ff8e12eb534",
  "755-base753-proof.json": "1fe3007832e33dc23628f07bf83a00e98f2ba457fd2c92ca83a16ad2e38da58d",
  "755-source.log": "2bad32956347cd1835dd37c95c06d51ca38029bc06994d1d7ee04a1f890b330d",
  "755-overlay.log": "c8a810ef080d1c679f665382ece0653689cd082754daa743fc592f314abb5339",
  "755-overlay-proof.json": "0f0b30280fec59330e387fe88071c10ca94e9df5bfd0d4ceeb1bea91c39562f1",
  "755-javap.log": "ad201307e6797e04032565c89f4b8ea1058c34ee71d1cbfdcad9acb1c34f7a0d",
  "755-contract.log": "3024dcf30cda0e95c3e5e3bbb4a58703c2608ceecfacff2e329bc70c7fd80ef0"
}
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
assert len(sys.argv)==5
archive,before,after,proof=map(pathlib.Path,sys.argv[1:])
assert file_sha(archive)==ARCHIVE and before.is_file() and not after.exists() and not proof.exists()
with zipfile.ZipFile(archive) as a:
    expected=set(LOG_PINS)|{"755-classes/"+k for k in PINS}
    assert set(a.namelist())==expected and len(a.namelist())==len(expected)==24 and a.testzip() is None
    assert all(sha(a.read(k))==v for k,v in LOG_PINS.items())
    assert b"P121_STAGE749_RANK_CONTRACT 100000 exact permutation/fairness/budget tests" in a.read("755-contract.log")
    assert b"P121_STAGE753_GEOMETRY_CONTRACT 100000 exact near intersection/bound/rotation/age tests" in a.read("755-contract.log")
    assert b"P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.ChunkGenerationManager" in a.read("755-overlay.log")
    assert b"P121_STAGE679_LINK_VERIFIED org.powernukkitx.level.generator.ExactBarrierRank749" in a.read("755-overlay.log")
    p=json.loads(a.read("755-overlay-proof.json"));base=json.loads(a.read("755-base753-proof.json"))
    assert base["classes"]=={k:v for k,v in BASE_PINS.items() if k!=MANAGER} and base["artifactId"]==18443893005 and base["artifactSha256"]=="99d1c99cd7af7b842b3fd027a5e9339f9ba07f479df99a0ca952b74950d5259b"
    assert p["baseStage753CoreSha256"]==base["localFixtureCoreSha256"] and p["stage749ManagerSHA256"]==BASE_PINS[MANAGER] and p["classes"]==PINS
    assert set(p["changed"])==set(BASE_PINS)-{MANAGER} and set(p["added"])==set(PINS)-set(BASE_PINS)
    assert p["generalRankHardOff"] is True and b"P121_STAGE755_ARM_CONTRACT 100000 exact identity/expiry/weak-reference/one-shot tests" in a.read("755-contract.log")
    assert not any(p[k] for k in ("nativeRun","productionAcceptance","selected"))
    changes={k:a.read("755-classes/"+k) for k in PINS}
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
result={"artifactId":18445991815,"artifactSha256":ARCHIVE,"baseStage753FixtureCoreSha256":file_sha(before),"localFixtureCoreSha256":file_sha(after),
        "stage749ManagerSHA256":BASE_PINS[MANAGER],"changed":sorted(changed),"added":sorted(added),"classes":PINS,
        "productionAcceptance":False,"selected":False}
proof.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print("P121_STAGE756_EXACT_OVERLAY",json.dumps(result,sort_keys=True))
