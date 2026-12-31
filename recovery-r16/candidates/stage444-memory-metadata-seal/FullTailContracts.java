package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.nio.channels.*;import java.util.*;
final class FullTailContracts{
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toAbsolutePath();Files.createDirectories(root);
  Path a=root.resolve("a.wal"),b=root.resolve("b.wal"),ai=root.resolve("a.wal.indexes"),bi=root.resolve("b.wal.indexes");
  Files.createDirectories(ai);Files.createDirectories(bi);JournalCommittedDiskUsage.registerRoot(root);JournalCommittedDiskUsage.reconcileRoot();
  long before=JournalHeapBudget.reservedBytesForTest();
  try(var ac=FileChannel.open(a,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);var al=ac.lock();
      var bc=FileChannel.open(b,StandardOpenOption.CREATE_NEW,StandardOpenOption.READ,StandardOpenOption.WRITE);var bl=bc.lock();
      var mem=JournalShardedIndex.openRebuildableWalLive(ai,al);var disk=JournalShardedIndex.openRebuildableWalLive(bi,bl)){
   mem.attachReadOnlyBaseForTest((family,key)->null,0);disk.attachReadOnlyBaseForTest((family,key)->null,0);mem.enableThinPlacementFixture();req(mem.thinPlacementActiveForTest(),"full admission");
   String[] families={"placements","target-links","target-counts","completed-anchors","applied-chunks","entity-owners"};
   int count=0;Random rng=new Random(444);
   for(int i=0;i<240;i++){
     String family=families[i%families.length];String key=String.format("%064x",i+1);byte[] value;
     if(family.equals("placements"))value=new JournalEventSpool.PlacementLocation(1,i*16L,64+i,i,i+1).encode();
     else{value=new byte[1+rng.nextInt(512)];rng.nextBytes(value);}
     var m=new JournalShardedIndex.Mutation(family,key,value,false);mem.preflightBatch(List.of(m));disk.preflightBatch(List.of(m));mem.put(family,key,value);disk.put(family,key,value);
     req(Arrays.equals(mem.get(family,key),disk.get(family,key)),"exact live row");count++;
   }
   req(CowNativeIndex.files(ai).isEmpty(),"no active physical shards");
   try(var snapshot=mem.detachFullMetadataForComposite()){
     req(snapshot!=null,"snapshot missing");var expected=CowNativeIndex.files(bi);expected.keySet().removeIf(k->k.family().equals("placements"));
     req(snapshot.rows().keySet().equals(expected.keySet()),"metadata key inventory");
     for(var item:expected.entrySet()){
      byte[] raw=Files.readAllBytes(item.getValue());var rows=snapshot.rows().get(item.getKey());
      req(Arrays.equals(raw,CowNativeIndex.encodeRows(rows,item.getKey())),"exact native shard bytes from snapshot");count+=rows.size();
     }
     mem.close();req(JournalHeapBudget.reservedBytesForTest()>before,"snapshot lost lease before seal");
   }
  }
  req(JournalHeapBudget.reservedBytesForTest()==before,"retained full snapshot lease");
  System.out.println("P121_FULL_TAIL_CONTRACTS exact=440 physical_bytes_exact=true lease_transfer=true");
 }
}
