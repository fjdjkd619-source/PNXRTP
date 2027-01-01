package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.Callable;
import java.util.concurrent.locks.ReentrantLock;

/** Actual native composite index and capacity check, not a row-map imitation. */
final class AnchorCapacitySameReadContracts {
 static void require(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Field field(String n)throws Exception{
    Field f=PlacementJournal.class.getDeclaredField(n);f.setAccessible(true);return f;
 }
 static void requiresCapacity(Callable<?> action)throws Exception{
    try{action.call();throw new AssertionError("retained capacity overrun");}
    catch(JournalCapacityException expected){require(expected.getMessage().contains("started-anchor"),"wrong quota failure");}
 }
 public static void main(String[] args)throws Exception{
    require(AnchorCapacityReuseTrace.TRACE,"actual fixture trace");
    Path cwd=Path.of(".").toRealPath(), marker=cwd.resolve(".pnxterra-local-protocol-fixture");
    Path root=cwd.resolve(args[0]); Files.createDirectory(root);
    Files.writeString(marker,"pnxterra-local-protocol-fixture-v1\n"+cwd+"\n",StandardOpenOption.CREATE_NEW);
    String world="stage633-capacity-contract";
    String hex=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(world.getBytes(StandardCharsets.UTF_8))),zero="0".repeat(64);
    Path wal=root.resolve(hex+".pnxterra.wal");
    var policy=new GenerationPolicyReceipt.Identity(hex,zero,zero,zero,zero);
    GenerationPolicyReceipt.bind(wal,policy,true);
    Map<ChunkPos,Long> sealed=new TreeMap<>();
    ChunkPos existing=new ChunkPos(101,102),newStart=new ChunkPos(201,202),newComplete=new ChunkPos(301,302);
    try {
       try(var j=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
          for(int i=0;i<24;i++){
             var pos=new ChunkPos(-40+i,30-i);
             long n=j.appendAnchorStarted(world,pos);
             require(j.appendAnchorStarted(world,pos)==n&&j.isAnchorStarted(world,pos),"idempotent start");
             require(!j.isAnchorCompleted(world,pos),"start must not complete");
             long complete=j.appendAnchorCompleted(world,pos);
             require(j.appendAnchorCompleted(world,pos)==complete&&j.isAnchorCompleted(world,pos),"idempotent complete");
             sealed.put(pos,complete);
          }
          for(int i=0;i<8;i++){
            var pos=new ChunkPos(-60+i,70-i);
            require(!j.isAnchorStarted(world,pos),"absent control");
            sealed.put(pos,j.appendAnchorCompleted(world,pos));
            require(j.isAnchorStarted(world,pos)&&j.isAnchorCompleted(world,pos),"implicit start and completion");
          }
          long start=j.appendAnchorStarted(world,existing);
          ReentrantLock lock=(ReentrantLock)field("lock").get(j);
          var count=field("startedAnchorCount");
          var seq=field("nextSequence");
          var max=field("MAX_RETAINED_ANCHORS");
          lock.lock();
          try{
              int real=count.getInt(j);
              count.setInt(j,max.getInt(null));
              try{
                 long before=seq.getLong(j);
                 requiresCapacity(()->j.appendAnchorStarted(world,newStart));
                 requiresCapacity(()->j.appendAnchorCompleted(world,newComplete));
                 require(seq.getLong(j)==before,"capacity failure cannot append or consume sequence");
                 require(!j.isAnchorStarted(world,newStart)&&!j.isAnchorStarted(world,newComplete),"capacity failure cannot publish row");
                 require(j.appendAnchorStarted(world,existing)==start,"existing start idempotent even at quota");
                 sealed.put(existing,j.appendAnchorCompleted(world,existing));
                 require(j.isAnchorCompleted(world,existing),"existing start completion allowed at start quota");
              }finally{count.setInt(j,real);}
          }finally{lock.unlock();}
          var stats=AnchorCapacityReuseTrace.snapshot();
          require(stats[0]==stats[1]+stats[2]&&stats[2]==stats[3]+stats[4]&&stats[0]==stats[5]+stats[6],"actual accounting");
          require(stats[1]>0&&stats[3]>0&&stats[4]>0,"all actual append paths exercised");
          if(AnchorCapacityReuseTrace.ENABLED)require(stats[6]>0&&stats[7]>0&&stats[5]==stats[7],"actual bypass/shadow equality");
          else require(stats[5]==stats[0]&&stats[6]==0&&stats[7]==0,"original re-read retained");
          j.rolloverCompositeInPlaceForFixture();
          for(var row:sealed.entrySet())require(j.appendAnchorCompleted(world,row.getKey())==row.getValue(),"sealed rollover sequence");
       }
       try(var j=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
           for(var row:sealed.entrySet())require(j.appendAnchorCompleted(world,row.getKey())==row.getValue(),"reopened exact sequence");
           require(!j.isAnchorStarted(world,newStart)&&!j.isAnchorCompleted(world,newComplete),"reopen absent keys");
       }
    }finally{Files.deleteIfExists(marker);}
    System.out.println("P121_ANCHOR_CAPACITY_SAME_READ_CONTRACT native=true enabled="+AnchorCapacityReuseTrace.ENABLED+" paths=true quotaRefused=true sequenceExact=true rolloverReopen=true");
 }
}
