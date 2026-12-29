package org.powernukkitx.terra.crosschunk.physics;

import java.io.IOException;
import java.util.*;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.security.MessageDigest;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
import org.iq80.leveldb.DB;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;

/** Read-only recovery candidate discovery from a stored native SETTLED
 * commitment. This is not admission, WAL acknowledgement or release.
 * The caller must additionally prove loaded policy, WAL source evidence,
 * raw and live terrain, queues, actor lifecycle and held publication state. */
public record NativeEnvelopeDurableRecoveryProof(
        InitialPhysicsNativeFrontierReceipt receipt,GenerationPublicationHold hold,
        GenerationEnvelopePhaseReceipt phase,Map<ChunkPos,NativeEnvelopeDurableMemberProof> members) {
    public NativeEnvelopeDurableRecoveryProof{Objects.requireNonNull(receipt);Objects.requireNonNull(hold);Objects.requireNonNull(phase);members=Map.copyOf(members);}
    private static void must(boolean pass,String message)throws IOException{if(!pass)throw new IOException(message);}
    private static CompoundTag extra(DB db,ReadOptions opt,ChunkPos p)throws IOException{
        return ColdPendingNativePreflight.compound(ColdPendingNativePreflight.required(db,opt,
                LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),1024*1024,"native durable member metadata"),false);
    }
    private static String sha(byte[] b){
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
        catch(java.security.NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
    }
    /** Check every native raw/live member while publicly unavailable. No
     * activation or WAL modification; detached held reader only. */
    public Map<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity> verifyColdPhysical(Level level,Map<ChunkPos,Chunk> physical)throws IOException{
        return verifyColdPhysical(level,physical,false);
    }
    public Map<ChunkPos,InitialPhysicsNativeFrontierReceipt.NativeIdentity> verifyColdPhysical(Level level,Map<ChunkPos,Chunk> physical,boolean pinned)throws IOException{
        must(level.getServer().isPrimaryThread()&&level.getDimension()==Level.DIMENSION_OVERWORLD
                &&level.getProvider() instanceof LevelDBProvider&&physical.keySet().equals(members.keySet()),"Wrong native durable recovery physical scope");
        var storage=((LevelDBProvider)level.getProvider()).getStorage();var db=storage.getDb();
        var seed=new TreeSet<>(members.keySet()).first();
        must(equals(read(db,seed)),"Durable native recovery metadata changed before physical proof");
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            ColdPendingNativePreflight.verifyRawLimbo(db,opt,physical.keySet());
            for(var e:new TreeMap<>(physical).entrySet()){
                var p=e.getKey();var c=e.getValue();var m=members.get(p);var expected=m.settled();
                must(level.getPhysicalChunkIfLoaded(p.x(),p.z())==c&&level.getChunkIfLoaded(p.x(),p.z())==null
                        &&c.isStorageResolved()&&c.isGenerationComplete()&&!c.isInitiated()&&!c.isAvailable()&&!c.isDiscarded()
                        &&c.hasPersistentGenerationPublicationHold()&&c.requireGenerationPublicationHold().equals(hold)&&c.hasGenerationCheckpointPin()==pinned
                        &&(expected.frozenActor()!=null||c.isColdHeldRuntimeContentFrozen())&&c.getBlockEntities().isEmpty()&&c.getEntities().isEmpty()
                        &&!storage.hasPendingLimboActors(c.getDimensionData(),p.x(),p.z()),"Native durable recovery participant changed "+p);
                var raw=extra(db,opt,p);
                must(raw.toNetwork().equals(c.getExtraData().toNetwork())
                        &&raw.getString(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY).equals(m.encode())
                        &&raw.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode())
                        &&raw.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
                        &&raw.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                        &&expected.metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(raw)),"Native durable recovery raw/live metadata differs "+p);
                var version=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),1,"chunk version");
                var finalized=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),4,"chunk finalization");
                var actorVersion=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(p.x(),p.z()),1,"actor version");
                var actors=db.get(LevelDBActorStorage.getDigestKey(p.x(),p.z(),c.getDimensionData()),opt);
                must(version.length==1&&(version[0]&255)==IChunk.VERSION&&finalized.length==4&&ByteBuffer.wrap(finalized).order(ByteOrder.LITTLE_ENDIAN).getInt()==2
                        &&actorVersion.length==1&&actorVersion[0]==0&&actors!=null&&actors.length==0,"Native durable recovery raw version/actor digest differs "+p);
                for(var unsupported:List.of(LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.LEGACY_TERRAIN))
                    must(db.get(unsupported.getKey(p.x(),p.z()),opt)==null,"Unsupported durable recovery actor/terrain "+p);
                var tile=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(p.x(),p.z()),opt);
                if(expected.frozenActor()==null)must(tile==null,"Unexpected durable recovery tile "+p);
                else{
                    must(!receipt.owners().owners().contains(p)&&tile!=null&&expected.frozenActor().equals(sha(tile)),"Native durable recovery unsupported frozen tile "+p);
                    var typed=PnxBlockEntityNbtCodec.decode(tile);
                    must(typed.getString("id").equals("Beehive")&&c.getColdHeldExteriorBeehiveNbtForFixture().equals(typed),"Native durable recovery pending exterior Beehive differs "+p);
                }
                must(ColdPendingNativePreflight.terrainDigest(p,c,db,opt,true).equals(expected.terrain())
                        &&ColdPendingNativePreflight.terrainDigest(p,c,db,opt,false).equals(expected.terrain()),"Native durable recovery raw/live final terrain differs "+p);
                // The exact V2 envelope is already bounded by the hold.
                // Keep the legacy group cap unchanged: verify every member
                // directly within this same checked native DB snapshot.
                NativeFrozenTickCheckpoint.verifyRawAndLive(c,db,opt,expected.ticks());
            }
        }
        must(equals(read(db,seed)),"Durable native recovery metadata changed after physical proof");
        return NativeEnvelopeDurableMemberProof.verifyInitialShape(receipt,members).frontier();
    }
    /** Return only exact verified retained native pending exterior tile for
     * the bounded marked retention capability. The full physical proof is
     * still required again under the exclusive pin. */
    public Map<Chunk,CompoundTag> verifiedFrozenExterior(Level level,Map<ChunkPos,Chunk> physical)throws IOException{
        verifyColdPhysical(level,physical);
        var db=((LevelDBProvider)level.getProvider()).getStorage().getDb();
        var out=new HashMap<Chunk,CompoundTag>();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var e:physical.entrySet()){
                var p=e.getKey();var m=members.get(p);var c=e.getValue();
                if(m.settled().frozenActor()==null)continue;
                var tile=ColdPendingNativePreflight.required(db,opt,LevelDBKeyUtil.BLOCK_ENTITIES.getKey(p.x(),p.z()),1024*1024,"native frozen exterior tile");
                var typed=PnxBlockEntityNbtCodec.decode(tile);
                must(m.settled().frozenActor().equals(sha(tile))&&typed.equals(c.getColdHeldExteriorBeehiveNbtForFixture()),"Cold exterior actor changed before pin");
                out.put(c,typed);
            }
        }
        must(out.size()<=1,"Unbounded actual cold exterior tile proof");
        return Map.copyOf(out);
    }
    /** Current protocol owns exact overworld-format metadata keys only;
     * callers must separately require the actual overworld provider. */
    public static NativeEnvelopeDurableRecoveryProof read(DB db,ChunkPos seed)throws IOException{
        Objects.requireNonNull(db);Objects.requireNonNull(seed);
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            var first=extra(db,opt,seed);
            var receipt=InitialPhysicsNativeFrontierReceipt.decode(first.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY));
            var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
            var phase=GenerationEnvelopePhaseReceipt.decode(first.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY));
            must(hold.contains(seed.x(),seed.z())&&phase.matches(hold)&&phase.phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED,"No native SETTLED member receipt for recovery seed");
            var members=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();
            for(var owner:hold.owners()){
                var p=new ChunkPos(owner.x(),owner.z());var raw=extra(db,opt,p);
                must(raw.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
                        &&raw.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                        &&raw.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode()),"Native durable recovery group metadata differs "+p);
                var proof=NativeEnvelopeDurableMemberProof.decode(raw.getString(NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY));
                must(proof.settled()!=null&&proof.settled().metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(raw))
                        &&members.put(p,proof)==null,"Native durable recovery member metadata differs "+p);
            }
            must(phase.effectsSha256().equals(NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,members)),
                    "Native durable recovery phase commitment differs");
            return new NativeEnvelopeDurableRecoveryProof(receipt,hold,phase,members);
        }catch(IllegalArgumentException|IllegalStateException bad){throw new IOException("Invalid native durable recovery receipt",bad);}
    }
}
