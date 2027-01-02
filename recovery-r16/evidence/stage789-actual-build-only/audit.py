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
 assert len(base_outer)==122471273 and sha(base_outer)=="66924cbf47cf3d970ea8ac175430f26171a14e36bd93288bc12dfdec643fcde5"
 assert len(candidate_outer)==66305 and sha(candidate_outer)=="ab91c2b8e59624e57178476bc5b0d493151d28465125934a8b369fc27bc280f8"
 b=zopen(base_outer);c=zopen(candidate_outer);a=zopen(actual_outer)
 base=b.read("PNXRTP-STAGE774-OFFLINE-COLD-BENCHMARK-ONLY.zip")
 plugin=c.read("stage786-output/PNXRTP-Stage786-NIGHTLY-UNACCEPTED.jar")
 result=a.read("PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip")
 assert len(base)==122465438 and sha(base)=="9e2d65b5eabb565d1078ca093d3c8a45199afbc372ef527be4f95a7dc06aa46d"
 assert len(plugin)==61200 and sha(plugin)=="fd6caa5666e362789b8be3d861c16ff8023eda0a5c0ebae93ccd3af023cfa2b0"
 assert len(result)==122479672 and sha(result)=="4d97c54f922acef2217a98a1a07b714b44c0d3d1872578a506dbbe2ca5aa978f"
 x,y=zopen(base),zopen(result)
 ox={i.filename:i for i in x.infolist()};ny={i.filename:i for i in y.infolist()}
 assert len(ox)==1991 and len(ny)==1993 and set(ox)<=set(ny)
 changed={};added={};same=0
 for n,i in ox.items():
  j=ny[n];assert i.external_attr==j.external_attr and i.create_system==j.create_system
  old,new=x.read(n),y.read(n)
  if old!=new:changed[n]=[sha(old),sha(new)]
  elif not i.is_dir():same+=1
 for n in set(ny)-set(ox):added[n]=sha(y.read(n))
 assert same==1984 and set(changed)=={"ENGINE_SHA256SUMS","SHA256SUMS","MANIFEST.json","plugins/PNXRTP-1.2.0-P121.jar"}
 assert added=={"start-nightly-prewarm.sh":"320e9aee1b36aaec0147832962b6c7e54d952c6db2cef23b6e23251c99a5a53f",
                "STAGE789-NIGHTLY-BENCHMARK-RU.md":"3718a14985458922b0c785415701b2b43fd810e92be6909e8140acb61d0d4cd6"}
 assert y.read("plugins/PNXRTP-1.2.0-P121.jar")==plugin
 assert stat.S_IMODE(ny["start-nightly-prewarm.sh"].external_attr>>16)==0o755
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
 assert len(allhash)==1989 and allhash=={n:d for n,d in filehash.items() if n!="SHA256SUMS"}
 m=json.loads(y.read("MANIFEST.json"));prior=json.loads(x.read("MANIFEST.json"))
 assert m["priorStage774OfflineBenchmark"]==prior["offlineBenchmark"]
 assert all(m[k]==v for k,v in prior.items() if k not in ("status","candidateLabel","pregenPlugin","offlineBenchmark"))
 assert not m["productionAcceptance"] and not m["includesExistingWorlds"] and m["strictStoppedPhysicalGate"].startswith("RED 60;")
 n=m["offlineBenchmark"];assert n["actualHostedFiniteRawAckCount"]==113 and n["actualHostedLowBudgetRefusal"] and not n["actualAcceptedDrainBoundaryProven"] and not n["actualJoinTested"]
 assert not n["nativeOfflineSafetyGate"] and not n["defaultEnabled"] and n["explicitCanonicalQuotaRoot"] and n["manualSpawnOnly"]
 assert n["notPanelQuotaGuarantee"] and n["externalPanelMonitoringRequired"] and n["softBytes"]==20000000000 and n["reserveBytes"]==2000000000
 assert not n["realHostVerified"] and not n["release"] and not n["deploymentAuthorized"]
 log=a.read("wrapper-contract.log").decode().splitlines()
 lines=[l for l in log if l.startswith("STAGE789_STUB")]
 assert len(lines)==2
 for mode,l in zip(("fresh","resume"),lines):
  match=re.fullmatch(r"STAGE789_STUB mode="+mode+r" options=-Dpnxrtp.stage686.autoTravel=false -Dpnxrtp.stage738.offlineProbePipeline=true -Dpnxrtp.stage762.offlinePersistedBatchPipeline=false -Dpnxrtp.nightly.enabled=true -Dpnxrtp.nightly.root=(/tmp/stage789-wrapper-[A-Za-z0-9]+/container) -Dpnxrtp.nightly.softBytes=20000000000 -Dpnxrtp.nightly.reserveBytes=2000000000",l)
  assert match,l
 assert log[-1]=="STAGE789_WRAPPER_CONTRACT_PASS positives=2 negatives=13 isolatedCanonicalRoot=true explicitNightly=true defaultOff=true noJava=true"
 v=json.loads(a.read("verification.json"));v2=json.loads(a.read("independent-overlay-proof.json"))
 assert v["archiveSha256"]==v2["archiveSha256"]==sha(result) and v["archiveBytes"]==v2["archiveBytes"]==len(result)
 assert v["changedOldNewSha256"]==v2["changedOldNewSha256"]==changed and v["addedSha256"]==v2["addedSha256"]==added
 assert v["unchangedFiles"]==v2["unchangedFiles"]==same
 assert all(not q["runtimeExecuted"] and not q["realHostAccessed"] and not q["productionAcceptance"] for q in (v,v2))
 assert a.read("PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip.sha256").decode()==sha(result)+"  PNXRTP-STAGE789-NIGHTLY-BENCHMARK-ONLY.zip\n"
 return {"outerBytes":len(actual_outer),"outerSHA":sha(actual_outer),"outerMembers":{i.filename:{"sha256":sha(a.read(i)),"bytes":i.file_size} for i in a.infolist()},
  "innerBytes":len(result),"innerSHA":sha(result),"unchangedFiles":same,"changed":changed,"added":added,"engineHashRows":len(e1),"archiveHashRows":len(allhash),
  "actualWrapperContract":log,"wrapperMode":oct(stat.S_IMODE(ny["start-nightly-prewarm.sh"].external_attr>>16)),
  "normalLauncherExact":True,"priorWrapperExact":True,"actualJoinTested":False,"actualAcceptedDrainBoundaryProven":False,"productionAcceptance":False,"runtimeExecuted":False,"realHostAccessed":False}

if __name__=="__main__":
 import sys
 assert len(sys.argv)==4,'pass Stage774 outer ZIP, Stage786 outer ZIP, Stage789 outer ZIP'
 b,c,a=[Path(p).read_bytes() for p in sys.argv[1:]]
 assert len(a)==122486428 and sha(a)=="e73654230a2e3aab510bb7d66b89b1b93b6898d050a8cb324320bd19eac68bc9"
 print(json.dumps(assess(b,c,a),indent=2,sort_keys=True))
