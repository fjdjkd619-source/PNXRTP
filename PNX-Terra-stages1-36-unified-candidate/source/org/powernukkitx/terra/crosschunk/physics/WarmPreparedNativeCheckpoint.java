package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.terra.crosschunk.finalize.PnxChunkHandle;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime;
import java.io.IOException;
import java.util.*;

/** Narrow warm native PENDING checkpoint of actual storage-COMPLETE prepared
 * PNX handles. Restricted dry native effects can be explicitly started in
 * an isolated player-free scope; no production dispatch/publication permission.
 * Physical owners cannot be evicted during checkpoint; after
 * irreversible admission a failure deliberately retains claim/physical pins. */
public final class WarmPreparedNativeCheckpoint {
    private WarmPreparedNativeCheckpoint(){}
    private static void require(boolean good,String reason){if(!good)throw new IllegalStateException(reason);}
    public static final class Held {
        private final Level level;
        private final PnxGenerationJournalRuntime runtime;
        private final PnxGenerationJournalRuntime.PreparedGroupClaim claim;
        private final Map<ChunkPos,Chunk> owners;
        private final Object token;
        private final ColdPendingNativePreflight.Proof proof;
        private Level.WarmGenerationEffects effects;
        private OwnedNormalUpdateBatch batch;
        private Held(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim,
                Map<ChunkPos,Chunk> owners,Object token,ColdPendingNativePreflight.Proof proof){
            this.level=level;this.runtime=runtime;this.claim=claim;this.owners=Map.copyOf(owners);this.token=token;this.proof=proof;
        }
        public ColdPendingNativePreflight.Proof verify()throws IOException{
            require(claim.nativeCheckpointStarted(),"missing irreversible prepared ownership");
            var checked=WalBoundColdPendingPreflight.verifyWarmPending(level,proof.receipt(),claim.closure().requested(),owners,proof.frozenTicks(),runtime.journal(),token);
            require(checked.equals(proof),"warm held native proof changed");return checked;
        }
        /** Enter the previously proved exact dry warm scope. Native RUNNING
         * is committed and independently checked BEFORE the first direct
         * normal update. No live player or arbitrary native material admitted. */
        public OwnedNormalUpdateBatch startDryNativeEffects()throws Exception{
            require(batch==null&&effects==null,"warm effects already reserved");
            verify();claim.verifyPinnedBoundary();
            effects=level.reserveWarmGenerationEffects(token,proof.hold(),owners.values());
            claim.revokePendingShutdownBeforeEffects();
            var roots=claim.closure().plan().activeRoots().stream().map(r->new OwnedNormalUpdateBatch.Root(r.x(),r.y(),r.z())).toList();
            var pending=proof.receipt();var running=pending.beginNativeEffects();
            batch=effects.enqueue(roots,()->{
                claim.verifyPinnedBoundary();
                WalBoundColdPendingPreflight.verifyWarmWal(level,pending,runtime.journal(),false);
                ColdPendingNativePreflight.verifyWarmSettlementSnapshot(level,proof,owners,pending,proof.terrainSha256(),false,false,token,effects);
                for(var c:owners.values()){c.getExtraData().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,running.encode());c.setChanged();}
                ((LevelDBProvider)level.getProvider()).getStorage().writePrivateGenerationGroupDurable(List.copyOf(owners.values()));
                ColdPendingNativePreflight.verifyWarmSettlementSnapshot(level,proof,owners,running,proof.terrainSha256(),false,false,token,effects);
                WalBoundColdPendingPreflight.verifyWarmWal(level,pending,runtime.journal(),false);
            });
            return batch;
        }
        public boolean readyToSettle(){
            require(batch!=null&&effects!=null,"warm effects not started");
            return effects.readyToSettle();
        }
        /** Complete exact dry native effects; the caller must supply independently
         * expected final full terrain. Leaves the Core transient publication
         * fence closed; production futures are not a part of this scope. */
        public InitialPhysicsGroupReceipt settleDryNativeEffects(Map<ChunkPos,String> independentlyFinalTerrain)throws Exception{
            require(batch!=null&&effects!=null,"warm effects not started");
            var expected=Map.copyOf(independentlyFinalTerrain);
            require(expected.keySet().equals(owners.keySet())&&expected.values().stream().allMatch(v->v.matches("[0-9a-f]{64}")),"incomplete independent final terrain");
            var pending=proof.receipt();var running=pending.beginNativeEffects();
            var settled=running.settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(expected));
            effects.commitSettled(()->{
                claim.verifyPinnedBoundary();
                WalBoundColdPendingPreflight.verifyWarmWal(level,pending,runtime.journal(),false);
                ColdPendingNativePreflight.verifyWarmSettlementSnapshot(level,proof,owners,running,expected,false,false,token,null);
                for(var c:owners.values()){c.getExtraData().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,settled.encode());c.setChanged();}
            },()->{
                ColdPendingNativePreflight.verifyWarmSettlementSnapshot(level,proof,owners,settled,expected,true,false,token,null);
                claim.verifyPinnedBoundary();
                WalBoundColdPendingPreflight.acknowledgeWarmHeld(level,pending,runtime.journal());
            },()->{
                ColdPendingNativePreflight.verifyWarmSettlementSnapshot(level,proof,owners,settled,expected,true,true,token,null);
                WalBoundColdPendingPreflight.verifyWarmWal(level,pending,runtime.journal(),true);
            });
            claim.completeNativeCheckpoint(settled);
            for(var c:owners.values())level.releaseGenerationTask(c.getIndex());
            return settled;
        }
        private void handoffPendingShutdown()throws IOException{
            require(level.isClosing()&&level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode(),"only stable primary Level close may hand off held PENDING");
            verify();
            // The durable native hold and pin stay until provider teardown.
            // Release our transient generation task retains; never expose or
            // save the owner individually. Closed Level objects are discarded.
            for(var c:owners.values())level.releaseGenerationTask(c.getIndex());
        }
        // Deliberately no ordinary close() or release() for a live durable hold here.
    }
    public static Held arm(Level level,PnxGenerationJournalRuntime runtime,PnxGenerationJournalRuntime.PreparedGroupClaim claim)throws IOException{
        Objects.requireNonNull(level);Objects.requireNonNull(runtime);Objects.requireNonNull(claim);
        require(level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode()&&!level.isClosing()
                &&level.getServer().getOnlinePlayers().isEmpty()&&level.getPlayers().isEmpty(),"exclusive player-free warm diagnostic scope");
        require(level.getProvider() instanceof LevelDBProvider,"native LevelDB required");
        require(claim.belongsTo(runtime)&&!claim.nativeCheckpointStarted(),"foreign or already armed warm claim");
        var closure=claim.closure();var physical=new TreeMap<ChunkPos,Chunk>();
        for(var e:closure.prepared().entrySet()){
            require(e.getValue().chunk() instanceof PnxChunkHandle,"not a real prepared PNX handle");
            var handle=(PnxChunkHandle)e.getValue().chunk();
            require(handle.chunk() instanceof Chunk&&handle.isGenerationComplete()&&handle.chunk().getLevel()==level
                    &&level.getPhysicalChunkIfLoaded(e.getKey().x(),e.getKey().z())==handle.chunk(),"not exact COMPLETE physical prepared owner");
            physical.put(e.getKey(),(Chunk)handle.chunk());
        }
        require(physical.keySet().equals(Set.copyOf(closure.plan().owners())),"incomplete warm group");
        var token=new Object();var pinned=new ArrayList<Chunk>();var retained=new HashSet<Chunk>();
        try{
            for(var c:physical.values()){
                c.pinWarmGenerationCheckpoint(token);pinned.add(c);level.retainGenerationTask(c.getIndex());retained.add(c);
                require(level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c,"warm owner changed during pin");
            }
            require(!level.hasQueuedNormalUpdatesForColdOwners(physical.values()),"warm native normal queue not empty");
            var ticks=new TreeMap<ChunkPos,NativeFrozenTickCheckpoint.Proof>();
            var projections=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
            for(var e:physical.entrySet()){
                require(e.getValue().matchesWarmGenerationCheckpoint(token,null),"warm checkpoint identity changed");
                var tick=NativeFrozenTickCheckpoint.captureBeforeHold(level,e.getValue());ticks.put(e.getKey(),tick);
                projections.put(e.getKey(),new InitialPhysicsOwnerClosure.Projection(e.getKey(),
                        ColdPendingNativePreflight.capturePrivateTerrain(level,e.getValue()),closure.prepared().get(e.getKey()).physicsIntents()));
            }
            var unbound=NativeFrozenTickCheckpoint.bind(InitialPhysicsGroupReceipt.prepare(runtime.worldKey(),closure.requested(),projections),ticks);
            var bound=claim.bindNativeReceipt(unbound);
            var hold=NativeFrozenTickCheckpoint.requireBoundHold(bound,ticks);
            claim.beginNativeCheckpoint(unbound,bound);
            for(var c:physical.values()){
                require(c.matchesWarmGenerationCheckpoint(token,null),"warm owner changed before hold");
                c.armGenerationPublicationHold(hold);c.getExtraData().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,bound.encode());c.setChanged();
            }
            for(var e:physical.entrySet())require(e.getValue().matchesWarmGenerationCheckpoint(token,hold)
                    &&NativeFrozenTickCheckpoint.captureWarm(level,e.getValue()).equals(ticks.get(e.getKey())),"warm owner or queue changed before native sync");
            ((LevelDBProvider)level.getProvider()).getStorage().writePrivateGenerationGroupDurable(List.copyOf(physical.values()));
            var proof=WalBoundColdPendingPreflight.verifyWarmPending(level,bound,closure.requested(),physical,ticks,runtime.journal(),token);
            require(proof.inspectedCells()==(long)physical.size()*24L*4096L*2L,"incomplete independent native warm terrain");
            var result=new Held(level,runtime,claim,physical,token,proof);
            claim.registerDurablePendingShutdown(result::handoffPendingShutdown);
            return result;
        }catch(IOException|RuntimeException|Error failure){
            if(!claim.nativeCheckpointStarted()){
                for(var c:pinned){
                    try{c.unpinWarmGenerationCheckpoint(token);if(retained.contains(c))level.releaseGenerationTask(c.getIndex());}
                    catch(RuntimeException|Error cleanup){failure.addSuppressed(cleanup);}
                }
                try{claim.close();}catch(RuntimeException|Error cleanup){failure.addSuppressed(cleanup);}
            }
            throw failure;
        }
    }
}
