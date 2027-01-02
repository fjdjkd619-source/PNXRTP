#!/usr/bin/env python3
"""Stage792 exact Stage789 + actual Stage790 byte overlay; no runtime or host access."""
import argparse,hashlib,io,json,re,stat,zipfile
from pathlib import Path,PurePosixPath
BASE_OUTER="e73654230a2e3aab510bb7d66b89b1b93b6898d050a8cb324320bd19eac68bc9"
BASE_INNER="4d97c54f922acef2217a98a1a07b714b44c0d3d1872578a506dbbe2ca5aa978f"
CAND_OUTER="cde4c9a1c96a21320f8e8a1223f43ce1feaeb9831b33d91511c6f9dcd98370b0"
CAND_JAR="4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182"
BASE_NAME="PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip"
CAND_NAME="stage790-output/PNXRTP-Stage790-DEADLINE-UNACCEPTED.jar"
PLUGIN="plugins/PNXRTP-1.2.0-P121.jar"
WRAPPER="start-nightly-deadline-bench.sh"
DOC="STAGE792-NIGHTLY-DEADLINE-BENCHMARK-RU.md"
OUTPUT_NAME="PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip"
OLD_PINS={
 "powernukkitx.jar":"4470e280f88e5ccd0c93fa908aad5192fe6c87423faabda8dd9b2ced3c17e569",
 "plugins/PNX-Terra-1.0.0.jar":"0acba9210ef38084026b4785369de4c37e9425fb1cf6e75b9421dc4bc27ada74",
 PLUGIN:"fd6caa5666e362789b8be3d861c16ff8023eda0a5c0ebae93ccd3af023cfa2b0",
 "start-immutable-new-world.sh":"3d153b86f22f052c82106d7b9d75dda91a5950214584fe48a91f48a09e5bbd24",
 "start-offline-prewarm-bench.sh":"a369b8db78bcce36930780ff9c86cb42d6856dd72835f0e253d9c4627f182367",
 "STAGE757-OFFLINE-BENCHMARK-RU.md":"2d747354b95d27905cd574397087948f318c3dce57400cb5b8087eb0eebb87d8",
 "STAGE774-OFFLINE-COLD-BENCHMARK-RU.md":"fc4de6c13742925d5ed9e2e3c6f71b82345f40e7037f13d42a9db0092b4d338c",
 "pnx.yml":"41e06b202c294307deff4a667ba3d1c3e3772e39ddca773af2660e5108a5c3b3",
 "server.properties":"ad444f1f6e53aebb70d6c956d51db8164a6c54585a12547d54e69c8b1d40619e",
 "worlds/world/config.json":"9765f1855a8408b4fe6b97d3149a8237e11a44882f38a740d9f28eb80d8c1fc5",
 "start-nightly-prewarm.sh":"320e9aee1b36aaec0147832962b6c7e54d952c6db2cef23b6e23251c99a5a53f",
 "STAGE789-NIGHTLY-BENCHMARK-RU.md":"3718a14985458922b0c785415701b2b43fd810e92be6909e8140acb61d0d4cd6",
 "MANIFEST.json":"2d805a409fc32081d97a28ac6e20293b4cc1041f06c8556a511bab58f059a898",
 "ENGINE_SHA256SUMS":"a35e6c86d73d37642813766e3559a94bed9976a49640f855bf60bc63b3a81e2a",
 "SHA256SUMS":"a9e51626111b1264b6762cc56dc99427610c5e432121747ab4f5c79591c76c92",
}
CAND_MEMBERS={
  "stage786-output/candidate.sha256": "8c813e37fb6dd3fa3f699f03477237a5db8451ebb8af17b53109958be310439d",
  "stage786-output/contract-run.log": "411ba563e3d0413bdd86051e210c1cb6d69ad969d28d77a4cb2ef8561ef10803",
  "stage786-output/exact-source.log": "2cf944d9987739ebcee3491a803e7a5ccd5cc7a7922d628813ae76574aa8d726",
  "stage790-output/PNXRTP-Stage790-DEADLINE-UNACCEPTED.jar": "4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182",
  "stage790-output/candidate.sha256": "808cdce2876ae5845bc43ee133cc78bbdefbd6a1001cf45fff82905e7fa0290d",
  "stage790-output/contract-run.log": "3edb0e293319445d80232c6481326deffb9080a37b180fd428f7c6ef5292176b",
  "stage790-output/exact-source.log": "c4778e517d3627c63fbccd06de855e785809100fc14a35dd145548f28ae3027c",
  "stage790-output/jar-delta.json": "703c70772688126abfce79632c2ddf788cbafcc506a9d3555e35bc7cd789dc12",
  "stage790-output/rebuild.log": "3edb0e293319445d80232c6481326deffb9080a37b180fd428f7c6ef5292176b"
}
CHANGED={"ENGINE_SHA256SUMS","SHA256SUMS","MANIFEST.json",PLUGIN}
ADDED={WRAPPER,DOC}
def sha(data):return hashlib.sha256(data).hexdigest()
def infos(z):
    members=z.infolist()
    assert len({x.filename for x in members})==len(members)
    for entry in members:
        name=entry.filename;p=PurePosixPath(name)
        assert not p.is_absolute() and ".." not in p.parts and "\\" not in name
        assert name.rstrip("/")==str(p) and not entry.flag_bits&1,name
        assert stat.S_IFMT(entry.external_attr>>16) in (stat.S_IFREG,stat.S_IFDIR,0),name
    assert z.testzip() is None
    return {entry.filename:entry for entry in members}
def check_table(data,filehash,complete=False):
    rows=[]
    for line in data.decode().splitlines():
        digest,rel=line.split("  ",1)
        assert re.fullmatch(r"[a-f0-9]{64}",digest) and filehash.get(rel)==digest,line
        rows.append((digest,rel))
    assert len({r for _,r in rows})==len(rows)
    if complete:assert {r for _,r in rows}==set(filehash)-{"SHA256SUMS"}
    return rows
def table(rows,hashes,extra=()):
    return "".join(f"{hashes[r]}  {r}\n" for r in [r for _,r in rows]+sorted(extra)).encode()
def stage(base_outer,cand_outer,wrapper,doc,output):
    assert len(base_outer)==122486428 and sha(base_outer)==BASE_OUTER
    assert len(cand_outer)==69604 and sha(cand_outer)==CAND_OUTER
    with zipfile.ZipFile(io.BytesIO(base_outer)) as z:
        infos(z)
        base=z.read(BASE_NAME)
        oldproof=json.loads(z.read("verification.json"))
        assert oldproof["status"]=="BUILD_ONLY_STRUCTURAL_VALIDATION_NOT_ACCEPTED"
        assert oldproof["archiveSha256"]==BASE_INNER and oldproof["candidateJarSha256"]==OLD_PINS[PLUGIN]
        assert not oldproof["productionAcceptance"] and not oldproof["realHostAccessed"]
    assert len(base)==122479672 and sha(base)==BASE_INNER
    with zipfile.ZipFile(io.BytesIO(cand_outer)) as z:
        assert set(infos(z))==set(CAND_MEMBERS)
        assert all(sha(z.read(n))==d for n,d in CAND_MEMBERS.items())
        candidate=z.read(CAND_NAME)
        log=z.read("stage790-output/contract-run.log")
        assert log==z.read("stage790-output/rebuild.log")
        assert b"P121_STAGE790_CONTRACTS_PASS defaultOff=true invalid=true exactBoundary=true noRearm=true explicitRestart=true clockLatch=true signedWrap=true ownerRecheckModel=true noNative=true" in log.splitlines()
        delta=json.loads(z.read("stage790-output/jar-delta.json"))
    assert len(candidate)==64377 and sha(candidate)==CAND_JAR
    with zipfile.ZipFile(io.BytesIO(base)) as z,zipfile.ZipFile(io.BytesIO(candidate)) as newjar:
        entries=infos(z);newentries=infos(newjar)
        files={n:z.read(n) for n,i in entries.items() if not i.is_dir()}
        assert len(entries)==1993 and len(files)==1990 and len(newentries)==35
        assert {n for n in files if n.startswith("worlds/")}=={"worlds/world/config.json"}
        assert files[".pnxterra-nexuz-bench"]==b"PNXRTP-NEXUZ-BENCH-v1\n" and not ADDED&set(files)
        for n,d in OLD_PINS.items():assert sha(files[n])==d,n
        with zipfile.ZipFile(io.BytesIO(files[PLUGIN])) as oldjar:
            assert len(infos(oldjar))==33
            assert oldjar.read("plugin.yml")==newjar.read("plugin.yml") and oldjar.read("META-INF/MANIFEST.MF")==newjar.read("META-INF/MANIFEST.MF")
            a,b=set(oldjar.namelist()),set(newjar.namelist())
            assert a<=b
            added={n:sha(newjar.read(n)) for n in sorted(b-a)}
            changed={n:sha(newjar.read(n)) for n in sorted(a&b) if oldjar.read(n)!=newjar.read(n)}
            assert delta=={"added":added,"changed":changed,"unchanged":29,"nativeRun":False,"productionAcceptance":False}
        oldhash={n:sha(v) for n,v in files.items()}
        engine_rows=check_table(files["ENGINE_SHA256SUMS"],oldhash)
        all_rows=check_table(files["SHA256SUMS"],oldhash,complete=True)
        assert len(engine_rows)==1935 and len(all_rows)==1989 and PLUGIN in {r for _,r in engine_rows}
        manifest=json.loads(files["MANIFEST.json"]);original=dict(manifest)
        assert manifest["productionAcceptance"] is False and manifest["includesExistingWorlds"] is False
        assert manifest["testOnlyEngineFlagsEnabled"] is False and manifest["immutableNewWorldProfile"] is True
        assert manifest["benchmarkProfile"]=={"seed":999,"cpu":3,"ramMiB":6144,"java":25,"heapMiB":2560,"freshSeparateDirectory":True}
        assert manifest["pregenPlugin"]==OLD_PINS[PLUGIN] and manifest["status"]=="stage789-nightly-finite-benchmark-only-not-accepted"
        assert manifest["strictStoppedPhysicalGate"].startswith("RED 60;")
        old=manifest.pop("offlineBenchmark")
        assert old["sourceArtifact"]==18465898504 and not old["defaultEnabled"] and not old["release"] and not old["deploymentAuthorized"]
        manifest.update(status="stage792-nightly-deadline-benchmark-only-not-accepted",
            candidateLabel="Stage792 isolated nightly finite deadline benchmark; no release or deployment",
            pregenPlugin=CAND_JAR,priorStage789OfflineBenchmark=old,
            offlineBenchmark={
                "sourceRun":53310389770,"sourceArtifact":18471385165,
                "previousBuildArtifact":18468080346,"previousBuildZipSha256":BASE_INNER,
                "candidateExactPreviouslyRebuilt":True,"currentSourceRebuilt":False,
                "property":"pnxrtp.nightly.maxSeconds","nightlyProperty":"pnxrtp.nightly.enabled","defaultEnabled":False,
                "explicitBudgetSeconds":{"min":1,"max":86400,"example":28800},"manualSpawnOnly":True,"noPlayers":True,
                "explicitCanonicalQuotaRoot":True,"manualStartRequired":True,"noAutoStop":True,"noAutoRearm":True,
                "restartUnarmed":True,"softBytes":20000000000,"reserveBytes":2000000000,"effectiveSoftRefusalBytes":18000000000,
                "notPanelQuotaGuarantee":True,"externalPanelMonitoringRequired":True,
                "baseOverlapEnabledOnlyInWrapper":True,"coldOverlapEnabled":False,"autoTravel":False,
                "separateOptInLauncher":WRAPPER,"readme":DOC,
                "hostedNativeEvidenceRun":53311121239,"hostedNativeEvidenceArtifact":18472590046,
                "hostedNativeEvidenceSha256":"f03fcc674df81b85b7ed312facb1fd2c1d7f75769032cb4236765d131d894f71",
                "actualHostedFiniteRawAckCount":113,"actualHostedDeadlineSeconds":45,
                "actualHostedDeadlineGate":True,"actualDeadlineAcceptedDrainBoundaryProven":True,
                "actualHostedLowBudgetRefusal":True,"actualDiskAcceptedDrainBoundaryProven":False,
                "actualJoinTested":False,"unattendedEightHourProof":False,
                "scope":"Manual finite offline timed benchmark only; prior physical RED retained. No actual user host or foreground claim.",
                "realHostVerified":False,"release":False,"deploymentAuthorized":False,"basePhysicalGateStillRed":True})
        for n,v in original.items():
            if n not in {"status","candidateLabel","pregenPlugin","offlineBenchmark"}:assert manifest[n]==v,n
        assert manifest["priorStage789OfflineBenchmark"]==original["offlineBenchmark"]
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
                    old=entries.get(n);i=zipfile.ZipInfo(n,date_time=(2027,1,2,0,0,0))
                    i.create_system=old.create_system if old else 3
                    i.external_attr=old.external_attr if old else (stat.S_IFREG|(0o755 if n==WRAPPER else 0o644))<<16
                    i.compress_type=zipfile.ZIP_STORED if n.endswith("/") else zipfile.ZIP_DEFLATED
                    out.writestr(i,b"" if n.endswith("/") else updated[n],compresslevel=6)
            return sink.getvalue()
        archive=serialize();assert archive==serialize()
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
            assert (ri[WRAPPER].external_attr>>16)&0o111 and not (ri[DOC].external_attr>>16)&0o111
            assert all(newhash[n]==oldhash[n] for n in files if n not in CHANGED)
        evidence={
            "status":"BUILD_ONLY_STRUCTURAL_VALIDATION_NOT_ACCEPTED",
            "baseArtifact":18468080346,"baseOuterSha256":BASE_OUTER,"baseInnerSha256":BASE_INNER,
            "candidateArtifact":18471385165,"candidateOuterSha256":CAND_OUTER,"candidateJarSha256":CAND_JAR,
            "archiveSha256":sha(archive),"archiveBytes":len(archive),
            "unchangedFiles":len(files)-len(CHANGED),"baseEntries":len(entries),"resultEntries":len(entries)+len(ADDED),
            "changedOldNewSha256":{n:[oldhash[n],newhash[n]] for n in sorted(CHANGED)},
            "addedSha256":{n:newhash[n] for n in sorted(ADDED)},"pluginJarClassDelta":delta,
            "allExistingModeBitsPreserved":True,"allExistingCreateSystemPreserved":True,"completeHashTablesVerified":True,
            "engineHashRows":len(engine_rows),"archiveHashRows":len(all_rows)+len(ADDED),
            "duplicateOrUnsafeEntries":0,"zipCrcPass":True,"twoIndependentSerializationsEqual":True,
            "normalLauncherBytesUnchanged":True,"priorStage774WrapperBytesUnchanged":True,"priorStage789WrapperBytesUnchanged":True,
            "seedConfigBytesUnchanged":True,"networkAndAuthBytesUnchanged":True,
            "oldArchivesUnchanged":True,"includesExistingWorlds":False,"productionAcceptance":False,
            "actualDeadlineAcceptedDrainBoundaryProven":True,"actualDiskAcceptedDrainBoundaryProven":False,"actualJoinTested":False,
            "runtimeExecuted":False,"realHostAccessed":False}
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
