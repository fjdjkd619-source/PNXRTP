#!/usr/bin/env python3
"""Exact audited Stage779b Java25 archive, no replacement of unrelated adapter entries."""
import sys,pathlib,zipfile,io,hashlib,json
PINS={
  "classes/org/powernukkitx/terra/crosschunk/finalize/OwnerPersistence779$Sample.class": "7ec536f76f9901dbdc2294c2af4d47ccdca4657c0b52134a840529c162baafeb",
  "classes/org/powernukkitx/terra/crosschunk/finalize/OwnerPersistence779$State.class": "0bdbe152e9b317e4174e2c5e85a975a33c0845e5ede1ac5747ff3ae85d53cdea",
  "classes/org/powernukkitx/terra/crosschunk/finalize/OwnerPersistence779.class": "aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f",
  "classes/org/powernukkitx/terra/crosschunk/finalize/OwnerPersistenceGuard779b.class": "fba0435a2128984c9b4c8452bb5b134074cfdf962fa4b1fe9ba297d66c8c7bd2",
  "proof/actual779.json": "845b065fa90326b95238e60de83b279d77d0d2aa03778ad7e3232e62f71e7704",
  "proof/exact779.log": "f90f23a8545d45c28276715d81fc5b9ba22a2934c48a07ca954fe5dd36d3021c",
  "proof/guard-contract.log": "2cafe329b27a8a6df5f74c057b1967a0711182896bf7c037bf408d9684a4fab7",
  "proof/guarded-overlay.log": "588301c489b738a4caf1f86afdfb42e3dae5cba5ed4b709c4880812c34f92eeb",
  "proof/helper-method.log": "28364004fb8425d2fffed8688b1b1cc8ddff8f80bc9e0bd13bb193ff4e43b3f6",
  "proof/link.log": "a554afac09e3e559ab7e2dcc4bc0d5ae6086ce732ba7bac64a5e107fdc500cce",
  "proof/off.log": "6afdedf73a0393d176b63f5339d3d51ff1a7bf9c9b4e584ca8fd25ac835de3a6",
  "proof/on.log": "128e59315c3ed21ab6fdfe62be042b6314cce49d630c086587f3808bea1c16bb",
  "proof/phase-contract.log": "4c9ae003aaa3e0ada851a58092e84d89a86188de28478639be7d5c530fc0a832",
  "proof/source-inverse.log": "5aece83e72e290949aa2b67c417758fd6ad944372d061234f8224f291451177f",
  "SHA256SUMS": "d233031eb43d2ccd094a37a5b20a3997f4efca1b18e9a5a7694424a6f6471154"
}
h=lambda b:hashlib.sha256(b).hexdigest()
archive,out=map(pathlib.Path,sys.argv[1:])
raw=archive.read_bytes();assert len(raw)==16507 and h(raw)=="c71984495f4f34253d1bcfb2858c163ba4988067cd4ad8bf6612e7eb72513f48"
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert len(z.namelist())==len(set(z.namelist()))==15 and z.testzip() is None
 assert {n:h(z.read(n)) for n in z.namelist()}==PINS
 assert z.read("proof/guard-contract.log")==b"P121_STAGE779B_GUARD_CONTRACT valid=2 negative=5 noServerOrLevelStarted=true\n"
 assert z.read("proof/off.log")==b"P121_STAGE779_CONTRACT OFF exact no selected sample\n"
 assert z.read("proof/phase-contract.log")==b"P121_STAGE779_SYNTHETIC_PROOF 4 exact rows, default OFF zero, sums exact; not native/runtime acceptance\n"
 assert z.read("proof/helper-method.log").decode().strip()=="P121_STAGE779B_HELPER_EXACT scheduled only old=237ea9ec0e9a01141c88b77f3a74cf4d0b0cff6fe48d31ac0192efbf7248e7a5 new=aadeb6c7365a174432a315484b204fd410743a48cf5ade547a14dae054b4328f"
 for n in z.namelist():
  if n.startswith("classes/"):
   o=out/n[len("classes/"):];o.parent.mkdir(parents=True,exist_ok=True)
   with o.open("xb") as f:f.write(z.read(n))
print("P121_STAGE780_EXACT_779B_ARTIFACT "+json.dumps({"artifact":18461536990,"sha":h(raw),"members":len(PINS),"allPinsExact":True,"guardBuildOnly":True},sort_keys=True))
