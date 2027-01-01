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
final class AnchorFairContracts {
 static void require(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Field field(String n)throws Exception{
    Field f=PlacementJournal.class.getDeclaredField(n);f.setAccessible(true);return f;
 }
 static ReentrantLock lock(PlacementJournal j)throws Exception{return (ReentrantLock)field("lock").get(j);}
 static int scan(PlacementJournal j,String world,List<ChunkPos> list){
    int reads=0;
    for(ChunkPos pos:list){
       var read=j.readAnchorCompletionTimed(world,pos);
       require(read.waitNs()>=0&&read.holdNs()>=0,"one exact native read");
       require(read.positive()==j.isAnchorCompleted(world,pos),"exact native positive or negative");
       reads++;
    }
    return reads;
 }
 static void refuses(Callable<?> action)throws Exception{
   try{action.call();throw new AssertionError("invalid timed read admitted");}
   catch(IllegalStateException|IllegalArgumentException expected){}
 }
 @SuppressWarnings("unchecked")
 public static void main(String[] args)throws Exception{
    require(AnchorFairTrace.TRACE,"actual fixture trace");
    Path cwd=Path.of(".").toRealPath(), marker=cwd.resolve(".pnxterra-local-protocol-fixture");
    Path root=cwd.resolve(args[0]); Files.createDirectory(root);
    Files.writeString(marker,"pnxterra-local-protocol-fixture-v1\n"+cwd+"\n",StandardOpenOption.CREATE_NEW);
    String world="stage629-fair-contract";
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
       require(lock(journal).isFair()==AnchorFairTrace.ENABLED,"actual journal lock fairness");
       require(scan(journal,world,list)==list.size(),"original one read locking");
       for(int i=0;i<list.size();i+=2)sealed.put(list.get(i),journal.appendAnchorCompleted(world,list.get(i)));
       scan(journal,world,list);
       lock(journal).lock();try{
           refuses(()->journal.readAnchorCompletionTimed(world,list.getFirst()));
           Future<?> blocked=worker.submit(()->journal.readAnchorCompletionTimed(world,list.getFirst()));
           long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);
           while(!lock(journal).hasQueuedThreads()&&System.nanoTime()<deadline)Thread.onSpinWait();
           require(lock(journal).hasQueuedThreads()&&!blocked.isDone(),"timed read is not lock bypass");
       }finally{lock(journal).unlock();}
       require(worker.submit(()->scan(journal,world,list)).get(10,TimeUnit.SECONDS)>0,"exact worker scan after contention");
       // On the actual lock, while one thread is queued, a fair contender
       // must not barge into the critical section ahead of it. Reentry works.
       List<Integer> order=Collections.synchronizedList(new ArrayList<>());
       ExecutorService queuedWorker=Executors.newSingleThreadExecutor();
       ReentrantLock actual=lock(journal);
       try{
           actual.lock();
           Future<?> first;
           try{
               actual.lock();try{require(actual.getHoldCount()==2,"reentrant exact lock");}finally{actual.unlock();}
               first=queuedWorker.submit(()->{actual.lock();try{order.add(1);}finally{actual.unlock();}});
               long end=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);
               while(!actual.hasQueuedThreads()&&System.nanoTime()<end)Thread.onSpinWait();
               require(actual.hasQueuedThreads(),"actual queued predecessor");
           }finally{actual.unlock();}
           actual.lock();try{order.add(2);}finally{actual.unlock();}
           first.get(10,TimeUnit.SECONDS);
           require(order.size()==2&&new HashSet<>(order).equals(Set.of(1,2)),"both actual contenders observed");
           if(AnchorFairTrace.ENABLED)require(order.equals(List.of(1,2)),"fair lock allowed barging");
       }finally{queuedWorker.shutdownNow();}

       // A journal failure must always reach native ensureOpen.
       lock(journal).lock();try{field("poisoned").setBoolean(journal,true);}finally{lock(journal).unlock();}
       refuses(()->journal.readAnchorCompletionTimed(world,list.getFirst()));
       lock(journal).lock();try{field("poisoned").setBoolean(journal,false);}finally{lock(journal).unlock();}
       AtomicReference<IOException> failure=(AtomicReference<IOException>)field("derivedRetirementFailure").get(journal);
       failure.set(new IOException("controlled retirement test latch"));
       refuses(()->journal.readAnchorCompletionTimed(world,list.getFirst()));failure.set(null);
       journal.rolloverCompositeInPlaceForFixture();
       scan(journal,world,list);
    }finally{journal.close();worker.shutdownNow();}
    try {
       refuses(()->journal.readAnchorCompletionTimed(world,list.getFirst()));
       try(var reopened=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
          require(lock(reopened).isFair()==AnchorFairTrace.ENABLED,"actual reopened lock fairness");
          scan(reopened,world,list);
          for(var row:sealed.entrySet())require(reopened.appendAnchorCompleted(world,row.getKey())==row.getValue(),"sealed sequence exact");
          for(int i=1;i<list.size();i+=2)require(!reopened.isAnchorCompleted(world,list.get(i)),"uncompleted stays uncompleted");
       }
    }finally{Files.deleteIfExists(marker);}
    System.out.println("P121_ANCHOR_FAIR_CONTRACT native=true fair="+AnchorFairTrace.ENABLED+" completeAndMissingExact=true noBypass=true reentrant=true queuedContenders=true failureRefused=true rolloverAndReopenExact=true");
 }
}
