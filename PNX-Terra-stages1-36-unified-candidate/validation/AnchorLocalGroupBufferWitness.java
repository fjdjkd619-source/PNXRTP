package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** A staged-only lifecycle model using the actual candidate journal. No Terra/PNX
 * world is touched. Candidate future caller must keep these writes anchor-local. */
public final class AnchorLocalGroupBufferWitness {
    static final class Buffer implements AutoCloseable {
        private static final long CAP=8L*1024L*1024L;
        private record Held(PlacementRecord record,long weight,JournalHeapBudget.Lease lease){}
        private final PlacementJournal journal;
        private final String world;
        private final ChunkPos anchor;
        private final Thread owner=Thread.currentThread();
        private final List<Held> pending=new ArrayList<>();
        private long weight;
        private long lastOrdinal=-1;
        private boolean ready,failed,closed;
        Buffer(PlacementJournal journal,String world,ChunkPos anchor){this.journal=journal;this.world=world;this.anchor=anchor;}
        private void owner(){if(Thread.currentThread()!=owner)throw new IllegalStateException("anchor buffer is owner-thread confined");}
        private void open(){owner();if(ready||failed||closed)throw new IllegalStateException("anchor buffer cannot accept work");}
        /** This is explicitly staging, never a durable placement-ticket return. */
        void stage(PlacementRecord record)throws IOException {
            open();
            if(!world.equals(record.key().worldKey())||!anchor.equals(record.key().anchor())||record.key().placementOrdinal()<=lastOrdinal)
                throw new IllegalArgumentException("wrong anchor or non-increasing ordinal");
            try {
                long n=retainedWeight(record);
                if(pending.size()==32||n>CAP-weight)drain();
                if(n>CAP)journal.appendPlacement(record); // oversized singleton, original safe API
                else {
                    var lease=JournalHeapBudget.reserve(n);
                    try{pending.add(new Held(record,n,lease));}
                    catch(RuntimeException|Error failure){lease.close();throw failure;}
                    weight+=n;
                }
                lastOrdinal=record.key().placementOrdinal();
            } catch(IOException|RuntimeException|Error failure){failed=true;discard();throw failure;}
        }
        private long retainedWeight(PlacementRecord record)throws IOException{
            var temporary=JournalHeapBudget.reserve(2L*1024L*1024L);
            try {
                class Counter extends OutputStream {
                    long count;
                    @Override public void write(int a){count=Math.addExact(count,1);}
                    @Override public void write(byte[] a,int o,int l){count=Math.addExact(count,l);}
                }
                var count=new Counter();
                try(var out=new DataOutputStream(count)){JournalCheckpoint.writeEvent(out,new JournalEvent.PlacementCommitted(1,record));}
                return Math.addExact(JournalHeapBudget.estimateWeight(count.count,3L,65536L),
                        96L*(record.writes().size()+(long)record.blockEntities().size()+record.physics().size()+record.entitySpawns().size()));
            } finally {temporary.close();}
        }
        private void drain()throws IOException {
            if(pending.isEmpty())return;
            var records=pending.stream().map(Held::record).toList();
            publish(records);
            discard();
        }
        private void publish(List<PlacementRecord> records)throws IOException {
            try {
                if(journal.appendPlacementGroupForTest(records).size()!=records.size())throw new IOException("incomplete group result");
            } catch(PlacementJournal.GroupPlanLimitException safelyUnwritten) {
                // Only this explicit local pre-force limit permits splitting. Never
                // retry a generic journal quota, post-force or uncertain I/O failure.
                if(records.size()==1){journal.appendPlacement(records.getFirst());return;}
                int middle=records.size()/2;
                publish(records.subList(0,middle));publish(records.subList(middle,records.size()));
            }
        }
        void finish()throws IOException{
            open();try{drain();ready=true;}catch(IOException|RuntimeException|Error failure){failed=true;discard();throw failure;}
        }
        void requireReadyForChunkApply(){owner();if(!ready||failed||closed||!pending.isEmpty())throw new IllegalStateException("anchor WAL stage not durable");}
        private void discard(){for(var h:pending)h.lease.close();pending.clear();weight=0;}
        @Override public void close(){owner();discard();closed=true;}
    }
    public static void main(String[] args)throws Exception {
        Path dir=Files.createTempDirectory("anchor-stage-buffer");
        ChunkPos anchor=new ChunkPos(0,0);
        Path wal=dir.resolve("staged.wal");
        try(PlacementJournal journal=new PlacementJournal(wal)){
            journal.appendAnchorStarted("world",anchor);
            try(Buffer buffer=new Buffer(journal,"world",anchor)){
                for(int i=0;i<32;i++)buffer.stage(record(i));
                require(journal.lastSequence()==1,"staged records became externally visible");
                refuse(buffer::requireReadyForChunkApply);
                buffer.stage(record(32)); // count-bound intermediate flush
                require(journal.lastSequence()==33,"32 record bounded flush");
                refuse(buffer::requireReadyForChunkApply);
                for(int i=33;i<40;i++)buffer.stage(record(i));
                require(journal.lastSequence()==33,"last group visible prematurely");
                buffer.finish();buffer.requireReadyForChunkApply();
                require(journal.lastSequence()==41,"finish did not drain");
                journal.appendAnchorCompleted("world",anchor);
                require(journal.lastSequence()==42,"completion order");
            }
        }
        try(PlacementJournal journal=new PlacementJournal(wal)){
            require(journal.isAnchorCompleted("world",anchor)&&journal.lastSequence()==42,"complete reopen");
            require(journal.placementsFor(anchor).size()==40,"all root placements recovered");
        }
        Path abandoned=dir.resolve("abandoned.wal");
        try(PlacementJournal journal=new PlacementJournal(abandoned)){
            journal.appendAnchorStarted("world",anchor);
            Buffer buffer=new Buffer(journal,"world",anchor);
            buffer.stage(record(0));
            var other=new java.util.concurrent.FutureTask<Void>(()->{refuse(buffer::requireReadyForChunkApply);return null;});
            new Thread(other).start();other.get(5,java.util.concurrent.TimeUnit.SECONDS);
            buffer.close();
            require(journal.lastSequence()==1,"abort published buffered roots");
            refuse(buffer::requireReadyForChunkApply);
        }
        try(PlacementJournal journal=new PlacementJournal(abandoned)){
            require(!journal.isAnchorCompleted("world",anchor)&&journal.lastSequence()==1,"abort became complete");
        }
        Path prefix=dir.resolve("partial-prefix.wal");
        try(PlacementJournal journal=new PlacementJournal(prefix)){
            journal.appendAnchorStarted("world",anchor);
            try(Buffer buffer=new Buffer(journal,"world",anchor)){
                for(int i=0;i<33;i++)buffer.stage(record(i));
                require(journal.lastSequence()==33,"intermediate durable prefix");
                refuse(buffer::requireReadyForChunkApply);
            }
            require(journal.lastSequence()==33&&!journal.isAnchorCompleted("world",anchor),"abort lost durable prefix or completed");
        }
        try(PlacementJournal journal=new PlacementJournal(prefix)){
            try(Buffer buffer=new Buffer(journal,"world",anchor)){
                for(int i=0;i<40;i++)buffer.stage(record(i));
                buffer.finish();buffer.requireReadyForChunkApply();
                require(journal.lastSequence()==41,"retry duplicated durable prefix");
                journal.appendAnchorCompleted("world",anchor);
            }
            require(journal.placementsFor(anchor).size()==40&&journal.lastSequence()==42,"partial retry exact");
        }
        Path fault=dir.resolve("stage-fault.wal");
        try(PlacementJournal journal=new PlacementJournal(fault)){
            journal.appendAnchorStarted("world",anchor);
            try(Buffer buffer=new Buffer(journal,"world",anchor)){
                buffer.stage(record(0));buffer.stage(record(1));
                var field=PlacementJournal.class.getDeclaredField("history");field.setAccessible(true);
                var history=(JournalEventSpool)field.get(journal);
                var outputField=JournalEventSpool.class.getDeclaredField("output");outputField.setAccessible(true);
                var original=(DataOutputStream)outputField.get(history);
                outputField.set(history,new DataOutputStream(new FilterOutputStream(original){
                    @Override public void write(int a)throws IOException{throw new IOException("injected stage drain failure");}
                    @Override public void write(byte[] a,int o,int l)throws IOException{throw new IOException("injected stage drain failure");}
                }));
                try{buffer.finish();throw new AssertionError("drain fault hidden");}catch(IOException expected){}
                refuse(buffer::requireReadyForChunkApply);
            }
        }
        try(PlacementJournal journal=new PlacementJournal(fault)){
            require(journal.lastSequence()==3&&!journal.isAnchorCompleted("world",anchor),"fault completed anchor");
            require(journal.placementsFor(anchor).size()==2,"drain failure did not recover durable group");
        }
        System.out.println("ANCHOR_LOCAL_BUFFER_PASS stagedBeforeForce=32 intermediateForce=32 finalDrain=8 complete=1 abandoned=1 prefixRetry=1 postForceFault=1; diagnostic only");
    }
    private static PlacementRecord record(int i){
        var key=new PlacementKey("world",44,new ChunkPos(0,0),"test","group",0,70,0,0,i);
        return new PlacementRecord(key,List.of(new BlockWrite(0,70+i,0,0,new byte[]{1})));
    }
    private static void refuse(Runnable action){try{action.run();}catch(IllegalStateException expected){return;}throw new AssertionError("required refusal");}
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
