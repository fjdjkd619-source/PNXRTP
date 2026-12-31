package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.concurrent.*;
public final class DeferredInventoryContracts{
 public static void main(String[]args)throws Exception{
  Path root=Files.createDirectory(Path.of(args[0])).toRealPath(),old=root.resolve("old-derived"),live=root.resolve("live");
  Files.write(old,new byte[128],StandardOpenOption.CREATE_NEW);JournalCommittedDiskUsage.registerRoot(root);
  if(JournalCommittedDiskUsage.reconcileRoot().totalBytes()!=128)throw new AssertionError("initial count");
  var pool=Executors.newFixedThreadPool(3);var entered=new CountDownLatch(1);var allow=new CountDownLatch(1);
  try{
   var cleanup=pool.submit(()->JournalCommittedDiskUsage.withoutInventoryTraversal(()->{
     entered.countDown();try{if(!allow.await(10,TimeUnit.SECONDS))throw new java.io.IOException("cleanup barrier");}
     catch(InterruptedException e){Thread.currentThread().interrupt();throw new java.io.IOException(e);}
     Files.delete(old);return true;
   }));
   if(!entered.await(5,TimeUnit.SECONDS))throw new AssertionError("cleanup not entered");
   var ordinary=pool.submit(()->{
     long previous=JournalCommittedDiskUsage.withSnapshotForAdmission(root,x->x.totalBytes());
     Files.write(live,new byte[64],StandardOpenOption.CREATE_NEW);JournalCommittedDiskUsage.adjustCommitted(live,64);
     return previous==128&&JournalCommittedDiskUsage.processWideBytes()==192;
   });
   if(!ordinary.get(2,TimeUnit.SECONDS))throw new AssertionError("ordinary admission and delta while prune waits");
   var scan=pool.submit(()->JournalCommittedDiskUsage.reconcileRoot().totalBytes());
   Thread.sleep(200);if(scan.isDone())throw new AssertionError("inventory scan crossed traversal fence");
   allow.countDown();if(!cleanup.get(5,TimeUnit.SECONDS)||scan.get(5,TimeUnit.SECONDS)!=64)throw new AssertionError("post-prune exact inventory");
   if(Files.exists(old)||Files.size(live)!=64)throw new AssertionError("scope mismatch");
   System.out.println("P121_DEFERRED_INVENTORY_PASS conservativeOldBytes=128 liveAppend=64 reconciled=64");
  }finally{allow.countDown();pool.shutdownNow();}
 }
}