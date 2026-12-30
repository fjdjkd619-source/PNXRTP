package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.*;
import java.util.*;
import java.security.*;
import java.io.*;
/** Evidence-only: a known stopped fixture, copied into a NEW destination. Never opens a live WAL. */
public class FullCopiedIndexReopenProbe {
 static String sha(Path p)throws Exception{
    var m=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];int n;while((n=in.read(b))>=0)m.update(b,0,n);}return HexFormat.of().formatHex(m.digest());
 }
 public static void main(String[] args)throws Exception{
    if(args.length!=2)throw new IllegalArgumentException("known stopped WAL, new isolated directory");
    Path dir=Files.createDirectory(Path.of(args[1])).toRealPath(),source=Path.of(args[0]).toRealPath(),wal=dir.resolve("fixture.pnxterra.wal");
    String expected="15ca7eba3d6ad28bf0893c32968733112fc3699c52f00aed6e98ecdbffbc598a";
    if(Files.size(source)!=31575345||!sha(source).equals(expected))throw new IllegalArgumentException("unexpected test fixture");
    Files.copy(source,wal);
    Map<ChunkPos,String> receipts=Map.of(new ChunkPos(-1,0),"686462ff01aab518d9b85a84b373044aab3a7e1235b07420cde5017af85b1589",
      new ChunkPos(0,-1),"2d20f1f6985c766fd0ac31aea1877cd0148f6df44cdb7cd11ea261ef3938e910",
      new ChunkPos(0,0),"6eac6f648754ebd552dcfb313eed59085d3bfedcc3a98800d677332db550642d",
      new ChunkPos(0,1),"465bcaba63e8e43eae5a77a0b4b1928a0f08c21ad73fbe07b56e7c5d1339fb06",
      new ChunkPos(1,0),"37924666724cb34a34106b3132350aec0331864573c0e42ad477c08b6aaae082");
    long begin=System.nanoTime();
    try(var j=new PlacementJournal(wal,true)){
      long total=(System.nanoTime()-begin)/1000000;var stats=j.stats();
      if(stats.walBytes()!=31575345||stats.eventCount()!=99788||stats.lastSequence()!=99788||stats.placementCount()!=99341||stats.completedAnchorCount()!=221||stats.startedAnchorCount()!=221||stats.appliedChunkCount()!=5||stats.recoveredTailBytes()!=0)
        throw new AssertionError(stats);
      for(var e:receipts.entrySet()){
        String actual=j.placementDigestFor(e.getKey());
        if(!actual.equals(e.getValue())||!j.isChunkApplied("world|20261227|dimension=0",e.getKey(),actual))throw new AssertionError(e);
      }
      System.out.println("PASS grouped fixture 99788 events,99341 placements,221 anchors,5 applied and five independently known target digests; totalOpenMillis="+total+" rawReplayMillis="+stats.recoveryDurationNanos()/1000000);
    }
    if(!sha(source).equals(expected)||!sha(wal).equals(expected))throw new AssertionError("WAL changed");
    System.out.println("PASS original and derived-index candidate copy retained exact authoritative WAL "+expected);
 }
}
