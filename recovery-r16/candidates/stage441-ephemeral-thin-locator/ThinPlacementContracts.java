package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.channels.*;import java.util.*;
final class ThinPlacementContracts{
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 static String id(int n){return String.format("%064x",n+1);}
 static byte[] val(int n){return new JournalEventSpool.PlacementLocation(1L,16L*n,64+n,n,n+1).encode();}
 public static void main(String[] a)throws Exception{
  Path root=Path.of(a[0]).toAbsolutePath();Files.createDirectories(root);Path wal=root.resolve("fixture.wal"),idx=root.resolve("fixture.wal.indexes");Files.createDirectories(idx);
  JournalCommittedDiskUsage.registerRoot(root);JournalCommittedDiskUsage.reconcileRoot();
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var ch=FileChannel.open(wal,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);var own=ch.lock();
      var s=JournalShardedIndex.openRebuildableWalLive(idx,own)){
   s.attachReadOnlyBaseForTest((family,key)->null,0);s.enableThinPlacementFixture();req(s.thinPlacementActiveForTest(),"fixture admission");
   boolean spilled=false;
   for(int i=0;i<96;i++){
    byte[] v=val(i);s.preflightBatch(List.of(new JournalShardedIndex.Mutation("placements",id(i),v,false)));s.put("placements",id(i),v);v[0]^=1;
    req(Arrays.equals(s.get("placements",id(i)),val(i)),"published pointer");
    byte[] copy=s.get("placements",id(i));copy[0]^=1;req(Arrays.equals(s.get("placements",id(i)),val(i)),"no backing bytes escape");
    if(!s.thinPlacementActiveForTest())spilled=true;
    else if(Files.exists(idx.resolve("placements")))try(var files=Files.walk(idx.resolve("placements"))){req(files.noneMatch(Files::isRegularFile),"unexpected disk placement pointer");}
   }
   req(spilled,"cap spill not exercised");for(int i=0;i<96;i++)req(Arrays.equals(s.get("placements",id(i)),val(i)),"spill parity");
   req(s.get("placements",id(1000))==null,"negative parity");
  }
  req(JournalHeapBudget.reservedBytesForTest()==before,"retained heap lease after close");
  System.out.println("P121_THIN_MEMORY_CONTRACTS exact=289 isolation=true cap_spill=true lease_returned=true");
 }
}
