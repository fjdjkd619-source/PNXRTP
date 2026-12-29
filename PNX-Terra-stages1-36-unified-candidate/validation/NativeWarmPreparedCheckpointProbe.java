package org.powernukkitx.terra.validation;

import java.io.IOException;
import java.util.*;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Native warm checkpoint now uses the real reusable claim/pin/receipt bridge.
 * Only a marked, player-free normal terrain fixture, no production caller. */
public final class NativeWarmPreparedCheckpointProbe extends NativeWalBoundFrozenSeedProbe {
    @Override protected void persistFixtureCheckpoint(List<Chunk> chunks,InitialPhysicsGroupReceipt bound,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> proofs,GenerationPublicationHold hold)throws Exception{
        var checkpoint=WarmPreparedNativeCheckpoint.arm(level,runtime,claim);
        var verified=checkpoint.verify();
        must(verified.receipt().equals(bound)&&verified.hold().equals(hold)&&verified.frozenTicks().equals(proofs)
                &&verified.inspectedCells()==786432,"actual warm checkpoint independent identity");
        must(claim.nativeCheckpointStarted()&&runtime.journal().stats().appliedChunkCount()==0,"exact irreversible claim, no ACK");
        try{claim.close();throw new AssertionError("durable claim abandoned");}catch(IllegalStateException refused){}
        var provider=(LevelDBProvider)level.getProvider();
        for(Chunk c:chunks){
            int x=c.getX(),z=c.getZ();
            must(c.hasWarmGenerationCheckpointPin()&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable(),"warm native physical pin");
            must(!level.unloadChunk(x,z,false,false)&&!provider.unloadChunk(x,z,false)&&!c.unload(false,false),"warm forced unload escaped");
            try{c.setX(x+1);throw new AssertionError("warm position changed");}catch(IllegalStateException refused){}
            try{provider.putChunk(c.getIndex(),chunks.get(c==chunks.getFirst()?1:0));throw new AssertionError("warm replacement accepted");}
            catch(IllegalStateException refused){}
            must(!runtime.scheduleTargetPersistence(new ChunkPos(x,z)),"ordinary persistence accepted group owner");
        }
        try{provider.getStorage().writePrivateGenerationGroupDurableAndReleaseHold(chunks,hold);throw new AssertionError("warm direct hold release escaped");}
        catch(IllegalStateException|IOException refused){}
        must(checkpoint.verify().equals(verified),"warm proof changed after direct negative controls");
        // Inject a hydration-style loaded addition into only this disposable
        // live checkpoint. It does not update the ordinary storage version.
        // Our pinned proof must reject it and the subsequent cold process will
        // still read the exact pre-mutation raw ticks from disk.
        if(!Boolean.getBoolean("pnxterra.privategroup.warmCleanShutdown")){
            var victim=chunks.getFirst();var scheduler=victim.getBlockUpdateScheduler();
            long version=scheduler.getStorageChangeVersion();int x=victim.getX()*16+8,z=victim.getZ()*16+8;
            var block=org.powernukkitx.block.Block.get(org.powernukkitx.block.BlockStone.PROPERTIES.getDefaultState(),level,x,195,z,0);
            scheduler.addLoaded(block,x,195,z,scheduler.getLastTick()+100000,0,true);
            must(!scheduler.hasStorageChanges()&&scheduler.getStorageChangeVersion()==version,"loaded warm mutation changed storage version");
            try{checkpoint.verify();throw new AssertionError("warm loaded tick mutation escaped");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("not exact empty cold-held")||refused.getMessage().contains("changed"),"incorrect warm mutation refusal "+refused);}
            must(victim.hasWarmGenerationCheckpointPin()&&victim.hasPersistentGenerationPublicationHold()&&!victim.isAvailable(),"warm quarantine lost");
            getLogger().info("WARM_PREPARED_NATIVE_LOADED_MUTATION_REFUSED unchanged storageVersion; held raw tick checkpoint remains");
        }
        getLogger().info("WARM_PREPARED_NATIVE_CHECKPOINT_PASS owners=4 exact cells=786432 pins=4 ACK=0 irreversible claim; forced unload/replace/relocate/release refused");
    }
}
