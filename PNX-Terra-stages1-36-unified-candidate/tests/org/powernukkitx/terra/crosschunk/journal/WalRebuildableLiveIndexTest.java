package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Live derived replacements need atomic CRC publication, not independent
 * durability: the exclusive authoritative WAL is forced before visibility.
 * Exercise a killed child with durable records/ACK and corrupted/deleted
 * derived shards, plus isolation/legacy constructor controls. */
public final class WalRebuildableLiveIndexTest {
    static void require(boolean v,String m){if(!v)throw new AssertionError(m);}
    static byte[] hash(Path p)throws Exception{try(var in=Files.newInputStream(p)){var d=MessageDigest.getInstance("SHA-256");byte[] b=new byte[8192];for(int n;(n=in.read(b))>=0;)d.update(b,0,n);return d.digest();}}
    static boolean mode(PlacementJournal j)throws Exception{var f=PlacementJournal.class.getDeclaredField("placementStore");f.setAccessible(true);return indexMode((JournalShardedIndex)f.get(j));}
    static boolean indexMode(JournalShardedIndex j)throws Exception{var f=JournalShardedIndex.class.getDeclaredField("rebuildableWalLive");f.setAccessible(true);return f.getBoolean(j);}
    static final ChunkPos TARGET=new ChunkPos(0,0);
    static PlacementRecord record(int i){var k=new PlacementKey("world",1234,TARGET,"test:feature","test:root",(i&15),64+(i>>4),1,0,i);return new PlacementRecord(k,List.of(new BlockWrite(i&15,64+(i>>4),1,0,new byte[]{(byte)i,2,3})),List.of(),List.of(),List.of());}
    static void write(Path path,Path ready)throws Exception{
        JournalCommittedDiskUsage.resetForTest();try(var j=new PlacementJournal(path)){
            require(mode(j),"ordinary WAL did not select rebuildable live index");j.appendAnchorStarted("world",TARGET);for(int i=0;i<64;i++){j.appendPlacement(record(i));require(j.placementsFor(TARGET).size()==i+1,"missing live visibility");}j.appendAnchorCompleted("world",TARGET);String digest=j.placementDigestFor(TARGET);j.appendChunkApplied("world",TARGET,digest);require(j.isChunkApplied("world",TARGET,digest),"missing live ACK");Files.writeString(ready,digest,StandardOpenOption.CREATE_NEW);Thread.sleep(120_000L);throw new AssertionError("child was not killed");}
    }
    public static void main(String[] args)throws Exception{
        if(args.length==3&&args[0].equals("child")){write(Path.of(args[1]),Path.of(args[2]));return;}
        var root=Files.createTempDirectory("wal-rebuildable-live-");var wal=root.resolve("world.wal");var ready=root.resolve("child-ready");String java=Path.of(System.getProperty("java.home"),"bin","java").toString();var proc=new ProcessBuilder(java,"-Xmx512m","-XX:ActiveProcessorCount=2","-Djava.io.tmpdir="+System.getProperty("java.io.tmpdir"),"-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true","-cp",System.getProperty("java.class.path"),WalRebuildableLiveIndexTest.class.getName(),"child",wal.toString(),ready.toString()).redirectErrorStream(true).redirectOutput(root.resolve("child.log").toFile()).start();
        try{long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(60);while(!Files.isRegularFile(ready)&&proc.isAlive()&&System.nanoTime()<deadline)Thread.sleep(50);require(Files.isRegularFile(ready),"child failed: "+Files.readString(root.resolve("child.log")));}finally{proc.destroyForcibly();require(proc.waitFor(15,TimeUnit.SECONDS),"child did not finish");}
        String digest=Files.readString(ready);byte[] authoritative=hash(wal);var index=Path.of(wal+".indexes");List<Path> shards;try(var stream=Files.walk(index)){shards=stream.filter(p->p.toString().endsWith(".idx")).toList();}require(shards.size()>2,"missing shards");Files.write(shards.get(0),new byte[]{0,1,2},StandardOpenOption.TRUNCATE_EXISTING);Files.delete(shards.get(1));
        JournalCommittedDiskUsage.resetForTest();try(var j=new PlacementJournal(wal)){
            require(mode(j),"ordinary reopen lost mode");require(j.isAnchorStarted("world",TARGET)&&j.isAnchorCompleted("world",TARGET)&&j.isChunkApplied("world",TARGET,digest),"lost durable anchor/ACK");require(j.placementsFor(TARGET).size()==64&&j.placementDigestFor(TARGET).equals(digest),"derived reconstruction differs");require(Arrays.equals(authoritative,hash(wal)),"authoritative WAL changed during derived replay");
        }
        JournalCommittedDiskUsage.resetForTest();var standalone=Files.createDirectory(root.resolve("standalone"));try(var j=new JournalShardedIndex(standalone)){require(!indexMode(j),"standalone sync behavior changed");}
        var locked=Files.createDirectory(root.resolve("locked"));try(var chan=FileChannel.open(root.resolve("lock.wal"),StandardOpenOption.CREATE,StandardOpenOption.WRITE);var lock=chan.lock()){
            Files.writeString(locked.resolve("unexpected"),"data");try{JournalShardedIndex.openRebuildableWalLive(locked,lock);throw new AssertionError("uncleared directory accepted");}catch(IOException expected){}require(Files.readString(locked.resolve("unexpected")).equals("data"),"unexpected prior data changed");
        }
        System.out.println("WAL_REBUILDABLE_LIVE_INDEX_PASS SIGKILL durable placements=64 anchors=1 ACK=1 corrupt+deleted derived shards reconstructed; exact WAL unchanged; standalone sync/nonempty refused");
    }
}
