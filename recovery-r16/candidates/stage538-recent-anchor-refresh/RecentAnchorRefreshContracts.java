package org.powernukkitx.terra.crosschunk.scheduler;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.nio.file.*;
import java.util.*;
public final class RecentAnchorRefreshContracts {
 static void yes(boolean b){if(!b)throw new AssertionError("recent anchor refresh");}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("pnx-recent-anchor-");Path file=root.resolve("test.wal");
  var a=new ChunkPos(4,-7);var absent=new ChunkPos(5,-7);String world="fixture";
  try{
   try(var journal=new PlacementJournal(file);var scheduler=new CrossChunkDependencyScheduler(world,journal,k->true)){
    var anchor=scheduler.openAnchor(a);
    var pending=scheduler.registerTarget(a,0,0,false);
    yes(!pending.isDone());yes(journal.completedAnchorBatch(world,List.of(a,absent)).isEmpty());
    anchor.finishPopulation();anchor.close();
    yes(pending.isDone()&&!pending.isCompletedExceptionally());
    scheduler.activateTarget(a).join();
    var fromRecent=scheduler.registerTarget(a,0,0,false);yes(fromRecent.isDone()&&!fromRecent.isCompletedExceptionally());
    yes(journal.completedAnchorBatch(world,List.of(a,absent)).equals(Set.of(a)));
    yes(!scheduler.registerTarget(absent,0,0,false).isDone());
    try{journal.completedAnchorBatch(world,Collections.nCopies(33,a));throw new AssertionError("oversize batch accepted");}catch(IllegalArgumentException expected){}
   }
   try(var journal=new PlacementJournal(file);var scheduler=new CrossChunkDependencyScheduler(world,journal,k->true)){
    // New scheduler has no prior hint; exact recovered native index proves only a.
    yes(scheduler.registerTarget(a,0,0,false).isDone());
    yes(!scheduler.registerTarget(absent,0,0,false).isDone());
    yes(journal.completedAnchorBatch(world,List.of(a,absent)).equals(Set.of(a)));
   }
  }finally{try(var walk=Files.walk(root)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}}
  System.out.println("P121_RECENT_ANCHOR_CONTRACTS PASS active never ready, actual live marker cached, bounded batch, cold exact positives");
 }
}
