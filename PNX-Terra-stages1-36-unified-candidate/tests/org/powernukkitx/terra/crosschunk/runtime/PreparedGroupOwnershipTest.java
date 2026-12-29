package org.powernukkitx.terra.crosschunk.runtime;
import java.io.IOException;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Actual WAL/prepare/ownership lifecycle on the platform-neutral Level stub.
 * No native dispatch or publication, never an actual server acceptance test. */
public final class PreparedGroupOwnershipTest {
    static int checks;
    static final ChunkPos C=new ChunkPos(0,0),N=new ChunkPos(0,1),E=new ChunkPos(1,0),D=new ChunkPos(1,1);
    static final List<ChunkPos> OWNERS=List.of(C,N,E,D);
    static void yes(boolean v,String m){if(!v)throw new AssertionError(m);checks++;}
    interface Action{void run()throws Exception;}
    static void reject(Action r){try{r.run();throw new AssertionError("unexpected permission");}catch(IllegalStateException|IllegalArgumentException|IOException good){checks++;}catch(Exception wrong){throw new AssertionError(wrong);}}
    static final Set<ChunkPos> NOT_STORAGE_COMPLETE=new HashSet<>();
    record Fake(ChunkPos position) implements ChunkFinalizationCoordinator.ChunkHandle{
        @Override public boolean isGenerationComplete(){return !NOT_STORAGE_COMPLETE.contains(position);}
        @Override public boolean isLoaded(){return true;}
        @Override public boolean isGenerated(){return true;}
        @Override public boolean isInitiated(){return true;}
        @Override public void applyProjection(NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> p){}
        @Override public void saveDurably(){throw new AssertionError("pre-dispatch claim saved native state");}
    }
    static PlacementRecord record(String world,ChunkPos p,int id,PhysicsIntent root){
        return new PlacementRecord(new PlacementKey(world,1,p,"fixture","structure",p.x()*16+8,64,p.z()*16+8,0,id),
                List.of(new BlockWrite(p.x()*16+8,64,p.z()*16+8,0,new byte[]{(byte)id})),List.of(),root==null?List.of():List.of(root));
    }
    public static void main(String[] args)throws Exception{
        var level=new Level();var dir=Files.createTempDirectory("pnx-prepared-group-");
        try(var runtime=PnxGenerationJournalRuntime.open(dir,level,0)){
            var j=runtime.journal();var w=runtime.worldKey();
            // Actual WAL records generate three roots whose direct fixed-point
            // requires the diagonal fourth owner, which has no active root.
            Map<ChunkPos,PhysicsIntent> roots=Map.of(C,new PhysicsIntent(15,100,15,true),N,new PhysicsIntent(15,100,16,true),E,new PhysicsIntent(16,100,15,true));
            for(var p:OWNERS){j.appendAnchorStarted(w,p);j.appendPlacement(record(w,p,1,roots.get(p)));if(!p.equals(D))j.appendAnchorCompleted(w,p);}
            var coordinator=new ChunkFinalizationCoordinator<Fake>(w,j,Runnable::run);
            Map<ChunkPos,ChunkFinalizationCoordinator.Prepared<Fake>> handles=new TreeMap<>();
            for(var p:OWNERS){
                var f=new Fake(p);
                runtime.startTargetFinalization(p,()->coordinator.prepare(p,CompletableFuture.completedFuture(null),()->f).thenAccept(v->{runtime.putPendingFinalization(p,v);handles.put(p,v);})).join();
                var closure=runtime.snapshotPreparedClosure(List.of(C));
                if(!p.equals(D)){yes(!closure.plan().hasCompleteDirectClosure(),"missing actual prepared neighbor");reject(()->runtime.claimPreparedClosure(closure));}
            }
            var closure=runtime.snapshotPreparedClosure(List.of(C));yes(closure.plan().owners().equals(OWNERS)&&closure.plan().activeRoots().size()==3,"actual prepared direct closure");
            NOT_STORAGE_COMPLETE.add(D);
            try{reject(()->runtime.claimPreparedClosure(closure));}
            finally{NOT_STORAGE_COMPLETE.clear();}
            yes(runtime.scheduleTargetPersistence(C),"individual reservation");reject(()->runtime.claimPreparedClosure(closure));runtime.clearScheduledTargetPersistence(C);
            runtime.beginTargetPersistence(E,handles.get(E));reject(()->runtime.claimPreparedClosure(closure));runtime.endTargetPersistence(E);
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> nativeInputs=new TreeMap<>();Map<ChunkPos,String> wal=new TreeMap<>();
            for(var e:handles.entrySet()){
                nativeInputs.put(e.getKey(),new InitialPhysicsOwnerClosure.Projection(e.getKey(),"a".repeat(64),e.getValue().physicsIntents()));
                wal.put(e.getKey(),e.getValue().digest());
            }
            var nativeReceipt=InitialPhysicsGroupReceipt.prepare(w,List.of(C),nativeInputs).bindFrozenTicks("b".repeat(64));
            try(var claim=runtime.claimPreparedClosure(closure)){
                reject(()->runtime.claimPreparedClosure(closure));
                for(var p:OWNERS){yes(!runtime.scheduleTargetPersistence(p),"individual callback escaped group");reject(()->runtime.beginTargetPersistence(p,handles.get(p)));yes(!runtime.clearPendingFinalization(p,handles.get(p)),"group handle removed");yes(!runtime.discardStaleFinalization(p,handles.get(p)),"group stale removal");reject(()->runtime.endTargetPersistence(p));}
                reject(()->claim.bindNativeReceipt(nativeReceipt));j.appendAnchorCompleted(w,D);
                var bound=claim.bindNativeReceipt(nativeReceipt);yes(bound.hasWalProjections(),"distinct WAL binding");bound.verifyWalProjections(wal);checks++;
                yes(bound.equals(InitialPhysicsGroupReceipt.decode(bound.encode())),"v3 native+WAL round trip");
                yes(claim.belongsTo(runtime)&&!claim.nativeCheckpointStarted(),"reversible exact runtime claim");
                reject(()->claim.beginNativeCheckpoint(nativeReceipt,nativeReceipt));
                yes(!claim.nativeCheckpointStarted(),"wrong binding made claim irreversible");
                var wrong=new TreeMap<>(nativeInputs);wrong.put(C,new InitialPhysicsOwnerClosure.Projection(C,"a".repeat(64),List.of(new PhysicsIntent(14,100,15,true))));
                var different=InitialPhysicsGroupReceipt.prepare(w,OWNERS,wrong).bindFrozenTicks("b".repeat(64));reject(()->claim.bindNativeReceipt(different));
                // WAL mutation after acquisition invalidates binding, but no
                // native save/publish or acknowledgement has occurred.
                j.appendPlacement(record(w,E,2,null));reject(()->claim.bindNativeReceipt(nativeReceipt));
                yes(j.stats().appliedChunkCount()==0,"no fake group ACK");
            }
            for(var p:OWNERS){yes(runtime.<Fake>getPendingFinalization(p)==handles.get(p),"release preserved prepared handle");yes(runtime.discardStaleFinalization(p,handles.get(p)),"reversible claim released");}
        }
        System.out.println("PREPARED_GROUP_OWNERSHIP_PASS checks="+checks+" actual WAL + prepared ownership only; no native publication");
    }
}
