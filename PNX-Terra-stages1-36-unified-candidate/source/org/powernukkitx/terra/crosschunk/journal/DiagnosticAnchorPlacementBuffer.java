package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;

/** Bounded owner-thread anchor staging, explicitly selected by a diagnostic
 * fixture or receipt-bound new-world immutable policy. No chunk writes, durable ticket return or ACK.
 * The owning scheduler must keep its anchor session alive until the buffer drains. */
public final class DiagnosticAnchorPlacementBuffer implements AutoCloseable {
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
    DiagnosticAnchorPlacementBuffer(PlacementJournal journal,String world,ChunkPos anchor){this.journal=journal;this.world=world;this.anchor=anchor;}
    public void requireOwner(){if(Thread.currentThread()!=owner)throw new IllegalStateException("anchor buffer is owner-thread confined");}
    /** Only the explicitly marked stable-terrain smoke may select this diagnostic. */
    public static DiagnosticAnchorPlacementBuffer openFreshFixture(PlacementJournal journal,String world,ChunkPos anchor) throws IOException {
        if (!Boolean.getBoolean("pnxterra.testOnly.groupedAnchorPlacement")
                || !Boolean.getBoolean("pnxterra.testOnly.stableAnchorTerrain")
                || !Boolean.getBoolean("pnx.terra.smoke.generate-neighbors")
                || !Boolean.getBoolean("pnxterra.journal.heap.testOnlyAllowHeapOnly")
                || Boolean.getBoolean("pnxterra.testOnly.exactR16WriteReach")
                || Boolean.getBoolean("pnxterra.testOnly.privateHospiceWriteReach")
                || Boolean.getBoolean("pnxterra.testOnly.levelDbDerivedFixture"))
            throw new IllegalStateException("Grouped anchor placement requires explicit full-reach stable diagnostic");
        Path root=Path.of(".").toRealPath();
        Path marker=root.resolve(".pnxterra-fresh-world-diagnostic");
        if (!Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS) || Files.size(marker)>8192
                || !Files.readString(marker).equals("pnxterra-fresh-test-v1\n"+root+"\n"))
            throw new IllegalStateException("Refusing grouped anchor placement outside disposable fixture");
        return new DiagnosticAnchorPlacementBuffer(journal,world,anchor);
    }
    /** Ordinary entry, independent of all diagnostic JVM properties and markers.
     * The journal has already validated its exact versioned receipt. */
    public static DiagnosticAnchorPlacementBuffer openBoundImmutable(PlacementJournal journal,String world,ChunkPos anchor)throws IOException{
        journal.requireNewWorldImmutableGrouping(world);
        return new DiagnosticAnchorPlacementBuffer(journal,world,anchor);
    }
    public void requireAccepting(){open();}
    private void open(){requireOwner();if(ready||failed||closed)throw new IllegalStateException("anchor buffer cannot accept work");}
    /** This is explicitly staging, never a durable placement-ticket return. */
    public void stage(PlacementRecord record)throws IOException {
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
    public void finish()throws IOException{
        open();try{drain();ready=true;}catch(IOException|RuntimeException|Error failure){failed=true;discard();throw failure;}
    }
    public void requireReadyForChunkApply(){requireOwner();if(!ready||failed||closed||!pending.isEmpty())throw new IllegalStateException("anchor WAL stage not durable");}
    private void discard(){for(var h:pending)h.lease.close();pending.clear();weight=0;}
    @Override public void close(){requireOwner();discard();closed=true;}
}
