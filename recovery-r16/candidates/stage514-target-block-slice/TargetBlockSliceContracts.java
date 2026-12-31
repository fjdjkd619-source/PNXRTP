package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;import java.nio.*;import java.util.*;
final class TargetBlockSliceContracts{
 static void req(boolean ok){if(!ok)throw new AssertionError("target slice parity");}
 public static void main(String[]args)throws Exception{
  var random=new SplittableRandom(514);long remote=0;int cases=0;
  for(int i=0;i<2000;i++){
   ChunkPos anchor=new ChunkPos(i%31-15,i%17-8),target=new ChunkPos(anchor.x()+1,anchor.z()-1);
   var key=new PlacementKey("probe|999|dimension=0",999,anchor,"feature","root"+i,anchor.x()*16,64,anchor.z()*16,0,i);
   var writes=new ArrayList<BlockWrite>();
   for(int j=0;j<30+i%100;j++){
    ChunkPos at=j%3==0?target:anchor;byte[] value=new byte[1+(j+i)%127];random.nextBytes(value);
    writes.add(new BlockWrite(at.x()*16+j%16,64+j%6,at.z()*16+(j/2)%16,j&1,value));
   }
   var full=new PlacementRecord(key,writes);
   byte[] raw=PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(i+1,full));
   var selected=TargetBlockSlice.select(raw,target);
   req(selected!=null&&selected.record().equals(TargetBlockSlice.shadow(full,target)));
   req(PlacementDigest.compute(List.of(full),target).equals(PlacementDigest.compute(List.of(selected.record()),target)));
   req(PlacementProjection.resolve(List.of(full),target).equals(PlacementProjection.resolve(List.of(selected.record()),target)));
   req(PlacementProjection.resolveBlockEntities(List.of(full),target).equals(PlacementProjection.resolveBlockEntities(List.of(selected.record()),target)));
   req(TargetBlockSlice.select(raw,new ChunkPos(999999,999999))==null);
   remote+=selected.totalWrites()-selected.localWrites();cases++;
   if(i%100==0){
    var complex=new PlacementRecord(key,writes,List.of(new BlockEntityIntent(target.x()*16,64,target.z()*16,"fixture",new byte[]{1})),List.of());
    req(TargetBlockSlice.select(PlacementJournal.encodeCurrentEvent(new JournalEvent.PlacementCommitted(i+1,complex)),target)==null);
    byte[] bad=raw.clone();int off=PlacementJournal.currentPlacementHeader(bad).writesOffset();
    bad[off+4+12]=2;try{TargetBlockSlice.select(bad,target);throw new AssertionError("layer");}catch(IOException expected){}
    bad=raw.clone();ByteBuffer.wrap(bad).putInt(off,-1);try{TargetBlockSlice.select(bad,target);throw new AssertionError("count");}catch(IOException expected){}
   }
  }
  System.out.printf("P121_TARGET_BLOCK_SLICE_CONTRACTS cases=%d remote=%d%n",cases,remote);
 }
}
