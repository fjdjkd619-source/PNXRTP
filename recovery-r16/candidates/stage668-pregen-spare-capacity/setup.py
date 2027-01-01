#!/usr/bin/env python3
"""Read-only fixture telemetry; exact Stage352 plugin and Stage659 grounded fixture pins."""
from pathlib import Path
import ast, subprocess, sys
def patch(path, sha, edits):
    path=Path(path)
    observed=subprocess.check_output(['git','hash-object',str(path)],text=True).strip()
    assert observed==sha, (path,observed,sha)
    s=path.read_text()
    for before,after,count in edits:
        assert s.count(before)==count,(path,before[:140],s.count(before),count)
        s=s.replace(before,after)
    path.write_text(s)
    print('P121_STAGE668_TRANSFORM',path,sha,len(edits))
def one(before,after): return (before,after,1)
if len(sys.argv)!=4: raise SystemExit('plugin Java, run.py, probe Java')
plugin,run,probe=sys.argv[1:]
patch(plugin,'3cccbbacbf6a7acf2c07048205c74ca744bc0a78',[
one('    private boolean nearCorridor;', '''    private boolean nearCorridor;
    private boolean stage668Trace;
    private static boolean stage668Fixture(){
        if(!Boolean.getBoolean("pnxterra.fixture.pregenCoexistence"))return false;
        try{
            var root=java.nio.file.Path.of(".").toRealPath();
            return java.nio.file.Files.readString(root.resolve(".pnxterra-local-protocol-fixture")).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n");
        }catch(java.io.IOException e){return false;}
    }
    private void stage668(String kind,String fields){
        if(stage668Trace)System.out.println("P121_STAGE668_"+kind+" "+fields+" atMs="+System.currentTimeMillis());
    }
    private void stage668Owner(long id,Target target){
        if(!stage668Trace)return;
        try{
            var d=target.level().getChunkGenerationDiagnostic(target.coord().x(),target.coord().z());
            stage668("NATIVE_ENTRY","id="+id+" x="+target.coord().x()+" z="+target.coord().z()
                    +" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()
                    +" hadCompleteDemand="+target.level().hasCompleteChunkGenerationDemand(target.coord().x(),target.coord().z())
                    +" near="+nearPlayer(target.level(),target.coord())+" memory="+memoryPercent()+" tps="+getServer().getTicksPerSecondAverage());
        }catch(RuntimeException e){stage668("TRACE_ERROR","id="+id+" reason=entryDiagnostic");}
    }'''),
one('        loadHistory();','        loadHistory();\n        stage668Trace=stage668Fixture();\n        stage668("ENABLED","nearMode="+nearCorridor+" speed="+speed+" mode="+mode);'),
one('        sender.sendMessage("§aРежим "+mode+"; максимум "+MAX_PENDING+" собственных незавершённых запросов. "', '        stage668("START","nearMode="+nearCorridor+" speed="+speed+" mode="+mode+" requests="+requestAttempts+" pending="+pending.size());\n        sender.sendMessage("§aРежим "+mode+"; максимум "+MAX_PENDING+" собственных незавершённых запросов. "'),
one('    private void stopGenerator(boolean automatic) {\n        generating = false;', '    private void stopGenerator(boolean automatic) {\n        stage668("STOP","automatic="+automatic+" running="+generating+" requests="+requestAttempts+" completed="+completedRequests+" failures="+failedRequests+" pending="+pending.size());\n        generating = false;'),
one('            if(memory>=75||tps<18f){','            if(memory>=75||tps<18f){\n                stage668("GUARD","reason=MEMORY_TPS tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size());'),
one('                if(memory>=65||tps<19f)return;','                if(memory>=65||tps<19f){stage668("GUARD","reason=HYSTERESIS tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size());return;}'),
one('            if(wanted.isEmpty()){waitReason="нет движущихся игроков / цель пуста";return;}','            if(wanted.isEmpty()){stage668("GUARD","reason=EMPTY tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size());waitReason="нет движущихся игроков / цель пуста";return;}'),
one('            if((congested&&!nearPriority)||d.suspended()>8||d.inFlightCount()>2){','            if((congested&&!nearPriority)||d.suspended()>8||d.inFlightCount()>2){\n                stage668("GUARD","reason=QUEUE tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size()+" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()+" nearPriority="+nearPriority);'),
one('            if(nearPriority)cap=Math.min(cap,1);','            if(nearPriority)cap=Math.min(cap,1);\n            stage668("GUARD","reason=ALLOW tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size()+" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()+" nearPriority="+nearPriority+" cap="+cap+" corridor="+activeCorridor.size());'),
one('                            issue(target);lastIssuedTick=tickCounter;firstPlayer++;','                            stage668("ISSUE","id="+(requestAttempts+1)+" x="+coord.x()+" z="+coord.z()+" tick="+tickCounter+" elapsed="+(tickCounter-lastIssuedTick)+" interval="+interval+" memory="+memory+" tps="+tps+" ownPending="+pending.size()+" cap="+cap+" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()+" nearPriority="+nearPriority+" near="+nearPlayer(level,coord)+" storage="+entry.getValue());\n                            issue(target);lastIssuedTick=tickCounter;firstPlayer++;'),
one('try{ready=probe.getNow(null);}','try{ready=probe.getNow(null);if(ready!=null)stage668("PROBE_READY","tick="+tickCounter+" rows="+ready.results().size()+" epochMatch="+(ready.epoch()==epoch));}'),
one('            if(examine.isEmpty()){waitReason="готовые/занятые чанки";return;}','            if(examine.isEmpty()){stage668("NO_TARGET","tick="+tickCounter+" corridor="+wanted.size());waitReason="готовые/занятые чанки";return;}'),
one('            probe=CompletableFuture.supplyAsync(()->readStorage(level,planEpoch,snapshot),reads);','            stage668("PROBE_SUBMIT","tick="+tickCounter+" rows="+snapshot.size());\n            probe=CompletableFuture.supplyAsync(()->readStorage(level,planEpoch,snapshot),reads);'),
one('        pending.put(target,flight);requestAttempts++;','        pending.put(target,flight);requestAttempts++;\n        final long stage668Id=requestAttempts;'),
one('                    result.complete(false);return;\n                }\n                try{\n                    target.level().requestChunkGenerationToState','                    stage668("CANCEL","id="+stage668Id+" reason=ownerGuard");\n                    result.complete(false);return;\n                }\n                try{\n                    stage668Owner(stage668Id,target);\n                    target.level().requestChunkGenerationToState'),
one('                                if(error!=null)result.completeExceptionally(error);\n                                else result.complete(chunk instanceof Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()\n                                        &&!c.isGenerationPublicationPending()&&c.isLightingReady());','''                                if(error!=null){stage668("RESULT","id="+stage668Id+" success=false error=true");result.completeExceptionally(error);}
                                else {
                                    boolean complete=chunk instanceof Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()
                                        &&!c.isGenerationPublicationPending()&&c.isLightingReady();
                                    stage668("RESULT","id="+stage668Id+" success="+complete+" error=false");
                                    result.complete(complete);
                                }'''),
])
patch(run,'8b979b54b17890bd15c0691cd11fba89a0dc4050',[
one("root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()", '''root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()
pregenMode=os.environ['PNX_PREGEN_MODE'];assert pregenMode in ('off','on')
pregenControl={'mode':pregenMode,'motionArmedAtMs':None,'startRequestedAtMs':None,'stopRequestedAtMs':None,'memorySamples':[],'memoryErrors':[]}
def stage668_now():return time.time_ns()//1000000
def stage668_memory():
 try:pregenControl['memorySamples'].append([stage668_now(),int((cg/'memory.current').read_text()),int((cg/'memory.max').read_text())])
 except (OSError,ValueError) as e:pregenControl['memoryErrors'].append(type(e).__name__)
'''),
("'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],","'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.fixture.pregenCoexistence=true','-Dpnxterra.fixture.stage668RouteProof=true',",2),
one("      (root/'.begin-native-motion').write_text('disposable native survival motion; no teleport\\n');armed=True;motionLogStart=len(current)",'''      (root/'.begin-native-motion').write_text('disposable native survival motion; no teleport\\n');armed=True;motionLogStart=len(current)
      pregenControl['motionArmedAtMs']=stage668_now()
      if pregenMode=='on':
       pregenControl['startRequestedAtMs']=stage668_now()
       cmd('rtpgen start')
    if armed:stage668_memory()'''),
one('while server.poll() is None and time.monotonic()-begin<620:', 'while server.poll() is None and time.monotonic()-begin<780:'),
one("    if any(c.poll() not in (None,0) for c in clients.values()):break", "    if all('LOCAL_STAGE668_MAIN_COMPLETE' in logs[name] for name in names) and motionLogEnd is None:motionLogEnd=len(current)\n    if any(c.poll() not in (None,0) for c in clients.values()):break"),
one('motionLogEnd=len(current);state=','motionLogEnd=motionLogEnd if motionLogEnd is not None else len(current);state='),
one("'phases':phases,'clientTail':", "'phases':[q for q in phases if q['mode']!='survival-scout'],'stage668Scout':[q for q in phases if q['mode']=='survival-scout'],'clientTail':"),
one(" finally:\n  for c in clients.values():",""" finally:
  if pregenMode=='on' and pregenControl['startRequestedAtMs'] is not None and server.poll() is None:
   try:
    pregenControl['stopRequestedAtMs']=stage668_now();cmd('rtpgen stop')
    end=time.monotonic()+5
    while time.monotonic()<end and server.poll() is None:
     stage668_memory()
     if 'P121_STAGE668_STOP ' in serverlog.read_text(errors='replace'):break
     time.sleep(.2)
   except (OSError,ValueError) as e:pregenControl['stopError']=type(e).__name__
  (p/'pregen-control.json').write_text(json.dumps(pregenControl,indent=2))
  for c in clients.values():"""),
])
ast.parse(Path(run).read_text())
patch(probe,'ae6d53b5966fd9e98814c6ce88d1dec966811ba2',[
one('System.out.printf("LOCAL_RECEIVED_COORD %d %d bytes=%d atNanos=%d%n",p.getChunkX(),p.getChunkZ(),bytes,System.nanoTime());','System.out.printf("LOCAL_RECEIVED_COORD %d %d bytes=%d atNanos=%d wallMs=%d%n",p.getChunkX(),p.getChunkZ(),bytes,System.nanoTime(),System.currentTimeMillis());'),
one('for(int phase=0;phase<2;phase++){','''for(int phase=0;phase<3;phase++){
        if(phase==2){
          Thread.sleep(10000); // same final native packet delivery as main fixture
          System.out.println("LOCAL_STAGE668_MAIN_COMPLETE atMs="+System.currentTimeMillis());
          System.out.println("LOCAL_STAGE668_IDLE_BEGIN atMs="+System.currentTimeMillis());
          Thread.sleep(35000); // natural pause, no movement, no teleport or warmup before main
          System.out.println("LOCAL_STAGE668_IDLE_END atMs="+System.currentTimeMillis());
          map=GroundSnapshot.read(groundPath); stamp=Files.getLastModifiedTime(groundPath).toMillis();
          if(!map.survival || map.flying || !map.grounded || map.near(map.x,map.y,map.z,.35)==null || System.currentTimeMillis()-stamp>=4500){
            System.out.println("LOCAL_STAGE668_SCOUT_UNAVAILABLE reason=no-supported-grounded-native-position");break;
          }
          // Rebase client prediction to the newly sampled real stationary native position, no teleport.
          pos=Vector3f.from((float)map.x,(float)(map.y+map.eye),(float)map.z);
          edge=null; fallingVelocity=0; planner.resetGoal(); planner.observe(map); lastCorrection=corrections.get();
        }'''),
one('double speed=phase==0?4.317:5.612;', 'double speed=phase==0?4.317:phase==1?5.612:1.8;'),
one('String label=phase==0?"survival-walk":"survival-sprint";', 'String label=phase==0?"survival-walk":phase==1?"survival-sprint":"survival-scout";'),
one('for(int n=0;n<640;n++){','for(int n=0;n<(phase==2?1280:640);n++){'),
one('if(phase==1&&n==0)input.getInputData().add(PlayerAuthInputData.START_SPRINTING);','if(phase==1&&n==0)input.getInputData().add(PlayerAuthInputData.START_SPRINTING);\n          if(phase==2&&n==0)input.getInputData().add(PlayerAuthInputData.STOP_SPRINTING);')
])
