from pathlib import Path
import hashlib,json,zipfile
def sha(data): return hashlib.sha256(data).hexdigest()
original=Path("ready/powernukkitx.jar")
derived=Path("build-candidate/production-candidate-core.jar")
changes={f.relative_to("build-candidate/core").as_posix():f.read_bytes() for f in Path("build-candidate/core").rglob("*.class")}
allowed_prefixes=("org/powernukkitx/level/generator/NativeTerrainAccess","org/powernukkitx/level/generator/populator/normal/ShipwreckPopulator","org/powernukkitx/level/generator/populator/normal/OceanRuinPopulator","org/powernukkitx/level/generator/object/structures/utils/NativeStructureReservations","org/powernukkitx/level/generator/populator/generic/PopulatorRuinedPortal","org/powernukkitx/level/generator/populator/generic/PortalTargetGeometry")
exact={"org/powernukkitx/Server.class","org/powernukkitx/ItemRegistryDependency.class"}
def allowed(n):
 return n in exact or any(n==prefix+".class" or (n.startswith(prefix+"$") and n.endswith(".class")) for prefix in allowed_prefixes)
assert all(allowed(n) for n in changes),[n for n in changes if not allowed(n)]
assert exact<=set(changes)
with zipfile.ZipFile(original) as a,zipfile.ZipFile(derived) as b:
 assert len(a.namelist())==len(set(a.namelist())) and len(b.namelist())==len(set(b.namelist()))
 left={n:sha(a.read(n)) for n in a.namelist() if not n.endswith('/')}
 right={n:sha(b.read(n)) for n in b.namelist() if not n.endswith('/')}
 assert set(left)<=set(right)
 changed={n for n in left if left[n]!=right[n]}
 added=set(right)-set(left)
 assert changed|added<=set(changes),(changed,added)
 assert all(right[n]==sha(data) for n,data in changes.items())
 assert "org/powernukkitx/Server.class" in changed and "org/powernukkitx/ItemRegistryDependency.class" in added
 assert not any("OfflinePlayerUuid" in n or "FixtureAuth" in n or "LocalProtocol" in n for n in changed|added)
 for n in ("org/powernukkitx/Player.class","org/powernukkitx/registry/BlockRegistry.class","org/powernukkitx/registry/ItemRegistry.class"):
  assert left[n]==right[n],n
 assert b'pnxterra.fixture.itemRegistryDependency' not in b.read("org/powernukkitx/ItemRegistryDependency.class")
 report={"scope":"exact compiled entry allowlist; Server all non-startRegistries methods independently checked by injector; no identity overlay", "original":sha(original.read_bytes()),"candidate":sha(derived.read_bytes()),"changed":{n:[left[n],right[n]] for n in sorted(changed)},"added":{n:right[n] for n in sorted(added)},"unchanged":len(left)-len(changed)}
Path("build-candidate/standalone-core-proof.json").write_text(json.dumps(report,indent=2)+"\n")
print("STAGE671_EXACT_STANDALONE_CORE",len(changed),len(added),report["unchanged"])
