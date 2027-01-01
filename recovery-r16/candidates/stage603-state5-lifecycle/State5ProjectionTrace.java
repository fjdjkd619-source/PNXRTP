package org.powernukkitx.terra.crosschunk.finalize;
import java.util.concurrent.*;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.level.generator.State5Trace;

/** Preserve original continuation and executor. Trace actual submission, not activation. */
public final class State5ProjectionTrace {
 private State5ProjectionTrace(){}
 public static CompletableFuture<Void> thenRunAsync(CompletableFuture<?> ready,Runnable action,Executor executor,ChunkPos target){
  if(!State5Trace.enabled())return ready.thenRunAsync(action,executor);
  final int x=target.x(),z=target.z();
  State5Trace.event("PROJECT_REGISTER",x,z,ready.isDone()?"done":"pending");
  return ready.thenRunAsync(()->{
   State5Trace.event("PROJECT_START",x,z,"0");
   boolean success=false;
   try{action.run();success=true;}finally{State5Trace.event(success?"PROJECT_END":"PROJECT_FAILURE",x,z,"0");}
  }, work->{
   State5Trace.event("PROJECT_SUBMIT",x,z,"0");
   executor.execute(work);
  });
 }
}
