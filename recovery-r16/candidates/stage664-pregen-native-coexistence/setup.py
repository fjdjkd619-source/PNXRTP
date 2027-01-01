#!/usr/bin/env python3
"""Read-only fixture telemetry; exact Stage352 plugin and Stage655 grounded fixture pins."""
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
    print('P121_STAGE664_TRANSFORM',path,sha,len(edits))
def one(before,after): return (before,after,1)
if len(sys.argv)!=4: raise SystemExit('plugin Java, run.py, probe Java')
plugin,run,probe=sys.argv[1:]
patch(plugin,'3cccbbacbf6a7acf2c07048205c74ca744bc0a78',[
one('    private boolean nearCorridor;', '''    private boolean nearCorridor;
    private boolean stage664Trace;
    private static boolean stage664Fixture(){
        if(!Boolean.getBoolean("pnxterra.fixture.pregenCoexistence"))return false;
        try{
            var root=java.nio.file.Path.of(".").toRealPath();
            return java.nio.file.Files.readString(root.resolve(".pnxterra-local-protocol-fixture")).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n");
        }catch(java.io.IOException e){return false;}
    }
    private void stage664(String kind,String fields){
        if(stage664Trace)System.out.println("P121_STAGE664_"+kind+" "+fields+" atMs="+System.currentTimeMillis());
    }
    private void stage664Owner(long id,Target target){
        if(!stage664Trace)return;
        try{
            var d=target.level().getChunkGenerationDiagnostic(target.coord().x(),target.coord().z());
            stage664("NATIVE_ENTRY","id="+id+" x="+target.coord().x()+" z="+target.coord().z()
                    +" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()
                    +" hadCompleteDemand="+target.level().hasCompleteChunkGenerationDemand(target.coord().x(),target.coord().z())
                    +" near="+nearPlayer(target.level(),target.coord())+" memory="+memoryPercent()+" tps="+getServer().getTicksPerSecondAverage());
        }catch(RuntimeException e){stage664("TRACE_ERROR","id="+id+" reason=entryDiagnostic");}
    }'''),
one('        loadHistory();','        loadHistory();\n        stage664Trace=stage664Fixture();\n        stage664("ENABLED","nearMode="+nearCorridor+" speed="+speed+" mode="+mode);'),
one('        sender.sendMessage("§aРежим "+mode+"; максимум "+MAX_PENDING+" собственных незавершённых запросов. "', '        stage664("START","nearMode="+nearCorridor+" speed="+speed+" mode="+mode+" requests="+requestAttempts+" pending="+pending.size());\n        sender.sendMessage("§aРежим "+mode+"; максимум "+MAX_PENDING+" собственных незавершённых запросов. "'),
one('    private void stopGenerator(boolean automatic) {\n        generating = false;', '    private void stopGenerator(boolean automatic) {\n        stage664("STOP","automatic="+automatic+" running="+generating+" requests="+requestAttempts+" completed="+completedRequests+" failures="+failedRequests+" pending="+pending.size());\n        generating = false;'),
one('            if(memory>=75||tps<18f){','            if(memory>=75||tps<18f){\n                stage664("GUARD","reason=MEMORY_TPS tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size());'),
one('                if(memory>=65||tps<19f)return;','                if(memory>=65||tps<19f){stage664("GUARD","reason=HYSTERESIS tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size());return;}'),
one('            if(wanted.isEmpty()){waitReason="нет движущихся игроков / цель пуста";return;}','            if(wanted.isEmpty()){stage664("GUARD","reason=EMPTY tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size());waitReason="нет движущихся игроков / цель пуста";return;}'),
one('            if((congested&&!nearPriority)||d.suspended()>8||d.inFlightCount()>2){','            if((congested&&!nearPriority)||d.suspended()>8||d.inFlightCount()>2){\n                stage664("GUARD","reason=QUEUE tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size()+" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()+" nearPriority="+nearPriority);'),
one('            if(nearPriority)cap=Math.min(cap,1);','            if(nearPriority)cap=Math.min(cap,1);\n            stage664("GUARD","reason=ALLOW tick="+tickCounter+" memory="+memory+" tps="+tps+" ownPending="+pending.size()+" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()+" nearPriority="+nearPriority+" cap="+cap+" corridor="+activeCorridor.size());'),
one('                            issue(target);lastIssuedTick=tickCounter;firstPlayer++;','                            stage664("ISSUE","id="+(requestAttempts+1)+" x="+coord.x()+" z="+coord.z()+" tick="+tickCounter+" elapsed="+(tickCounter-lastIssuedTick)+" interval="+interval+" memory="+memory+" tps="+tps+" ownPending="+pending.size()+" cap="+cap+" pending="+d.pendingCount()+" suspended="+d.suspended()+" flight="+d.inFlightCount()+" nearPriority="+nearPriority+" near="+nearPlayer(level,coord)+" storage="+entry.getValue());\n                            issue(target);lastIssuedTick=tickCounter;firstPlayer++;'),
one('        pending.put(target,flight);requestAttempts++;','        pending.put(target,flight);requestAttempts++;\n        final long stage664Id=requestAttempts;'),
one('                    result.complete(false);return;\n                }\n                try{\n                    target.level().requestChunkGenerationToState','                    stage664("CANCEL","id="+stage664Id+" reason=ownerGuard");\n                    result.complete(false);return;\n                }\n                try{\n                    stage664Owner(stage664Id,target);\n                    target.level().requestChunkGenerationToState'),
one('                                if(error!=null)result.completeExceptionally(error);\n                                else result.complete(chunk instanceof Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()\n                                        &&!c.isGenerationPublicationPending()&&c.isLightingReady());','''                                if(error!=null){stage664("RESULT","id="+stage664Id+" success=false error=true");result.completeExceptionally(error);}
                                else {
                                    boolean complete=chunk instanceof Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()
                                        &&!c.isGenerationPublicationPending()&&c.isLightingReady();
                                    stage664("RESULT","id="+stage664Id+" success="+complete+" error=false");
                                    result.complete(complete);
                                }'''),
])
patch(run,'b5eee75b7befefdff305ce52d51f0017df9a3779',[
one("root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()", '''root=p/'payload';java=p.parent/'jdk25/bin/java';jar=root/'engine/powernukkitx.jar';addon=root/'plugins/PNX-Terra-1.0.0.jar';env=os.environ.copy()
pregenMode=os.environ['PNX_PREGEN_MODE'];assert pregenMode in ('off','on')
pregenControl={'mode':pregenMode,'motionArmedAtMs':None,'startRequestedAtMs':None,'stopRequestedAtMs':None,'memorySamples':[],'memoryErrors':[]}
def stage664_now():return time.time_ns()//1000000
def stage664_memory():
 try:pregenControl['memorySamples'].append([stage664_now(),int((cg/'memory.current').read_text()),int((cg/'memory.max').read_text())])
 except (OSError,ValueError) as e:pregenControl['memoryErrors'].append(type(e).__name__)
'''),
("'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],","'-Dpnxterra.prefetch.near='+os.environ['PNX_PREFETCH_NEAR'],'-Dpnxterra.fixture.pregenCoexistence=true',",2),
one("      (root/'.begin-native-motion').write_text('disposable native survival motion; no teleport\\n');armed=True;motionLogStart=len(current)",'''      (root/'.begin-native-motion').write_text('disposable native survival motion; no teleport\\n');armed=True;motionLogStart=len(current)
      pregenControl['motionArmedAtMs']=stage664_now()
      if pregenMode=='on':
       pregenControl['startRequestedAtMs']=stage664_now()
       cmd('rtpgen start')
    if armed:stage664_memory()'''),
one(" finally:\n  for c in clients.values():",""" finally:
  if pregenMode=='on' and pregenControl['startRequestedAtMs'] is not None and server.poll() is None:
   try:
    pregenControl['stopRequestedAtMs']=stage664_now();cmd('rtpgen stop')
    end=time.monotonic()+5
    while time.monotonic()<end and server.poll() is None:
     stage664_memory()
     if 'P121_STAGE664_STOP ' in serverlog.read_text(errors='replace'):break
     time.sleep(.2)
   except (OSError,ValueError) as e:pregenControl['stopError']=type(e).__name__
  (p/'pregen-control.json').write_text(json.dumps(pregenControl,indent=2))
  for c in clients.values():"""),
])
ast.parse(Path(run).read_text())
patch(probe,'cf74cfecf0a920a1161661f754d2c4f31108e035',[
one('System.out.printf("LOCAL_RECEIVED_COORD %d %d bytes=%d atNanos=%d%n",p.getChunkX(),p.getChunkZ(),bytes,System.nanoTime());','System.out.printf("LOCAL_RECEIVED_COORD %d %d bytes=%d atNanos=%d wallMs=%d%n",p.getChunkX(),p.getChunkZ(),bytes,System.nanoTime(),System.currentTimeMillis());')
])
