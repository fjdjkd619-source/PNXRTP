package org.powernukkitx.terra.crosschunk.finalize;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.nio.file.*;import java.io.*;import java.util.*;import java.util.concurrent.*;
public final class DeferredAckContracts{
 static final String W="deferred-ack-fixture|999|dimension=0";
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static final class Fake implements ChunkFinalizationCoordinator.ChunkHandle{
  final ChunkPos target;final boolean failSave;Thread saveThread,confirmThread;int saves;
  Fake(ChunkPos target,boolean failSave){this.target=target;this.failSave=failSave;}
  public ChunkPos position(){return target;}public boolean isGenerationComplete(){return true;}
  public boolean isLoaded(){return true;}public boolean isGenerated(){return true;}public boolean isInitiated(){return true;}
  public void applyProjection(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> projection){must(!projection.isEmpty(),"fixture projection");}
  public void saveDurably()throws Exception{saveThread=Thread.currentThread();saves++;if(failSave)throw new IOException("injected native save failure");}
  public void confirmBlockEntityIntents(){confirmThread=Thread.currentThread();}
 }
 static PlacementRecord placement(ChunkPos source,ChunkPos target,long ordinal){
  var k=new PlacementKey(W,999,source,"deferred-ack","fixture",source.x()*16,65,source.z()*16,0,ordinal);
  return new PlacementRecord(k,List.of(new BlockWrite(target.x()*16,65,target.z()*16,0,new byte[]{(byte)ordinal,17})));
 }
 static ChunkFinalizationCoordinator.Prepared<Fake> prepare(PlacementJournal j,ChunkFinalizationCoordinator<Fake> c,Fake f)throws Exception{
  j.appendAnchorStarted(W,f.target);j.appendPlacement(placement(f.target,f.target,0));j.appendAnchorCompleted(W,f.target);
  return c.prepare(f.target,CompletableFuture.completedFuture(null),()->f).get();
 }
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toAbsolutePath();Files.createDirectories(root);
  try(var j=new PlacementJournal(root.resolve("fixture.wal"))){
   var c=new ChunkFinalizationCoordinator<Fake>(W,j,Runnable::run);
   var good=new Fake(new ChunkPos(-4,7),false);var p=prepare(j,c,good);var saved=c.persistNativeOnlyFixture(p,()->good);
   must(good.saves==1&&good.saveThread==Thread.currentThread()&&good.confirmThread==Thread.currentThread()&&!j.isChunkApplied(W,good.target,p.digest()),"native save strictly before ACK");
   try{new ChunkFinalizationCoordinator<Fake>(W,j,Runnable::run).acknowledgeNativeOnlyFixture(saved);throw new AssertionError("foreign proof accepted");}catch(IllegalStateException expected){}
   var future=new CompletableFuture<Void>();var worker=new Thread(()->{try{c.acknowledgeNativeOnlyFixture(saved);future.complete(null);}catch(Throwable fail){future.completeExceptionally(fail);}},"contract-pure-ack");worker.start();future.get();worker.join();
   must(j.isChunkApplied(W,good.target,p.digest())&&good.saves==1&&good.confirmThread!=worker,"journal-only deferred force, native ownership untouched");
   try{c.acknowledgeNativeOnlyFixture(saved);throw new AssertionError("duplicate proof accepted");}catch(IllegalStateException expected){}
   var bad=new Fake(new ChunkPos(-8,7),true);var b=prepare(j,c,bad);
   try{c.persistNativeOnlyFixture(b,()->bad);throw new AssertionError("failed native save returned proof");}catch(IOException expected){}
   must(!j.isChunkApplied(W,bad.target,b.digest()),"failed native save no acknowledgement");
   var stale=new Fake(new ChunkPos(-12,7),false);var q=prepare(j,c,stale);var proof=c.persistNativeOnlyFixture(q,()->stale);
   var foreign=new ChunkPos(-13,7);j.appendAnchorStarted(W,foreign);j.appendPlacement(placement(foreign,stale.target,0));j.appendAnchorCompleted(W,foreign);
   try{c.acknowledgeNativeOnlyFixture(proof);throw new AssertionError("stale deferred digest accepted");}catch(IOException expected){}
   must(!j.isChunkApplied(W,stale.target,q.digest()),"stale deferred ACK refused");
   var old=new Fake(new ChunkPos(-16,7),false);var v=prepare(j,c,old);c.persist(v,()->old);must(j.isChunkApplied(W,old.target,v.digest()),"ordinary synchronous unchanged");
   System.out.println("DEFERRED_ACK_CONTRACT_PASS ordered=true exactOwner=true failedSaveRejected=true staleProjectionRejected=true duplicateRejected=true synchronous=true");
  }
 }
}
