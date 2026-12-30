package org.powernukkitx.terra.crosschunk.physics;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.terra.crosschunk.journal.*;
import java.io.IOException;
import java.util.*;

/** Separate journal-aware v3 bridge. Existing empty/frozen native diagnostics
 * remain independently buildable. Only the existing narrow player-free,
 * actor-free, dry-native runtime scope is admitted; generalized production
 * scheduling remains unauthorized. */
public final class WalBoundColdPendingPreflight {
    private WalBoundColdPendingPreflight(){}
    private static void require(boolean good,String reason){if(!good)throw new IllegalStateException(reason);}
    private record Inputs(String world,Map<ChunkPos,String> digests,Map<ChunkPos,List<PhysicsIntent>> roots){}
    private enum AckMode{NONE,ALL,ANY}
    private static Inputs inputs(Level level,InitialPhysicsGroupReceipt expected,PlacementJournal journal,AckMode acknowledged)throws IOException{
        Objects.requireNonNull(journal);require(!expected.hasBoundaryProjections(),"V4 requires an independent cold/warm frontier lease; V3 bridge refused");
        require(expected.hasWalProjections()&&expected.phase()==InitialPhysicsGroupReceipt.Phase.PENDING,
                "exact WAL-bound PENDING receipt required");
        String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
        var digests=new TreeMap<ChunkPos,String>();var roots=new TreeMap<ChunkPos,List<PhysicsIntent>>();
        for(var p:expected.owners()){
            var records=journal.placementsFor(p);var anchors=new TreeSet<ChunkPos>();anchors.add(p);
            for(var record:records){require(world.equals(record.key().worldKey()),"foreign WAL placement world");anchors.add(record.key().anchor());}
            for(var anchor:anchors)require(journal.isAnchorCompleted(world,anchor),"incomplete WAL source anchor "+anchor);
            String digest=PlacementDigest.compute(records,p);
            require(digest.equals(journal.placementDigestFor(p))&&(acknowledged==AckMode.ANY
                    ||journal.isChunkApplied(world,p,digest)==(acknowledged==AckMode.ALL)),"WAL projection or acknowledgement changed "+p);
            digests.put(p,digest);roots.put(p,PlacementProjection.resolvePhysics(records,p));
        }
        expected.verifyWalProjections(digests);
        return new Inputs(world,Map.copyOf(digests),Map.copyOf(roots));
    }
    /** Read-only bridge; cannot by itself authorize a lease. */
    public static ColdPendingNativePreflight.Proof verify(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,Chunk> physical,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,PlacementJournal journal)throws IOException{
        var original=inputs(level,expected,journal,AckMode.NONE);
        var proof=ColdPendingNativePreflight.verifyWalBoundNativeReadOnly(level,expected,requested,original.roots(),physical,frozenTicks);
        require(original.equals(inputs(level,expected,journal,AckMode.NONE)),"WAL changed during native observation");
        return proof;
    }
    static ColdPendingNativePreflight.Proof verifyWarmPending(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,Chunk> physical,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,PlacementJournal journal,Object warmToken)throws IOException{
        var original=inputs(level,expected,journal,AckMode.NONE);
        var proof=ColdPendingNativePreflight.verifyWalBoundWarmPending(level,expected,requested,original.roots(),physical,ticks,warmToken);
        require(original.equals(inputs(level,expected,journal,AckMode.NONE)),"WAL changed during warm native checkpoint");
        return proof;
    }
    static void verifyWarmWal(Level level,InitialPhysicsGroupReceipt pending,PlacementJournal journal,boolean acknowledged)throws IOException{
        inputs(level,pending,journal,acknowledged?AckMode.ALL:AckMode.NONE);
    }
    static void acknowledgeWarmHeld(Level level,InitialPhysicsGroupReceipt pending,PlacementJournal journal)throws IOException{
        var original=inputs(level,pending,journal,AckMode.NONE);
        var ack=journal.appendSettledGroupApplied(original.world(),original.digests());
        require(ack.keySet().equals(original.digests().keySet()),"incomplete warm durable ACK");
        require(original.equals(inputs(level,pending,journal,AckMode.ALL)),"warm WAL changed after group ACK");
    }
    /** Exact v3 private lease. PENDING can activate only against independently
     * checked actual WAL inputs, and publication is fenced by a native held
     * SETTLED sync followed by durable ACKs then a second native hold release.
     * Failure in either store does not authorize ordinary initialization.
     */
    public static ColdPendingNativePreflight.Reservation reserve(Level level,InitialPhysicsGroupReceipt expected,
            Collection<ChunkPos> requested,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,PlacementJournal journal)throws IOException{
        var original=inputs(level,expected,journal,AckMode.NONE);
        var binding=new ColdPendingNativePreflight.WalBinding(){
            @Override public void verifyUnacknowledged()throws IOException{
                require(original.equals(inputs(level,expected,journal,AckMode.NONE)),"WAL changed before native group action");
            }
            @Override public void acknowledgeHeld()throws IOException{
                verifyUnacknowledged();
                var ack=journal.appendSettledGroupApplied(original.world(),original.digests());
                require(ack.keySet().equals(original.digests().keySet()),"incomplete durable group ACK");
            }
            @Override public void verifyAcknowledged()throws IOException{
                require(original.equals(inputs(level,expected,journal,AckMode.ALL)),"WAL changed after group acknowledgement");
            }
        };
        return ColdPendingNativePreflight.reserveWalBound(level,expected,requested,original.roots(),physical,ticks,binding);
    }
    /** Recover only an independently certified, exact SETTLED+hold group.
     * Native effects are never replayed. A valid WAL prefix is completed,
     * already acknowledged members are idempotent, and raw hold removal is
     * strictly after acknowledgement and before the ordinary lifecycle. */
    public static InitialPhysicsGroupReceipt recoverHeldSettled(Level level,InitialPhysicsGroupReceipt expected,
            Collection<ChunkPos> requested,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,Map<ChunkPos,String> independentlyFinalTerrain,
            PlacementJournal journal)throws Exception{
        var original=inputs(level,expected,journal,AckMode.ANY);
        return ColdPendingNativePreflight.recoverWalBoundHeldSettlement(level,expected,requested,original.roots(),physical,ticks,independentlyFinalTerrain,()->{
            require(original.equals(inputs(level,expected,journal,AckMode.ANY)),"WAL changed before held recovery ACK");
            var ack=journal.appendSettledGroupApplied(original.world(),original.digests());
            require(ack.keySet().equals(original.digests().keySet()),"incomplete held recovery ACK");
        },()->require(original.equals(inputs(level,expected,journal,AckMode.ALL)),"held recovery WAL ACK changed"));
    }
}
