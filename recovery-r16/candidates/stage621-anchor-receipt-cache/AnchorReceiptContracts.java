package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.file.*;
import java.nio.channels.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.ReentrantLock;

/** Actual tiny composite journal lifecycle plus controlled volatile fault latches.
 * Fault latches are test-only reflection, not a production recovery path. */
final class AnchorReceiptContracts {
 static void require(boolean b,String why){if(!b)throw new AssertionError(why);}
 static Field field(String n)throws Exception{
    Field f=PlacementJournal.class.getDeclaredField(n);f.setAccessible(true);return f;
 }
 static AnchorCompletionReceiptCache cache(PlacementJournal j)throws Exception{return (AnchorCompletionReceiptCache)field("anchorReceipts").get(j);}
 static ReentrantLock lock(PlacementJournal j)throws Exception{return (ReentrantLock)field("lock").get(j);}
 static void refuses(Future<Boolean> result)throws Exception{
    try{result.get(5,TimeUnit.SECONDS);throw new AssertionError("cache bypassed latched journal failure");}
    catch(ExecutionException e){require(e.getCause() instanceof IllegalStateException,"unexpected refusal "+e.getCause());}
 }
 static void directTable(Path root)throws Exception{
    Path f=root.resolve("cache-table.test");
    try(FileChannel channel=FileChannel.open(f,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);
        FileLock lease=channel.lock()){
      var c=new AnchorCompletionReceiptCache();c.activate("world",channel,lease);var first=c.current();
      ChunkPos a=new ChunkPos(Integer.MIN_VALUE,Integer.MAX_VALUE),b=null;
      for(int x=0;x<200000&&b==null;x++)if(AnchorCompletionReceiptCache.slot(x,77)==AnchorCompletionReceiptCache.slot(a.x(),a.z()))b=new ChunkPos(x,77);
      require(b!=null&&!b.equals(a),"distinct colliding coordinate");
      require(c.prepare("foreign",a,1)==null&&c.prepare("world",a,0)==null&&c.exact(first,"world",a)==null,"no negative/foreign entries");
      var one=c.prepare("world",a,1);c.publish(one);require(c.exact(first,"world",a)==one,"exact signed coordinate");
      require(c.exact(first,"world",b)==null&&c.exact(first,"foreign",a)==null,"collision and foreign miss");
      var two=c.prepare("world",b,2);c.publish(two);require(c.exact(first,"world",a)==null&&c.exact(first,"world",b)==two,"fixed replacement no alias");
      c.retire();require(c.current()==null,"retired");
      c.activate("world",channel,lease);var second=c.current();require(first!=second&&first.token()!=second.token(),"never ABA");
      c.publish(one);require(c.exact(second,"world",a)==null&&c.exact(second,"world",b)==null,"stale generation cannot publish or hit");
      var three=c.prepare("world",a,3);c.publish(three);require(c.exact(second,"world",a)==three,"new epoch receipt");
    }finally{Files.deleteIfExists(f);}
 }
 @SuppressWarnings("unchecked")
 public static void main(String[] args)throws Exception{
    require(AnchorCompletionReceiptCache.ENABLED&&!AnchorCompletionReceiptCache.TRACE,"candidate on, diagnostic shadow off for held lock contract");
    Path cwd=Path.of(".").toRealPath(),marker=cwd.resolve(".pnxterra-local-protocol-fixture");
    Path root=cwd.resolve(args[0]);Files.createDirectory(root);
    directTable(root);
    Files.writeString(marker,"pnxterra-local-protocol-fixture-v1\n"+cwd+"\n",StandardOpenOption.CREATE_NEW);
    String world="stage621-receipt-contract";
    String hex=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(world.getBytes(StandardCharsets.UTF_8))),zero="0".repeat(64);
    Path wal=root.resolve(hex+".pnxterra.wal");
    var policy=new GenerationPolicyReceipt.Identity(hex,zero,zero,zero,zero);
    GenerationPolicyReceipt.bind(wal,policy,true);
    ChunkPos a=new ChunkPos(-7,9),b=new ChunkPos(20,-19),c=new ChunkPos(0,0),d=new ChunkPos(3,4);
    long aSeq,bSeq,cSeq;
    ExecutorService worker=Executors.newSingleThreadExecutor();
    PlacementJournal journal=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world);
    try {
      var memo=cache(journal);var before=memo.current();
      require(before!=null&&memo.exact(before,world,a)==null&&!journal.isAnchorCompleted(world,a),"fresh no speculative positive");
      aSeq=journal.appendAnchorCompleted(world,a);
      require(memo.exact(before,world,a).sequence()==aSeq,"new durable completion seeded");
      // A genuine lock-free positive must complete while another thread holds the journal lock.
      lock(journal).lock();try{
         require(worker.submit(()->journal.isAnchorCompleted(world,a)).get(3,TimeUnit.SECONDS),"positive bypass while journal lock held");
      }finally{lock(journal).unlock();}
      // The exact same immutable cached receipt must not hide a poison latch.
      lock(journal).lock();Future<Boolean> poisoned;
      try{field("poisoned").setBoolean(journal,true);poisoned=worker.submit(()->journal.isAnchorCompleted(world,a));}
      finally{lock(journal).unlock();}
      refuses(poisoned);
      field("poisoned").setBoolean(journal,false); // controlled fixture-only fault reset
      AtomicReference<IOException> failed=(AtomicReference<IOException>)field("derivedRetirementFailure").get(journal);
      failed.set(new IOException("controlled retirement latch"));refuses(worker.submit(()->journal.isAnchorCompleted(world,a)));failed.set(null);
      require(journal.isAnchorCompleted(world,a),"explicit synthetic reset retains authoritative completion");
      // Native actual rollover publishes a new generation (all old entries inaccessible).
      journal.rolloverCompositeInPlaceForFixture();
      var after=memo.current();require(after!=null&&after!=before&&after.token()!=before.token(),"native new generation");
      require(memo.exact(after,world,a)==null&&journal.isAnchorCompleted(world,a),"old durable row uses native path");
      require(journal.appendAnchorCompleted(world,a)==aSeq&&memo.exact(after,world,a)==null,"duplicate historical receipt never seeded");
      // Reentrant callers are also not allowed to publish cache entries.
      lock(journal).lock();try{bSeq=journal.appendAnchorCompleted(world,b);}finally{lock(journal).unlock();}
      require(memo.exact(after,world,b)==null&&journal.isAnchorCompleted(world,b),"reentrant append original path");
      cSeq=journal.appendAnchorCompleted(world,c);
      require(memo.exact(after,world,c).sequence()==cSeq,"new durable entry in exact active epoch");
      require(!journal.isAnchorCompleted(world,d),"still no negative cache");
      // Closing while another thread owns the journal lock invalidates before
      // any wait/roll and cannot restore a cache even on successful final seal.
      var closing=Executors.newSingleThreadExecutor();
      Future<?> closeTask;
      lock(journal).lock();try{
        closeTask=closing.submit(()->{try{journal.close();}catch(IOException e){throw new CompletionException(e);}});
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(3);
        while(!field("anchorReceiptClosing").getBoolean(journal)&&System.nanoTime()<deadline)Thread.onSpinWait();
        require(field("anchorReceiptClosing").getBoolean(journal),"close latched before lock wait");
      }finally{lock(journal).unlock();}
      closeTask.get(60,TimeUnit.SECONDS);closing.shutdownNow();
      require(memo.current()==null,"close cannot reactivate cache");refuses(worker.submit(()->journal.isAnchorCompleted(world,c)));
    }finally{journal.close();worker.shutdownNow();}
    try(var reopened=PlacementJournal.openCompositeRuntimeFixture(wal,policy,world)){
      var memo=cache(reopened);var epoch=memo.current();
      require(epoch!=null&&memo.exact(epoch,world,a)==null&&memo.exact(epoch,world,c)==null,"new instance starts empty");
      require(reopened.isAnchorCompleted(world,a)&&reopened.isAnchorCompleted(world,b)&&reopened.isAnchorCompleted(world,c)&&!reopened.isAnchorCompleted(world,d),"real cold native exact completion states");
      require(reopened.appendAnchorCompleted(world,a)==aSeq&&reopened.appendAnchorCompleted(world,b)==bSeq&&reopened.appendAnchorCompleted(world,c)==cSeq,"no duplicate completion on reopen");
      require(memo.exact(epoch,world,a)==null&&memo.exact(epoch,world,c)==null,"no historical seeding");
      long next=reopened.appendAnchorCompleted(world,d);
      require(next>cSeq&&memo.exact(epoch,world,d).sequence()==next,"new authority only on restart");
    }finally{Files.deleteIfExists(marker);}
    System.out.println("P121_ANCHOR_RECEIPT_CONTRACT native=true bypassWhileLocked=true collision=true negative=false poisonRefused=true retirementRefused=true noABA=true sealedReopen=true reentrantNoSeed=true closeNoRearm=true");
 }
}
