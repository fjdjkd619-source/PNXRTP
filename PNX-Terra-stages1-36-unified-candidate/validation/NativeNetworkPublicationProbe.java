package org.powernukkitx.terra.validation;

import io.netty.buffer.ByteBufUtil;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.utils.ChunkException;
import java.nio.file.*;
import java.util.*;

/** Native direct encoder negative; it does not pretend to be a Bedrock client. */
public final class NativeNetworkPublicationProbe extends PluginBase {
    private static final int X=18,Z=18;
    private static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("c".repeat(64),
            List.of(new GenerationPublicationHold.Owner(X,Z),new GenerationPublicationHold.Owner(X+1,Z)));
    private Level level;
    private Level.ChunkPrewarmView retain;
    private String mode;
    private static void must(boolean condition,String message){if(!condition)throw new AssertionError(message);}
    private LevelDBProvider provider(){return (LevelDBProvider)level.getProvider();}
    private byte[] inline(int x,int z){
        var pair=provider().requestChunkData(x,z);
        try{return ByteBufUtil.getBytes(pair.first());}finally{pair.first().release();}
    }
    private byte[] sub(int x,int z){
        var data=provider().requestSubChunkModeData(x,z);
        try{return ByteBufUtil.getBytes(data.biomeData());}
        finally{data.biomeData().release();data.borderBlockData().release();}
    }
    private boolean denied(Runnable request){
        try{request.run();return false;}catch(ChunkException e){return true;}
    }
    private void checkBoth(boolean reject,String phase){
        boolean a=denied(()->inline(X,Z)),b=denied(()->sub(X,Z));
        must(a==reject&&b==reject,phase+" inline="+a+" submode="+b);
        getLogger().info("NETWORK_ENCODERS phase="+phase+" inlineRefused="+a+" subRefused="+b);
    }
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked diagnostic only");
                must(getServer().getOnlinePlayers().isEmpty(),"no real players");
                level=getServer().getDefaultLevel();mode=System.getProperty("pnxterra.privategroup.mode","");
                if(mode.startsWith("cold-")){
                    cold();return;
                }
                var first=level.requestChunkGenerationToState(X,Z,ChunkGenerationState.COMPLETE);
                var second=level.requestChunkGenerationToState(X+1,Z,ChunkGenerationState.COMPLETE);
                java.util.concurrent.CompletableFuture.allOf(first,second).whenComplete((raw,error)->
                    getServer().getScheduler().scheduleTask(this,()->{
                        try{if(error!=null)throw new IllegalStateException(error);warm((Chunk)first.join(),(Chunk)second.join());}
                        catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
                    }));
            }catch(Throwable e){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",e);}
        },20);
    }
    private void warm(Chunk c,Chunk neighbor)throws Exception{
        retain=level.beginChunkPrewarm();
        must(retain.retainLoadedChunk(X,Z)&&c.isInitiated()&&c.isAvailable(),"warm genuine public owner");
        byte[] full=inline(X,Z),biome=sub(X,Z);
        must(full.length>0&&biome.length>0&&Arrays.equals(full,inline(X,Z))&&Arrays.equals(biome,sub(X,Z)),"public repeat payload");
        must(c.getNetworkPayload()!=null,"actual inline network cache");
        must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"fixture reentry");
        must(retain.retainLoadedChunk(X+1,Z)&&neighbor.isInitiated()&&neighbor.isAvailable(),"warm neighbor");
        must(neighbor.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&neighbor.beginGenerationPublication(),"fixture neighbor reentry");
        var owners=List.of(c,neighbor);
        boolean green=mode.equals("warm-green");
        checkBoth(green,"transient-cached");
        c.releaseNetworkPayloads();must(c.getNetworkPayload()==null,"uncached path");
        checkBoth(green,"transient-uncached");
        for(Chunk owner:owners){owner.armGenerationPublicationHold(HOLD);owner.getExtraData().putString("pnx:test-network-phase","PENDING");owner.setChanged();}
        provider().getStorage().writePrivateGenerationGroupDurable(owners);
        checkBoth(green,"durable-held");
        if(mode.equals("warm-seed")){
            getLogger().info("NETWORK_HELD_SEED actual durable owner");return;
        }
        // Real atomic hold release leaves the transient gate closed until its explicit owner confirms.
        for(Chunk owner:owners)owner.getExtraData().putString("pnx:test-network-phase","SETTLED");
        provider().getStorage().writePrivateGenerationGroupDurableAndReleaseHold(owners,HOLD);
        checkBoth(green,"durable-released-not-public");
        for(Chunk owner:owners){must(owner.confirmGenerationPublication(),"confirm");owner.setAvailable(true);must(owner.isAvailable(),"available");}
        must(Arrays.equals(full,inline(X,Z))&&Arrays.equals(biome,sub(X,Z)),"released payload changed");
        getLogger().info("NETWORK_WARM_"+(green?"GREEN":"RED")+" public and released byte-identical");
    }
    private void cold(){
        boolean green=mode.equals("cold-green");
        must(provider().getLoadedChunk(X,Z)==null,"initial cold owner already loaded");
        checkBoth(green,"cold-unloaded-held");
        if(green)must(provider().getLoadedChunk(X,Z)==null,"encoder loaded hidden world");
        // Explicit physical load is for the storage/recovery controller only.
        Chunk c=(Chunk)provider().getChunk(X,Z,false);
        must(c!=null&&c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isInitiated(),"raw physical hold");
        checkBoth(green,"cold-loaded-held");
        must(!c.isInitiated()&&!c.isAvailable()&&c.hasPersistentGenerationPublicationHold(),"encoder published owner");
        must(level.getChunkIfLoaded(X,Z)==null,"ordinary cold visibility");
        getLogger().info("NETWORK_COLD_"+(green?"GREEN":"RED")+" raw hold preserved");
    }
}
