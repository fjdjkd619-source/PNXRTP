package org.powernukkitx.terra.crosschunk.journal;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.nio.file.*;import java.util.*;
public final class SourceBarrierWitness {
 static final String W=NativeScaleWitness.W;
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void complete(PlacementJournal j,ChunkPos p)throws Exception{j.appendAnchorStarted(W,p);j.appendAnchorCompleted(W,p);}
 static void plan(PlacementJournal j,ChunkPos a)throws Exception{
  var t=j.beginFreshSourcePlanFixture(W,a);
  var k=new PlacementKey(W,999,a,"source-barrier","fixture",a.x()*16,65,a.z()*16,0,0);
  j.appendPlacement(new PlacementRecord(k,List.of(new BlockWrite(a.x()*16,65,a.z()*16,0,new byte[]{1,2}))));
  j.finishFreshSourcePlanFixture(t,NativeScaleWitness.sha("local "+a));
 }
 public static void main(String[] args)throws Exception{
  Path root=Path.of(".").toRealPath(),dir=root.resolve("journal");Files.createDirectories(dir);
  var policy=NativeScaleWitness.policy();Path logical=dir.resolve(policy.worldKeySha256()+".pnxterra.wal");
  if(args[0].equals("write"))GenerationPolicyReceipt.bind(logical,policy,true);
  try(var j=PlacementJournal.openCompositeRuntimeFixture(logical,policy,W);
      var scheduler=new CrossChunkDependencyScheduler(W,j,a->{throw new AssertionError("unexpected fixture request");})){
   var target=new ChunkPos(-8,9);var remote=new ChunkPos(-9,9);var later=new ChunkPos(72,-80);var remote2=new ChunkPos(73,-80);
   if(args[0].equals("write")){
    for(var p:CrossChunkDependencyScheduler.expectedAnchors(target,16,16))if(!p.equals(remote))complete(j,p);
    var f=scheduler.registerTarget(target,16,16,false);
    var own=scheduler.registerTarget(remote,0,0,false);
    must(!f.isDone()&&!own.isDone(),"pending remote and own");
    try{scheduler.publishSourcePlanFixture(remote);throw new AssertionError("unpublished proof accepted");}catch(IllegalStateException expected){}
    plan(j,remote);must(!scheduler.isAnchorComplete(remote)&&scheduler.isAnchorSourceReadyFixture(remote)&&!f.isDone(),"distinct marker before live notification");
    scheduler.publishSourcePlanFixture(remote);
    must(f.isDone()&&!f.isCompletedExceptionally()&&!own.isDone(),"foreign source ready; own target not bypassed");
    // Standalone journal marker fixture only, no actual physical target.
    try(var a=scheduler.openAnchor(remote)){a.finishPopulation();}
    must(own.isDone()&&scheduler.isAnchorComplete(remote),"ordinary native completion hook retains authority");
    for(var p:CrossChunkDependencyScheduler.expectedAnchors(later,16,16))if(!p.equals(remote2))complete(j,p);
    plan(j,remote2);must(!scheduler.isAnchorComplete(remote2),"cold source remains nonphysical");
   }else{
    var f=scheduler.registerTarget(later,16,16,false);
    var own=scheduler.registerTarget(remote2,0,0,false);
    must(f.isDone()&&!f.isCompletedExceptionally()&&!own.isDone()&&!scheduler.isAnchorComplete(remote2),"cold marker only satisfies foreign source");
    try(var a=scheduler.openAnchor(remote2)){a.finishPopulation();}
    must(own.isDone()&&scheduler.isAnchorComplete(remote2),"cold own target ordinary completion");
   }
   System.out.printf("SOURCE_BARRIER_PHASE_PASS phase=%s seq=%d%n",args[0],j.lastSequence());
  }
  System.out.println("SOURCE_BARRIER_CLEAN_CLOSE");
 }
}
