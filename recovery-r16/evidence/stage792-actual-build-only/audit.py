import io,zipfile,hashlib,stat,re,json
from pathlib import PurePosixPath,Path
sha=lambda b:hashlib.sha256(b).hexdigest()
def zopen(data):
 z=zipfile.ZipFile(io.BytesIO(data))
 assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
 for i in z.infolist():
  p=PurePosixPath(i.filename)
  assert not p.is_absolute() and ".." not in p.parts and "\\" not in i.filename and i.filename.rstrip("/")==str(p)
  assert stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR)
 return z
def assess(base_outer,candidate_outer,actual_outer):
 assert len(base_outer)==122486428 and sha(base_outer)=="e73654230a2e3aab510bb7d66b89b1b93b6898d050a8cb324320bd19eac68bc9"
 assert len(candidate_outer)==69604 and sha(candidate_outer)=="cde4c9a1c96a21320f8e8a1223f43ce1feaeb9831b33d91511c6f9dcd98370b0"
 b=zopen(base_outer);c=zopen(candidate_outer);a=zopen(actual_outer)
 base=b.read("PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip")
 plugin=c.read("stage790-output/PNXRTP-Stage790-DEADLINE-UNACCEPTED.jar")
 result=a.read("PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip")
 assert len(base)==122479672 and sha(base)=="4d97c54f922acef2217a98a1a07b714b44c0d3d1872578a506dbbe2ca5aa978f"
 assert len(plugin)==64377 and sha(plugin)=="4a721156fbb33b182a4ce8ae5757ade17695b38135f151e35e98084ed3719182"
 assert len(result)==122487138 and sha(result)=="56319955e2439646373e7681bc3f0d757cef06f1cb2969f1768ed7b3449b4491"
 x,y=zopen(base),zopen(result)
 ox={i.filename:i for i in x.infolist()};ny={i.filename:i for i in y.infolist()}
 assert len(ox)==1993 and len(ny)==1995 and set(ox)<=set(ny)
 changed={};added={};same=0
 for n,i in ox.items():
  j=ny[n];assert i.external_attr==j.external_attr and i.create_system==j.create_system
  old,new=x.read(n),y.read(n)
  if old!=new:changed[n]=[sha(old),sha(new)]
  elif not i.is_dir():same+=1
 for n in set(ny)-set(ox):added[n]=sha(y.read(n))
 assert same==1986 and set(changed)=={"ENGINE_SHA256SUMS","SHA256SUMS","MANIFEST.json","plugins/PNXRTP-1.2.0-P121.jar"}
 assert added=={"start-nightly-deadline-bench.sh":"21fe68de0ce4eb4d1a661045a7bb2f50f4f6b78f900c7a564d30b59715c56e95",
                "STAGE792-NIGHTLY-DEADLINE-BENCHMARK-RU.md":"ab5d848e1dee935982e6bb27fc7e8bbbb2f7a68c53df5eb0d95a3e6ab2f6cbb5"}
 assert y.read("plugins/PNXRTP-1.2.0-P121.jar")==plugin
 assert stat.S_IMODE(ny["start-nightly-deadline-bench.sh"].external_attr>>16)==0o755
 assert {n for n,i in ny.items() if n.startswith("worlds/") and not i.is_dir()}=={"worlds/world/config.json"}
 filehash={n:sha(y.read(n)) for n,i in ny.items() if not i.is_dir()}
 def table(name,z):
  m={}
  for l in z.read(name).decode().splitlines():
   d,n=l.split("  ",1);assert n not in m
   m[n]=d
  return m
 e0=table("ENGINE_SHA256SUMS",x);e1=table("ENGINE_SHA256SUMS",y);allhash=table("SHA256SUMS",y)
 assert len(e0)==len(e1)==1935 and set(e0)==set(e1)
 assert {n for n in e1 if e1[n]!=e0[n]}=={"plugins/PNXRTP-1.2.0-P121.jar"}
 assert all(filehash[n]==d for n,d in e1.items())
 assert len(allhash)==1991 and allhash=={n:d for n,d in filehash.items() if n!="SHA256SUMS"}
 m=json.loads(y.read("MANIFEST.json"));prior=json.loads(x.read("MANIFEST.json"))
 assert m["priorStage789OfflineBenchmark"]==prior["offlineBenchmark"]
 assert all(m[k]==v for k,v in prior.items() if k not in ("status","candidateLabel","pregenPlugin","offlineBenchmark"))
 assert not m["productionAcceptance"] and not m["includesExistingWorlds"] and m["strictStoppedPhysicalGate"].startswith("RED 60;")
 n=m["offlineBenchmark"];assert n["actualHostedFiniteRawAckCount"]==113 and n["actualHostedLowBudgetRefusal"] and not n["actualDiskAcceptedDrainBoundaryProven"] and not n["actualJoinTested"]
 assert n["actualHostedDeadlineGate"] and n["actualDeadlineAcceptedDrainBoundaryProven"] and n["actualHostedDeadlineSeconds"]==45
 assert n["explicitBudgetSeconds"]=={"min":1,"max":86400,"example":28800} and n["manualStartRequired"] and n["noAutoStop"] and n["noAutoRearm"] and n["restartUnarmed"] and not n["unattendedEightHourProof"]
 assert not n["defaultEnabled"] and n["explicitCanonicalQuotaRoot"] and n["manualSpawnOnly"]
 assert n["notPanelQuotaGuarantee"] and n["externalPanelMonitoringRequired"] and n["softBytes"]==20000000000 and n["reserveBytes"]==2000000000
 assert not n["realHostVerified"] and not n["release"] and not n["deploymentAuthorized"]
 log=a.read("wrapper-contract.log").decode().splitlines()
 lines=[l for l in log if l.startswith("STAGE792_STUB")]
 assert len(lines)==3
 for (mode,secs),l in zip((("fresh","1"),("fresh","28800"),("resume","86400")),lines):
  match=re.fullmatch(r"STAGE792_STUB mode="+mode+r" options=-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=false -Dpnxrtp.nightly.enabled=true -Dpnxrtp.nightly.root=(/tmp/stage792-wrapper-[A-Za-z0-9]+/container) -Dpnxrtp.nightly.softBytes=20000000000 -Dpnxrtp.nightly.reserveBytes=2000000000 -Dpnxrtp.nightly.maxSeconds="+secs,l)
  assert match,l
 assert log[-1]=="STAGE792_WRAPPER_CONTRACT_PASS positives=3 negatives=28 isolatedCanonicalRoot=true explicitBoundedDeadline=true defaultOff=true noJava=true"
 v=json.loads(a.read("verification.json"));v2=json.loads(a.read("independent-overlay-proof.json"))
 assert v["archiveSha256"]==v2["archiveSha256"]==sha(result) and v["archiveBytes"]==v2["archiveBytes"]==len(result)
 assert v["changedOldNewSha256"]==v2["changedOldNewSha256"]==changed and v["addedSha256"]==v2["addedSha256"]==added
 assert v["unchangedFiles"]==v2["unchangedFiles"]==same
 assert all(not q["runtimeExecuted"] and not q["realHostAccessed"] and not q["productionAcceptance"] for q in (v,v2))
 assert a.read("PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip.sha256").decode()==sha(result)+"  PNXRTP-STAGE792-NIGHTLY-DEADLINE-BENCHMARK-ONLY.zip\n"
 return {"outerBytes":len(actual_outer),"outerSHA":sha(actual_outer),"outerMembers":{i.filename:{"sha256":sha(a.read(i)),"bytes":i.file_size} for i in a.infolist()},
  "innerBytes":len(result),"innerSHA":sha(result),"unchangedFiles":same,"changed":changed,"added":added,"engineHashRows":len(e1),"archiveHashRows":len(allhash),
  "actualWrapperContract":log,"wrapperMode":oct(stat.S_IMODE(ny["start-nightly-deadline-bench.sh"].external_attr>>16)),
  "normalLauncherExact":True,"priorWrapperExact":True,"actualJoinTested":False,"actualDeadlineAcceptedDrainBoundaryProven":True,"actualDiskAcceptedDrainBoundaryProven":False,"productionAcceptance":False,"runtimeExecuted":False,"realHostAccessed":False}


if __name__=="__main__":
 import sys
 assert len(sys.argv)==4,'pass Stage789 outer ZIP, Stage790 outer ZIP, Stage792 outer ZIP'
 b,c,a=[Path(p).read_bytes() for p in sys.argv[1:]]
 assert len(a)==122494197 and sha(a)=="f4c1c9d648b56c3d50614cbdf1ebb59f00822384741cb92381435538dcfeaf8e"
 print(json.dumps(assess(b,c,a),indent=2,sort_keys=True))
