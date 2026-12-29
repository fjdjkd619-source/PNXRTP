package org.powernukkitx.terra.validation;

import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.terra.crosschunk.finalize.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.*;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;

/** Same normal-world dry pool/ticks, but roots are real prepared WAL winners. */
public final class NativeWalBoundFrozenSeedProbe extends NativeFrozenTickCheckpointProbe {
    private PnxGenerationJournalRuntime runtime;
    private PnxGenerationJournalRuntime.PreparedGroupClaim claim;
    @Override protected void prepareFixtureJournal(List<Chunk> chunks)throws Exception{
        runtime=PnxGenerationJournalRuntime.open(Path.of("fixture-wal"),level,0);
        var journal=runtime.journal();
        for(Chunk c:chunks){
            var p=new ChunkPos(c.getX(),c.getZ());
            var roots=NativeFencedInitialPhysicsGroupProbe.ROOTS.stream().filter(r->r.chunk().equals(p)).toList();
            var root=roots.getFirst();
            int x=root.x(),y=root.y(),z=root.z();
            // The identical air cell belongs to the WAL projection. The
            // surrounding independently authored diagnostic pool is unchanged.
            var state=PnxBlockStateCodec.encode(c.getBlockState(x&15,y,z&15,0));
            var record=new PlacementRecord(new PlacementKey(runtime.worldKey(),20261228,p,"private_group_fixture","dry_pool",x,y,z,0,1),
                    List.of(new BlockWrite(x,y,z,0,state)),List.of(),roots);
            journal.appendAnchorStarted(runtime.worldKey(),p);journal.appendPlacement(record);journal.appendAnchorCompleted(runtime.worldKey(),p);
        }
        var coordinator=new ChunkFinalizationCoordinator<PnxChunkHandle>(runtime.worldKey(),journal,Runnable::run);
        for(Chunk c:chunks){
            var p=new ChunkPos(c.getX(),c.getZ());var handle=new PnxChunkHandle(c);
            runtime.startTargetFinalization(p,()->coordinator.prepare(p,CompletableFuture.completedFuture(null),()->handle)
                    .thenAccept(prepared->runtime.putPendingFinalization(p,prepared))).join();
        }
        var closure=runtime.snapshotPreparedClosure(NativeFencedInitialPhysicsGroupProbe.REQUESTED);
        must(closure.plan().hasCompleteDirectClosure()&&closure.plan().owners().equals(OWNERS)
                &&closure.plan().activeRoots().size()==4,"real WAL prepared dry group");
        claim=runtime.claimPreparedClosure(closure);
        for(var p:OWNERS)must(!runtime.scheduleTargetPersistence(p),"individual persistence accepted");
    }
    @Override protected InitialPhysicsGroupReceipt bindFixtureJournal(InitialPhysicsGroupReceipt pending)throws Exception{
        var v3=claim.bindNativeReceipt(pending);
        must(v3.hasWalProjections()&&runtime.journal().stats().appliedChunkCount()==0,"exact v3 no ACK");
        return v3;
    }
}
