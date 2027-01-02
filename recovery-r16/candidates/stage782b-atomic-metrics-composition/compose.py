#!/usr/bin/env python3
"""Stage782b actual donor + actual atomic capture, build only."""
import hashlib,io,json,pathlib,sys,zipfile,importlib.util,subprocess,os
P=pathlib.Path
H=lambda b:hashlib.sha256(b).hexdigest()
here=P(__file__).resolve().parent
repo=here.parent.parent.parent
design=repo/'recovery-r16/candidates/stage782-heartbeat-native-contrast-design'
def load(path,pin):
 b=path.read_bytes()
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==pin
 ns={'__name__':'composition_dependency','__file__':str(path)}
 exec(compile(b,str(path),'exec'),ns)
 return ns
def zipopen(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 return z
PINS={
 '18461787962':'553e9287e55a13be97d7f715256d2c37c21a7deb43fbe41b5308a85b1afbe559',
 '18460994042':'34eff0186766a12ccbeef35cc1b084d15461fbf836050e35c26db6d37d97d2ed',
 '18457217207':'649441a3fdc410a86470c122841fa3877fc5fdfff55ff7e50bfeb39744b9835e',
 '18465118349':'801032e22c88a3c4364119d0287b17cec2d0b59af278edc75e43a7ac68920563',
 '18465189904':'b857712a6cc4ee5fcf12068d2d83ca4daf0c507e374f940435026dd07ad1815b',
 '18424709368':'5eceb5bcf148fb154b2679de2968b67741809a9b9d0a75611b34bd4017ead722'}
MAIN='org/powernukkitx/terra/probe/R16NetworkReadinessProbe.class'
OWNER='org/powernukkitx/terra/probe/Stage763OwnerPhaseProbe.class'
HELPER='org/powernukkitx/terra/probe/AtomicMetricLine.class'
OLDMAIN='761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21'
NEWMAIN='e0db2de8835ee42cc7505446ac8003875ab312c2a3e839f9e39830af99b15ae8'
def compose(blobs,raw,restore,audit):
 assert {k:H(v) for k,v in blobs.items()}==PINS
 b=blobs['18461787962'];old,actualMetrics,p,_=restore['verify'](b,zipopen(b).read('build771/fixture-trace.jar'))
 oldProof=json.loads(p)
 a=zipopen(blobs['18460994042'])
 assert H(a.read('build-proof.json'))=='fb053645414bbd430006447558b93bce6d4ffde103c1be5d3225308d24d52fbd'
 payload={n:a.read('candidate-classes/'+n) for n in oldProof['payloadSHA']}
 assert {n:H(v) for n,v in payload.items()}==oldProof['payloadSHA']
 engine,ep=raw['splice'](old,{n:v for n,v in payload.items() if n.startswith('org/powernukkitx/') and n!=OWNER},{n:v for n,v in payload.items() if n.startswith('stage778/')})
 metrics,mp=raw['splice'](zipopen(blobs['18457217207']).read('build775/NetworkReadinessProbe.jar'),{OWNER:payload[OWNER]}, {})
 assert ep==oldProof['engine'] and mp==oldProof['metrics'] and metrics==actualMetrics
 z=zipopen(blobs['18465118349'])
 assert H(z.read('build-proof.json'))=='7ea304e4c6d1d242e924a91872bbeec60e2c069646ec8fd45c7b60b45acc6bbc'
 p=json.loads(z.read('build-proof.json'))
 assert p['actualSetupGuardContract'] and not p['nativeActivationAuthorized']
 new={n:z.read('candidate-classes/'+n) for n in p['newPayloadSHA']}
 assert {n:H(v) for n,v in new.items()}==p['newPayloadSHA']
 assert set(new)=={OWNER,'stage778/HeartbeatProbe.class','stage778/HeartbeatProbe$Session.class'}
 engine,ep=raw['splice'](engine,{n:v for n,v in new.items() if n!=OWNER},{})
 metrics,mp=raw['splice'](metrics,{OWNER:new[OWNER]}, {})
 assert ep==p['engineRawInverse'] and mp==p['metricsRawInverse']
 assert H(engine)=='20bda0fc198c9919a23f56830b4798924a3499253d8828267a3de8fdea2436fa'
 assert H(metrics)=='e46c555f4e775b71bb512ebd29bee6676a96f8fb1009f00b564ce489ab44f058'
 atom=zipopen(blobs['18465189904'])
 donor=atom.read('out/heartbeat-metrics-capture-only.jar')
 assert H(donor)=='2aeac63e741d3746c3b624f933e6fdec2e70aa932f59b7f77eec43baf7402ae4'
 helper=atom.read('helper/'+HELPER);assert H(helper)=='80f4e05098ce1910f2efcd98bac2ce21716f4765c13a10b3f13da53a1403716e'
 donorMain=zipopen(donor).read(MAIN);assert H(donorMain)==NEWMAIN
 assert H(zipopen(metrics).read(MAIN))==OLDMAIN
 composed,cp=raw['splice'](metrics,{MAIN:donorMain},{HELPER:helper})
 independent=audit['zip_audit'](metrics,composed,helper,OLDMAIN,NEWMAIN)
 helperProof=audit['helper_audit'](helper)
 assert cp['exactArchiveInverse'] and cp['changedEntries']==[MAIN] and cp['addedEntries']==[HELPER]
 assert zipopen(composed).read(OWNER)==new[OWNER]
 assert H(new[OWNER])=='86757856dea9a51354bf1bfbfc06df65758f0871e25ab2954c5d17c897d734db'
 return engine,composed,helper,{'scope':'build only; capture only; no native','inputs':PINS,'actualOwnerEngineSHA':H(engine),'actualOwnerMetricsSHA':H(metrics),'composedMetricsSHA':H(composed),'actualOwnerHelperSHA':H(new[OWNER]),'atomicHelperSHA':H(helper),'rawSplice':cp,'independent':independent,'helperProof':helperProof,'nativeRun':False,'nativeActivationAuthorized':False}
def main():
 inputs,out=map(lambda x:P(x).resolve(),sys.argv[1:])
 assert not out.exists();out.mkdir()
 raw=load(design/'raw_splice.py','305bbd032b56f30d5193401ffdf9591a1711d739')
 restore=load(design/'restore_archived.py','9675d9bcf07ac1c4b18861ef65421e86675bfd0b')
 audit=load(repo/'recovery-r16/evidence/atomic-metric-capture-actual-independent/replay.py','d9632b693ca85aacd9044e54f4587449cc949f4d')
 blobs={n:(inputs/(n+'.zip')).read_bytes() for n in PINS}
 engine,metrics,helper,report=compose(blobs,raw,restore,audit)
 assert H(metrics)=='d5b904b0f076645508124c901b61314285cd252519c82cff8684a73670d44576'
 work=out/'work';work.mkdir()
 guard=work/'guard';guard.mkdir()
 prev=repo/'recovery-r16/evidence/stage778b-activation-build-only'
 contract=repo/'recovery-r16/candidates/owner-metrics-atomic-line-build-only/MetricLineContract.java'
 def pin(path,sha):
  b=path.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==sha
 pin(prev/'VerifyActivation.java','654855ca39cf43c20ada2453faef06024feabaae')
 pin(contract,'20833ab514868758ba08a2bb61c3955c7e1bb420')
 def run(*a,**kw):
  result=subprocess.run([str(x) for x in a],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,**kw)
  print(result.stdout,end='');result.check_returncode();return result.stdout
 run('javac','--release','25','-proc:none','-d',guard,prev/'VerifyActivation.java')
 root=work/'build771'/'paired-on';(root/'engine').mkdir(parents=True);(root/'plugins').mkdir()
 kit=zipopen(blobs['18424709368']).read('stage703-built/PNXRTP-STAGE703-CLOUD-TEST-ONLY.zip')
 assert H(kit)=='2787f991ba6740e6cce087d635704dca04ae7e84f043ed9ac2da381417e630a8'
 frozen=zipopen(kit).read('powernukkitx.jar')
 coreSHA=H(frozen);assert coreSHA=='89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02'
 (root/'powernukkitx.jar').write_bytes(frozen)
 eng=root/'engine/powernukkitx.jar';eng.write_bytes(engine)
 met=root/'plugins/NetworkReadinessProbe.jar';met.write_bytes(metrics)
 for n,s in {'.pnxterra-nexuz-bench':'PNXRTP-NEXUZ-BENCH-v1\n','.pnxterra-stage695-cloud-test':'PNXRTP-STAGE695-CLOUD-TEST-v1\n'+str(root)+'\n','.pnxterra-stage771-prearm':'PNXRTP-STAGE771-PREARM-v1\n'+str(root)+'\n'+coreSHA+'\n','.pnxterra-stage763-owner-phase':'PNXRTP-STAGE763-OWNER-PHASE-v1\n'+str(root)+'\n'+coreSHA+'\n','.pnxterra-stage778-heartbeat':'PNXRTP-STAGE778-HEARTBEAT-v1\n'+str(root)+'\n'+coreSHA+'\n02a22c138bcdcfaf94cd1a3285e40bbaca8be758028f8b07b2c42417494d9270\n'}.items():(root/n).write_text(s)
 cp=str(guard)+os.pathsep+str(eng)
 logs=[]
 for mode in ('off','positive','missing-marker'):
  if mode=='missing-marker':(root/'.pnxterra-stage778-heartbeat').unlink()
  log=run('java','-Xverify:all','-Dpnxterra.stage771.prearmTrace=true','-Dpnxterra.stage763.ownerPhaseProfile=true','-Dpnx.stage778.heartbeatProbe='+str(mode!='off').lower(),'-cp',cp,'VerifyActivation',met,mode,cwd=root)
  assert 'P121_STAGE778B_BUILD_GUARD mode='+mode+' setupOnly=true ordinalPlanExact=true noServerOrLevelStarted=true' in log
  logs.append(log)
 (out/'guard.log').write_text(''.join(logs))
 classes=work/'contracts';classes.mkdir()
 run('javac','--release','25','-proc:none','-implicit:none','-sourcepath','','-cp',met,'-d',classes,contract)
 link=run('java','-Xverify:all','-cp',os.pathsep.join(map(str,(classes,met,eng))),'MetricLineContract','link',met)
 assert 'P121_METRIC_LINE_LINK noServerStarted=true' in link
 (out/'link.log').write_text(link)
 report['java25SetupGuardModes']=['off','positive','missing-marker']
 report['actualComposedJarLinkOnly']=True
 report['guardLogSHA']=H((out/'guard.log').read_bytes())
 report['linkLogSHA']=H((out/'link.log').read_bytes())
 (out/'composed-metrics.jar').write_bytes(metrics)
 (out/'proof.json').write_text(json.dumps(report,indent=2)+'\n')
 print('P121_STAGE782B_ATOMIC_CAPTURE',json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
