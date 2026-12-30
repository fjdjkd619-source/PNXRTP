package org.powernukkitx.terra.validation;

import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.block.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.plugin.PluginBase;
import java.io.ByteArrayInputStream;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

/** Native cold quarantine/atomic release only; no production recovery caller. */
public final class NativePersistentGenerationHoldProbe extends PluginBase {
    static final List<GenerationPublicationHold.Owner> OWNERS=List.of(
        new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19),
        new GenerationPublicationHold.Owner(19,18),new GenerationPublicationHold.Owner(19,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("a".repeat(64),OWNERS);
    static final String KEY=GenerationPublicationHold.EXTRA_DATA_KEY, PHASE="pnx:test-private-hold-phase";
    private Level level;
    private Level.ChunkPrewarmView retain;
    private String mode;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    interface Checked{void run()throws Exception;}
    static void reject(Checked checked,String message)throws Exception{
        try{checked.run();}catch(java.io.IOException|IllegalStateException|IllegalArgumentException ex){return;}
        throw new AssertionError(message);
    }
    private LevelDBProvider provider(){return (LevelDBProvider)level.getProvider();}
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked diagnostic only");
                must(getServer().getOnlinePlayers().isEmpty(),"no real players");
                level=getServer().getDefaultLevel();
                must(level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0,"fixture world");
                mode=System.getProperty("pnxterra.privategroup.mode","");
                List<CompletableFuture<IChunk>> futures=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
                CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                    try{
                        if(Set.of("inspect-held","inspect-held-boolean-red","inspect-held-boolean-green").contains(mode)) {inspectHeld(futures);return;}
                        if(error!=null)throw new IllegalStateException("normal generation failed",error);
                        List<Chunk> chunks=futures.stream().map(f->(Chunk)f.join()).toList();
                        if(mode.equals("inspect-released")){inspectReleased(chunks);return;}
                        fresh(chunks);
                    }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
                }));
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        },20);
    }
    private NbtMap raw(GenerationPublicationHold.Owner p)throws Exception{
        byte[] bytes=provider().getStorage().getDb().get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),new ReadOptions().verifyChecksums(true));
        must(bytes!=null,"missing raw extra data");
        try(var reader=NbtUtils.createReader(new ByteArrayInputStream(bytes))){return (NbtMap)reader.readTag();}
    }
    private void rawPhase(String phase,boolean held)throws Exception{
        for(var p:OWNERS){
            NbtMap n=raw(p);must(n.getString(PHASE).equals(phase),"raw phase mismatch");
            must(n.containsKey(KEY)==held,"raw hold presence mismatch");
            if(held)must(n.getString(KEY).equals(HOLD.encode()),"raw hold mismatch");
        }
    }
    private void fresh(List<Chunk> chunks)throws Exception{
        retain=level.beginChunkPrewarm();
        for(Chunk c:chunks){
            must(c.isInitiated()&&c.isLoaded()&&c==level.getChunkIfLoaded(c.getX(),c.getZ()),"exact native owner");
            must(retain.retainLoadedChunk(c.getX(),c.getZ()),"retain");
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION),"test-only reentry");
            must(c.beginGenerationPublication(),"begin");
            c.armGenerationPublicationHold(HOLD);
            c.getExtraData().putString(PHASE,"PENDING");
            c.setBlockState(8,195,8,BlockStone.PROPERTIES.getDefaultState(),0);c.setChanged();
            must(!c.confirmGenerationPublication()&&!c.isAvailable(),"hold allowed publication");
        }
        var storage=provider().getStorage();
        storage.writePrivateGenerationGroupDurable(chunks);rawPhase("PENDING",true);
        reject(()->storage.writeChunkDurable(chunks.getFirst()),"single save accepted");
        reject(()->storage.writePrivateGenerationGroupDurable(chunks.subList(0,3)),"subset save accepted");
        reject(()->storage.writePrivateGenerationGroupDurableAndReleaseHold(chunks.subList(0,3),HOLD),"subset release accepted");
        var wrong=GenerationPublicationHold.create("b".repeat(64),OWNERS);
        reject(()->storage.writePrivateGenerationGroupDurableAndReleaseHold(chunks,wrong),"foreign release accepted");
        rawPhase("PENDING",true);
        if(mode.equals("seed-hold")){getLogger().info("NATIVE_HOLD_PENDING_RAW four exact holds; single/subset/foreign rejected");return;}
        must(mode.equals("fresh-release"),"unknown mode");
        for(var c:chunks){c.getExtraData().putString(PHASE,"SETTLED");c.setBlockState(8,195,8,BlockGoldBlock.PROPERTIES.getDefaultState(),0);c.setChanged();}
        storage.writePrivateGenerationGroupDurableAndReleaseHold(chunks,HOLD);
        rawPhase("SETTLED",false);
        for(var c:chunks)must(!c.hasPersistentGenerationPublicationHold()&&c.isGenerationPublicationPending()&&!c.isAvailable(),"runtime fence released prematurely");
        getLogger().info("NATIVE_HOLD_SETTLED_RAW four hold markers removed in one native batch; transient fence remains");
    }
    private void inspectHeld(List<CompletableFuture<IChunk>> futures)throws Exception{
        rawPhase("PENDING",true);
        int falseLoaded=0, falseNoCreate=0, falseCreate=0;
        for(int i=0;i<OWNERS.size();i++){
            var p=OWNERS.get(i);var f=futures.get(i);
            must(f.isCompletedExceptionally(),"cold COMPLETE request resolved");
            try{f.join();throw new AssertionError("cold complete returned");}catch(CompletionException ex){must(ex.toString().contains("hold"),"unexpected cold failure "+ex);}
            must(level.getChunkIfLoaded(p.x(),p.z())==null&&level.getChunk(p.x(),p.z(),false)==null,"ordinary cold lookup exposed held owner");
            reject(()->level.getChunk(p.x(),p.z(),true),"create exposed held owner");
            var async=level.getChunkAsync(p.x(),p.z(),false);
            must(async.isCompletedExceptionally(),"ordinary async exposed held owner");
            var physical=(Chunk)level.getPhysicalChunkIfLoaded(p.x(),p.z());
            must(physical!=null&&physical.hasPersistentGenerationPublicationHold()&&physical.requireGenerationPublicationHold().equals(HOLD)
                    &&!physical.isInitiated()&&!physical.isAvailable()&&physical.isGenerationPublicationPending(),"cold physical owner not quarantined");
            must(physical.getBlockState(8,195,8,0).getIdentifier().equals("minecraft:stone"),"cold raw terrain differs");
            if(!mode.equals("inspect-held")) {
                if(!level.isChunkLoaded(p.x(),p.z()))falseLoaded++;
                if(!level.loadChunk(p.x(),p.z(),false))falseNoCreate++;
                if(!level.loadChunk(p.x(),p.z(),true))falseCreate++;
                must(provider().isChunkLoaded(p.x(),p.z())&&level.getPhysicalChunkIfLoaded(p.x(),p.z())==physical
                    &&!physical.isInitiated()&&!physical.isAvailable(),"physical owner lost or initialized by boolean APIs");
            }
        }
        rawPhase("PENDING",true);
        getLogger().info("NATIVE_HOLD_COLD_QUARANTINE four COMPLETE requests rejected; four public lookups hidden; no actor initialization; exact raw markers");
        if(mode.equals("inspect-held-boolean-red")){
            must(falseLoaded==0&&falseNoCreate==0&&falseCreate==0,"old Core did not reproduce boolean false-success");
            getLogger().info("NATIVE_HOLD_BOOLEAN_RED falseSuccess=12/12 physical=4 raw=4");
        }else if(mode.equals("inspect-held-boolean-green")){
            must(falseLoaded==4&&falseNoCreate==4&&falseCreate==4,"held owner boolean API reported loaded");
            getLogger().info("NATIVE_HOLD_BOOLEAN_GREEN refused=12/12 physical=4 raw=4");
        }
    }
    private void inspectReleased(List<Chunk> chunks)throws Exception{
        rawPhase("SETTLED",false);
        for(var c:chunks){
            must(c.isInitiated()&&!c.hasPersistentGenerationPublicationHold()&&!c.isGenerationPublicationPending()
                    &&c==level.getChunkIfLoaded(c.getX(),c.getZ()),"released owner not normal");
            must(c.getBlockState(8,195,8,0).getIdentifier().equals("minecraft:gold_block"),"released terrain differs");
            must(level.isChunkLoaded(c.getX(),c.getZ())&&level.loadChunk(c.getX(),c.getZ(),false)
                &&level.loadChunk(c.getX(),c.getZ(),true),"ordinary released owner boolean lookup failed");
        }
        getLogger().info("NATIVE_HOLD_COLD_RELEASE four ordinary COMPLETE owners; four gold markers; zero durable holds");
    }
}
