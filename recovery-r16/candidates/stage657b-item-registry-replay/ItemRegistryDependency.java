package org.powernukkitx;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;

/** Fixture-only correction of the missing native BLOCK dependency for ITEM. */
public final class ItemRegistryDependency {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.itemRegistryDependency");
    private ItemRegistryDependency() {}

    static CompletableFuture<Void> gate(CompletableFuture<?>[] original, CompletableFuture<?> block, boolean enabled){
        if(original.length!=2 || block==null || original[0]==null || original[1]==null)
            throw new IllegalStateException("unexpected exact native ITEM dependency shape");
        return enabled ? CompletableFuture.allOf(block,original[0],original[1]) : CompletableFuture.allOf(original);
    }

    public static CompletableFuture<Void> gate(CompletableFuture<?>[] original, CompletableFuture<?> block){
        var result=gate(original,block,ENABLED);
        System.out.println("P121_REGISTRY_ITEM_GATE enabled="+ENABLED+" prerequisites="+(ENABLED?3:2));
        return result;
    }

    static CompletableFuture<Void> continuation(CompletableFuture<?> gate, Runnable item, Executor pool,
            CompletableFuture<?> block, boolean enabled, boolean trace){
        return gate.thenRunAsync(()->{
            boolean done=block.isDone(), failed=block.isCompletedExceptionally();
            if(trace) System.out.println("P121_REGISTRY_ITEM_ENTRY enabled="+enabled+" blockDone="+done+" blockFailed="+failed);
            if(enabled && (!done || failed)) throw new IllegalStateException("ITEM entered before successful BLOCK completion");
            item.run(); // same native runnable; no exception suppression
            if(trace) System.out.println("P121_REGISTRY_ITEM_RESULT enabled="+enabled+" success=true");
        },pool);
    }

    public static CompletableFuture<Void> continuation(CompletableFuture<?> gate, Runnable item, Executor pool,
            CompletableFuture<?> block){
        return continuation(gate,item,pool,block,ENABLED,true);
    }
}
