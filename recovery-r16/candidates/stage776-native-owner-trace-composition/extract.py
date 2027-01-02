#!/usr/bin/env python3
"""Verify complete actual Stage775b build archive before native fixture setup."""
import hashlib,io,json,pathlib,sys,zipfile
PINS={"build705/767-metrics-proof.json":"136b4f3417b3090b15bd19ebd0e367482a55cb3364f3d9d7034a30019e7bbfd7","build771/proof/overlay.json":"96224da3c9fb0ebeabd1b4047f4c13720d074af0a7b995a09cc89b4a75a14796","build771/proof/raw-gate.log":"6968882e1be280797e043dec69f1ba6e298a535d5221ebe54241c1ea93250afa","build771/proof/rawcomp-report.json":"d742fac3178149c376d26f6a21111f755e49f4960b1acdb17665986676a97964","build775/NetworkReadinessProbe.jar":"2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a","build775/helper/org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class":"24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105","build775/proof/guard.log":"56da257c89b673c35ff9361f340dc14bc53ac84b6f74ac9629cceed3818245a2","build775/proof/method-proof.json":"ca27e8c8fc274a0178245dabb84a68baa82158de1d828e111eadc1fd548e8fcd","build775/proof/method-proof.log":"9e783cd277276c7b57fb3afd20ed6376c740b40ff8cde3bece7b09df4ec7c0b7","build775/proof/output-sha.txt":"9eaea449b4cd779138c2b79261c6a4af4803d680503a231e12baa5ecb9f18bc0","build775/proof/overlay.json":"ff6abf6702529a4551ea5579cf08965ea143cfff63a812ed1f9da9849ea1d41d","build775/proof/overlay.log":"29928fcf3f86ea660b41b3ee44d093d6fd71be76ebdf3c59a5153596da342fe4","build775/proof/source-inverse.log":"5b1e55a2932bf71236e03d5ac80f7b03aa6fb7c08f8411b66a0ce6189484ca67","build775/proof/split-loader.log":"e8a99df1d777691690eec8d5379bade3584b866ccab96cf331f5c2c98dec80ce"}
H=lambda b:hashlib.sha256(b).hexdigest()
archive,old,engine,out,proof=map(pathlib.Path,sys.argv[1:])
raw=archive.read_bytes();assert len(raw)==44220 and H(raw)=="649441a3fdc410a86470c122841fa3877fc5fdfff55ff7e50bfeb39744b9835e"
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==14
 assert {n:H(z.read(n)) for n in z.namelist()}==PINS
 b=z.read('build775/NetworkReadinessProbe.jar');helper=z.read('build775/helper/org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class')
 assert len(b)==20768 and H(b)=='2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a'
 assert len(helper)==16118 and H(helper)=='24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105'
 g=z.read('build775/proof/guard.log').decode().splitlines();expected=['true','true']+['false']*16+['true']
 assert [x.split('expected=')[1].split()[0] for x in g if x.startswith('P121_STAGE763_OWNER_PHASE_CONTRACTS expected=')]==expected
 assert sum(x.startswith('P121_STAGE763_PROFILE_READY ') for x in g)==3 and sum(x.startswith('P121_STAGE763_PROFILE_REFUSE guard=') for x in g)==14
 assert 'P121_STAGE775_SPLIT_LOADER_REFUSED exactOrigins=true noServerOrLevelStarted=true' in z.read('build775/proof/split-loader.log').decode()
 o=json.loads(z.read('build775/proof/overlay.json'));m=json.loads(z.read('build775/proof/method-proof.json'))
 assert o['allMemberMetadataExact'] and o['unrelatedRawLocalRecordsExact'] and o['deterministicRepeat'] and o['candidate']==H(b)
 assert len(m['sameMethods'])==16 and len(m['guardChangedMethods'])==3 and m['unchangedOwnerObservationAndWindowSemantics'] and not m['nativeRun']
 assert 'P121_STAGE773C_EXACT_RAW_GATE classes=17 unchangedMethods=142 allowedChanged=13 unallowed=0 oldAndNewClassPins=47 nativeRunBeforeGate=false' in z.read('build771/proof/raw-gate.log').decode()
assert H(old.read_bytes())=='d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521'
P='org/powernukkitx/terra/probe/';core='org/powernukkitx/network/process/handler/'
with zipfile.ZipFile(old) as a,zipfile.ZipFile(io.BytesIO(b)) as n,zipfile.ZipFile(engine) as e:
 assert a.namelist()==n.namelist() and n.testzip() is None and [q for q in a.namelist() if a.read(q)!=n.read(q)]==[P+'Stage763OwnerPhaseProbe.class']
 assert n.read(P+'Stage763OwnerPhaseProbe.class')==helper and H(n.read(P+'R16NetworkReadinessProbe.class'))=='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21'
 for name,sha in {core+'LoginHandler.class':'04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57',core+'Stage771PrearmTrace.class':'1b41d36c0c75032d2a363ce00d8d4998d4188ca511ac5231af4450db9924392f',core+'Stage771PrearmTrace$TraceCounter.class':'521f50133baedd5105027beacc82cb752e93762d17974b111433cbf51e7a85b9','org/powernukkitx/level/Level.class':'1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01'}.items():assert H(e.read(name))==sha
with out.open('xb') as f:f.write(b)
record={'sourceArtifact':18457217207,'metricsJarSHA':H(b),'helperSHA':H(helper),'allMemberPinsExact':True,'exactGuardBuildEvidence':True,'actualCandidateEngineTracePins':True,'noNativeRunHere':True}
proof.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n');print('P121_STAGE776_EXACT_METRICS_ARTIFACT',json.dumps(record,sort_keys=True))
