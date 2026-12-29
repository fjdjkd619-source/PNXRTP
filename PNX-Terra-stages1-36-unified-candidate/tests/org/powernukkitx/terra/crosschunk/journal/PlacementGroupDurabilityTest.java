package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Scoped test-only same-anchor append group; not the production placement ticket API. */
public final class PlacementGroupDurabilityTest {
    private static final String WORLD="group-test";
    private static final ChunkPos ANCHOR=new ChunkPos(-1,2),TARGET=new ChunkPos(0,2);
    public static void main(String[] args)throws Exception {
        Path dir=Files.createTempDirectory("placement-group-contract");
        Path ordinary=dir.resolve("ordinary.wal"),grouped=dir.resolve("grouped.wal");
        var records=List.of(record(0,null,1),record(1,null,2),record(2,UUID.fromString("12345678-0000-5000-8000-123456789abc"),3));
        List<JournalEvent> expected;
        String digest;
        try(PlacementJournal reference=new PlacementJournal(ordinary)) {
            require(reference.appendAnchorStarted(WORLD,ANCHOR)==1,"start");
            for(int i=0;i<records.size();i++)require(reference.appendPlacement(records.get(i))==i+2L,"reference sequence");
            require(reference.appendAnchorCompleted(WORLD,ANCHOR)==5,"complete");
            digest=reference.placementDigestFor(TARGET);
            require(reference.appendChunkApplied(WORLD,TARGET,digest)==6,"ACK");
            expected=reference.events();
        }
        try(PlacementJournal candidate=new PlacementJournal(grouped)) {
            candidate.appendAnchorStarted(WORLD,ANCHOR);
            require(candidate.appendPlacementGroupForTest(List.of(records.get(0),records.get(1),records.get(0),records.get(2))).equals(List.of(2L,3L,2L,4L)),"group sequence and duplicate");
            require(candidate.appendPlacementGroupForTest(records).equals(List.of(2L,3L,4L)),"already durable duplicates");
            require(candidate.appendAnchorCompleted(WORLD,ANCHOR)==5,"complete");
            require(candidate.placementDigestFor(TARGET).equals(digest),"target digest");
            require(candidate.appendChunkApplied(WORLD,TARGET,digest)==6,"ACK");
            require(candidate.events().equals(expected),"live exact event sequence");
            require(candidate.placementsFor(TARGET).containsAll(records),"live target links");
            require(Arrays.equals(Files.readAllBytes(ordinary),Files.readAllBytes(grouped)),"actual authoritative bytes differ");
        }
        try(PlacementJournal candidate=new PlacementJournal(grouped)) {
            require(candidate.events().equals(expected),"reopen");
            require(candidate.isChunkApplied(WORLD,TARGET,digest),"recovered ACK");
            require(candidate.placementsFor(TARGET).containsAll(records),"recovered targets");
        }
        Path refused=dir.resolve("refused.wal");
        try(PlacementJournal candidate=new PlacementJournal(refused)) {
            expectIo(()->candidate.appendPlacementGroupForTest(List.of(record(0,null,1),record(0,null,2))));
            UUID owner=UUID.fromString("87654321-0000-5000-8000-123456789abc");
            expectIo(()->candidate.appendPlacementGroupForTest(List.of(record(1,owner,1),record(2,owner,2))));
            expectGroupPlanLimit(()->candidate.appendPlacementGroupForTest(Collections.nCopies(33,records.getFirst())));
            var key=new PlacementKey(WORLD,77,ANCHOR,"group","oversized",-1,70,32,0,9);
            byte[] max=new byte[65536];var large=new ArrayList<BlockWrite>();
            for(int i=0;i<129;i++)large.add(new BlockWrite(-1,70+i,32,0,max));
            expectGroupPlanLimit(()->candidate.appendPlacementGroupForTest(List.of(new PlacementRecord(key,large))));
            var h=PlacementJournal.class.getDeclaredField("history");h.setAccessible(true);
            var history=(JournalEventSpool)h.get(candidate);
            var eventsField=JournalEventSpool.class.getDeclaredField("eventCount");eventsField.setAccessible(true);
            var eventCap=JournalEventSpool.class.getDeclaredField("MAX_EVENTS");eventCap.setAccessible(true);
            eventsField.setInt(history,eventCap.getInt(null)-1);
            expectIo(()->candidate.appendPlacementGroupForTest(records)); // individual frame fits, whole group does not
            eventsField.setInt(history,0);
            var bytesField=JournalEventSpool.class.getDeclaredField("bytesWritten");bytesField.setAccessible(true);
            var byteCap=JournalEventSpool.class.getDeclaredField("MAX_SPOOL_BYTES");byteCap.setAccessible(true);
            bytesField.setLong(history,byteCap.getLong(null)-32);
            expectIo(()->candidate.appendPlacementGroupForTest(records));
            bytesField.setLong(history,0);
            var unrelated=new PlacementRecord(new PlacementKey(WORLD,77,TARGET,"group","other",0,70,32,0,1),
                    List.of(new BlockWrite(0,70,32,0,new byte[]{1})));
            boolean wrongAnchor=false;
            try{candidate.appendPlacementGroupForTest(List.of(records.getFirst(),unrelated));}
            catch(IllegalArgumentException expectedFailure){wrongAnchor=true;}
            require(wrongAnchor,"mixed anchor group accepted");
            require(candidate.lastSequence()==0&&Files.size(refused)==0,"rejected group consumed sequence or wrote WAL");
            require(candidate.appendPlacementGroupForTest(records).equals(List.of(1L,2L,3L)),"rejection poisoned healthy journal");
        }
        // Actual post-force scratch failure: the complete authoritative group survives.
        Path fault=dir.resolve("fault.wal");byte[] faultBytes;
        try(PlacementJournal candidate=new PlacementJournal(fault)) {
            var field=PlacementJournal.class.getDeclaredField("history");field.setAccessible(true);
            var history=(JournalEventSpool)field.get(candidate);
            var outputField=JournalEventSpool.class.getDeclaredField("output");outputField.setAccessible(true);
            var original=(DataOutputStream)outputField.get(history);
            outputField.set(history,new DataOutputStream(new FilterOutputStream(original){
                @Override public void write(int a)throws IOException{throw new IOException("injected group spool fault");}
                @Override public void write(byte[] a,int o,int l)throws IOException{throw new IOException("injected group spool fault");}
            }));
            expectIo(()->candidate.appendPlacementGroupForTest(records));
            boolean poisoned=false;try{candidate.lastSequence();}catch(IllegalStateException expectedFailure){poisoned=true;}
            require(poisoned,"post-force group fault exposed stale sequence");
            faultBytes=Files.readAllBytes(fault);require(faultBytes.length>0,"group not durable");
        }
        try(PlacementJournal candidate=new PlacementJournal(fault)){
            require(candidate.lastSequence()==3,"all group frames recovered");
            require(candidate.placementsFor(TARGET).containsAll(records),"all group targets recovered");
            require(Arrays.equals(faultBytes,Files.readAllBytes(fault)),"recovery modified intact group WAL");
            require(candidate.appendPlacementGroupForTest(records).equals(List.of(1L,2L,3L)),"retry duplicated group");
        }
        System.out.println("PLACEMENT_GROUP_DURABILITY_PASS exactWal=1 duplicate=2 rejection=7 postForceRecovery=3");
    }
    private static PlacementRecord record(int ordinal,UUID owner,int payload) {
        PlacementKey key=new PlacementKey(WORLD,77,ANCHOR,"group","root",-1,70,32,0,ordinal);
        var writes=List.of(new BlockWrite(-1,70+ordinal,32,0,new byte[]{(byte)payload}),
                new BlockWrite(0,70+ordinal,32,1,new byte[]{(byte)(payload+1)}));
        var entities=owner==null?List.<EntitySpawnIntent>of():List.of(new EntitySpawnIntent(owner,"minecraft:villager",0,70,32,0,0,new byte[0]));
        return new PlacementRecord(key,writes,List.of(),List.of(),entities);
    }
    @FunctionalInterface interface Operation {void run()throws IOException;}
    private static void expectGroupPlanLimit(Operation a)throws IOException{
        try{a.run();}catch(PlacementJournal.GroupPlanLimitException expected){return;}throw new AssertionError("expected pre-force group-local marker");
    }
    private static void expectIo(Operation a)throws IOException{
        try{a.run();}catch(PlacementJournal.GroupPlanLimitException wrong){throw new AssertionError("nonlocal failure misclassified",wrong);}catch(IOException expected){return;}throw new AssertionError("expected IOException");
    }
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
