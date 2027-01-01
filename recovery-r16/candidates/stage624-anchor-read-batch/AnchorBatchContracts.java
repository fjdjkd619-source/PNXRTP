package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.ReentrantLock;

/** Actual native composite index, not an in-memory imitation. */
final class AnchorBatchContracts {
 static void require(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Field field(String n)throws Exception{
    Field f=PlacementJournal.class.getDeclaredField(n);f.setAccessible(true);return f;
 }
 static ReentrantLock lock(PlacementJournal j)throws Exception{return (ReentrantLock)field("lock").get(j);}
 static int scan(PlacementJournal j,String world,List<ChunkPos> list,int cap){
    int groups=0;
    for(int i=0;i<list.size();){
       int start=i;
       var batch=j.readAnchorCompletionBatch(world,list,start,cap);
       i=batch.end();
       require(i>start&&i<=list.size()&&i-start<=cap&&batch.waitNs()>=0&&batch.holdNs()>=0,"bounded exact prefix");
       require((batch.positiveMask()>>>(i-start))==0,"no excess positive");
       for(int bit=0;bit<i-start;bit++){
          require(((batch.positiveMask()&(1<<bit))!=0)==j.isAnchorCompleted(world,list.get(start+bit)),"exact native positive or negative");
       }
       groups++;
    }
    return groups;
 }
 static void refuses(Callable<?> action)throws Exception{
   try{action.call();throw new AssertionError("invalid batch admitted");}
   catch(IllegalStateException|IllegalArgumentException expected){}
 }
 @SuppressWarnings("unchecked")
 public static void main(String[] args)throws Exception{
    require(AnchorBatchTrace.ENABLED&&AnchorBatchTrace.TRACE,"actual fixture flags");
    Path cwd=Path.of(".").toRealPath(), marker=cwd.resolve(".pnxterra-local-protocol-fixture");
    Path root=cwd.resolve(args[0]); Files.createDirectory(root);
    Files.writeString(marker,"pnxterra-local-protocol-fixture-v1\n"+cwd+"\n",StandardOpenOption.CREATE_NEW);
    String world="stage624-batch-contract";
    String hex=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(world.getBytes(StandardCharsets.UTF_8))),zero="0".repeat(64);
    Path wal=root.resolve(hex+".pnxterra.wal");
    var policy=new GenerationPolicyReceipt.Identity(hex,zero,zero,zero,zero);
    GenerationPolicyReceipt.bind(wal,policy,true);
    final List<ChunkPos> list=new ArrayList<>();
    for(int n=0;n<21;n++)list.add(new ChunkPos(-31+n,9-n));
    final Map<ChunkPos,Long> sealed=new HashMap<>();
    ExecutorService worker=Executors.newSingleThreadExecutor();
    PlacementJournal journal=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world);
    try {
       require(scan(journal,world,list,1)==list.size(),"original one read locking");
       for(int i=0;i<list.size();i+=2)sealed.put(list.get(i),journal.appendAnchorCompleted(world,list.get(i)));
       scan(journal,world,list,8);
       refuses(()->journal.readAnchorCompletionBatch(world,list,0,9));
       refuses(()->journal.readAnchorCompletionBatch(world,list,list.size(),8));
       lock(journal).lock();try{
           refuses(()->journal.readAnchorCompletionBatch(world,list,0,8));
           Future<?> blocked=worker.submit(()->journal.readAnchorCompletionBatch(world,list,0,1));
           long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);
           while(!lock(journal).hasQueuedThreads()&&System.nanoTime()<deadline)Thread.onSpinWait();
           require(lock(journal).hasQueuedThreads()&&!blocked.isDone(),"batch is not lock bypass");
       }finally{lock(journal).unlock();}
       require(worker.submit(()->scan(journal,world,list,8)).get(10,TimeUnit.SECONDS)>0,"exact worker scan after contention");
       // A journal failure must always reach native ensureOpen.
       lock(journal).lock();try{field("poisoned").setBoolean(journal,true);}finally{lock(journal).unlock();}
       refuses(()->journal.readAnchorCompletionBatch(world,list,0,8));
       lock(journal).lock();try{field("poisoned").setBoolean(journal,false);}finally{lock(journal).unlock();}
       AtomicReference<IOException> failure=(AtomicReference<IOException>)field("derivedRetirementFailure").get(journal);
       failure.set(new IOException("controlled retirement test latch"));
       refuses(()->journal.readAnchorCompletionBatch(world,list,0,8));failure.set(null);
       journal.rolloverCompositeInPlaceForFixture();
       scan(journal,world,list,8);
    }finally{journal.close();worker.shutdownNow();}
    try {
       refuses(()->journal.readAnchorCompletionBatch(world,list,0,8));
       try(var reopened=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
          scan(reopened,world,list,8);
          for(var row:sealed.entrySet())require(reopened.appendAnchorCompleted(world,row.getKey())==row.getValue(),"sealed sequence exact");
          for(int i=1;i<list.size();i+=2)require(!reopened.isAnchorCompleted(world,list.get(i)),"uncompleted stays uncompleted");
       }
    }finally{Files.deleteIfExists(marker);}
    System.out.println("P121_ANCHOR_BATCH_CONTRACT native=true completeAndMissingExact=true bounded=true noBypass=true failureRefused=true rolloverAndReopenExact=true");
 }
}
