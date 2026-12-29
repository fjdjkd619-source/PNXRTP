package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.io.IOException;
import java.util.*;

/** Separate journal-aware observational v3 bridge. Existing empty/frozen
 * native diagnostics remain independently buildable. */
public final class WalBoundColdPendingPreflight {
    private WalBoundColdPendingPreflight(){}
    private static void require(boolean good,String reason){if(!good)throw new IllegalStateException(reason);}
    /** V3 observational bridge: derive actual placement winners and physics
     * roots from the opened WAL, NOT from the cold native terrain. Verify the
     * separate native hashes/ticks/hold under a checked DB snapshot, then
     * recheck the journal. This never grants a lease or dispatch permission. */
    public static ColdPendingNativePreflight.Proof verify(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,Chunk> physical,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,PlacementJournal journal)throws IOException{
        Objects.requireNonNull(journal);require(expected.hasWalProjections()&&expected.phase()==InitialPhysicsGroupReceipt.Phase.PENDING,
                "exact WAL-bound PENDING receipt required");
        String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
        var digests=new TreeMap<ChunkPos,String>();var roots=new TreeMap<ChunkPos,List<PhysicsIntent>>();
        for(var p:expected.owners()){
            var records=journal.placementsFor(p);var anchors=new TreeSet<ChunkPos>();anchors.add(p);
            for(var record:records){require(world.equals(record.key().worldKey()),"foreign WAL placement world");anchors.add(record.key().anchor());}
            for(var anchor:anchors)require(journal.isAnchorCompleted(world,anchor),"incomplete WAL source anchor "+anchor);
            String digest=PlacementDigest.compute(records,p);
            require(digest.equals(journal.placementDigestFor(p))&&!journal.isChunkApplied(world,p,digest),"WAL changed or already acknowledged "+p);
            digests.put(p,digest);roots.put(p,PlacementProjection.resolvePhysics(records,p));
        }
        expected.verifyWalProjections(digests);
        var proof=ColdPendingNativePreflight.verifyWalBoundNativeReadOnly(level,expected,requested,roots,physical,frozenTicks);
        for(var e:digests.entrySet())require(e.getValue().equals(journal.placementDigestFor(e.getKey()))
                &&!journal.isChunkApplied(world,e.getKey(),e.getValue()),"WAL changed during native observation "+e.getKey());
        return proof;
    }
}
