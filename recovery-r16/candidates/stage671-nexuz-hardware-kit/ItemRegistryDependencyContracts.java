package org.powernukkitx;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;
public final class ItemRegistryDependencyContracts {
    public static void main(String[] args) {
        for(int i=0;i<1000;i++) for(boolean enabled:new boolean[]{false,true}){
            CompletableFuture<Void> block=new CompletableFuture<>(),potion=new CompletableFuture<>(),effect=new CompletableFuture<>();
            AtomicInteger runs=new AtomicInteger();
            var gate=ItemRegistryDependency.gate(new CompletableFuture<?>[]{potion,effect},block,enabled);
            var done=ItemRegistryDependency.continuation(gate,()->{
                if(enabled && !block.isDone())throw new AssertionError("early native dependency");
                runs.incrementAndGet();
            },Runnable::run,block,enabled,false);
            if(i%2==0){potion.complete(null);effect.complete(null);}else{effect.complete(null);potion.complete(null);}
            if(enabled ? done.isDone() || runs.get()!=0 : !done.isDone() || runs.get()!=1)
                throw new AssertionError("gate ordering");
            block.complete(null);
            done.join();if(runs.get()!=1)throw new AssertionError("duplicate or missing item init");
        }
        for(int failed=0;failed<3;failed++){
            CompletableFuture<Void> block=new CompletableFuture<>(),potion=new CompletableFuture<>(),effect=new CompletableFuture<>();
            AtomicInteger runs=new AtomicInteger();
            var gate=ItemRegistryDependency.gate(new CompletableFuture<?>[]{potion,effect},block,true);
            var done=ItemRegistryDependency.continuation(gate,runs::incrementAndGet,Runnable::run,block,true,false);
            CompletableFuture<?>[] futures={block,potion,effect};
            for(int j=0;j<3;j++)if(j==failed) futures[j].completeExceptionally(new IllegalStateException("native prerequisite failed"));else futures[j].complete(null);
            if(!done.isCompletedExceptionally()||runs.get()!=0)throw new AssertionError("failed prerequisite reached ITEM");
        }
        // Public hardware-test entry must always require actual BLOCK completion.
        var block=new CompletableFuture<Void>();var potion=new CompletableFuture<Void>();var effect=new CompletableFuture<Void>();
        AtomicInteger runs=new AtomicInteger();
        var gate=ItemRegistryDependency.gate(new CompletableFuture<?>[]{potion,effect},block);
        var done=ItemRegistryDependency.continuation(gate,runs::incrementAndGet,Runnable::run,block);
        potion.complete(null);effect.complete(null);
        if(done.isDone()||runs.get()!=0)throw new AssertionError("public dependency not always enabled");
        block.complete(null);done.join();if(runs.get()!=1)throw new AssertionError("public dependency did not complete");
        System.out.println("P121_REGISTRY_ITEM_CONTRACT exact=true trials=2000 failureCases=3 publicAlwaysEnabled=true");
    }
}
