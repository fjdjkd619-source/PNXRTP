#!/usr/bin/env python3
"""Stage757 build-only deterministic exact archived-input overlay; never runs Java or deploys."""
import argparse
import hashlib
import io
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

BASE_OUTER = "b03ae20b138e819a5f92b81c27d0a6f0a8e7cb245d9e7466a45b954fa5a7aab0"
BASE_INNER = "b7eae2f52df5f183d3d6bc16b9eeceead913d95bca960e61f088b74a17010b72"
CAND_OUTER = "e134f57160f9cbc5faed7e517059994253745bb0a1b2d264e298b4525f36c6fe"
CAND_JAR = "058eefcd837c17d57c656e9e15e0634566c61f9a4a2348dad625b3dc3eab3e14"
BASE_NAME = "PNXRTP-NEXUZ-STAGE680-HARDWARE-TEST.zip"
CAND_NAME = "stage738-output/PNXRTP-Stage738-OFFLINE-TEST.jar"
PLUGIN = "plugins/PNXRTP-1.2.0-P121.jar"
WRAPPER = "start-offline-prewarm-bench.sh"
DOC = "STAGE757-OFFLINE-BENCHMARK-RU.md"
OUTPUT_NAME = "PNXRTP-STAGE757-OFFLINE-BENCHMARK-ONLY.zip"
OLD_PINS = {
    "powernukkitx.jar": "4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569",
    "plugins/PNX-Terra-1.0.0.jar": "0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74",
    PLUGIN: "51eb621df7ec3ea634f00ac01467a135f390d5e9030db16ec09aa8dc4fc9b8e7",
    "start-immutable-new-world.sh": "3d153b86f22f052c82106d7b9d75dda91a5950214584fe48a91f48a09e5bbd24",
}
CHANGED = {"ENGINE_SHA256SUMS", "MANIFEST.json", "SHA256SUMS", PLUGIN}
ADDED = {WRAPPER, DOC}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def infos(z):
    members = z.infolist()
    assert len({x.filename for x in members}) == len(members), "duplicate entries"
    for entry in members:
        name = entry.filename
        p = PurePosixPath(name)
        assert not p.is_absolute() and ".." not in p.parts and "\\" not in name
        assert name.rstrip("/") == str(p) and not entry.flag_bits & 1, name
        assert stat.S_IFMT(entry.external_attr >> 16) in (
            stat.S_IFREG, stat.S_IFDIR, 0), name
    assert z.testzip() is None, "ZIP CRC failure"
    return {entry.filename: entry for entry in members}

def check_table(data, filehash, complete=False):
    rows = []
    for line in data.decode("utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        assert re.fullmatch(r"[a-f0-9]{64}", digest), line
        assert rel in filehash and filehash[rel] == digest, rel
        rows.append((digest, rel))
    assert len({rel for _, rel in rows}) == len(rows)
    if complete:
        assert {rel for _, rel in rows} == set(filehash) - {"SHA256SUMS"}
    return rows

def table(rows, hashes, extra=()):
    return "".join(f"{hashes[rel]}  {rel}\n"
                   for rel in [r for _,r in rows]+sorted(extra)).encode()

def stage(base_outer, cand_outer, rebuilt, wrapper, doc, output):
    assert sha(base_outer)==BASE_OUTER and sha(cand_outer)==CAND_OUTER
    with zipfile.ZipFile(io.BytesIO(base_outer)) as z:
        infos(z)
        base = z.read(BASE_NAME)
    with zipfile.ZipFile(io.BytesIO(cand_outer)) as z:
        infos(z)
        candidate = z.read(CAND_NAME)
    assert sha(base)==BASE_INNER and sha(candidate)==CAND_JAR
    assert sha(rebuilt)==CAND_JAR and rebuilt==candidate, "not exact source rebuilt candidate"
    with zipfile.ZipFile(io.BytesIO(base)) as z, zipfile.ZipFile(io.BytesIO(candidate)) as newjar:
        entries=infos(z)
        infos(newjar)
        files={n:z.read(n) for n,i in entries.items() if not i.is_dir()}
        assert len(entries)==1988 and len(files)==1985
        for n,d in OLD_PINS.items():
            assert sha(files[n])==d,n
        assert {n for n in files if n.startswith("worlds/")}=={"worlds/world/config.json"}
        assert files[".pnxterra-nexuz-bench"]==b"PNXRTP-NEXUZ-BENCH-v1\n"
        with zipfile.ZipFile(io.BytesIO(files[PLUGIN])) as oldjar:
            infos(oldjar)
            assert oldjar.read("plugin.yml")==newjar.read("plugin.yml")
            a,b=set(oldjar.namelist()),set(newjar.namelist())
            removed=sorted(a-b)
            added=sorted(b-a)
            changed=sorted(n for n in a&b if oldjar.read(n)!=newjar.read(n))
            assert not removed and len(added)==6 and len(changed)==6
            assert all(n.endswith(".class") and n.startswith("ru/leshaxarisha/pnxrtp/") for n in added+changed)
        oldhash={n:sha(b) for n,b in files.items()}
        engine_rows=check_table(files["ENGINE_SHA256SUMS"],oldhash)
        all_rows=check_table(files["SHA256SUMS"],oldhash,complete=True)
        assert len(engine_rows)==1935 and len(all_rows)==1984
        assert PLUGIN in {rel for _,rel in engine_rows}
        manifest=json.loads(files["MANIFEST.json"])
        assert manifest["productionAcceptance"] is False
        assert manifest["includesExistingWorlds"] is False
        assert manifest["testOnlyEngineFlagsEnabled"] is False
        assert manifest["immutableNewWorldProfile"] is True
        assert manifest["benchmarkProfile"]=={"seed":999,"cpu":3,"ramMiB":6144,"java":25,"heapMiB":2560,"freshSeparateDirectory":True}
        assert manifest["pregenPlugin"]==OLD_PINS[PLUGIN]
        assert manifest["strictStoppedPhysicalGate"].startswith("RED 60;")
        original_manifest=dict(manifest)
        manifest.update(
            status="stage757-offline-benchmark-only-not-accepted",
            candidateLabel="Stage757 isolated offline benchmark; no release or deployment",
            pregenPlugin=CAND_JAR,
            offlineBenchmark={
                "sourceRun":53222951339,"sourceArtifact":18435775970,
                "baseRun":53180361225,"baseArtifact":18418112975,
                "baseZipSha256":BASE_INNER,"sourceRebuildExact":True,
                "property":"pnxrtp.stage738.offlineProbePipeline",
                "defaultEnabled":False,"manualSpawnOnly":True,"noPlayers":True,
                "separateOptInLauncher":WRAPPER,
                "scope":"Stage738 from Stage686; no equivalence claim versus Stage680 foreground",
                "realHostVerified":False,"release":False,"deploymentAuthorized":False,
                "hostedLargerSoakEvidenceRun":53237990873,
                "basePhysicalGateStillRed":True,
            },
        )
        for n,v in original_manifest.items():
            if n not in {"status","candidateLabel","pregenPlugin"}:
                assert manifest[n]==v,n
        updated=dict(files)
        updated[PLUGIN]=candidate
        updated["MANIFEST.json"]=(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n").encode()
        # Existing immutable table's coverage and order remain exactly the same.
        hashes={n:sha(b) for n,b in updated.items()}
        updated["ENGINE_SHA256SUMS"]=table(engine_rows,hashes)
        for digest,n in engine_rows:
            assert digest==hashes[n] or n==PLUGIN,n
        assert WRAPPER not in files and DOC not in files
        updated[WRAPPER]=wrapper
        updated[DOC]=doc
        hashes={n:sha(b) for n,b in updated.items()}
        updated["SHA256SUMS"]=table(all_rows,hashes,ADDED)
        assert {n for n in files if files[n]!=updated[n]}==CHANGED
        assert set(updated)-set(files)==ADDED and set(files)<=set(updated)
        # Reproduce deterministically, retaining original UNIX file modes and
        # directory entries. No path extraction or filesystem side effects.
        def serialize():
            sink=io.BytesIO()
            with zipfile.ZipFile(sink,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
                for n in sorted(set(entries)|ADDED):
                    old=entries.get(n)
                    i=zipfile.ZipInfo(n,date_time=(2027,1,2,0,0,0))
                    i.create_system=old.create_system if old else 3
                    i.external_attr=old.external_attr if old else (
                        (stat.S_IFREG | (0o755 if n==WRAPPER else 0o644))<<16)
                    i.compress_type=zipfile.ZIP_STORED if n.endswith("/") else zipfile.ZIP_DEFLATED
                    out.writestr(i,b"" if n.endswith("/") else updated[n],compresslevel=6)
            return sink.getvalue()
        archive=serialize()
        assert archive==serialize(),"nondeterministic output"
        with zipfile.ZipFile(io.BytesIO(archive)) as result:
            ri=infos(result)
            assert set(ri)==set(entries)|ADDED
            for n,i in entries.items():
                assert ri[n].external_attr==i.external_attr
                if i.is_dir():
                    assert ri[n].is_dir()
                else:
                    assert result.read(n)==updated[n], n
            for n in ADDED:
                assert result.read(n)==updated[n]
            newhash={n:sha(result.read(n)) for n,i in ri.items() if not i.is_dir()}
            check_table(result.read("ENGINE_SHA256SUMS"),newhash)
            check_table(result.read("SHA256SUMS"),newhash,complete=True)
            assert (ri[WRAPPER].external_attr>>16)&0o111
            assert all(newhash[n]==oldhash[n] for n in files if n not in CHANGED)
        evidence={
            "status":"BUILD_ONLY_STRUCTURAL_VALIDATION_NOT_ACCEPTED",
            "sourceRebuildExact":True,"baseArtifact":18418112975,
            "baseOuterSha256":BASE_OUTER,"baseInnerSha256":BASE_INNER,
            "candidateArtifact":18435775970,"candidateOuterSha256":CAND_OUTER,
            "candidateJarSha256":CAND_JAR,"archiveSha256":sha(archive),
            "unchangedFiles":len(files)-len(CHANGED),"baseEntries":len(entries),
            "resultEntries":len(entries)+len(ADDED),"changed":sorted(CHANGED),"added":sorted(ADDED),
            "changedOldNewSha256":{n:[oldhash[n],newhash[n]] for n in sorted(CHANGED)},
            "addedSha256":{n:newhash[n] for n in sorted(ADDED)},
            "pluginJarClassDelta":{"added":added,"changed":changed,"removed":removed},
            "allExistingModeBitsPreserved":True,"completeHashTablesVerified":True,
            "engineHashRows":len(engine_rows),"archiveHashRows":len(all_rows)+len(ADDED),
            "duplicateOrUnsafeEntries":0,"zipCrcPass":True,"twoIndependentSerializationsEqual":True,
            "normalLauncherBytesUnchanged":True,"seedConfigBytesUnchanged":True,
            "networkAndAuthBytesUnchanged":True,"productionAcceptance":False,
            "foregroundEquivalenceClaim":False,"runtimeExecuted":False,"realHostAccessed":False,
        }
    if output is not None:
        output.mkdir(parents=True,exist_ok=False)
        (output/OUTPUT_NAME).write_bytes(archive)
        (output/(OUTPUT_NAME+".sha256")).write_text(sha(archive)+"  "+OUTPUT_NAME+"\n")
        (output/"verification.json").write_text(json.dumps(evidence,indent=2)+"\n")
    return evidence

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("base_outer",type=Path)
    p.add_argument("candidate_outer",type=Path)
    p.add_argument("rebuilt_jar",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    here=Path(__file__).parent
    evidence=stage(args.base_outer.read_bytes(),args.candidate_outer.read_bytes(),args.rebuilt_jar.read_bytes(),
                   (here/WRAPPER).read_bytes(),(here/DOC).read_bytes(),args.output)
    print(json.dumps(evidence,indent=2))
