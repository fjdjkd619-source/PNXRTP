#!/usr/bin/env python3
"""Stage774 exact archived-input deterministic overlay; build-only, never Java/runtime/deploy."""
import argparse,hashlib,io,json,re,stat,zipfile
from pathlib import Path,PurePosixPath
BASE_OUTER="aeef2bea5704859e33e3d558d211b767147b1ee429f48bc517038d1933177fd3"
BASE_INNER="ab790a2ee602877c0da5045cca849f6945a3fc67899b595e0d8f92b53dba809c"
CAND_OUTER="8df7ca52b60e7bbffee0952d6f8b0155db3c18864a5e427f7180ce2d40c351e0"
CAND_JAR="2a909b52574b8e081b274a26e3bd602a2f74ea71d455c4d1a7cbd65280851941"
BASE_NAME="stage757-output/PNXRTP-STAGE757-OFFLINE-BENCHMARK-ONLY.zip"
CAND_NAME="stage762-output/PNXRTP-Stage762-OFFLINE-UNACCEPTED.jar"
PLUGIN="plugins/PNXRTP-1.2.0-P121.jar"
WRAPPER="start-offline-prewarm-bench.sh"
DOC="STAGE774-OFFLINE-COLD-BENCHMARK-RU.md"
OLD_DOC="STAGE757-OFFLINE-BENCHMARK-RU.md"
OUTPUT_NAME="PNXRTP-STAGE774-OFFLINE-COLD-BENCHMARK-ONLY.zip"
OLD_PINS={
    "powernukkitx.jar":"4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569",
    "plugins/PNX-Terra-1.0.0.jar":"0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74",
    PLUGIN:"058eefcd837c17d57c656e9e15e0634566c61f9a4a2348dad625b3dc3eab3e14",
    "start-immutable-new-world.sh":"3d153b86f22f052c82106d7b9d75dda91a5950214584fe48a91f48a09e5bbd24",
    WRAPPER:"abe52187bdad701d5826afa393e8d84f87bcc11d0bcce4406a23b1cf6e269bc9",
    OLD_DOC:"2d747354b95d27905cd574397087948f318c3dce57400cb5b8087eb0eebb87d8",
}
CAND_MEMBERS={
    CAND_NAME:CAND_JAR,
    "stage762-output/candidate.sha256":"f5343f47743c5eef36b985cfcaf2a68fbda261aedbbaf95cf82ab1588e77baa1",
    "stage762-output/contract-run.log":"ba722669c18264d31e39efa740463c235842004cf110ff1d844ffbf24c1175ff",
    "stage762-output/rebuild.log":"ba722669c18264d31e39efa740463c235842004cf110ff1d844ffbf24c1175ff",
    "stage762-output/exact-source.log":"bfb28ae73ed9d72006cc2752fda1723fef595d83ce3bf6c28544822e4cf59d2c",
    "stage738-output/candidate-contracts.log":"df734d0ebe5ae4625a131ca43ae02f540a045966212f2d70e821ea8662fba6eb",
    "stage738-output/candidate-rebuild.log":"df734d0ebe5ae4625a131ca43ae02f540a045966212f2d70e821ea8662fba6eb",
    "stage738-output/plugin-candidate.sha256":"63f9813529c462179a6d994fc9df7215b321b104450720b98f9d664a19ac9e8b",
    "stage686-output/candidate-contracts.log":"3c2a8798ce15ad053a37a88e9afddef601ca3951fb173a20732d58735e7a50a1",
}
CHANGED={"ENGINE_SHA256SUMS","SHA256SUMS","MANIFEST.json",PLUGIN,WRAPPER}
ADDED={DOC}
# Exact original Stage757 hash/ZIP/path safety and checksum-table helpers.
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

def stage(base_outer,cand_outer,wrapper,doc,output):
    assert len(base_outer)==122467375 and sha(base_outer)==BASE_OUTER
    assert len(cand_outer)==55688 and sha(cand_outer)==CAND_OUTER
    with zipfile.ZipFile(io.BytesIO(base_outer)) as z:
        infos(z)
        base=z.read(BASE_NAME)
        baseproof=json.loads(z.read("stage757-output/verification.json"))
        assert baseproof["status"]=="BUILD_ONLY_STRUCTURAL_VALIDATION_NOT_ACCEPTED"
        assert baseproof["archiveSha256"]==BASE_INNER and baseproof["candidateJarSha256"]==OLD_PINS[PLUGIN]
        assert baseproof["productionAcceptance"] is False and baseproof["realHostAccessed"] is False
    with zipfile.ZipFile(io.BytesIO(cand_outer)) as z:
        assert set(infos(z))==set(CAND_MEMBERS)
        assert all(sha(z.read(n))==d for n,d in CAND_MEMBERS.items())
        candidate=z.read(CAND_NAME)
        log=z.read("stage762-output/contract-run.log")
        assert log==z.read("stage762-output/rebuild.log")
        assert b"P121_STAGE762_CONTRACTS_PASS cases=896000 eligible=2 negatives=172 nativeIdleCases=64 nativeIdlePass=1 fullPersistedOnly=true" in log.splitlines()
    assert len(base)==122460623 and sha(base)==BASE_INNER
    assert len(candidate)==51235 and sha(candidate)==CAND_JAR
    with zipfile.ZipFile(io.BytesIO(base)) as z, zipfile.ZipFile(io.BytesIO(candidate)) as newjar:
        entries=infos(z)
        newentries=infos(newjar)
        files={n:z.read(n) for n,i in entries.items() if not i.is_dir()}
        assert len(entries)==1990 and len(files)==1987 and len(newentries)==28
        assert {n for n in files if n.startswith("worlds/")}=={"worlds/world/config.json"}
        assert files[".pnxterra-nexuz-bench"]==b"PNXRTP-NEXUZ-BENCH-v1\n" and DOC not in files
        for n,d in OLD_PINS.items():assert sha(files[n])==d,n
        with zipfile.ZipFile(io.BytesIO(files[PLUGIN])) as oldjar:
            assert len(infos(oldjar))==27
            assert oldjar.read("plugin.yml")==newjar.read("plugin.yml")
            a,b=set(oldjar.namelist()),set(newjar.namelist())
            removed=sorted(a-b)
            added=sorted(b-a)
            changed=sorted(n for n in a&b if oldjar.read(n)!=newjar.read(n))
            assert not removed
            assert added==["ru/leshaxarisha/pnxrtp/Stage762BatchPipeline.class"]
            assert changed==["ru/leshaxarisha/pnxrtp/PNXRTP$1.class","ru/leshaxarisha/pnxrtp/PNXRTP$SavedPoint.class","ru/leshaxarisha/pnxrtp/PNXRTP$WorldIndex.class","ru/leshaxarisha/pnxrtp/PNXRTP.class"]
        oldhash={n:sha(b) for n,b in files.items()}
        engine_rows=check_table(files["ENGINE_SHA256SUMS"],oldhash)
        all_rows=check_table(files["SHA256SUMS"],oldhash,complete=True)
        assert len(engine_rows)==1935 and len(all_rows)==1986
        assert PLUGIN in {rel for _,rel in engine_rows}
        assert WRAPPER not in {rel for _,rel in engine_rows} and OLD_DOC not in {rel for _,rel in engine_rows}
        manifest=json.loads(files["MANIFEST.json"])
        assert manifest["productionAcceptance"] is False and manifest["includesExistingWorlds"] is False
        assert manifest["testOnlyEngineFlagsEnabled"] is False and manifest["immutableNewWorldProfile"] is True
        assert manifest["benchmarkProfile"]=={"seed":999,"cpu":3,"ramMiB":6144,"java":25,"heapMiB":2560,"freshSeparateDirectory":True}
        assert manifest["pregenPlugin"]==OLD_PINS[PLUGIN] and manifest["status"]=="stage757-offline-benchmark-only-not-accepted"
        assert manifest["strictStoppedPhysicalGate"].startswith("RED 60;")
        original_manifest=dict(manifest)
        previous=manifest.pop("offlineBenchmark")
        assert previous["sourceArtifact"]==18435775970 and previous["defaultEnabled"] is False
        assert previous["release"] is False and previous["deploymentAuthorized"] is False
        manifest.update(
            status="stage774-offline-cold-resume-benchmark-only-not-accepted",
            candidateLabel="Stage774 isolated cold-resume-only benchmark; no release or deployment",
            pregenPlugin=CAND_JAR,
            priorStage757OfflineBenchmark=previous,
            offlineBenchmark={
                "sourceRun":53266649798,"sourceArtifact":18453490714,
                "previousBuildArtifact":18446374344,"previousBuildZipSha256":BASE_INNER,
                "candidateExactPreviouslyRebuilt":True,"currentSourceRebuilt":False,
                "baseProperty":"pnxrtp.stage738.offlineProbePipeline",
                "baseOverlapEnabledInBothArms":True,
                "property":"pnxrtp.stage762.offlinePersistedBatchPipeline",
                "defaultEnabled":False,"freshColdOnRejected":True,"explicitResumeOnly":True,
                "manualSpawnOnly":True,"noPlayers":True,"separateOptInLauncher":WRAPPER,
                "readme":DOC,"historicalReadmeNotForThisKit":OLD_DOC,
                "hostedNativeEvidenceRuns":[53267358150,53272102295],
                "scope":"Manual offline saved-world cursor comparison; no gameplay or new-generation improvement claim. No automatic travel.",
                "realHostVerified":False,"release":False,"deploymentAuthorized":False,
                "basePhysicalGateStillRed":True,
            },
        )
        for n,v in original_manifest.items():
            if n not in {"status","candidateLabel","pregenPlugin","offlineBenchmark"}:assert manifest[n]==v,n
        assert manifest["priorStage757OfflineBenchmark"]==original_manifest["offlineBenchmark"]
        updated=dict(files);updated[PLUGIN]=candidate;updated[WRAPPER]=wrapper;updated[DOC]=doc
        updated["MANIFEST.json"]=(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n").encode()
        hashes={n:sha(b) for n,b in updated.items()}
        updated["ENGINE_SHA256SUMS"]=table(engine_rows,hashes)
        for digest,n in engine_rows:assert digest==hashes[n] or n==PLUGIN,n
        hashes={n:sha(b) for n,b in updated.items()}
        updated["SHA256SUMS"]=table(all_rows,hashes,ADDED)
        assert {n for n in files if files[n]!=updated[n]}==CHANGED
        assert set(updated)-set(files)==ADDED and set(files)<=set(updated)
        def serialize():
            sink=io.BytesIO()
            with zipfile.ZipFile(sink,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
                for n in sorted(set(entries)|ADDED):
                    old=entries.get(n)
                    i=zipfile.ZipInfo(n,date_time=(2027,1,2,0,0,0))
                    i.create_system=old.create_system if old else 3
                    i.external_attr=old.external_attr if old else (stat.S_IFREG|0o644)<<16
                    i.compress_type=zipfile.ZIP_STORED if n.endswith("/") else zipfile.ZIP_DEFLATED
                    out.writestr(i,b"" if n.endswith("/") else updated[n],compresslevel=6)
            return sink.getvalue()
        archive=serialize()
        assert archive==serialize(),"nondeterministic output"
        with zipfile.ZipFile(io.BytesIO(archive)) as result:
            ri=infos(result);assert set(ri)==set(entries)|ADDED
            for n,i in entries.items():
                assert ri[n].external_attr==i.external_attr and ri[n].create_system==i.create_system
                if i.is_dir():assert ri[n].is_dir() and result.read(n)==z.read(n)
                else:assert result.read(n)==updated[n],n
            for n in ADDED:assert result.read(n)==updated[n]
            newhash={n:sha(result.read(n)) for n,i in ri.items() if not i.is_dir()}
            check_table(result.read("ENGINE_SHA256SUMS"),newhash)
            check_table(result.read("SHA256SUMS"),newhash,complete=True)
            assert (ri[WRAPPER].external_attr>>16)&0o111
            assert all(newhash[n]==oldhash[n] for n in files if n not in CHANGED)
        evidence={
            "status":"BUILD_ONLY_STRUCTURAL_VALIDATION_NOT_ACCEPTED",
            "previousCandidateSourceRebuildExact":True,"currentSourceRebuilt":False,
            "baseArtifact":18446374344,"baseOuterSha256":BASE_OUTER,"baseInnerSha256":BASE_INNER,
            "candidateArtifact":18453490714,"candidateOuterSha256":CAND_OUTER,"candidateJarSha256":CAND_JAR,
            "archiveSha256":sha(archive),"archiveBytes":len(archive),
            "unchangedFiles":len(files)-len(CHANGED),"baseEntries":len(entries),"resultEntries":len(entries)+len(ADDED),
            "changed":sorted(CHANGED),"added":sorted(ADDED),
            "changedOldNewSha256":{n:[oldhash[n],newhash[n]] for n in sorted(CHANGED)},
            "addedSha256":{n:newhash[n] for n in sorted(ADDED)},
            "pluginJarClassDelta":{"added":added,"changed":changed,"removed":removed},
            "allExistingModeBitsPreserved":True,"allExistingCreateSystemPreserved":True,"completeHashTablesVerified":True,
            "engineHashRows":len(engine_rows),"archiveHashRows":len(all_rows)+len(ADDED),
            "duplicateOrUnsafeEntries":0,"zipCrcPass":True,"twoIndependentSerializationsEqual":True,
            "normalLauncherBytesUnchanged":True,"seedConfigBytesUnchanged":True,"networkAndAuthBytesUnchanged":True,
            "historicalStage757DocumentationPreserved":True,"productionAcceptance":False,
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
    p.add_argument("base_outer",type=Path);p.add_argument("candidate_outer",type=Path);p.add_argument("output",type=Path)
    args=p.parse_args();here=Path(__file__).parent
    evidence=stage(args.base_outer.read_bytes(),args.candidate_outer.read_bytes(),(here/WRAPPER).read_bytes(),(here/DOC).read_bytes(),args.output)
    print(json.dumps(evidence,indent=2))
