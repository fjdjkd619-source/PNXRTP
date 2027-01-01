package org.powernukkitx.level.generator;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicLong;
import org.powernukkitx.level.format.Chunk;

/** Bounded fixture-only observations. No ownership, waits or altered return values. */
public final class State5Trace {
 private static final AtomicLong SEQ=new AtomicLong();
 private static final long CAP=8192;
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.state5Trace");
 private State5Trace(){}
 public static boolean enabled(){return ENABLED;}
 public static void event(String kind,int x,int z,String detail){
  if(!ENABLED)return;
  long at=System.nanoTime(),n=SEQ.incrementAndGet();
  if(n<=CAP)System.out.println("P121_STATE5_EVENT n="+n+" kind="+kind+" x="+x+" z="+z+" at="+at+" detail="+detail);
  else if(n==CAP+1)System.out.println("P121_STATE5_DROPPED");
 }
 public static void submit(Chunk c,ChunkGenerationTask task){
  if(task.activeState()==ChunkGenerationState.POPULATING)event("TASK_SUBMIT",c.getX(),c.getZ(),"5");
 }
 public static void entry(Chunk c,ChunkGenerationTask task){
  if(task.activeState()==ChunkGenerationState.POPULATING)event("WORKER_ENTRY",c.getX(),c.getZ(),"5");
 }
 public static boolean isDone(CompletableFuture<?> future,Chunk c,ChunkGenerationTask task){
  boolean result=future.isDone();
  if(task.activeState()==ChunkGenerationState.POPULATING)event(result?"ASYNC_DONE":"ASYNC_SUSPEND",c.getX(),c.getZ(),"5");
  return result;
 }
 public static boolean stateCAS(Chunk c,ChunkGenerationState old,ChunkGenerationState next){
  boolean result=c.compareAndSetGenerationState(old,next);
  if(result&&old==ChunkGenerationState.POPULATING)event(next==ChunkGenerationState.NEEDS_LIGHTING?"NATIVE_READY":"STATE5_EXIT",c.getX(),c.getZ(),Integer.toString(next.getNativeId()));
  return result;
 }
}
