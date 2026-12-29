package org.powernukkitx.terra.crosschunk.runtime;

import java.io.IOException;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.physics.*;
import static org.powernukkitx.terra.crosschunk.runtime.PreparedGroupOwnershipTest.*;

/** Platform-neutral close/retry protocol with actual journal. No native effects.
 * Separate JVM because process-wide journal root is immutable by design. */
public final class PendingGroupShutdownOwnershipTest{
    public static void main(String[] args)throws Exception{
        // Stub-only lifecycle test; the real native proof is tested by the
        // marked normal-world graceful shutdown fixture.
        var closeLevel=new Level();var closeDir=Files.createTempDirectory("pnx-pending-close-");
        var closingRuntime=PnxGenerationJournalRuntime.open(closeDir,closeLevel,0);
        var cj=closingRuntime.journal();var cw=closingRuntime.worldKey();
        Map<ChunkPos,PhysicsIntent> closeRoots=Map.of(C,new PhysicsIntent(15,100,15,true),N,new PhysicsIntent(15,100,16,true),E,new PhysicsIntent(16,100,15,true));
        var cc=new ChunkFinalizationCoordinator<Fake>(cw,cj,Runnable::run);
        var inputs=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
        var ch=new TreeMap<ChunkPos,ChunkFinalizationCoordinator.Prepared<Fake>>();
        for(var p:OWNERS){
            cj.appendAnchorStarted(cw,p);cj.appendPlacement(record(cw,p,1,closeRoots.get(p)));cj.appendAnchorCompleted(cw,p);
            var f=new Fake(p);
            closingRuntime.startTargetFinalization(p,()->cc.prepare(p,CompletableFuture.completedFuture(null),()->f)
                    .thenAccept(v->{closingRuntime.putPendingFinalization(p,v);ch.put(p,v);})).join();
            inputs.put(p,new InitialPhysicsOwnerClosure.Projection(p,"a".repeat(64),ch.get(p).physicsIntents()));
        }
        var pending=InitialPhysicsGroupReceipt.prepare(cw,List.of(C),inputs).bindFrozenTicks("b".repeat(64));
        var claim=closingRuntime.claimPreparedClosure(closingRuntime.snapshotPreparedClosure(List.of(C)));
        var bound=claim.bindNativeReceipt(pending);claim.beginNativeCheckpoint(pending,bound);
        var calls=new java.util.concurrent.atomic.AtomicInteger();
        claim.registerDurablePendingShutdown(()->{
            yes(closeLevel.isClosing()&&cj.stats().appliedChunkCount()==0,"handoff before native close or false ACK");
            if(calls.incrementAndGet()==1)throw new IOException("injected independent proof refusal");
        });
        closeLevel.beginClosing();
        reject(closingRuntime::close);
        for(var p:OWNERS)yes(closingRuntime.<Fake>getPendingFinalization(p)==ch.get(p)&&!closingRuntime.scheduleTargetPersistence(p),"failed close lost exact owned handle");
        yes(cj.stats().appliedChunkCount()==0,"failed handoff journal closed or ACKed");
        closingRuntime.close();yes(calls.get()==2,"verified close retry");
        try(var reopened=PnxGenerationJournalRuntime.open(closeDir,new Level(),0)){
            yes(reopened.journal().stats().appliedChunkCount()==0&&reopened.journal().stats().completedAnchorCount()==4,"durable pending handoff changed WAL");
        }
        System.out.println("PENDING_GROUP_SHUTDOWN_PASS checks="+checks+" verified pending handoff and failed close retry; no ACK");
    }
}
