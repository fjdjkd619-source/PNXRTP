package org.powernukkitx.terra.crosschunk.journal;

import java.nio.channels.FileChannel;
import java.nio.channels.FileLock;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.atomic.AtomicReferenceArray;

/** Stage621: optional positive-only cache of actually newly committed active-tail
 * AnchorCompleted receipts. One fixed-size table per journal lifetime. Entries
 * intentionally cannot represent a missing receipt or any mutable chunk ACK.
 * Only journal owner calls activate/prepare/publish, after ordinary guards.
 * Current Generation is published with release/acquire; token never reused. */
final class AnchorCompletionReceiptCache {
    static final int CAPACITY=4096;
    record Generation(long token,String world,FileChannel channel,FileLock lease) {
        boolean open(){return channel.isOpen() && lease.isValid();}
    }
    record Entry(long token,int x,int z,long sequence){}
    private final AtomicReferenceArray<Entry> table=new AtomicReferenceArray<>(CAPACITY);
    private volatile Generation current;
    // Activation is under PlacementJournal.lock, or before publishing the new journal.
    private long nextToken;
    void activate(String world,FileChannel channel,FileLock lease) {
        nextToken=Math.incrementExact(nextToken);
        current=new Generation(nextToken,world,channel,lease);
    }
    void retire(){current=null;}
    Generation current(){return current;}
    static int slot(int x,int z) {
        int h=x*0x9e3779b9 ^ Integer.rotateLeft(z*0x85ebca6b,16);
        return (h^(h>>>16)) & (CAPACITY-1);
    }
    Entry prepare(String world,ChunkPos pos,long sequence) {
        Generation g=current;
        return g!=null && g.world().equals(world) && sequence>0
                ? new Entry(g.token(),pos.x(),pos.z(),sequence) : null;
    }
    void publish(Entry e) {
        Generation g=current;
        if(e!=null && g!=null && e.token()==g.token()) table.set(slot(e.x(),e.z()),e);
    }
    Entry exact(Generation g,String world,ChunkPos pos) {
        if(g==null || world==null || pos==null || !g.world().equals(world))return null;
        Entry e=table.get(slot(pos.x(),pos.z()));
        return e!=null && e.token()==g.token() && e.x()==pos.x() && e.z()==pos.z() && e.sequence()>0 ? e : null;
    }

    static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.anchorReceiptTrace");
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.anchorReceiptMemo");
    private static final ThreadLocal<Trace> TRACES=ThreadLocal.withInitial(Trace::new);
    static Trace trace(){return TRACE?TRACES.get():null;}
    static void marker(String line){System.out.writeBytes((line+"\n").getBytes(StandardCharsets.UTF_8));}
    static final class Trace {
        long count,bypass,locked,positive,shadow,lockWaitNs,queryNs,eligible;
        boolean shadowHit(){return ++eligible==1 || eligible%128==0;}
        void record(long start,long wait,boolean skipped,boolean yes,boolean checked){
            count++; if(skipped)bypass++;else locked++;if(yes)positive++;if(checked)shadow++;
            lockWaitNs+=wait;queryNs+=System.nanoTime()-start;
            if(count<=8 || count%256==0 || skipped&&bypass==1 || checked&&shadow==1)
                marker("P121_ANCHOR_RECEIPT_SAMPLE n="+count+" enabled="+ENABLED+" bypass="+bypass+
                        " locked="+locked+" positive="+positive+" shadow="+shadow+" waitNs="+lockWaitNs+
                        " queryNs="+queryNs+" thread="+Thread.currentThread().getName());
        }
    }
}
