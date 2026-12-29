package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** A staged-only lifecycle model using the actual candidate journal. No Terra/PNX
 * world is touched. Candidate future caller must keep these writes anchor-local. */
public final class AnchorLocalGroupBufferWitness {
    public static void main(String[] args)throws Exception {
        Path dir=Files.createTempDirectory("anchor-stage-buffer");
        ChunkPos anchor=new ChunkPos(0,0);
        Path wal=dir.resolve("staged.wal");
        try(PlacementJournal journal=new PlacementJournal(wal)){
            journal.appendAnchorStarted("world",anchor);
            try(DiagnosticAnchorPlacementBuffer buffer=new DiagnosticAnchorPlacementBuffer(journal,"world",anchor)){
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
            DiagnosticAnchorPlacementBuffer buffer=new DiagnosticAnchorPlacementBuffer(journal,"world",anchor);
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
            try(DiagnosticAnchorPlacementBuffer buffer=new DiagnosticAnchorPlacementBuffer(journal,"world",anchor)){
                for(int i=0;i<33;i++)buffer.stage(record(i));
                require(journal.lastSequence()==33,"intermediate durable prefix");
                refuse(buffer::requireReadyForChunkApply);
            }
            require(journal.lastSequence()==33&&!journal.isAnchorCompleted("world",anchor),"abort lost durable prefix or completed");
        }
        try(PlacementJournal journal=new PlacementJournal(prefix)){
            try(DiagnosticAnchorPlacementBuffer buffer=new DiagnosticAnchorPlacementBuffer(journal,"world",anchor)){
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
            try(DiagnosticAnchorPlacementBuffer buffer=new DiagnosticAnchorPlacementBuffer(journal,"world",anchor)){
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
