package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import java.io.IOException;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Real composite journal, identical coordinator path, simple controllable native-handle substitute. */
final class PersistPreflightContracts {
 static void require(boolean b,String why){if(!b)throw new AssertionError(why);}
 @FunctionalInterface interface Save {void run()throws Exception;}
 static final class Handle implements ChunkFinalizationCoordinator.ChunkHandle {
    final ChunkPos pos;int saves;Save save=()->{};
    Handle(ChunkPos p){pos=p;}
    public ChunkPos position(){return pos;}
    public boolean isGenerationComplete(){return true;}
    public boolean isLoaded(){return true;}
    public boolean isGenerated(){return true;}
    public boolean isInitiated(){return true;}
    public void applyProjection(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> ignored){}
    public void saveDurably()throws Exception{saves++;save.run();}
 }
 static PlacementRecord record(String world,ChunkPos target,long ordinal){
    int x=target.x()*16,z=target.z()*16;
    return new PlacementRecord(new PlacementKey(world,999,target,"contract-feature","contract-structure",x,64,z,0,ordinal),
      List.of(new BlockWrite(x,64,z,0,new byte[]{1,2,3})));
 }
 static void requiresFailure(Throwing action,String contains)throws Exception{
    try{action.run();throw new AssertionError("unexpected persistence success");}
    catch(IOException expected){require(expected.getMessage().contains(contains),"wrong failure: "+expected);}
 }
 @FunctionalInterface interface Throwing {void run()throws Exception;}
 public static void main(String[] args)throws Exception{
    require(PersistPreflightTrace.TRACE,"actual fixture trace");
    Path cwd=Path.of(".").toRealPath(), marker=cwd.resolve(".pnxterra-local-protocol-fixture");
    Path root=cwd.resolve(args[0]);Files.createDirectory(root);
    Files.writeString(marker,"pnxterra-local-protocol-fixture-v1\n"+cwd+"\n",StandardOpenOption.CREATE_NEW);
    String world="stage636-persist-preflight-contract";
    String hex=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(world.getBytes(StandardCharsets.UTF_8))),zero="0".repeat(64);
    Path wal=root.resolve(hex+".pnxterra.wal");
    var policy=new GenerationPolicyReceipt.Identity(hex,zero,zero,zero,zero);
    GenerationPolicyReceipt.bind(wal,policy,true);
    var a=new Handle(new ChunkPos(2,3));var b=new Handle(new ChunkPos(4,5));var c=new Handle(new ChunkPos(6,7));
    String accepted;
    try{
       try(var j=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
          var coordinator=new ChunkFinalizationCoordinator<Handle>(world,j,Runnable::run);
          j.appendPlacement(record(world,a.pos,0));
          var preparedA=coordinator.prepare(a.pos,CompletableFuture.completedFuture(null),()->a).join();
          accepted=preparedA.digest();
          coordinator.persist(preparedA,()->a);
          require(a.saves==1&&j.isChunkApplied(world,a.pos,accepted),"real durable ACK after save");
          coordinator.persist(preparedA,()->a);
          require(a.saves==1,"already applied never saved twice");

          var preparedB=coordinator.prepare(b.pos,CompletableFuture.completedFuture(null),()->b).join();
          j.appendPlacement(record(world,b.pos,0));
          requiresFailure(()->coordinator.persist(preparedB,()->b),"Projection changed after prepare");
          require(b.saves==0&&!j.isChunkApplied(world,b.pos,preparedB.digest()),"stale digest did not save or ACK");

          var preparedC=coordinator.prepare(c.pos,CompletableFuture.completedFuture(null),()->c).join();
          // New actual durable placement AFTER precheck but during native storage save.
          c.save=()->j.appendPlacement(record(world,c.pos,0));
          requiresFailure(()->coordinator.persist(preparedC,()->c),"applied acknowledgement withheld");
          require(c.saves==1&&!j.isChunkApplied(world,c.pos,preparedC.digest())
                &&!j.isChunkApplied(world,c.pos,j.placementDigestFor(c.pos)),"post-save digest check mandatory, no ACK");
          long[] q=PersistPreflightTrace.snapshot();
          require(q[0]==4&&q[1]==(PersistPreflightTrace.ENABLED?4:7)&&q[2]==4&&q[3]==3
                &&q[4]==2&&q[5]==1&&q[6]==1&&q[7]==0,"exact acquired locks and directional native preflight counts "+Arrays.toString(q));
          j.rolloverCompositeInPlaceForFixture();
          require(j.isChunkApplied(world,a.pos,accepted),"sealed ACK retained");
       }
       try(var j=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
          require(j.isChunkApplied(world,a.pos,accepted),"reopened exact ACK");
          require(!j.isChunkApplied(world,b.pos,j.placementDigestFor(b.pos))
                &&!j.isChunkApplied(world,c.pos,j.placementDigestFor(c.pos)),"reopened rejected ACKs absent");
       }
    }finally{Files.deleteIfExists(marker);}
    System.out.println("P121_PERSIST_PREFLIGHT_CONTRACT enabled="+PersistPreflightTrace.ENABLED+" actualJournal=true locks="+(PersistPreflightTrace.ENABLED?4:7)+" staleBeforeSave=true alreadyApplied=true mutationDuringSaveRejected=true rolloverReopen=true");
 }
}
