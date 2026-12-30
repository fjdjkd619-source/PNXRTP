package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Native V5 candidate scope: actual group API, repeated target mutations, ownership,
 * cold recovery and both post-WAL/native-sync failure boundaries. No game world. */
public final class GroupedNativeJournalWitness {
    static final String WORLD="v5-world";
    static final ChunkPos ANCHOR=new ChunkPos(-1,0), TARGET=new ChunkPos(0,0);
    static final String PROPERTY="pnxterra.testOnly.groupedNativeDerivedFixture";
    static final List<String> FAMILIES=List.of("placements","entity-owners","target-pages","target-directory","started-anchors","completed-anchors","applied-chunks");
    public static void main(String[] args)throws Exception {
        Path root=Files.createTempDirectory("v5-native");
        Path dir=Files.createDirectories(root.resolve("plugins/PNX-Terra/journal"));
        Files.writeString(root.resolve(".pnxterra-grouped-native-derived-fixture"),"pnxterra-grouped-native-derived-v1\n"+root.toRealPath()+"\n");
        Path ordinary=dir.resolve("ordinary.wal"),grouped=dir.resolve("grouped.wal");
        var records=new ArrayList<PlacementRecord>();
        for(int i=0;i<64;i++)records.add(record(i));
        Map<String,String> expected;String digest;
        try(var journal=new PlacementJournal(ordinary)) {
            journal.appendAnchorStarted(WORLD,ANCHOR);
            for(var record:records)journal.appendPlacement(record);
            journal.appendAnchorCompleted(WORLD,ANCHOR);
            digest=journal.placementDigestFor(TARGET);
            journal.appendChunkApplied(WORLD,TARGET,digest);
            expected=rows(journal);
        }
        System.setProperty(PROPERTY,"true");
        try(var journal=new PlacementJournal(grouped)) {
            journal.appendAnchorStarted(WORLD,ANCHOR);
            for(int i=0;i<records.size();i+=32) {
                var part=records.subList(i,i+32);
                require(journal.appendPlacementGroupForTest(part).size()==32,"group sequences");
            }
            require(journal.appendPlacementGroupForTest(List.of(records.getFirst())).equals(List.of(2L)),"idempotence");
            journal.appendAnchorCompleted(WORLD,ANCHOR);
            require(journal.placementDigestFor(TARGET).equals(digest),"live digest");
            journal.appendChunkApplied(WORLD,TARGET,digest);
            require(rows(journal).equals(expected),"live all-family native rows");
        }
        require(Files.mismatch(ordinary,grouped)==-1,"authoritative WAL parity");
        try(var journal=new PlacementJournal(grouped)) {
            require(rows(journal).equals(expected),"recovered all-family native rows");
            require(journal.isChunkApplied(WORLD,TARGET,digest)&&journal.placementDigestFor(TARGET).equals(digest),"cold digest and ACK");
        }
        for(var boundary:List.of("before","after")){
            var fault=dir.resolve(boundary+".wal");
            try(var journal=new PlacementJournal(fault)){
                journal.appendAnchorStarted(WORLD,ANCHOR);
                System.setProperty("pnxterra.testOnly.fixtureBatchFailure",boundary);
                try{journal.appendPlacementGroupForTest(records.subList(0,32));throw new AssertionError("fault hidden");}
                catch(IOException expectedFault){require(expectedFault.getMessage().contains("injected fixture failure"),"wrong fault");}
                finally{System.clearProperty("pnxterra.testOnly.fixtureBatchFailure");}
                require(journal.requiresMaintenance(),"post-WAL native uncertainty was not latched");
                try{journal.lastSequence();throw new AssertionError("poisoned sequence returned");}
                catch(IllegalStateException expectedFailure){}
            }
            var hash=Files.readAllBytes(fault);
            try(var journal=new PlacementJournal(fault)){
                require(journal.lastSequence()==33 && journal.placementsFor(TARGET).size()==32,"all 32 forced roots recovered");
                require(!journal.isAnchorCompleted(WORLD,ANCHOR),"fault produced complete anchor");
                require(journal.appendPlacementGroupForTest(records.subList(0,32)).size()==32 && journal.lastSequence()==33,"recovery retry exact");
            }
            require(Arrays.equals(hash,Files.readAllBytes(fault)),"fault WAL changed during recovery/retry");
        }
        System.out.println("GROUPED_NATIVE_JOURNAL_PASS exactNativeRows="+expected.size()+" groupedRoots=64 faultBoundaries=2 eachRecovered=32");
    }
    static Map<String,String> rows(PlacementJournal journal)throws Exception {
        var field=PlacementJournal.class.getDeclaredField("placementStore");field.setAccessible(true);
        var index=(JournalShardedIndex)field.get(journal);
        Map<String,String> values=new TreeMap<>();
        for(var family:FAMILIES)index.forEach(family,(key,value)->{
            if(values.put(family+"\0"+key,HexFormat.of().formatHex(value))!=null)throw new IOException("duplicate native key");
        });
        return values;
    }
    static PlacementRecord record(int i) {
        var key=new PlacementKey(WORLD,77,ANCHOR,"group","root",-1,70,0,0,i);
        var writes=List.of(new BlockWrite(-1,70+i,0,0,new byte[]{1}),new BlockWrite(0,70+i,0,0,new byte[]{2}));
        var intents=i%11==0?List.of(new EntitySpawnIntent(new UUID(0,i+1),"minecraft:villager",0,70+i,0,0,0,new byte[0])):List.<EntitySpawnIntent>of();
        return new PlacementRecord(key,writes,List.of(),List.of(),intents);
    }
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
