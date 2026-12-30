package org.powernukkitx.terra.crosschunk.runtime;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.physics.*;
import static org.powernukkitx.terra.crosschunk.runtime.PreparedGroupOwnershipTest.*;

/** Actual WAL + neutral prepared lifecycle: a frontier is a read-only
 * exclusive reservation, not an ACK or native owner. */
public final class PreparedBoundaryOwnershipTest {
    static ChunkPos p(int x,int z){return new ChunkPos(x,z);}
    static Set<ChunkPos> envelope(Collection<ChunkPos> group){
        var all=new TreeSet<>(group);for(var p:group)all.addAll(List.of(p(p.x()-1,p.z()),p(p.x()+1,p.z()),p(p.x(),p.z()-1),p(p.x(),p.z()+1)));return all;
    }
    public static void main(String[] args)throws Exception{
        var level=new Level();var dir=Files.createTempDirectory("pnx-prepared-boundary-");
        var runtime=PnxGenerationJournalRuntime.open(dir,level,0);var j=runtime.journal();var w=runtime.worldKey();
        var left=List.of(p(0,0),p(1,0));var right=List.of(p(3,0),p(4,0));var shared=p(2,0);var all=new TreeSet<>(envelope(left));all.addAll(envelope(right));
        var roots=Map.of(p(0,0),new PhysicsIntent(15,100,8,true),p(3,0),new PhysicsIntent(63,100,8,true));
        var cc=new ChunkFinalizationCoordinator<Fake>(w,j,Runnable::run);
        var handles=new TreeMap<ChunkPos,ChunkFinalizationCoordinator.Prepared<Fake>>();
        // Make a true inbound-only case: request the passive east owner, the
        // active source west of it must join through the actual prepared WAL.
        for(var pos:all){
            j.appendAnchorStarted(w,pos);j.appendPlacement(record(w,pos,1,roots.get(pos)));j.appendAnchorCompleted(w,pos);
            if(pos.equals(shared))continue; // missing prepared identity, not empty proof
            var fake=new Fake(pos);runtime.startTargetFinalization(pos,()->cc.prepare(pos,CompletableFuture.completedFuture(null),()->fake).thenAccept(v->{runtime.putPendingFinalization(pos,v);handles.put(pos,v);})).join();
        }
        var missing=runtime.snapshotPreparedBoundaryClosure(List.of(left.getLast()));
        yes(missing.plan().direct().owners().equals(left)&&!missing.plan().complete()&&missing.plan().missingBoundary().contains(shared),"missing shared exterior not treated as empty");
        reject(()->runtime.claimPreparedBoundaryClosure(missing));
        runtime.startTargetFinalization(shared,()->cc.prepare(shared,CompletableFuture.completedFuture(null),()->new Fake(shared)).thenAccept(v->{runtime.putPendingFinalization(shared,v);handles.put(shared,v);})).join();
        var a=runtime.snapshotPreparedBoundaryClosure(List.of(left.getLast()));var b=runtime.snapshotPreparedBoundaryClosure(List.of(right.getLast()));
        yes(a.plan().complete()&&b.plan().complete()&&a.owners().keySet().equals(Set.copyOf(left))&&b.owners().keySet().equals(Set.copyOf(right)),"both actual reverse closures");
        yes(a.boundary().size()==6&&b.boundary().size()==6&&a.boundary().containsKey(shared)&&b.boundary().containsKey(shared),"disjoint owner groups share read-only boundary");
        yes(runtime.scheduleTargetPersistence(shared),"individual before reservation");reject(()->runtime.claimPreparedBoundaryClosure(a));runtime.clearScheduledTargetPersistence(shared);
        NOT_STORAGE_COMPLETE.add(shared);try{reject(()->runtime.claimPreparedBoundaryClosure(a));}finally{NOT_STORAGE_COMPLETE.clear();}
        var nativeInputs=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();for(var pos:left)nativeInputs.put(pos,new InitialPhysicsOwnerClosure.Projection(pos,"a".repeat(64),handles.get(pos).physicsIntents()));
        var receipt=InitialPhysicsGroupReceipt.prepare(w,left,nativeInputs).bindFrozenTicks("b".repeat(64));
        try(var claim=runtime.claimPreparedBoundaryClosure(a)){
            yes(claim.frontier().equals(a)&&claim.closure().prepared().keySet().equals(Set.copyOf(left)),"frontier never native mutation owner");
            claim.verifyPinnedBoundary();checks++;
            reject(()->runtime.claimPreparedBoundaryClosure(b));reject(()->runtime.claimPreparedBoundaryClosure(a));
            for(var pos:a.boundary().keySet()){
                yes(!runtime.scheduleTargetPersistence(pos),"pinned boundary scheduled individually");reject(()->runtime.beginTargetPersistence(pos,handles.get(pos)));
                yes(!runtime.clearPendingFinalization(pos,handles.get(pos)),"pinned boundary removed");yes(!runtime.discardStaleFinalization(pos,handles.get(pos)),"pinned boundary discarded");reject(()->runtime.endTargetPersistence(pos));
            }
            var bound=claim.bindNativeReceipt(receipt);yes(bound.hasWalProjections(),"owner receipt only bound");
            var v4=claim.bindNativeBoundaryReceipt(receipt);yes(v4.hasBoundaryProjections(),"actual reserved full WAL frontier bound v4");v4.verifyBoundaryProjections(a.requested(),claim.boundaryWalInputs());checks++;
            reject(()->claim.beginNativeBoundaryCheckpoint(receipt,v4));yes(!claim.nativeCheckpointStarted(),"marked v4 write not authorized in ordinary runtime");
            reject(()->claim.beginNativeCheckpoint(receipt,bound));yes(!claim.nativeCheckpointStarted(),"production no durable frontier receipt native gate");
            j.appendPlacement(record(w,shared,2,null));
            reject(claim::verifyPinnedBoundary);reject(()->claim.bindNativeReceipt(receipt));reject(()->claim.bindNativeBoundaryReceipt(receipt));yes(j.stats().appliedChunkCount()==0,"changed frontier caused no fake ACK");
        }
        yes(runtime.scheduleTargetPersistence(shared),"boundary released for ordinary path after reversible abort");runtime.clearScheduledTargetPersistence(shared);
        yes(runtime.discardStaleFinalization(shared,handles.get(shared)),"reversible boundary handle can be replaced");
        runtime.startTargetFinalization(shared,()->cc.prepare(shared,CompletableFuture.completedFuture(null),()->new Fake(shared)).thenAccept(v->{runtime.putPendingFinalization(shared,v);handles.put(shared,v);})).join();
        reject(()->runtime.claimPreparedBoundaryClosure(b)); // digest and exact object changed
        var fresh=runtime.snapshotPreparedBoundaryClosure(List.of(right.getLast()));
        try(var claim=runtime.claimPreparedBoundaryClosure(fresh)){claim.verifyPinnedBoundary();checks++;}
        // Discard all reversible prepared handles so shutdown can't persist
        // the fake native handles. Actual journal reopens with no ACK.
        for(var e:handles.entrySet())yes(runtime.discardStaleFinalization(e.getKey(),e.getValue()),"all reversible owners released");
        level.beginClosing();runtime.close();try(var reopened=PnxGenerationJournalRuntime.open(dir,new Level(),0)){
            yes(reopened.journal().stats().appliedChunkCount()==0,"actual WAL reopen zero ACK");
        }
        System.out.println("PREPARED_BOUNDARY_OWNERSHIP_PASS checks="+checks+" actual WAL; no native publication");
    }
}
