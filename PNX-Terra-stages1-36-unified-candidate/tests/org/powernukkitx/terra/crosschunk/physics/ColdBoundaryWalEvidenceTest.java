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
            var policy=new org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt.Identity(receipt.worldSha256(),"1".repeat(64),"2".repeat(64),"3".repeat(64),"4".repeat(64));
            var physical=new TreeMap<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity>();
            for(var q:all)if(!owners.contains(q))physical.put(q,new InitialPhysicsNativeFrontierReceipt.NativeIdentity("5".repeat(64),"6".repeat(64)));
            var envelope=InitialPhysicsNativeFrontierReceipt.bind(j,receipt,world,requested,16,policy,physical);
            yes(envelope.equals(InitialPhysicsNativeFrontierReceipt.decode(envelope.encode())),"canonical new envelope receipt");
            envelope.verify(j,world,requested,16,policy,physical);checks++;
            reject(()->InitialPhysicsNativeFrontierReceipt.decode(receipt.encode()));
            var missingPhysical=new TreeMap<>(physical);missingPhysical.remove(missingPhysical.firstKey());
            reject(()->envelope.verify(j,world,requested,16,policy,missingPhysical));
            var extraPhysical=new TreeMap<>(physical);extraPhysical.put(left,physical.firstEntry().getValue());
            reject(()->envelope.verify(j,world,requested,16,policy,extraPhysical));
            var changedTerrain=new TreeMap<>(physical);changedTerrain.put(physical.firstKey(),new InitialPhysicsNativeFrontierReceipt.NativeIdentity("7".repeat(64),"6".repeat(64)));
            reject(()->envelope.verify(j,world,requested,16,policy,changedTerrain));
            var changedTicks=new TreeMap<>(physical);changedTicks.put(physical.firstKey(),new InitialPhysicsNativeFrontierReceipt.NativeIdentity("5".repeat(64),"8".repeat(64)));
            reject(()->envelope.verify(j,world,requested,16,policy,changedTicks));
            var actorPhysical=new TreeMap<>(physical);actorPhysical.put(actorPhysical.firstKey(),new InitialPhysicsNativeFrontierReceipt.NativeIdentity("5".repeat(64),"6".repeat(64),"a".repeat(64)));
            var actorEnvelope=InitialPhysicsNativeFrontierReceipt.bind(j,receipt,world,requested,16,policy,actorPhysical);
            yes(!actorEnvelope.identity().equals(envelope.identity())&&actorEnvelope.equals(InitialPhysicsNativeFrontierReceipt.decode(actorEnvelope.encode())),"actor presence bound to distinct native receipt identity");
            actorEnvelope.verify(j,world,requested,16,policy,actorPhysical);checks++;
            reject(()->actorEnvelope.verify(j,world,requested,16,policy,physical));
            reject(()->envelope.verify(j,world,requested,16,policy,actorPhysical));
            var changedActor=new TreeMap<>(actorPhysical);changedActor.put(changedActor.firstKey(),new InitialPhysicsNativeFrontierReceipt.NativeIdentity("5".repeat(64),"6".repeat(64),"b".repeat(64)));
            reject(()->actorEnvelope.verify(j,world,requested,16,policy,changedActor));
            var movedActor=new TreeMap<>(physical);movedActor.put(movedActor.lastKey(),actorPhysical.firstEntry().getValue());
            reject(()->actorEnvelope.verify(j,world,requested,16,policy,movedActor));
            var changedPolicy=new org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt.Identity(receipt.worldSha256(),"9".repeat(64),"2".repeat(64),"3".repeat(64),"4".repeat(64));
            reject(()->envelope.verify(j,world,requested,16,changedPolicy,physical));
            reject(()->envelope.verify(j,world,requested,0,policy,physical));
            yes(!envelope.identity().equals(InitialPhysicsNativeFrontierReceipt.bind(j,receipt,world,requested,0,policy,physical).identity()),"reach bound in opaque hold identity");

            reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,257));reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,-1));
            j.appendAnchorStarted(world,p(100,100));reject(()->ColdBoundaryWalEvidence.verifyAgain(j,wide)); // unrelated sequence change conservative
            yes(ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16).projections().equals(wide.projections()),"fresh exact proof after unrelated journal change");
            envelope.verify(j,world,requested,16,policy,physical);checks++;
            var ackPath=path.resolveSibling("held-settled-ack.wal");
            Files.copy(path,ackPath);
            try(var recovered=new PlacementJournal(ackPath)){
                var none=envelope.verifySettled(recovered,world,requested,16,policy,physical,ColdBoundaryWalEvidence.AckMode.NONE);
                yes(none.acknowledged().isEmpty(),"held SETTLED NONE");
                var first=none.inputs().projections().keySet().stream().sorted().findFirst().orElseThrow();
                recovered.appendChunkApplied(world,first,none.inputs().projections().get(first).projectionSha256());
                reject(()->envelope.verifySettled(recovered,world,requested,16,policy,physical,ColdBoundaryWalEvidence.AckMode.NONE));
                reject(()->envelope.verifySettled(recovered,world,requested,16,policy,physical,ColdBoundaryWalEvidence.AckMode.ALL));
                reject(()->ColdBoundaryWalEvidence.readPending(recovered,receipt,world,requested,16));
                var partial=envelope.verifySettled(recovered,world,requested,16,policy,physical,ColdBoundaryWalEvidence.AckMode.ANY);
                yes(partial.acknowledged().equals(Set.of(first))&&ColdBoundaryWalEvidence.sameInputs(none.inputs(),partial.inputs()),"exact SETTLED partial ACK");
                var ackDigests=new TreeMap<ChunkPos,String>();partial.inputs().projections().forEach((q,projection)->ackDigests.put(q,projection.projectionSha256()));
                recovered.appendSettledEnvelopeApplied(world,ackDigests,partial.inputs().sourceAnchors(),partial.inputs().journalSequence());
                var full=envelope.verifySettled(recovered,world,requested,16,policy,physical,ColdBoundaryWalEvidence.AckMode.ALL);
                yes(full.acknowledged().equals(ackDigests.keySet())&&ColdBoundaryWalEvidence.sameInputs(partial.inputs(),full.inputs()),"exact SETTLED ACK ALL");
            }
            var ext=p(1,0);j.appendPlacement(new PlacementRecord(new PlacementKey(world,1,ext,"fixture","changed",16,80,8,0,2),List.of(new BlockWrite(16,80,8,0,new byte[]{2})),List.of(),List.of()));
            reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16));reject(()->envelope.verify(j,world,requested,16,policy,physical));yes(j.stats().appliedChunkCount()==0,"no WAL ACK by evidence");
        }
        try(var j=new PlacementJournal(path)){reject(()->ColdBoundaryWalEvidence.readPending(j,receipt,world,requested,16));yes(j.stats().appliedChunkCount()==0,"actual cold reopen refused changed exterior");}
        System.out.println("COLD_BOUNDARY_WAL_EVIDENCE_PASS checks="+checks+" actual WAL; complete conservative source anchors, no native lease");
    }
}
