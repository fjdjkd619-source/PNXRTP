package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import java.io.IOException;
import java.util.*;

/** Read-only V4 PENDING source-completeness evidence. A projection's existing
 * records do not prove that unseen source anchors were completed. Reconstruct
 * the exact external face set and EVERY conservative source anchor of every
 * owner and frontier using the independently verified loaded reach. No native
 * acquisition, WAL mutation, ACK, effect replay or publication authority. */
public final class ColdBoundaryWalEvidence {
    private static final int MAX_REACH=256, MAX_ENVELOPE=40, MAX_SOURCE_ANCHORS=65536;
    private ColdBoundaryWalEvidence(){}
    public record Proof(InitialPhysicsGroupReceipt receipt,String world,List<ChunkPos> requested,int reach,long journalSequence,
                        Set<ChunkPos> sourceAnchors,Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> projections){
        public Proof{requested=List.copyOf(requested);sourceAnchors=Set.copyOf(sourceAnchors);projections=Map.copyOf(projections);}
    }
    private static void must(boolean condition,String reason)throws IOException{if(!condition)throw new IOException(reason);}
    public static Proof readPending(PlacementJournal journal,InitialPhysicsGroupReceipt expected,String world,
                                    Collection<ChunkPos> requested,int independentlyVerifiedReach)throws IOException{
        Objects.requireNonNull(journal);Objects.requireNonNull(expected);Objects.requireNonNull(world);requested=List.copyOf(requested);
        must(expected.hasBoundaryProjections()&&expected.phase()==InitialPhysicsGroupReceipt.Phase.PENDING,"Exact V4 PENDING receipt required");
        String worldHash;try{worldHash=HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(world.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
        catch(java.security.NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
        must(expected.worldSha256().equals(worldHash),"Cold boundary receipt world mismatch");
        // Current supported reach is the conservative R16 256. Larger loaded
        // packs must refuse, never substitute a smaller radius. Caller must
        // obtain reach independently from the exact immutable generation inputs.
        must(independentlyVerifiedReach>=0&&independentlyVerifiedReach<=MAX_REACH,"Unsupported verified source reach");
        long sequence=journal.lastSequence();var all=new TreeSet<>(expected.owners());
        int min=Math.floorDiv(Integer.MIN_VALUE,16),max=Math.floorDiv(Integer.MAX_VALUE,16);
        for(var p:expected.owners()){
            must(p.x()>=min&&p.x()<=max&&p.z()>=min&&p.z()<=max,"Owner outside block coordinate domain");
            if(p.x()>min)all.add(new ChunkPos(p.x()-1,p.z()));if(p.x()<max)all.add(new ChunkPos(p.x()+1,p.z()));
            if(p.z()>min)all.add(new ChunkPos(p.x(),p.z()-1));if(p.z()<max)all.add(new ChunkPos(p.x(),p.z()+1));
        }
        must(all.size()<=MAX_ENVELOPE,"Cold boundary envelope exceeds bounded proof");
        var perTarget=new TreeMap<ChunkPos,Set<ChunkPos>>();var anchors=new TreeSet<ChunkPos>();
        for(var p:all){var required=CrossChunkDependencyScheduler.expectedAnchors(p,independentlyVerifiedReach,independentlyVerifiedReach);
            perTarget.put(p,required);anchors.addAll(required);must(anchors.size()<=MAX_SOURCE_ANCHORS,"Cold source anchor proof exceeds budget");}
        // Not just anchors which already have placement records. Unknown/started
        // sources may still later contribute to an apparently empty exterior.
        for(var a:anchors)must(journal.isAnchorCompleted(world,a),"Incomplete required source anchor "+a);
        var projected=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
        for(var p:all){
            var records=journal.placementsFor(p);for(var record:records){must(world.equals(record.key().worldKey()),"Foreign source world");must(perTarget.get(p).contains(record.key().anchor()),"Placement source outside verified envelope "+p);}
            String digest=PlacementDigest.compute(records,p);
            must(digest.equals(journal.placementDigestFor(p))&&!journal.isChunkApplied(world,p,digest),"Cold PENDING projection or ACK differs "+p);
            projected.put(p,new InitialPhysicsOwnerClosure.Projection(p,digest,PlacementProjection.resolvePhysics(records,p)));
        }
        must(journal.lastSequence()==sequence,"WAL changed during full cold source observation");
        expected.verifyBoundaryProjections(requested,projected);
        must(journal.lastSequence()==sequence,"WAL changed while checking cold receipt");
        return new Proof(expected,world,List.copyOf(requested),independentlyVerifiedReach,sequence,anchors,projected);
    }
    /** Recheck after a separate physical observation. The sequence check is
     * conservative (even unrelated WAL changes invalidate), not a write lock. */
    public static void verifyAgain(PlacementJournal journal,Proof proof)throws IOException{
        Objects.requireNonNull(proof);must(proof.equals(readPending(journal,proof.receipt(),proof.world(),proof.requested(),proof.reach())),"Cold boundary evidence changed before lease");
    }
}
