package org.powernukkitx.level.generator.object.structures.utils;

import org.powernukkitx.level.Level;
import com.google.common.base.Preconditions;
import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;

import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;

/**
 * Caches deterministic structure starts for the lifetime of a generator.
 *
 * @author Curse
 */
public final class StructureStartCache {

    private final ConcurrentHashMap<Class<? extends StructureStart>, ConcurrentHashMap<Long, StructureStart>> starts = new ConcurrentHashMap<>();

    /** Generator-owned bounded cache for starts whose target post-processing
     * is explicitly stateless. Never use for legacy or mutable actor-start flags. */
    static final int MAX_STATELESS_WEIGHT=32768;
    private record StatelessKey(Class<?> type,long chunk){}
    private final Cache<StatelessKey,StructureStart> stateless=Caffeine.newBuilder()
            .maximumWeight(MAX_STATELESS_WEIGHT)
            .weigher((StatelessKey key,StructureStart start)->(int)Math.min(Integer.MAX_VALUE,8L+start.getPieces().size()))
            .executor(Runnable::run).build();

    public <T extends StructureStart> T getOrCreateStateless(Class<T> type,int chunkX,int chunkZ,Supplier<T> factory){
        Preconditions.checkNotNull(type);Preconditions.checkNotNull(factory);
        return type.cast(stateless.get(new StatelessKey(type,Level.chunkHash(chunkX,chunkZ)),
                ignored->Preconditions.checkNotNull(factory.get())));
    }

    long statelessRetainedWeightForTest(){
        stateless.cleanUp();return stateless.policy().eviction().orElseThrow().weightedSize().orElseThrow();
    }
    long statelessRetainedOriginsForTest(){stateless.cleanUp();return stateless.estimatedSize();}

    /**
     * Returns the structure start for an origin chunk, creating and caching it when absent.
     */
    public <T extends StructureStart> T getOrCreate(Class<T> type, int chunkX, int chunkZ, Supplier<T> factory) {
        Preconditions.checkNotNull(type);
        Preconditions.checkNotNull(factory);

        ConcurrentHashMap<Long, StructureStart> byChunk = this.starts.computeIfAbsent(type, ignored -> new ConcurrentHashMap<>());
        StructureStart start = byChunk.computeIfAbsent(
                Level.chunkHash(chunkX, chunkZ),
                ignored -> Preconditions.checkNotNull(factory.get())
        );
        return type.cast(start);
    }
}
