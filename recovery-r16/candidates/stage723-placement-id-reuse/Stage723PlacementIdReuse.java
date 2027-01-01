package org.powernukkitx.terra.crosschunk.journal;

import java.util.List;
import java.util.concurrent.atomic.AtomicLong;

/** Exact per-prepared-item identity reuse; no global memo, no new stored identity, no WAL or index change. */
final class Stage723PlacementIdReuse {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage723.placementIdReuse");
    private static final boolean WITNESS=Boolean.getBoolean("pnxterra.stage723.placementIdReuseWitness");
    private static final boolean SHADOW=Boolean.getBoolean("pnxterra.stage723.placementIdReuseShadow");
    private static final AtomicLong ORIGINAL=new AtomicLong(),REUSED=new AtomicLong(),FALLBACK=new AtomicLong(),SHADOW_CHECKED=new AtomicLong();
    private Stage723PlacementIdReuse(){}
    private static void witness(String kind,AtomicLong counter){
        if(!WITNESS)return;
        long n=counter.incrementAndGet();
        // One per exponentially growing count, including the first; no IDs,
        // coordinates, payload, per-placement logging or lock added.
        if(n>0&&(n&(n-1))==0)System.out.println("P121_STAGE723_ID_REUSE kind="+kind+" count="+n);
    }
    static String resolve(PlacementRecord record,List<JournalShardedIndex.Mutation> mutations){
        if(!ENABLED){String id=record.key().stableId();witness("original",ORIGINAL);return id;}
        if(!mutations.isEmpty()){
            JournalShardedIndex.Mutation first=mutations.getFirst();
            String key=first.key();
            if("placements".equals(first.family())&&!first.onlyIfAbsent()&&key.length()==64){
                // Pinned group constructs this immutable Mutation directly from
                // the original computed key, and List.copyOf preserves its order.
                if(SHADOW){
                    String original=record.key().stableId();
                    if(!original.equals(key))throw new IllegalStateException("Stage723 exact prepared placement identity mismatch");
                    witness("shadow",SHADOW_CHECKED);
                }
                witness("reused",REUSED);
                return key;
            }
        }
        String id=record.key().stableId();witness("fallback",FALLBACK);return id;
    }
}
