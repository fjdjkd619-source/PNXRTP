package org.powernukkitx.terra.crosschunk.physics;
import java.nio.file.Files;
import java.util.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
public final class ColdBoundaryWalEvidenceTest {
    static int checks;
    static ChunkPos p(int x,int z){return new ChunkPos(x,z);}
    static void yes(boolean v,String m){checks++;if(!v)throw new AssertionError(m);}
    interface Action{void run()throws Exception;}
    static void reject(Action r){try{r.run();throw new AssertionError("unexpected permission");}catch(java.io.IOException|IllegalStateException|IllegalArgumentException good){checks++;}catch(Exception wrong){throw new AssertionError(wrong);}}
    public static void main(String[] args)throws Exception{
        var path=Files.createTempDirectory("cold-boundary-wal-").resolve("test.wal");String world="test-world";var left=p(-1,0);var right=p(0,0);
        var owners=List.of(left,right);var requested=List.of(right);var all=new TreeSet<>(owners);for(var q:owners)all.addAll(List.of(p(q.x()-1,q.z()),p(q.x()+1,q.z()),p(q.x(),q.z()-1),p(q.x(),q.z()+1)));
        var reach16=new TreeSet<ChunkPos>();for(var q:all)reach16.addAll(CrossChunkDependencyScheduler.expectedAnchors(q,16,16));var missing=new TreeSet<>(reach16);missing.removeAll(all);var absent=missing.getFirst();
        InitialPhysicsGroupReceipt receipt;
        try(var j=new PlacementJournal(path)){
            for(var q:all){j.appendAnchorStarted(world,q);if(q.equals(left)){
                var root=new PhysicsIntent(-1,80,8,true);j.appendPlacement(new PlacementRecord(new PlacementKey(world,1,q,"fixture","test",-1,80,8,0,1),List.of(new BlockWrite(-1,80,8,0,new byte[]{1})),List.of(),List.of(root)));
            }j.appendAnchorCompleted(world,q);}
            var wal=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();var nativeOwners=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();var digests=new TreeMap<ChunkPos,String>();
            for(var q:all){var records=j.placementsFor(q);var digest=PlacementDigest.compute(records,q);var roots=PlacementProjection.resolvePhysics(records,q);wal.put(q,new InitialPhysicsOwnerClosure.Projection(q,digest,roots));if(owners.contains(q)){nativeOwners.put(q,new InitialPhysicsOwnerClosure.Projection(q,"a".repeat(64),roots));digests.put(q,digest);}}
            receipt=InitialPhysicsGroupReceipt.prepare(world,owners,nativeOwners).bindFrozenTicks("b".repeat(64)).bindWalProjections(digests).bindBoundaryProjections(requested,wal);
            var zero=ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,0);yes(zero.sourceAnchors().equals(all)&&zero.projections().size()==8,"fixture reach0 exact explicit source set");
            reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16));reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,"other-world",requested,0));
            for(var q:missing){j.appendAnchorStarted(world,q);if(!q.equals(absent))j.appendAnchorCompleted(world,q);}
            reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16)); // started is not completed
            j.appendAnchorCompleted(world,absent);var wide=ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16);yes(wide.sourceAnchors().equals(reach16)&&wide.sourceAnchors().size()>all.size(),"all conservative donors independently complete");
            ColdBoundaryWalEvidence.verifyAgain(j,wide);checks++;
            reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,257));reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,-1));
            j.appendAnchorStarted(world,p(100,100));reject(()->ColdBoundaryWalEvidence.verifyAgain(j,wide)); // unrelated sequence change conservative
            yes(ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16).projections().equals(wide.projections()),"fresh exact proof after unrelated journal change");
            var ext=p(1,0);j.appendPlacement(new PlacementRecord(new PlacementKey(world,1,ext,"fixture","changed",16,80,8,0,2),List.of(new BlockWrite(16,80,8,0,new byte[]{2})),List.of(),List.of()));
            reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16));yes(j.stats().appliedChunkCount()==0,"no WAL ACK by evidence");
        }
        try(var j=new PlacementJournal(path)){reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16));yes(j.stats().appliedChunkCount()==0,"actual cold reopen refused changed exterior");}
        System.out.println("COLD_BOUNDARY_WAL_EVIDENCE_PASS checks="+checks+" actual WAL; complete conservative source anchors, no native lease");
    }
}
