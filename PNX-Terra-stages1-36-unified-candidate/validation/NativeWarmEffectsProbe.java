package org.powernukkitx.terra.validation;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.OwnedNormalUpdateBatch;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.*;

/** Actual native warm dry normal/vertical falling-gravel effects after the
 * reusable real prepared v3 checkpoint. No production hook. */
public final class NativeWarmEffectsProbe extends NativeWalBoundFrozenSeedProbe {
    private WarmPreparedNativeCheckpoint.Held checkpoint;
    private List<Chunk> owners;
    private Map<ChunkPos,String> expectedFinal;
    private OwnedNormalUpdateBatch batch;
    private InitialPhysicsGroupReceipt initial;
    private static String terrain(Chunk c,boolean predictLanded)throws Exception{
        var h=MessageDigest.getInstance("SHA-256");h.update("pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII));
        var memo=new IdentityHashMap<BlockState,byte[]>();var ints=ByteBuffer.allocate(20);
        for(int sy=-4;sy<=19;sy++)for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<2;layer++){
            int wx=c.getX()*16+x,wz=c.getZ()*16+z,y=sy*16+ly;
            var state=predictLanded&&NativeFencedInitialPhysicsGroupProbe.pool(wx,y,wz)
                    ?NativeFencedInitialPhysicsGroupProbe.expected(wx,y,wz,layer,true):c.getBlockState(x,y,z,layer);
            byte[] canonical=memo.get(state);if(canonical==null){canonical=PnxBlockStateCodec.encode(state);memo.put(state,canonical);}
            ints.clear();ints.putInt(wx).putInt(y).putInt(wz).putInt(layer).putInt(canonical.length);
            h.update(ints.array());h.update(canonical);
        }
        return HexFormat.of().formatHex(h.digest());
    }
    private int liveActors(){return owners.stream().mapToInt(c->c.getEntities().size()).sum();}
    private int landed(){
        int n=0;
        for(var col:NativeFencedInitialPhysicsGroupProbe.COLUMNS){
            var c=owners.stream().filter(k->k.getX()==col.x()>>4&&k.getZ()==col.z()>>4).findFirst().orElseThrow();
            for(int y=NativeFencedInitialPhysicsGroupProbe.FLOOR+1;y<=NativeFencedInitialPhysicsGroupProbe.FLOOR+col.count();y++)
                if(c.getBlockState(col.x()&15,y,col.z()&15,0).getIdentifier().equals("minecraft:gravel"))n++;
        }
        return n;
    }
    @Override protected void prepareFixtureJournal(List<Chunk> chunks)throws Exception{
        super.prepareFixtureJournal(chunks);
        if(Boolean.getBoolean("pnxterra.privategroup.warmUnsupported")){
            var col=NativeFencedInitialPhysicsGroupProbe.COLUMNS.getFirst();
            var c=chunks.stream().filter(k->k.getX()==col.x()>>4&&k.getZ()==col.z()>>4).findFirst().orElseThrow();
            c.setBlockState(col.x()&15,col.start(),col.z()&15,org.powernukkitx.block.BlockWater.PROPERTIES.getDefaultState(),0);
        }
    }
    @Override protected void persistFixtureCheckpoint(List<Chunk> chunks,InitialPhysicsGroupReceipt bound,
            Map<ChunkPos,NativeFrozenTickCheckpoint.Proof> proofs,GenerationPublicationHold hold)throws Exception{
        owners=List.copyOf(chunks);initial=bound;
        checkpoint=WarmPreparedNativeCheckpoint.arm(level,runtime,claim);
        must(checkpoint.verify().receipt().equals(bound),"independent exact warm PENDING");
        if(Boolean.getBoolean("pnxterra.privategroup.warmUnsupported")){
            try{checkpoint.startDryNativeEffects();throw new AssertionError("water admitted to restricted dry warm scope");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("Unsupported private cold normal material"),"wrong material refusal "+refused);}
            must(checkpoint.verify().receipt().equals(bound)&&runtime.journal().stats().appliedChunkCount()==0,"unsupported native material changed durable PENDING");
            getLogger().info("WARM_NATIVE_UNSUPPORTED_MATERIAL_REFUSED rawPENDING=4 ACK=0");
            return;
        }
        expectedFinal=new TreeMap<>();
        for(var c:owners){
            var p=new ChunkPos(c.getX(),c.getZ());
            must(terrain(c,false).equals(bound.members().stream().filter(m->m.target().equals(p)).findFirst().orElseThrow().projectionSha256()),"independent warm baseline");
            expectedFinal.put(p,terrain(c,true));
        }
        // Independent expected complete terrain computed BEFORE any native effect.
        batch=checkpoint.startDryNativeEffects();
        try{checkpoint.settleDryNativeEffects(expectedFinal);throw new AssertionError("premature warm settle published");}
        catch(IllegalStateException refused){must(refused.getMessage().contains("not drained"),"wrong premature refusal "+refused);}
        must(runtime.journal().stats().appliedChunkCount()==0,"premature warm ACK");
        getLogger().info("WARM_NATIVE_EFFECTS_ENQUEUED_PERSISTENT_PENDING");
        getServer().getScheduler().scheduleDelayedTask(this,()->observe(0),Boolean.getBoolean("pnxterra.privategroup.warmMidCrash")?1:20);
    }
    private void observe(int round){
        try{
            must(!batch.hasFailed(),"warm native batch failed");
            for(var c:owners)must(c.hasPersistentGenerationPublicationHold()&&c.hasWarmGenerationCheckpointPin()
                    &&c.isGenerationPublicationPending()&&!c.isAvailable(),"warm publication escaped");
            int live=liveActors(),landed=landed();
            if(Boolean.getBoolean("pnxterra.privategroup.warmMidCrash")&&live>0){
                must(batch.hasStarted()&&runtime.journal().stats().appliedChunkCount()==0,"native effect before RUNNING or ACK");
                for(var c:owners)must(c.getExtraData().getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY).equals(initial.beginNativeEffects().encode()),"warm live RUNNING marker");
                ((org.powernukkitx.level.format.leveldb.LevelDBProvider)level.getProvider()).saveChunks(owners.stream().<org.powernukkitx.level.format.IChunk>map(c->c).toList());
                getLogger().info("WARM_NATIVE_EFFECTS_MID_CRASH live="+live+" landed="+landed+" holds=4 ACK=0");
                return;
            }
            if(!batch.hasStarted()||!batch.drained().isDone()||!batch.synchronousCascadesDrained().isDone()||batch.actorCascadesPending()!=0||live!=0||landed!=8){
                must(round<30,"warm native effects did not settle live="+live+" landed="+landed);
                getServer().getScheduler().scheduleDelayedTask(this,()->observe(round+1),Boolean.getBoolean("pnxterra.privategroup.warmMidCrash")?1:20);return;
            }
            must(batch.drained().join()==24&&batch.synchronousCascadesDrained().join()==48&&batch.actorCascadesProcessed()==48,"exact warm native accounting");
            for(var c:owners)must(terrain(c,false).equals(expectedFinal.get(new ChunkPos(c.getX(),c.getZ()))),"independent full final warm terrain differs");
            var wrong=new TreeMap<>(expectedFinal);wrong.put(OWNERS.getFirst(),"0".repeat(64));
            try{checkpoint.settleDryNativeEffects(wrong);throw new AssertionError("wrong independent warm terrain accepted");}
            catch(IllegalStateException refused){must(refused.getMessage().contains("independent final terrain mismatch"),"wrong warm final refusal "+refused);}
            must(runtime.journal().stats().appliedChunkCount()==0,"bad warm proof ACK");
            var settled=checkpoint.settleDryNativeEffects(expectedFinal);
            must(settled.equals(initial.beginNativeEffects().settleWithNativeEffects(ColdPendingNativePreflight.settledEffectsDigest(expectedFinal)))
                    &&runtime.journal().stats().appliedChunkCount()==4,"exact warm terminal ACK");
            for(var c:owners){
                var p=new ChunkPos(c.getX(),c.getZ());
                must(runtime.getPendingFinalization(p)==null&&!c.hasWarmGenerationCheckpointPin()&&!c.hasPersistentGenerationPublicationHold()
                        &&c.isGenerationPublicationPending()&&!c.isAvailable(),"Core warm transient fence must remain closed");
            }
            getLogger().info("WARM_NATIVE_EFFECTS_SETTLED_ACK_BEFORE_CORE_CONFIRM owners=4 direct=24 synchronous=48 actorLate=48 fullCells=786432 effects="+settled.effectsSha256());
            // Only the test emulates the existing Core publication owner.
            for(var c:owners){
                must(c.confirmGenerationPublication(),"warm Core confirmation refused");
                must(!c.confirmGenerationPublication(),"duplicate warm Core confirmation");
                c.setAvailable(true);must(c.isAvailable(),"warm Core normal availability");
            }
            getLogger().info("WARM_NATIVE_EFFECTS_CORE_CONFIRM_PASS owners=4");
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    }
}
