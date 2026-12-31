package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.channels.*;import java.util.*;
final class EmptyTailReadmissionContracts{
 static void require(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toAbsolutePath();Files.createDirectories(root);
  Path a=root.resolve("a.wal"),b=root.resolve("b.wal"),ai=root.resolve("a.wal.indexes"),bi=root.resolve("b.wal.indexes");
  Files.createDirectories(ai);Files.createDirectories(bi);JournalCommittedDiskUsage.registerRoot(root);JournalCommittedDiskUsage.reconcileRoot();
  long baseline=JournalHeapBudget.reservedBytesForTest();
  String key=String.format("%064x",1);byte[] value=new JournalEventSpool.PlacementLocation(1,16,64,1,2).encode();
  String prop="pnxterra.journal.heap.nonJournalFloorBytes",prev=System.getProperty(prop);
  try(var ac=FileChannel.open(a,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);var al=ac.lock();
      var bc=FileChannel.open(b,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);var bl=bc.lock();
      var mem=JournalShardedIndex.openRebuildableWalLive(ai,al);var disk=JournalShardedIndex.openRebuildableWalLive(bi,bl)){
   mem.attachReadOnlyBaseForTest((f,k)->null,0);disk.attachReadOnlyBaseForTest((f,k)->null,0);
   try{System.setProperty(prop,Long.toString(Long.MAX_VALUE));mem.enableThinPlacementFixture();disk.enableThinPlacementFixture();}
   finally{if(prev==null)System.clearProperty(prop);else System.setProperty(prop,prev);}
   require(!mem.thinPlacementActiveForTest()&&!disk.thinPlacementActiveForTest(),"controlled refusal");
   require(mem.retryEmptyTailAdmission(),"first re-admission");require(!mem.retryEmptyTailAdmission(),"one retry");
   disk.put("placements",key,value);require(!disk.retryEmptyTailAdmission(),"must refuse nonempty");
   mem.put("placements",key,value);
   require(Arrays.equals(mem.get("placements",key),disk.get("placements",key)),"exact value");
   require(CowNativeIndex.files(ai).isEmpty()&&!CowNativeIndex.files(bi).isEmpty(),"memory and physical paths");
  }
  require(JournalHeapBudget.reservedBytesForTest()==baseline,"lease returned");
  System.out.println("P121_EMPTY_TAIL_READMISSION_CONTRACT typedRefusal=true exactEmpty=true diskNonemptyRefused=true exactValue=true leaseReturned=true");
 }
}
