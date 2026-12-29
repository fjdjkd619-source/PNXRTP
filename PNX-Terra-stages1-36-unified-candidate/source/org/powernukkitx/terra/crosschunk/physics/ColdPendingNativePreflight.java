package org.powernukkitx.terra.crosschunk.physics;

import io.netty.buffer.Unpooled;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.iq80.leveldb.DB;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.migration.leveldb.LevelDBMigrationVersionStore;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.nbt.tag.Tag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.PhysicsIntent;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

/**
 * Read-only proof of a narrow actor/tile/tick-free native PENDING checkpoint.
 * The verify() observation alone DOES NOT grant initialization, retention,
 * replay, publication or recovery rights. The explicit reservation revalidates
 * physical/DB identities immediately before a narrow private native runtime;
 * general recovery and publication remain deliberately closed.
 *
 * The supplied receipt must independently bind the fully canonical native
 * two-layer terrain digests below, not an ordinary WAL placement-only hash.
 * This is a separate v9 native proof contract for the overworld, not a way
 * to reinterpret a historical production journal or RUNNING receipt.
 */
public final class ColdPendingNativePreflight {
    private static final String TERRAIN_DOMAIN="pnxterra-group-native-terrain-v1\0";
    private static final int MAX_METADATA=1024*1024, MAX_SECTION=2*1024*1024;
    private static final List<LevelDBKeyUtil> UNSUPPORTED=List.of(LevelDBKeyUtil.BLOCK_ENTITIES,
            LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.PENDING_TICKS,LevelDBKeyUtil.RANDOM_TICKS,LevelDBKeyUtil.LEGACY_TERRAIN);
    public record Proof(InitialPhysicsGroupReceipt receipt,GenerationPublicationHold hold,Map<ChunkPos,String> terrainSha256,long inspectedCells,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks){
        public Proof{terrainSha256=Map.copyOf(terrainSha256);frozenTicks=Map.copyOf(frozenTicks);}
    }
    /** Implemented only by the journal-aware bridge. No authority from
     * observed native data alone for a v3 receipt. */
    interface WalBinding{
        void verifyUnacknowledged()throws IOException;
        void acknowledgeHeld()throws IOException;
        void verifyAcknowledged()throws IOException;
    }
    /** A verified retention scope; explicit private runtime activation does not authorize public initialization or hold release. */
    public static final class Reservation implements AutoCloseable {
        private final Level.ColdGenerationReservation nativeReservation;
        private final Proof proof;
        private final Level level;
        private final List<ChunkPos> requested;
        private final Map<ChunkPos,List<PhysicsIntent>> roots;
        private final Map<ChunkPos,Chunk> physical;
        private final WalBinding wal;
        private Reservation(Level.ColdGenerationReservation nativeReservation,Proof proof,Level level,
                Collection<ChunkPos> requested,Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,WalBinding wal){
            this.wal=wal;this.nativeReservation=nativeReservation;this.proof=proof;this.level=level;this.requested=List.copyOf(requested);
            var copy=new TreeMap<ChunkPos,List<PhysicsIntent>>();roots.forEach((p,r)->copy.put(p,List.copyOf(r)));this.roots=Map.copyOf(copy);
            this.physical=Map.copyOf(physical);
        }
        public Proof proof(){nativeReservation.requireExactColdOwners();return proof;}
        /** Revalidate the checked native PENDING snapshot under the same pins
         * immediately before entering the private runtime. This does not
         * permit ordinary initialization or release the durable hold. */
        public void activatePrivateRuntime()throws IOException{
            nativeReservation.requireExactColdOwners();
            if(wal!=null)wal.verifyUnacknowledged();
            require(verify(level,proof.receipt(),requested,roots,physical,proof.frozenTicks()).equals(proof),"cold native proof changed before activation");
            if(wal!=null)wal.verifyUnacknowledged();
            nativeReservation.activate();
        }
        public <T> T inPrivateRuntime(java.util.concurrent.Callable<T> operation)throws Exception{
            return nativeReservation.inPrivateRuntime(operation);
        }
        /** Complete the narrow native cold group only against independently
         * certified final per-owner full terrain digests. Native raw readback
         * runs after the atomic storage transaction and before public init.
         * This remains a private diagnostic contract, not general recovery. */
        public InitialPhysicsGroupReceipt settlePrivateRuntime(org.powernukkitx.level.OwnedNormalUpdateBatch batch,
                Map<ChunkPos,String> independentlyExpectedFinalTerrain)throws Exception{
            var expected=Map.copyOf(independentlyExpectedFinalTerrain);
            require(expected.keySet().equals(physical.keySet())&&expected.values().stream().allMatch(v->v.matches("[0-9a-f]{64}")),
                    "incomplete final native terrain proof");
            var running=proof.receipt().beginNativeEffects();
            var settled=running.settleWithNativeEffects(settledEffectsDigest(expected));
            Level.ColdGenerationReservation.SettlementCheckpoint before=()->{
                verifySettlementSnapshot(level,proof,physical,running,expected,false,false);
                if(wal!=null)wal.verifyUnacknowledged();
                for(Chunk c:physical.values()){
                    c.getExtraData().putString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY,settled.encode());
                    c.setChanged();
                }
            };
            Level.ColdGenerationReservation.SettlementCheckpoint after=()->{
                verifySettlementSnapshot(level,proof,physical,settled,expected,true,true);
                if(wal!=null)wal.verifyAcknowledged();
            };
            if(wal==null)nativeReservation.commitSettled(batch,before,after);
            else nativeReservation.commitSettledWithHeldCheckpoint(batch,before,()->{
                // First native sync: exact settled terrain AND all holds still
                // present. The WAL ACK may now be made durable. Only then may
                // the second native sync remove holds.
                verifySettlementSnapshot(level,proof,physical,settled,expected,true,false);
                wal.acknowledgeHeld();
                wal.verifyAcknowledged();
            },after);
            return settled;
        }
        @Override public void close(){nativeReservation.close();}
    }
    public static String settledEffectsDigest(Map<ChunkPos,String> finalTerrain){
        MessageDigest hash=sha();hash.update("pnxterra-group-native-effects-v1\0".getBytes(StandardCharsets.US_ASCII));
        for(var e:new TreeMap<>(finalTerrain).entrySet()){
            hash.update(ByteBuffer.allocate(8).putInt(e.getKey().x()).putInt(e.getKey().z()).array());
            hash.update(HexFormat.of().parseHex(e.getValue()));
        }
        return hex(hash.digest());
    }

    private static void verifySettlementSnapshot(Level level,Proof initial,Map<ChunkPos,Chunk> physical,
            InitialPhysicsGroupReceipt receipt,Map<ChunkPos,String> finalTerrain,boolean durableFinal,boolean released)throws IOException{
        verifySettlementSnapshot(level,initial,physical,receipt,finalTerrain,durableFinal,released,null,null);
    }
    static void verifyWarmSettlementSnapshot(Level level,Proof initial,Map<ChunkPos,Chunk> physical,
            InitialPhysicsGroupReceipt receipt,Map<ChunkPos,String> finalTerrain,boolean durableFinal,boolean released,
            Object token,Level.WarmGenerationEffects beforeFirst)throws IOException{
        require(initial.receipt().hasWalProjections()&&token!=null,"warm v3 receipt/token required");
        verifySettlementSnapshot(level,initial,physical,receipt,finalTerrain,durableFinal,released,token,beforeFirst);
    }
    private static void verifySettlementSnapshot(Level level,Proof initial,Map<ChunkPos,Chunk> physical,
            InitialPhysicsGroupReceipt receipt,Map<ChunkPos,String> finalTerrain,boolean durableFinal,boolean released,
            Object warmToken,Level.WarmGenerationEffects beforeFirst)throws IOException{
        require(!initial.receipt().hasBoundaryProjections()&&!receipt.hasBoundaryProjections(),"V4 requires independently pinned frontier settlement");
        var provider=(LevelDBProvider)level.getProvider();
        var storage=provider.getStorage();DB db=storage.getDb();
        if(beforeFirst!=null)beforeFirst.verifyQueuedBeforeFirstEffect();
        else require(!level.hasQueuedNormalUpdatesForColdOwners(physical.values()),"settlement normal queue not empty");
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            verifyRawLimbo(db,opt,physical.keySet());
            for(var p:initial.receipt().owners()){
                Chunk c=physical.get(p);
                require((warmToken==null?level.isScopedColdGenerationOwner(c)&&!c.isInitiated():
                        c.isInitiated()&&c.matchesWarmGenerationCheckpoint(warmToken,released?null:initial.hold()))
                        &&!c.isAvailable()&&level.getPhysicalChunkIfLoaded(p.x(),p.z())==c
                        &&c.getEntities().isEmpty()&&c.getBlockEntities().isEmpty()
                        &&!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"settlement owner/actor scope changed "+p);
                var extra=compound(required(db,opt,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),MAX_METADATA,"settlement extra data"),false);
                require(LevelDBMigrationVersionStore.isRuntimeCurrent(extra)&&!extra.contains("pendingNormalTickBlocks")
                        &&!c.getExtraData().contains("pendingNormalTickBlocks"),"cold settlement metadata changed "+p);
                require(extra.getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                        &&c.getExtraData().getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY).equals(receipt.encode()),"cold settlement raw/live receipt mismatch "+p);
                if(released)require(!extra.contains(GenerationPublicationHold.EXTRA_DATA_KEY)
                        &&!c.hasPersistentGenerationPublicationHold()&&!c.getExtraData().contains(GenerationPublicationHold.EXTRA_DATA_KEY),
                        "cold settlement durable hold not released "+p);
                else require(extra.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(initial.hold().encode())
                        &&c.requireGenerationPublicationHold().equals(initial.hold()),"cold settlement hold mismatch "+p);
                byte[] version=required(db,opt,LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),1,"settlement chunk version");
                require(version.length==1&&(version[0]&255)==IChunk.VERSION,"settlement native chunk version");
                byte[] fin=required(db,opt,LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),4,"settlement finalization");
                require(fin.length==4&&ByteBuffer.wrap(fin).order(ByteOrder.LITTLE_ENDIAN).getInt()==2,"settlement raw not DONE");
                byte[] actorVersion=required(db,opt,LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(p.x(),p.z()),1,"settlement actor version");
                byte[] digest=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),c.getDimensionData()),opt);
                require(actorVersion.length==1&&actorVersion[0]==0&&digest!=null&&digest.length==0,"cold settlement actor digest changed "+p);
                for(var unsupported:UNSUPPORTED)if(!hasFrozenQueue(initial.frozenTicks(),unsupported))
                    require(db.get(unsupported.getKey(p.x(),p.z()),opt)==null,"cold settlement raw unsupported "+unsupported+" "+p);
                if(!initial.frozenTicks().isEmpty())NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,initial.frozenTicks().get(p));
                if(warmToken!=null&&!released)require(NativeFrozenTickCheckpoint.captureWarm(level,c).equals(initial.frozenTicks().get(p)),"warm settlement full tick identity changed "+p);
                String raw=terrainDigest(p,c,db,opt,true),live=terrainDigest(p,c,db,opt,false);
                require(raw.equals(durableFinal?finalTerrain.get(p):initial.terrainSha256().get(p)),"cold settlement raw terrain mismatch "+p);
                require(live.equals(finalTerrain.get(p)),"cold settlement independent final terrain mismatch "+p);
            }
        }
        if(beforeFirst!=null)beforeFirst.verifyQueuedBeforeFirstEffect();
        else require(!level.hasQueuedNormalUpdatesForColdOwners(physical.values()),"settlement normal queue changed during snapshot");

    }

    /** Pin exactly the physical group before the checked raw snapshot. A failed
     * proof closes the pin, never the serialized hold. A separate verified
     * activation is mandatory before any native runtime scope. */
    public static Reservation reserve(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical)throws IOException{
        return reserve(level,expected,requested,independentlyClosedRoots,physical,Map.of(),null);
    }
    /** Separate v2 entry point: only an independently supplied complete warm
     * checkpoint can be pinned; no observed cold data manufactures authority. */
    public static Reservation reserveFrozen(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks)throws IOException{
        require(!frozenTicks.isEmpty(),"missing independent frozen tick receipt");
        return reserve(level,expected,requested,independentlyClosedRoots,physical,frozenTicks,null);
    }
    static Reservation reserveWalBound(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,WalBinding wal)throws IOException{
        require(expected.hasWalProjections()&&!frozenTicks.isEmpty(),"exact v3 receipt required");
        return reserve(level,expected,requested,roots,physical,frozenTicks,Objects.requireNonNull(wal));
    }
    private static Reservation reserve(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,WalBinding wal)throws IOException{
        Objects.requireNonNull(expected);frozenTicks=Map.copyOf(frozenTicks);
        require(!expected.hasBoundaryProjections(),"V4 frontier lease required; legacy native reservation refused");
        require(expected.phase()==InitialPhysicsGroupReceipt.Phase.PENDING&&expected.hasWalProjections()==(wal!=null)&&expected.hasFrozenTicks()==!frozenTicks.isEmpty(),"native PENDING receipt/queue mode mismatch");
        physical=Map.copyOf(physical);
        require(physical.keySet().equals(Set.copyOf(expected.owners())),"exact reservation owners missing or extra");
        var hold=GenerationPublicationHold.create(hashString(expected.encode()),expected.owners().stream()
                .map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        if(!frozenTicks.isEmpty())require(hold.equals(NativeFrozenTickCheckpoint.requireBoundHold(expected,frozenTicks)),"frozen group hold mismatch");
        var reservation=frozenTicks.isEmpty()?level.reserveColdGenerationOwners(hold,physical.values())
                :level.reserveColdGenerationOwnersWithFrozenTicks(hold,physical.values());
        try{
            if(wal!=null)wal.verifyUnacknowledged();
            Proof proof=verify(level,expected,requested,independentlyClosedRoots,physical,frozenTicks);
            if(wal!=null)wal.verifyUnacknowledged();
            reservation.requireExactColdOwners();
            return new Reservation(reservation,proof,level,requested,independentlyClosedRoots,physical,wal);
        }catch(IOException|RuntimeException|Error failure){
            reservation.close();throw failure;
        }
    }

    private ColdPendingNativePreflight(){}
    private static void require(boolean good,String reason){if(!good)throw new IllegalStateException(reason);}
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String hex(byte[] value){return HexFormat.of().formatHex(value);}
    private static String hashString(String value){return hex(sha().digest(value.getBytes(StandardCharsets.UTF_8)));}

    public static Proof verify(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical)throws IOException{
        require(!expected.hasWalProjections(),"v3 requires independent WAL-bound read-only verification");
        return verify(level,expected,requested,independentlyClosedRoots,physical,Map.of());
    }
    public static Proof verifyFrozen(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks)throws IOException{
        require(!frozenTicks.isEmpty()&&!expected.hasWalProjections(),"v2 frozen receipt required");
        return verify(level,expected,requested,independentlyClosedRoots,physical,frozenTicks);
    }
    /** Native half of v3 observation; only the separate WAL-bound verifier
     * combines this with independently revalidated placement roots/digests.
     * No dispatch or lease authorization. */
    static Proof verifyWalBoundNativeReadOnly(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks)throws IOException{
        require(expected.hasWalProjections(),"v3 native proof required");
        return verify(level,expected,requested,roots,physical,frozenTicks);
    }
    /** Separate read-only SETTLED+hold proof. Requires independently supplied
     * final terrain; the observed cold receipt alone is not authority. */
    static Proof verifyWalBoundHeldSettlement(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,Map<ChunkPos,String> finalTerrain)throws IOException{
        require(expected.hasWalProjections()&&!ticks.isEmpty()&&!finalTerrain.isEmpty(),"exact held v3 final proof required");
        return verifyCheckpoint(level,expected,requested,roots,physical,ticks,finalTerrain,null);
    }
    /** Exact pin before observation, no public scope or effect replay. */
    static InitialPhysicsGroupReceipt recoverWalBoundHeldSettlement(Level level,InitialPhysicsGroupReceipt expected,
            Collection<ChunkPos> requested,Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,Map<ChunkPos,String> independentlyFinalTerrain,
            Level.ColdGenerationReservation.SettlementCheckpoint completeOrVerifyAck,
            Level.ColdGenerationReservation.SettlementCheckpoint verifyAck)throws Exception{
        physical=Map.copyOf(physical);ticks=Map.copyOf(ticks);var finalTerrain=Map.copyOf(independentlyFinalTerrain);
        require(!expected.hasBoundaryProjections(),"V4 frontier lease required; legacy held recovery refused");
        require(expected.hasWalProjections()&&!ticks.isEmpty()&&!finalTerrain.isEmpty()
                &&physical.keySet().equals(Set.copyOf(expected.owners())),"exact held v3 recovery owners");
        var hold=NativeFrozenTickCheckpoint.requireBoundHold(expected,ticks);
        var reservation=level.reserveColdGenerationOwnersWithFrozenTicks(hold,physical.values());
        var owners=physical;
        Proof proof;
        try{
            proof=verifyWalBoundHeldSettlement(level,expected,requested,roots,owners,ticks,finalTerrain);
            reservation.requireExactColdOwners();
        }catch(IOException|RuntimeException|Error failure){reservation.close();throw failure;}
        var receipt=expected.beginNativeEffects().settleWithNativeEffects(settledEffectsDigest(finalTerrain));
        // No try-with-resources after activation: an uncertain active failure
        // must never drop its pins or fall back to individual persistence.
        try{
            reservation.releaseVerifiedHeldSettlement(()->{
                verifySettlementSnapshot(level,proof,owners,receipt,finalTerrain,true,false);
                completeOrVerifyAck.run();verifyAck.run();
            },()->{
                verifySettlementSnapshot(level,proof,owners,receipt,finalTerrain,true,true);
                verifyAck.run();
            });
            return receipt;
        }catch(Exception|Error failure){
            // Pre-activation refusal can safely unpin; activated close rejects
            // and keeps the durable quarantine. Preserve the primary error.
            try{reservation.close();}catch(RuntimeException|Error refusal){if(refusal!=failure)failure.addSuppressed(refusal);}
            throw failure;
        }
    }
    private static boolean hasFrozenQueue(Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,LevelDBKeyUtil key){
        return !frozenTicks.isEmpty()&&(key==LevelDBKeyUtil.PENDING_TICKS||key==LevelDBKeyUtil.RANDOM_TICKS);
    }
    private static boolean eligible(Chunk c,Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks){
        return frozenTicks.isEmpty()?c.isColdHeldRuntimeContentEmpty():c.isColdHeldRuntimeContentFrozen();
    }
    private static Proof verify(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks)throws IOException{
        return verifyCheckpoint(level,expected,requested,independentlyClosedRoots,physical,frozenTicks,Map.of(),null);
    }

    static Proof verifyWalBoundWarmPending(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,Object warmToken)throws IOException{
        require(expected.hasWalProjections()&&!ticks.isEmpty(),"warm exact v3 pending proof required");
        return verifyCheckpoint(level,expected,requested,roots,physical,ticks,Map.of(),Objects.requireNonNull(warmToken));
    }
    private static Proof verifyCheckpoint(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,Map<ChunkPos,String> finalTerrain,Object warmToken)throws IOException{
        return verifyCheckpoint(level,expected,requested,independentlyClosedRoots,physical,frozenTicks,finalTerrain,warmToken,null);
    }
    /** Read-only warm V4 PENDING proof with independently current complete
     * WAL frontier. No reserve, release, effects or recovery admission. */
    static Proof verifyWalBoundWarmBoundaryPending(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> roots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> ticks,Object warmToken,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> independentlyExpectedWal)throws IOException{
        require(expected.hasBoundaryProjections()&&Boolean.getBoolean("pnxterra.privategroup.boundaryReceiptOnlyTest"),"V4 marked observation only");
        return verifyCheckpoint(level,expected,requested,roots,physical,ticks,Map.of(),Objects.requireNonNull(warmToken),Map.copyOf(independentlyExpectedWal));
    }
    private static Proof verifyCheckpoint(Level level,InitialPhysicsGroupReceipt expected,Collection<ChunkPos> requested,
            Map<ChunkPos,List<PhysicsIntent>> independentlyClosedRoots,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> frozenTicks,Map<ChunkPos,String> finalTerrain,Object warmToken,
            Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> independentlyExpectedWal)throws IOException{
        Objects.requireNonNull(level);Objects.requireNonNull(expected);frozenTicks=Map.copyOf(frozenTicks);finalTerrain=Map.copyOf(finalTerrain);
        boolean settled=!finalTerrain.isEmpty();
        require(expected.hasBoundaryProjections()==(independentlyExpectedWal!=null),"V4 frontier proof required; legacy checkpoint verification refused");
        if(independentlyExpectedWal!=null){require(warmToken!=null&&!settled,"V4 only observational warm PENDING");expected.verifyBoundaryProjections(requested,independentlyExpectedWal);}
        require(expected.phase()==InitialPhysicsGroupReceipt.Phase.PENDING&&expected.hasFrozenTicks()==!frozenTicks.isEmpty(),"native PENDING receipt/queue mode mismatch");
        if(settled)require(expected.hasWalProjections()&&finalTerrain.keySet().equals(Set.copyOf(expected.owners()))
                &&finalTerrain.values().stream().allMatch(v->v.matches("[0-9a-f]{64}")),"exact independent held final terrain required");
        var expectedDurable=settled?expected.beginNativeEffects().settleWithNativeEffects(settledEffectsDigest(finalTerrain)):expected;

        require(level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode(),"exclusive primary-thread diagnostic scope only");
        require(level.getDimension()==0&&level.getDimensionData().getMinSectionY()==-4&&level.getDimensionData().getMaxSectionY()==19,"unsupported native dimension/height");
        require(level.getProvider() instanceof LevelDBProvider,"native LevelDB provider required");
        var provider=(LevelDBProvider)level.getProvider();
        String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
        require(expected.worldSha256().equals(hashString(world)),"world mismatch");
        var keys=Set.copyOf(expected.owners());physical=Map.copyOf(physical);requested=List.copyOf(requested);
        require(physical.keySet().equals(keys)&&independentlyClosedRoots.keySet().equals(keys),"exact owner set missing or extra");
        var hold=GenerationPublicationHold.create(hashString(expected.encode()),expected.owners().stream()
                .map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        if(!frozenTicks.isEmpty())require(hold.equals(NativeFrozenTickCheckpoint.requireBoundHold(expected,frozenTicks)),"frozen group hold mismatch");
        require(!level.hasQueuedNormalUpdatesForColdOwners(physical.values()),"runtime normal queue contains a cold owner");
        var storage=provider.getStorage();DB db=storage.getDb();
        var receipts=new TreeMap<ChunkPos,String>();
        var terrains=new TreeMap<ChunkPos,String>();
        var projections=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
        // One checked consistent DB snapshot for every physical owner and global limbo.
        try(var snapshot=db.getSnapshot()){
            var options=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            verifyRawLimbo(db,options,keys);
            for(var p:expected.owners()){
                Chunk c=physical.get(p);
                require(c.getProvider()==provider&&level.getPhysicalChunkIfLoaded(p.x(),p.z())==c
                        &&c.getX()==p.x()&&c.getZ()==p.z()&&(warmToken==null?eligible(c,frozenTicks):c.matchesWarmGenerationCheckpoint(warmToken,hold)),
                        "not exact empty cold-held native owner "+p);
                require(!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"runtime limbo actor "+p);
                var rawExtra=required(db,options,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),MAX_METADATA,"extra data");
                CompoundTag extra=compound(rawExtra,false);
                require(LevelDBMigrationVersionStore.isRuntimeCurrent(extra),"unsupported native chunk migration");
                require(!extra.contains("pendingNormalTickBlocks")&&!c.getExtraData().contains("pendingNormalTickBlocks"),"unsupported persisted/loaded normal tick records "+p);
                require(extra.containsString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY)&&extra.containsString(GenerationPublicationHold.EXTRA_DATA_KEY),"missing native receipt/hold strings");
                String receipt=extra.getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY);
                String encodedHold=extra.getString(GenerationPublicationHold.EXTRA_DATA_KEY);
                require(receipt.equals(c.getExtraData().getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY)),"raw/live receipt differs "+p);
                require(encodedHold.equals(hold.encode())&&c.requireGenerationPublicationHold().equals(hold),"raw/live hold differs "+p);
                receipts.put(p,receipt);
                byte[] version=required(db,options,LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),1,"chunk version");
                require(version.length==1&&(version[0]&255)==IChunk.VERSION,"unsupported native chunk version");
                byte[] finalized=required(db,options,LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),4,"finalization");
                require(finalized.length==4&&ByteBuffer.wrap(finalized).order(ByteOrder.LITTLE_ENDIAN).getInt()==2,"raw chunk not exactly DONE "+p);
                byte[] actorVersion=required(db,options,LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(p.x(),p.z()),1,"actor version");
                require(actorVersion.length==1&&actorVersion[0]==0,"unsupported actor digest version "+p);
                byte[] digest=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),c.getDimensionData()),options);
                require(digest!=null&&digest.length==0,"missing/nonempty native actor digest "+p);
                for(var unsupported:UNSUPPORTED)if(!hasFrozenQueue(frozenTicks,unsupported))
                    require(db.get(unsupported.getKey(p.x(),p.z()),options)==null,"unsupported raw "+unsupported+" "+p);
                if(!frozenTicks.isEmpty())NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,options,frozenTicks.get(p));
                if(warmToken!=null)require(NativeFrozenTickCheckpoint.captureWarm(level,c).equals(frozenTicks.get(p)),"warm native full tick checkpoint differs "+p);
                String raw=terrainDigest(p,c,db,options,true);
                String live=terrainDigest(p,c,db,options,false);
                require(raw.equals(live),"raw/live two-layer terrain differs "+p);
                String baseline=expected.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256();
                require(raw.equals(settled?finalTerrain.get(p):baseline),(settled?"native independent held final terrain differs ":"native baseline terrain differs ")+p);
                if(settled)require(receipt.equals(expectedDurable.encode()),"native held SETTLED effect receipt differs "+p);
                terrains.put(p,raw);
                projections.put(p,new InitialPhysicsOwnerClosure.Projection(p,baseline,List.copyOf(independentlyClosedRoots.get(p))));
            }
            require((independentlyExpectedWal==null?InitialPhysicsGroupReceipt.recover(expected,receipts):InitialPhysicsGroupReceipt.recoverWithBoundary(expected,receipts,world,requested,projections,independentlyExpectedWal))==(settled?InitialPhysicsGroupReceipt.Recovery.NATIVE_EFFECTS_SETTLED:InitialPhysicsGroupReceipt.Recovery.DISPATCH_NOT_STARTED),
                    settled?"raw common receipt is not exact held SETTLED":"raw common receipt is not exact PENDING");
            if(independentlyExpectedWal==null)expected.verifyInputs(world,requested,projections);
            else expected.verifyInputsWithBoundary(world,requested,projections,independentlyExpectedWal);
        }
        // Observational recheck only; there is still no mutation lease.
        for(var p:expected.owners()){
            Chunk c=physical.get(p);
            require(level.getPhysicalChunkIfLoaded(p.x(),p.z())==c&&(warmToken==null?eligible(c,frozenTicks):c.matchesWarmGenerationCheckpoint(warmToken,hold))
                    &&c.requireGenerationPublicationHold().equals(hold)
                    &&!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"native cold owner changed during preflight "+p);
        }
        require(!level.hasQueuedNormalUpdatesForColdOwners(physical.values()),"runtime normal queue changed during preflight");
        return new Proof(expected,hold,terrains,(long)keys.size()*24L*4096L*2L,frozenTicks);
    }

    static byte[] required(DB db,ReadOptions options,byte[] key,int cap,String label){
        byte[] bytes=db.get(key,options);require(bytes!=null&&bytes.length<=cap,"missing/oversized raw "+label);return bytes;
    }
    static CompoundTag compound(byte[] bytes,boolean littleEndian)throws IOException{
        var in=new ByteArrayInputStream(bytes);
        try(var reader=littleEndian?NbtUtils.createReaderLE(in):NbtUtils.createReader(in)){
            Object value=reader.readTag();require(value instanceof NbtMap&&in.available()==0,"noncanonical/trailing raw NBT");
            return CompoundTag.fromNetwork((NbtMap)value);
        }
    }
    static void verifyRawLimbo(DB db,ReadOptions options,Set<ChunkPos> owners)throws IOException{
        var raw=required(db,options,"Overworld".getBytes(StandardCharsets.UTF_8),MAX_METADATA,"Overworld limbo");
        CompoundTag root=compound(raw,true);
        require(root.containsCompound("data"),"missing native dimension data");
        CompoundTag data=root.getCompound("data");
        require(data.containsList("LimboEntities"),"missing raw limbo");
        var list=data.getList("LimboEntities",CompoundTag.class);
        require(list.size()<=4096&&(list.size()==0||list.type==Tag.TAG_Compound),"oversized/malformed raw limbo");
        var seen=new HashSet<ChunkPos>();
        for(var bucket:list.getAll()){
            require(bucket.containsInt("ChunkX")&&bucket.containsInt("ChunkZ")&&bucket.containsList("EntityTagList"),"malformed raw limbo bucket");
            var p=new ChunkPos(bucket.getInt("ChunkX"),bucket.getInt("ChunkZ"));
            require(seen.add(p),"duplicate raw limbo bucket");
            var actors=bucket.getList("EntityTagList",CompoundTag.class);
            require(actors.size()==0||actors.type==Tag.TAG_Compound,"malformed raw limbo actor list");
            require(!owners.contains(p)||actors.size()==0,"raw limbo actor "+p);
        }
    }

    private static ChunkSection decode(byte[] payload,int sy){
        if(payload==null)return null;
        require(payload.length<=MAX_SECTION,"oversized native subchunk");
        var buf=Unpooled.wrappedBuffer(payload);
        try{
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),stored=buf.readByte();
            require(version==9&&stored==sy&&layers>=1&&layers<=2,"unsupported native subchunk version/layers");
            var section=new ChunkSection((byte)sy);
            for(int l=0;l<layers;l++)section.blockLayer()[l].readFromStoragePersistent(buf,h->{
                BlockState state=Registries.BLOCKSTATE.get(h);
                require(state!=null&&!state.getIdentifier().equals("minecraft:unknown"),"unknown raw native block");return state;
            });
            require(!buf.isReadable(),"trailing native subchunk");return section;
        }finally{buf.release();}
    }
    /** Diagnostic warm capture only: full canonical two-layer terrain, not
     * a substitute for the ordinary WAL projection or a recovery permission. */
    public static String capturePrivateTerrain(Level level,Chunk c)throws IOException{
        require(level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode()
                &&level.getDimension()==0&&level.getDimensionData().getMinSectionY()==-4&&level.getDimensionData().getMaxSectionY()==19
                &&level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c&&c.getLevel()==level&&c.isInitiated()
                &&c.isGenerationComplete()&&c.isStorageResolved()&&c.isGenerationPublicationPending()&&!c.isAvailable()&&!c.isDiscarded(),
                "not exact warm private terrain owner");
        return terrainDigest(new ChunkPos(c.getX(),c.getZ()),c,null,null,false);
    }

    /** Bounded full native raw/live enumeration of actual held diagnostic
     * differences. Observation only; no prediction or publication permission. */
    static List<String> captureRawLiveDifferences(ChunkPos p,Chunk c,DB db,ReadOptions options)throws IOException{
        var out=new ArrayList<String>();
        for(int sy=-4;sy<=19;sy++){
            var section=decode(db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(p.x(),p.z(),sy),options),sy);
            for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<2;layer++){
                var raw=section==null?BlockAir.STATE:section.getBlockState(x,ly,z,layer);
                var live=c.getBlockState(x,sy*16+ly,z,layer);
                if(!raw.equals(live)){
                    require(out.size()<4096,"actual native diff limit");
                    out.add((p.x()*16+x)+"\t"+(sy*16+ly)+"\t"+(p.z()*16+z)+"\t"+layer+"\t"+raw.getIdentifier()+"\t"+HexFormat.of().formatHex(PnxBlockStateCodec.encode(raw))+"\t"+live.getIdentifier()+"\t"+HexFormat.of().formatHex(PnxBlockStateCodec.encode(live)));
                }
            }
        }
        return List.copyOf(out);
    }
    static String terrainDigest(ChunkPos p,Chunk c,DB db,ReadOptions options,boolean raw)throws IOException{
        MessageDigest hash=sha();hash.update(TERRAIN_DOMAIN.getBytes(StandardCharsets.US_ASCII));
        var memo=new IdentityHashMap<BlockState,byte[]>();var coords=ByteBuffer.allocate(20);
        for(int sy=-4;sy<=19;sy++){
            ChunkSection section=raw?decode(db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(p.x(),p.z(),sy),options),sy):null;
            for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<2;layer++){
                int wx=Math.addExact(Math.multiplyExact(p.x(),16),x),wz=Math.addExact(Math.multiplyExact(p.z(),16),z),y=sy*16+ly;
                BlockState state=raw?(section==null?BlockAir.STATE:section.getBlockState(x,ly,z,layer)):c.getBlockState(x,y,z,layer);
                byte[] canonical=memo.get(state);if(canonical==null){canonical=PnxBlockStateCodec.encode(state);memo.put(state,canonical);}
                coords.clear();coords.putInt(wx).putInt(y).putInt(wz).putInt(layer).putInt(canonical.length);
                hash.update(coords.array());hash.update(canonical);
            }
        }
        return hex(hash.digest());
    }
}
