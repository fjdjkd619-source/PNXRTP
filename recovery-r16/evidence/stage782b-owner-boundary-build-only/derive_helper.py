#!/usr/bin/env python3
"""Exact Stage778B helper source derivation and inverse, no native."""
import hashlib,pathlib,sys
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
R=[
  [
    "import java.lang.management.ManagementFactory;",
    "import java.lang.management.ManagementFactory;\nimport java.lang.reflect.Field;"
  ],
  [
    "        volatile boolean closed;",
    "        volatile boolean closed;\n        Server pendingServer; Player pendingA, pendingB;\n        Field pendingOwnerField, pendingSampleCount;\n        int requestTick, activationTick;\n        long activationPriorSamples=-1;\n        volatile int activationState; // 1=requested, 2=actual first owner heartbeat, 3=refused/cancelled"
  ],
  [
    "    /** No arbitrary Level/scheduler/thread prearm: derive all three from actual singleton and online UUIDs. */",
    "    /** Request only: derive exact Level/scheduler/primary owner from actual singleton and online UUIDs. */"
  ],
  [
    "            if(ownerField.getType()!=Thread.class||!ownerField.trySetAccessible()||ownerField.get(l)!=Thread.currentThread())return false;\n            ServerScheduler scheduler=l.getScheduler();\n            if(scheduler==null||scheduler==server.getScheduler())return false;\n            session=new Session(l,scheduler,Thread.currentThread(),STRIDE,CAP);\n            return true;",
    "            // Global scheduler callback precedes Level.doTick; tickingThread must be null here.\n            if(ownerField.getType()!=Thread.class||!ownerField.trySetAccessible()||ownerField.get(l)!=null)return false;\n            var sampleCount=Level.class.getDeclaredField(\"tickPhaseSampleCount\");\n            if(sampleCount.getType()!=long.class||!sampleCount.trySetAccessible()||sampleCount.getLong(l)!=0||!l.isTickPhaseProfiling())return false;\n            ServerScheduler scheduler=l.getScheduler();\n            if(scheduler==null||scheduler==server.getScheduler())return false;\n            Session requested=new Session(l,scheduler,Thread.currentThread(),STRIDE,CAP);\n            requested.pendingServer=server;requested.pendingA=a;requested.pendingB=b;\n            requested.pendingOwnerField=ownerField;requested.pendingSampleCount=sampleCount;requested.requestTick=server.getTick();\n            requested.activationState=1;session=requested;\n            return true;"
  ],
  [
    "    public static void stop(){\n        Session s=session;if(s!=null)s.closed=true;\n    }",
    "    // Pure gate shape used by actual first wrapper and synthetic build-only contract; does not enroll anyone.\n    private static boolean activationBoundary(boolean exactCaller,boolean sharedOwner,boolean sameReferences,boolean eligiblePlayers,boolean fieldOwner,boolean profiling,long priorSamples,int requestTick,int tick,int serverTick){\n        long drift=(long)tick-requestTick;\n        return exactCaller&&sharedOwner&&sameReferences&&eligiblePlayers&&fieldOwner&&profiling&&priorSamples==0&&tick==serverTick&&drift>=0&&drift<=200;\n    }\n    private static void clearPending(Session s){\n        s.pendingServer=null;s.pendingA=null;s.pendingB=null;s.pendingOwnerField=null;s.pendingSampleCount=null;\n    }\n    private static void refusePending(Session s){\n        s.closed=true;clearPending(s);s.activationState=3;\n    }\n    /** Called only by the existing actual Level heartbeat wrapper, before its original dispatch. */\n    private static void finishPending(Session s,ServerScheduler scheduler,int tick,Level level,boolean exactCaller){\n        // One-time diagnostic-only transition; no recurring task or scheduler lock.\n        synchronized(s){\n        if(s.closed||s.activationState!=1)return;\n        try{\n            Server server=s.pendingServer;\n            boolean shared=server!=null&&server==Server.getInstance()&&server.isPrimaryThread()&&\n              !server.isLevelThreadMode()&&!server.getSettings().levelSettings().levelThread()&&Thread.currentThread()==s.owner;\n            var online=server==null?null:server.getOnlinePlayers();\n            Player a=online==null?null:online.get(A),b=online==null?null:online.get(B);\n            boolean same=level==s.level&&scheduler==s.scheduler&&level.getScheduler()==scheduler&&\n              server!=null&&scheduler!=server.getScheduler()&&a==s.pendingA&&b==s.pendingB;\n            boolean players=online!=null&&online.size()==2&&eligible(a,A,\"R16FixtureA\")&&eligible(b,B,\"R16FixtureB\")&&\n              a.getLevel()==level&&b.getLevel()==level&&!level.isClosing()&&\"world\".equals(level.getName())&&\n              \"org.powernukkitx.terra.TerraGenerator\".equals(level.getGenerator().getClass().getName());\n            boolean fieldOwner=s.pendingOwnerField!=null&&s.pendingOwnerField.get(level)==Thread.currentThread();\n            long count=s.pendingSampleCount==null?-1:s.pendingSampleCount.getLong(level);\n            if(!activationBoundary(exactCaller,shared,same,players,fieldOwner,level.isTickPhaseProfiling(),count,s.requestTick,tick,server==null?-1:server.getTick())||\n              s.completed!=0||s.invocations!=0||s.closed||s.activationState!=1){refusePending(s);return;}\n            // Publication before this SAME original heartbeat is sampled as ordinal zero.\n            s.activationTick=tick;s.activationPriorSamples=count;clearPending(s);s.activationState=2;\n        }catch(Exception|LinkageError failure){refusePending(s);}\n        }\n    }\n    private static void cancelPending(Session s){synchronized(s){if(s.activationState==1)refusePending(s);}}\n    public static void stop(){\n        Session s=session;\n        if(s!=null)synchronized(s){if(s.activationState==1)refusePending(s);else s.closed=true;}\n    }\n    /** Coarse observer only: state, requested server tick, actual activation Level tick, prior owner samples. */\n    public static long[] activationWitness(){\n        Session s=session;if(s==null)return new long[]{0,-1,-1,-1};\n        int state=s.activationState;return new long[]{state,s.requestTick,state==2?s.activationTick:-1,state==2?s.activationPriorSamples:-1};\n    }"
  ],
  [
    "        Session s=ENABLED?session:null;\n        if(s!=null && !s.closed && s.owner==Thread.currentThread() && s.active) {",
    "        Session s=ENABLED?session:null;\n        if(s!=null && !s.closed && s.activationState==1 && s.level==level && s.scheduler==scheduler){\n            // Exact existing Level.doTick caller (actual bytecode wrapper PC135), not arbitrary public invocation.\n            boolean exactCaller=false;\n            try{exactCaller=CALLER.walk(frames->frames.skip(1).findFirst().map(f->f.getDeclaringClass()==Level.class&&f.getMethodName().equals(\"doTick\")&&f.getDescriptor().equals(\"(I)V\")).orElse(false));}\n            catch(RuntimeException|LinkageError failure){cancelPending(s);}\n            if(exactCaller)finishPending(s,scheduler,tick,level,true);\n            else {scheduler.mainThreadHeartbeat(tick);return;}\n        }\n        if(s!=null && !s.closed && s.owner==Thread.currentThread() && s.active) {"
  ],
  [
    "        if(s==null || s.closed || s.owner!=Thread.currentThread() || s.level!=level || s.scheduler!=scheduler) {",
    "        if(s==null || s.closed || s.activationState!=2 || s.owner!=Thread.currentThread() || s.level!=level || s.scheduler!=scheduler) {"
  ]
]
src,out=map(pathlib.Path,sys.argv[1:])
original=src.read_text();assert H(original)=='d3853ae2f9393258210e460c9310938cae00ff893e7d74bdbdbe51ba1a2f5677'
s=original
for a,b in R:
 assert s.count(a)==1,a;s=s.replace(a,b,1)
inverse=s
for a,b in reversed(R):
 assert inverse.count(b)==1,b;inverse=inverse.replace(b,a,1)
assert inverse==original
with out.open('x') as f:f.write(s)
print('P121_STAGE782B_HELPER_SOURCE exactInverse=true source='+H(s)+' nativeRun=false')
