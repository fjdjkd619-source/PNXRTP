package org.powernukkitx.level;
import it.unimi.dsi.fastutil.longs.*;
import org.powernukkitx.level.generator.ChunkGenerationState;
public class WindowContracts {
    static void must(boolean x){if(!x)throw new AssertionError("window contract");}
    public static void main(String[] args){
        int full=ChunkGenerationState.COMPLETE.getNativeId(),terrain=ChunkGenerationState.NEEDS_POPULATION.getNativeId();
        var sent=new LongOpenHashSet();var flight=new LongOpenHashSet();var loading=new Long2ObjectOpenHashMap<Object>();
        long tickOnly=Level.chunkHash(4,4),a=Level.chunkHash(5,0),near=Level.chunkHash(2,2),signed=Level.chunkHash(Integer.MIN_VALUE,0);
        must(ScopedPublisherWindow.ceiling(full,a,0,0,6,4,sent,flight,loading)==terrain);
        must(ScopedPublisherWindow.ceiling(full,tickOnly,0,0,6,4,sent,flight,loading)==full);
        // Compare with the actual released core's native anchor and projection policies.
        must(PlayerChunkManager.scopedViewCeiling(10,10,4,6)==terrain);
        must(PlayerChunkManager.scopedViewCeiling(7,0,4,6)==ChunkGenerationState.NEEDS_LIGHTING.getNativeId());
        must(PlayerChunkManager.scopedViewCeiling(6,6,4,6)==full);
        must(ScopedPublisherWindow.ceiling(full,near,0,0,6,4,sent,flight,loading)==full);
        must(ScopedPublisherWindow.ceiling(full,a,0,0,4,6,sent,flight,loading)==full);
        must(ScopedPublisherWindow.ceiling(terrain,a,0,0,6,4,sent,flight,loading)==terrain);
        flight.add(a);must(ScopedPublisherWindow.ceiling(full,a,0,0,6,4,sent,flight,loading)==full);flight.clear();
        sent.add(a);must(ScopedPublisherWindow.ceiling(full,a,0,0,6,4,sent,flight,loading)==full);sent.clear();
        loading.put(a,new Object());must(ScopedPublisherWindow.ceiling(full,a,0,0,6,4,sent,flight,loading)==full);loading.clear();
        must(!ScopedPublisherWindow.close(Integer.MIN_VALUE,0,Integer.MAX_VALUE,0));
        System.out.println("P121_WINDOW_CONTRACT_PASS [physical retention, near full, no role change on non-full/tick-only, active/sent full, signed distances]");
    }
}
