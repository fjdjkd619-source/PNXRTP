package org.powernukkitx.terra.crosschunk.journal;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;

/** Public recovery rebuilds privately without changing normal live durability. */
public final class GroupedRecoveryPublicationTest {
    private GroupedRecoveryPublicationTest() { }
    public static void main(String[] args) throws Exception {
        JournalCommittedDiskUsage.resetForTest();
        Path dir=Files.createTempDirectory("pnx-grouped-checkpoint"), wal=dir.resolve("world.wal");
        Path checkpoint=dir.resolve("world.wal.checkpoint");
        ChunkPos first=new ChunkPos(-5,7), second=new ChunkPos(3,-9);
        try(var normal=new PlacementJournal(wal)){
            normal.appendAnchorStarted("test",first);
            normal.appendAnchorCompleted("test",first);
            normal.compact();
            normal.appendAnchorStarted("test",second);
        }
        byte[] history=Files.readAllBytes(wal), snap=Files.readAllBytes(checkpoint);
        try(var grouped=new PlacementJournal(wal,true)){
            require(grouped.isAnchorCompleted("test",first) && grouped.isAnchorStarted("test",second),"checkpoint plus WAL not recovered");
            require(grouped.stats().lastSequence()==3,"wrong recovery sequence");
            require(Files.isDirectory(dir.resolve("world.wal.indexes/.ready")),"private tree was not published");
            require(Arrays.equals(history,Files.readAllBytes(wal)) && Arrays.equals(snap,Files.readAllBytes(checkpoint)),"authoritative input was changed by index publication");
            grouped.appendAnchorCompleted("test",second);grouped.compact();
            require(grouped.isAnchorCompleted("test",second),"post-publication compaction lost second target");
        }
        // Corrupt a published derived shard after close: the next public open must
        // discard it and recover authoritative checkpoint/WAL, not trust .ready.
        Path ready=dir.resolve("world.wal.indexes/.ready");
        Path stale;
        try(var files=Files.walk(ready.resolve("completed-anchors"))){
            stale=files.filter(Files::isRegularFile).findFirst().orElseThrow();
        }
        byte[] valid=Files.readAllBytes(stale), invalid=valid.clone();
        invalid[0]^=0x40;Files.write(stale,invalid);
        byte[] afterHistory=Files.readAllBytes(wal), afterSnapshot=Files.readAllBytes(checkpoint);
        try(var published=new PlacementJournal(wal)){
            require(published.isAnchorCompleted("test",first) && published.isAnchorCompleted("test",second),"public reopen did not recover grouped-to-live compaction");
            require(Files.isDirectory(ready) && Arrays.equals(Files.readAllBytes(stale),valid),"public reopen trusted stale derived shard");
            require(Arrays.equals(afterHistory,Files.readAllBytes(wal)) && Arrays.equals(afterSnapshot,Files.readAllBytes(checkpoint)),"public replay changed authoritative input");
        }
        try(var normal=new PlacementJournal(wal,false)){
            require(normal.isAnchorCompleted("test",first) && normal.isAnchorCompleted("test",second),"legacy reopen did not recover grouped-to-live compaction");
            require(!Files.exists(dir.resolve("world.wal.indexes/.ready")),"stale grouped tree not discarded");
        }
        // A regular file appearing outside the known shard layout must fail closed,
        // never be sealed as part of a ready index.
        Path detached=dir.resolve("probe.indexes");Files.createDirectory(detached);
        try(var privateIndex=JournalShardedIndex.createUnpublished(detached)){
            privateIndex.put("placements","id",new byte[]{1,2,3});
            Files.writeString(detached.resolve(".unpublished/not-a-shard"),"invalid");
            try{privateIndex.publishRecoveredTree(JournalShardedIndex.RecoveryBarrierObserver.NONE);
                throw new AssertionError("malformed file was accepted");}
            catch(IOException expected){require(expected.getMessage().contains("Unexpected recovered shard"),"wrong failure: "+expected);}
            require(!Files.exists(detached.resolve(".ready")),"bad tree became visible");
        }
        System.out.println("GroupedRecoveryPublicationTest: PASS checkpoint+WAL, post-publication compaction, public stale derived rebuild, legacy reopen, malformed unpublished tree");
    }
    private static void require(boolean valid,String message){if(!valid)throw new AssertionError(message);}
}
