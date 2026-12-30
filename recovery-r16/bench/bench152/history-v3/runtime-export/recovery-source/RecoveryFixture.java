package org.powernukkitx.terra.crosschunk.journal;

import java.nio.file.*;
import java.util.*;

/** Tiny synthetic self-test of measurement plumbing, never a world/radius acceptance. */
public final class RecoveryFixture {
    public static void main(String[] args)throws Exception{
        Path root=Path.of("/workspace/bench152/recovery-selftest");
        Files.createDirectory(root);
        Path wal=root.resolve("fixture.wal");
        String world="world|20261220|dimension=0";
        var record=new PlacementRecord(new PlacementKey(world,20261220L,new ChunkPos(0,0),
            "HARNESS_FIXTURE","HARNESS_FIXTURE",0,64,0,0,0L),
            List.of(new BlockWrite(0,64,0,0,new byte[]{1,2,3})));
        Properties properties=new Properties();
        try(var journal=new PlacementJournal(wal)){
            long sequence=journal.appendPlacement(record);
            properties.setProperty("worldKey",world);
            for(int[] target:new int[][]{{0,0},{2,2},{-3,-3}}){
                ChunkPos position=new ChunkPos(target[0],target[1]);
                String digest=journal.placementDigestFor(position);
                journal.appendChunkApplied(world,position,digest);
                properties.setProperty("digest."+target[0]+"."+target[1],digest);
                properties.setProperty("ack."+target[0]+"."+target[1],"true");
            }
            var stats=journal.stats();
            for(var field:stats.getClass().getRecordComponents())
                properties.setProperty("stats."+field.getName(),String.valueOf(field.getAccessor().invoke(stats)));
            properties.setProperty("knownPlacementId",record.key().stableId());
            properties.setProperty("knownPlacementSequence",Long.toString(sequence));
            JournalCheckpoint.writeAtomically(root.resolve("known-placement.checkpoint"),
                new JournalCheckpoint.Snapshot(journal.lastSequence(),
                    List.of(new JournalEvent.PlacementCommitted(sequence,record))));
        }
        try(var output=Files.newOutputStream(root.resolve("journal-proof-before.properties"))){
            properties.store(output,"Synthetic four-event harness self-test only");
        }
        System.out.println("Synthetic journal fixture created (not a generated world)");
    }
}
