package org.powernukkitx.terra.delegate;

import org.powernukkitx.block.Block;
import org.powernukkitx.level.generator.object.BlockManager;
import java.util.List;

/** Fixture only: reuse the existing private root's list of queued block REFS after the root's
 * write set is frozen. No mutable snapshot is published and nested/legacy scopes are untouched. */
final class RootSnapshotReuse {
    static final boolean FAST=Boolean.getBoolean("pnxterra.fixture.rootSnapshotReuse");
    private static final ThreadLocal<Counters> LOCAL=ThreadLocal.withInitial(Counters::new);
    private static final class Counters {
        final long[] calls=new long[3], avoided=new long[3], rows=new long[3],
                avoidedRows=new long[3], shadow=new long[3], shadowRows=new long[3];
    }
    private RootSnapshotReuse() {}

    static List<Block> use(BlockManager manager,List<Block> frozen,int phase) {
        // Legacy no-ticket branch has no initial snapshot; preserve its original call.
        if(frozen==null)return manager.getBlocks();
        var c=LOCAL.get();
        long n=++c.calls[phase];
        final List<Block> result;
        if(!FAST) {
            result=manager.getBlocks();
        } else {
            result=frozen;
            // Each worker and call site gets a first and periodic actual native order/ref witness.
            if(n==1 || n%256==0) {
                List<Block> old=manager.getBlocks();
                assertSameOrder(frozen,old);
                c.shadow[phase]++;
                c.shadowRows[phase]+=old.size();
            } else {
                c.avoided[phase]++;
                c.avoidedRows[phase]+=frozen.size();
            }
        }
        c.rows[phase]+=result.size();
        if(n==1 || n%1024==0) {
            System.out.println("P121_ROOT_SNAPSHOT fast="+FAST+" thread="+Thread.currentThread().threadId()
                    +" phase="+phase+" n="+n+" rows="+c.rows[phase]
                    +" avoided="+c.avoided[phase]+" avoidedRows="+c.avoidedRows[phase]
                    +" shadow="+c.shadow[phase]+" shadowRows="+c.shadowRows[phase]);
        }
        return result;
    }

    /** Equality by reference, not block.equals(): the downstream code sees the exact original
     * block object and ordering, including when two blocks represent identical state. */
    static void assertSameOrder(List<?> frozen,List<?> actual) {
        if(frozen==actual || frozen.size()!=actual.size())
            throw new IllegalStateException("Root snapshot native shape disagreement");
        for(int i=0;i<frozen.size();i++)if(frozen.get(i)!=actual.get(i))
            throw new IllegalStateException("Root snapshot native reference/order disagreement at "+i);
    }
}
