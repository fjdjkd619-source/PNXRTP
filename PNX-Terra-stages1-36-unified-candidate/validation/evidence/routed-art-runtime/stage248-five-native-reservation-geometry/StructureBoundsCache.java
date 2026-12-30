package org.powernukkitx.level.generator.object.structures.utils;

import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import com.google.common.base.Preconditions;
import org.powernukkitx.level.Level;

import java.util.List;
import java.util.function.Supplier;

/**
 * Cache deterministic piece geometry, not mutable structure starts. A cache miss
 * re-plans exactly the same origin; eviction never discards world state. Weight
 * includes both the list entry and its pieces, rather than counting a large city
 * as one equal to an empty plan. The cache is owned by a single generator.
 */
public final class StructureBoundsCache {
    // 32,768 weighted slots, 8 per origin plus 1 per box. At 377 boxes
    // per observed native trial plan this retains ~85 such plans; smaller
    // plans share the same total budget. Oversized individual plans are returned
    // intact, not truncated, and aren't retained by Caffeine's weight policy.
    static final int MAX_WEIGHT = 32768;
    private record Key(Class<?> type, long chunk) {}
    private final Cache<Key,List<BoundingBox>> bounds = Caffeine.newBuilder()
            .maximumWeight(MAX_WEIGHT)
            .weigher((Key key,List<BoundingBox> value) -> (int)Math.min(Integer.MAX_VALUE,8L+value.size()))
            .executor(Runnable::run)
            .build();

    /** Geometry consumers must not mutate contained BoundingBox objects. */
    public List<BoundingBox> getOrCreate(Class<?> type,int chunkX,int chunkZ,Supplier<List<BoundingBox>> factory) {
        Preconditions.checkNotNull(type);Preconditions.checkNotNull(factory);
        return bounds.get(new Key(type,Level.chunkHash(chunkX,chunkZ)),
                ignored->List.copyOf(Preconditions.checkNotNull(factory.get())));
    }

    long retainedWeightForTest(){
        bounds.cleanUp();
        return bounds.policy().eviction().orElseThrow().weightedSize().orElseThrow();
    }
    long retainedOriginsForTest(){bounds.cleanUp();return bounds.estimatedSize();}
}
