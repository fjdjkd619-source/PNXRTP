package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;import java.util.*;
final class AnchorCompletionBatchContracts{
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("pnx-anchor-completion-batch");Path wal=root.resolve("world.wal");
  var a=new ChunkPos(-2,3);var b=new ChunkPos(4,-5);var c=new ChunkPos(0,0);var other=new ChunkPos(2,1);
  try{
   try(var j=new PlacementJournal(wal)){
    j.appendAnchorStarted("world",a);j.appendAnchorCompleted("world",a);
    j.appendAnchorStarted("world",b);j.appendAnchorCompleted("other",other);
    verify(j,List.of(a,b,c,other,a),Set.of(a));
    j.appendAnchorCompleted("world",b);
    verify(j,List.of(a,b,c,other),Set.of(a,b));
    try{j.completedAnchorsAmong("world",Collections.nCopies(9,a));throw new AssertionError("cap");}catch(IllegalArgumentException expected){}
   }
   try(var j=new PlacementJournal(wal)){verify(j,List.of(a,b,c,other),Set.of(a,b));}
   System.out.println("P121_ANCHOR_COMPLETION_BATCH_CONTRACT nativeWal=true bounded8=true reopen=true");
  }finally{try(var walk=Files.walk(root)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}}
 }
 private static void verify(PlacementJournal j,List<ChunkPos> keys,Set<ChunkPos> expected){
  var result=j.completedAnchorsAmong("world",keys);if(!result.equals(expected))throw new AssertionError("actual batch "+result);
  for(var a:keys)if(j.isAnchorCompleted("world",a)!=result.contains(a))throw new AssertionError("exact single read mismatch");
 }
}
