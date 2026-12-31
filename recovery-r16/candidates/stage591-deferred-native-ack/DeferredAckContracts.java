package org.powernukkitx.terra.crosschunk.finalize;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.util.*;
import java.nio.file.*;
import java.io.IOException;
import java.util.concurrent.*;
final class DeferredAckContracts {
 static final class Handle implements ChunkFinalizationCoordinator.ChunkHandle{
  final ChunkPos p;boolean saved,confirmed,rollback,fail;
  Handle(ChunkPos p){this.p=p;}
  public ChunkPos position(){return p;}
  public boolean isLoaded(){return true;}
  public boolean isGenerated(){return true;}
  public boolean isInitiated(){return true;}
  public boolean isGenerationComplete(){return true;}
  public void applyProjection(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> projection){}
  public void saveDurably() throws Exception {if(fail)throw new IOException("controlled save refusal");saved=true;}
  public void confirmEntitySpawnIntents(){if(!saved)throw new AssertionError();confirmed=true;}
  public void rollbackEntitySpawnIntents(){rollback=true;}
 }
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("pnx-native-deferred-ack");Path wal=root.resolve("world.wal");
  var pos=new ChunkPos(0,0);String digest;
  try{
   try(var j=new PlacementJournal(wal)){
    j.appendAnchorStarted("world",pos);j.appendAnchorCompleted("world",pos);
    var c=new ChunkFinalizationCoordinator<Handle>("world",j,Runnable::run);
    var h=new Handle(pos);var p=c.prepare(pos,CompletableFuture.completedFuture(null),()->h).get();
    digest=p.digest();
    try{c.saveForDeferredAck(p,()->new Handle(pos));throw new AssertionError("replaced owner");}catch(IOException expected){}
    h.fail=true;
    try{c.saveForDeferredAck(p,()->h);throw new AssertionError("save failure");}catch(IOException expected){}
    if(!h.rollback||j.isChunkApplied("world",pos,digest))throw new AssertionError("ACK before save");
    h.fail=false;
    var token=c.saveForDeferredAck(p,()->h);
    if(token==null||!h.saved||!h.confirmed||j.isChunkApplied("world",pos,digest))throw new AssertionError("save then ACK separation");
    var worker=Executors.newSingleThreadExecutor();
    try{worker.submit(()->{token.commit();return null;}).get(30,TimeUnit.SECONDS);}finally{worker.shutdownNow();}
    if(!j.isChunkApplied("world",pos,digest))throw new AssertionError("durable ACK missing");
    try{token.commit();throw new AssertionError("token reuse");}catch(IllegalStateException expected){}
    if(c.saveForDeferredAck(p,()->h)!=null)throw new AssertionError("repeat already applied");
   }
   try(var j=new PlacementJournal(wal)){if(!j.isChunkApplied("world",pos,digest))throw new AssertionError("cold ACK");}
   System.out.println("P121_DEFERRED_NATIVE_ACK_CONTRACT realWal=true saveFirst=true sameHandle=true failureNoAck=true reopen=true");
  }finally{try(var walk=Files.walk(root)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}}
 }
}
