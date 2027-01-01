"""Exact Stage732 fixture derivation; mirror-specific proof replaced only by trace-off scratch witness."""
from pathlib import Path
import hashlib
P=Path('recovery-r16/candidates/stage732-native-cooperative-route')
O=Path('build705/stage733-fixture');O.mkdir()
def source(name,want):
    b=(P/name).read_bytes();assert hashlib.sha256(b).hexdigest()==want,(name,want)
    return b.decode()
def revise(s,replacements):
    for old,new in replacements:
        assert s.count(old)==1,(old,s.count(old))
        s=s.replace(old,new)
    return s
run=source('run.py','5e20679a50b8c6a26eb21ef61190a8a9bc4713d4ec033b0e40a1b90afe1c3999')
analyze=source('analyze.py','fef21d1d068afd107a521d5f4e5b0775a81625606658efb646d6ff27393012e6')
config=source('fixture_config.py','2c2c8abfab4cdf258efd14d01362ce5f4bb462134473d0b2ef77b1dfc804b94f')
run=revise(run,[
  [
    "Stage712 exact verify-only immutable sparse mirror, native hosted loopback; controlled cold resume retains same world and seed, no Nexuz or release",
    "Stage733 exact Stage725 trace-off expression scratch, native hosted loopback; strict Stage732 route and cold, no Nexuz or release"
  ],
  [
    "ROOT/'.begin-native-motion', *ROOT.glob('.native-ground-*')",
    "ROOT/'.begin-native-motion', ROOT/'.stage733-scratch-probe', *ROOT.glob('.native-ground-*')"
  ],
  [
    "ADAPTER_SHA=os.environ['PNX_STAGE712_ADAPTER_SHA'];assert re.fullmatch('[a-f0-9]{64}',ADAPTER_SHA)",
    "ADAPTER_SHA=os.environ['PNX_STAGE712_ADAPTER_SHA'];assert ADAPTER_SHA=='4dc7f9f9a3a0391a61253dc6fc04cae5b85769432b5ebaa64291b228ee50491d'\nNOISE=ROOT/'plugins/PNX-Terra/addons/Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar'\nNOISE_SHA='e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181'\nassert NOISE.is_file() and not NOISE.is_symlink() and sha(NOISE)==NOISE_SHA"
  ],
  [
    "server=None;clients={};spawn={};armed=False;startup=None;error=None;state='STARTUP_TIMEOUT'",
    "server=None;clients={};spawn={};armed=False;startup=None;error=None;state='STARTUP_TIMEOUT'\nscratchWitnessAfterMotion=False;scratchWitnessStartMs=0\nassert not (ROOT/'.stage733-scratch-probe').exists()"
  ],
  [
    "'-Dpnxterra.stable.hotPairTrace=true'",
    "'-Dpnxterra.stable.hotPairTrace=false'"
  ],
  [
    "'-Dpnxterra.nearHoleTrace=true'",
    "'-Dpnxterra.nearHoleTrace=false'"
  ],
  [
    "'-Dpnxterra.nexuz.entityTrace=true'",
    "'-Dpnxterra.nexuz.entityTrace=false'"
  ],
  [
    "'-Dpnxterra.stage712.verifyMirror='+str(ARM=='on').lower(),'-Dpnxterra.stage712.verifyTrace=true',",
    "'-Dpnxterra.stage712.verifyMirror=false','-Dpnxterra.stage712.verifyTrace=false',\n            '-Dpnxterra.stage711.expressionScratch='+str(ARM=='on').lower(),'-Dpnxterra.stage711.expressionScratch.trace=false',"
  ],
  [
    "            time.sleep(.5)\nexcept Exception as exc:error=type(exc).__name__+': '+str(exc)",
    "            time.sleep(.5)\n        if state=='CLIENT_MOTION_COMPLETE':\n            assert all(c.poll()==0 for c in clients.values())\n            scratchWitnessStartMs=time.time_ns()//1_000_000\n            for n in names:\n                final=re.findall(r'^LOCAL_STAGE732_FINAL_DRAIN startMs=(\\d+) endMs=(\\d+)$',text(E/(n+'.log')),re.M)\n                assert len(final)==1 and int(final[0][1])<=scratchWitnessStartMs\n            (ROOT/'.stage733-scratch-probe').write_text('after native clients completed; no terrain requests\\n')\n            deadline=time.monotonic()+35\n            while server.poll() is None and time.monotonic()<deadline:\n                sample_cgroup();s=text(E/'server.log')\n                if 'P121_STAGE733_WITNESS_ERROR ' in s:break\n                if re.search(r'^P121_STAGE733_WITNESS_DONE phase=(fresh|cold) count=2 valid=true atMs=\\d+$',s,re.M):\n                    scratchWitnessAfterMotion=True;break\n                time.sleep(.5)\n            if not scratchWitnessAfterMotion:raise RuntimeError('post-motion trace-off scratch witness unavailable')\nexcept Exception as exc:error=type(exc).__name__+': '+str(exc)"
  ],
  [
    "assert sha(ADDON)==ADAPTER_SHA and sha(JAR)==fixture_core_sha and sha(ROOT/'powernukkitx.jar')==CORE_SHA",
    "assert sha(ADDON)==ADAPTER_SHA and sha(NOISE)==NOISE_SHA and sha(JAR)==fixture_core_sha and sha(ROOT/'powernukkitx.jar')==CORE_SHA"
  ],
  [
    "'adapterSha':ADAPTER_SHA,'frozenCoreSha':CORE_SHA",
    "'adapterSha':ADAPTER_SHA,'noiseAddonSha':NOISE_SHA,'scratchWitnessAfterMotion':scratchWitnessAfterMotion,'scratchWitnessStartMs':scratchWitnessStartMs,'frozenCoreSha':CORE_SHA"
  ]
])
analyze=revise(analyze,[
  [
    "PHASES=('survival-walk','survival-sprint')",
    "PRIOR=json.loads(pathlib.Path('build705/stage733-prior-route.json').read_text());assert PRIOR['priorRun']==53211493446 and PRIOR['actualRouteReady'] and PRIOR['seed']==20261228 and PRIOR['artifactId']==18430887194\nPHASES=('survival-walk','survival-sprint')"
  ],
  [
    "ADAPTER=os.environ['PNX_STAGE712_ADAPTER_SHA'];assert re.fullmatch('[a-f0-9]{64}',ADAPTER)",
    "ADAPTER=os.environ['PNX_STAGE712_ADAPTER_SHA'];assert ADAPTER=='4dc7f9f9a3a0391a61253dc6fc04cae5b85769432b5ebaa64291b228ee50491d'"
  ],
  [
    "mirrorWitness={}",
    "scratchWitness={}"
  ],
  [
    "for mode in ('off','on'):\n    p=base/mode",
    "def read_scratch(log,d,phase,directory):\n    assert d['scratchWitnessAfterMotion'] is True and d['scratchWitnessStartMs']>0\n    assert d['noiseAddonSha']=='e005aa8292ea7d1fa924494a0e236b842e5607cb0a59ba32fa0fd0676a3d6181'\n    assert all(x not in log for x in ('P121_STAGE711_SCRATCH ','P121_STAGE711_VERIFY ','P121_STAGE712_BYPASS ','P121_STAGE712_MODE ','P121_STAGE733_WITNESS_ERROR '))\n    start=d['scratchWitnessStartMs']\n    for name in d['names']:\n        cl=(directory/(name+'.log')).read_text(errors='replace')\n        finals=re.findall(r'^LOCAL_STAGE732_FINAL_DRAIN startMs=(\\d+) endMs=(\\d+)$',cl,re.M)\n        assert len(finals)==1 and int(finals[0][1])<=start\n        assert all(q['wallEndMs']<=start for q in d['phases'][name])\n    mode=re.findall(r'^P121_STAGE733_SCRATCH_MODE phase=(fresh|cold) mode=(true|false) trace=false parentHelper=true atMs=(\\d+)$',log,re.M)\n    assert len(mode)==1 and mode[0][:2]==(phase,str(d['arm']=='on').lower()) and int(mode[0][2])>=start\n    rows=re.findall(r'^P121_STAGE733_SCRATCH_WORKER phase=(fresh|cold) thread=(ComputeThreadPool-thread-\\d+) slots=(\\d+) depth=0 traceCountersZero=true atMs=(\\d+)$',log,re.M)\n    assert len(rows)==2 and len({q[1] for q in rows})==2\n    for p,t,n,at in rows:assert p==phase and int(at)>=int(mode[0][2]) and (2<=int(n)<=64 if d['arm']=='on' else n=='0')\n    done=re.findall(r'^P121_STAGE733_WITNESS_DONE phase=(fresh|cold) count=2 valid=true atMs=(\\d+)$',log,re.M)\n    assert len(done)==1 and done[0][0]==phase and int(done[0][1])>=max(int(q[3]) for q in rows)\n    return {'trace':False,'mode':d['arm'],'afterClientMotionDrain':True,'workerSlots':{q[1]:int(q[2]) for q in rows},\n            'sampleStartMs':start,'sampleDoneMs':int(done[0][1]),'scope':'actual trace-off nested slots after timing; not exact reuse count'}\n\nfor mode in ('off','on'):\n    p=base/mode"
  ],
  [
    "    fmt=r'^P121_STAGE712_BYPASS n=(\\d+) hits=(\\d+) misses=(\\d+) shadows=(\\d+) evicted=(\\d+) seed=(-?\\d+) x=(-?\\d+) z=(-?\\d+) thread=(\\S+) atMs=(\\d+)$'\n    rows=[dict(zip(('n','hits','misses','shadows','evicted','seed','x','z','thread','atMs'),[int(v) if i!=8 else v for i,v in enumerate(m.groups())])) for l in log.splitlines() if (m:=re.fullmatch(fmt,l))]\n    flag=str(mode=='on').lower()\n    modes=re.findall(r'^P121_STAGE712_MODE enabled=(true|false) trace=true$',log,re.M)\n    malformed=sum('P121_STAGE712_BYPASS ' in l for l in log.splitlines())!=len(rows)\n    windows=[(q['wallStartMs'],q['wallEndMs']) for ps in d.get('phases',{}).values() for q in ps]\n    positive=[q for q in rows if q['thread'].startswith('ComputeThreadPool-') and any(a<=q['atMs']<=b for a,b in windows)]\n    valid=modes==[flag] and not malformed and all(q['seed']==d.get('seed') and q['n']>0 and q['hits']>=q['n'] and q['hits']>=q['shadows'] for q in rows)\n    valid=valid and (bool(positive) if mode=='on' else not rows)\n    mirrorWitness[mode]={'valid':valid,'mode':modes,'rows':rows,'movingComputeRows':positive,'bypassLowerBound':max((q['n'] for q in rows),default=0),'shadowLowerBound':max((q['shadows'] for q in rows),default=0),'evictionLowerBound':max((q['evicted'] for q in rows),default=0)}\n    if not valid:issues.append(f'{mode}: actual verify-only sparse moving compute bypass proof absent or malformed')\n",
    "    try:scratchWitness[mode]={'fresh':read_scratch(log,d,'fresh',p)}\n    except Exception as exc:issues.append(f'{mode}: actual trace-off post-motion scratch witness red {type(exc).__name__}')\n"
  ],
  [
    "        assert re.findall(r'^P121_STAGE712_MODE enabled=(true|false) trace=true$',(base/(mode+'-cold')/'server.log').read_text(errors='replace'),re.M)==[flag]",
    "        scratchWitness[mode]['cold']=read_scratch(coldLog,c,'cold',base/(mode+'-cold'))"
  ],
  [
    "('seed','cpus','names','adapterSha','frozenCoreSha','localFixtureCoreSha','policyBefore')",
    "('seed','cpus','names','adapterSha','noiseAddonSha','frozenCoreSha','localFixtureCoreSha','policyBefore')"
  ],
  [
    "report={'scope':'actual native hosted loopback synthetic clients, Stage703b adapter plus exact verify-only sparse mirror; identical adapter both arms, local auth+identity only; no phone/Nexuz or release',",
    "performanceRows=[];startupSpawnRows=[];perfNonRegression=False;perfPositive=False\n# Exploratory numeric comparison may be recorded despite strict speed red, only if actual paired route and all durable/function gates are valid.\nrouteValid=set(motions)==set(coldMotion)=={'off','on'} and all(v['routeProtocolComplete'] and v['coTravelPass'] for x in (motions,coldMotion) for v in x.values())\nif set(r)==set(coldResults)=={'off','on'} and not issues and routeStartComparable and routeValid:\n    for label,group in [('fresh',r),('cold',coldResults)]:\n        for name in group['off']['names']:\n            for a,b in zip(group['off']['phases'][name],group['on']['phases'][name]):\n                assert a['mode']==b['mode']\n                ar=a['resources'];br=b['resources']\n                performanceRows.append({'phase':label,'player':name,'mode':a['mode'],\n                    'offRate':a['receivedPerSecond'],'onRate':b['receivedPerSecond'],'rateRatio':b['receivedPerSecond']/a['receivedPerSecond'] if a['receivedPerSecond']>0 else None,\n                    'offRadial':a['radialBlocks'],'onRadial':b['radialBlocks'],'radialRatio':b['radialBlocks']/a['radialBlocks'] if a['radialBlocks']>0 else None,\n                    'gapDeltaSeconds':b['maxReceiveGapSeconds']-a['maxReceiveGapSeconds'],\n                    'cpuPerNativeReceivedRatio':(br['cpuUsec']/b['received'])/(ar['cpuUsec']/a['received']) if ar and br and a['received']>0 and b['received']>0 and ar['cpuUsec']>0 else None,\n                    'minGlobalTPSDelta':br['minGlobalTPS']-ar['minGlobalTPS'] if ar and br and ar['minGlobalTPS'] is not None and br['minGlobalTPS'] is not None else None,'minLevelTPSDelta':br['minLevelTPS']-ar['minLevelTPS'] if ar and br and ar['minLevelTPS'] is not None and br['minLevelTPS'] is not None else None})\n    for label,group in [('fresh',r),('cold',coldResults)]:\n        for name,offValue in {'startup':group['off']['startupSeconds'],**group['off']['spawnSeconds']}.items():\n            onValue={'startup':group['on']['startupSeconds'],**group['on']['spawnSeconds']}[name]\n            startupSpawnRows.append({'phase':label,'name':name,'offSeconds':offValue,'onSeconds':onValue,'nonRegression':onValue<=offValue+max(2,offValue*0.10)})\n    completeRatios=len(performanceRows)==8 and all(all(x[k] is not None for k in ('rateRatio','radialRatio','cpuPerNativeReceivedRatio','minGlobalTPSDelta','minLevelTPSDelta')) for x in performanceRows)\n    perfNonRegression=completeRatios and len(startupSpawnRows)==6 and all(q['nonRegression'] for q in startupSpawnRows) and all(x['rateRatio']>=0.95 and x['radialRatio']>=0.90 and x['gapDeltaSeconds']<=0.5 and x['minGlobalTPSDelta']>=-1 and x['minLevelTPSDelta']>=-1 for x in performanceRows)\n    if completeRatios:\n        # Mean ratios per player/window, overlapping CPU observations not summed.\n        meanRate=sum(x['rateRatio'] for x in performanceRows)/len(performanceRows)\n        meanCpu=sum(x['cpuPerNativeReceivedRatio'] for x in performanceRows)/len(performanceRows)\n        perfPositive=meanRate>=1.05 or meanCpu<=0.90\n\nreport={'scope':'actual native hosted loopback synthetic clients, exact Stage725 adapter/addon both arms, trace-off scratch only; exploratory seed20261228 only, seed999 cold route red; no phone/Nexuz or release',"
  ],
  [
    "'specificSparseVerifyProofPass':not issues and set(r)=={'off','on'},'mirrorWitness':mirrorWitness",
    "'specificTraceOffScratchProofPass':not issues and set(r)=={'off','on'},'scratchWitness':scratchWitness"
  ],
  [
    "'combinedFlags':'Only sparse verify mirror differs; RLE/header/close/full-inline ON both; both use exact adapter overlay'",
    "'combinedFlags':'Only verified expression scratch differs; RLE/header/close/full-inline ON both, trace/shadow/mirror OFF both; exact Stage725 adapter and addon', 'performanceRows':performanceRows,'startupSpawnComparisons':startupSpawnRows,'favorablePerformanceSeed':bool(perfNonRegression and perfPositive and not issues and not motionIssues and routeValid),'exploratorySubsetSeeds':[20261228],'excludedSeed999':'actual cold route failed; original Stage733 remains held','exploratoryComparisonOnly':True,'strictPerformanceQualified':bool(routeValid and not issues and not motionIssues and routeStartComparable),'performanceSelection':False"
  ],
  [
    "paired-stage732.json",
    "paired-stage733b.json"
  ],
  [
    "P121_STAGE732_PAIR",
    "P121_STAGE733B_PAIR"
  ],
  [
    "if d.get('arm')!=mode or d.get('seed') not in (999,20261228)",
    "if d.get('arm')!=mode or d.get('seed')!=PRIOR['seed'] or d.get('seed') not in (999,20261228)"
  ],
  [
    "'performanceSelection':False",
    "'performanceSelection':False,'priorRouteReadiness':PRIOR"
  ]
])
for name,text in [('run.py',run),('analyze.py',analyze),('fixture_config.py',config)]:
    compile(text,name,'exec')
    (O/name).write_text(text)
print('P121_STAGE733_FIXTURE_EXACT stage732 retained strict raw/ACK/cold/movement gates and route; only scratch candidate and post-motion witness')
