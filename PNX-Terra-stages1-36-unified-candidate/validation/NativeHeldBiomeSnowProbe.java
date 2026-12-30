package org.powernukkitx.terra.validation;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.registry.Registries;

import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Actual global biome weather metadata refresh against four warm private owners. */
public final class NativeHeldBiomeSnowProbe extends PluginBase{
    static final List<GenerationPublicationHold.Owner> OWNERS=List.of(new GenerationPublicationHold.Owner(18,18),new GenerationPublicationHold.Owner(18,19),new GenerationPublicationHold.Owner(19,18),new GenerationPublicationHold.Owner(19,19));
    static final GenerationPublicationHold HOLD=GenerationPublicationHold.create("5".repeat(64),OWNERS);
    private Level level;private Level.ChunkPrewarmView retain;private List<Chunk> chunks;private Chunk publicControl;private boolean red;private int biome;
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,()->{
        try{
            must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked private fixture only");
            must(getServer().getOnlinePlayers().isEmpty(),"no real players");
            red=System.getProperty("pnxterra.privategroup.mode","").equals("snow-red");
            level=getServer().getDefaultLevel();
            var futures=OWNERS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            var control=level.requestChunkGenerationToState(20,19,ChunkGenerationState.COMPLETE);
            var all=new ArrayList<>(futures);all.add(control);
            CompletableFuture.allOf(all.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                try{if(error!=null)throw new IllegalStateException(error);chunks=futures.stream().map(f->(Chunk)f.join()).toList();publicControl=(Chunk)control.join();start();}
                catch(Throwable fail){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",fail);}
            }));
        }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
    },20);}
    private int snow(Chunk c){return c.getBiomeState().snowAccumulation().get(biome);}
    private void start()throws Exception{
        var provider=(LevelDBProvider)level.getProvider();
        biome=Registries.BIOME.getBiomeDefinitions().stream().mapToInt(d->Registries.BIOME.getBiomeId(Registries.BIOME.getFromBiomeStringList(d.first())))
                .filter(id->{var d=Registries.BIOME.get(id);if(d==null||!BiomeState.isTrackedBiome(id))return false;
                    var def=d.second();var climate=def.getChunkGenData().getClimate();return def.getTemperature()<=0.15f&&def.getDownfall()>0.5f&&BiomeState.getEffectiveSnowAccumulationMax(climate)-climate.getSnowAccumulationMin()>=0.125f;})
                .filter(id->id==140).findFirst().orElseThrow(); // pinned actual red biome for independent green

        retain=level.beginChunkPrewarm();
        var all=new ArrayList<>(chunks);all.add(publicControl);
        for(Chunk c:all){
            must(retain.retainLoadedChunk(c.getX(),c.getZ())&&c.isInitiated()&&c.isGenerationComplete(),"native retained owners");
            c.setBiomeId(0,0,0,biome);
            c.getBiomeState().updateBiome(biome);
        }
        // Genuine native weather refresh updates the initial quantized state.
        for(int i=0;i<100;i++)provider.tickBiomeSnowAccumulation(0,0);
        // Read exact tracked world climate baseline to avoid relying on a stale cache.
        var field=LevelDBProvider.class.getDeclaredField("biomeSnowState");field.setAccessible(true);Object world=field.get(provider);
        var getter=world.getClass().getDeclaredMethod("getSnowAccumulation",int.class);getter.setAccessible(true);
        int start=(int)(((Float)getter.invoke(world,biome))*8.0f);
        for(Chunk c:all){c.getBiomeState().snowAccumulation().put(biome,(byte)start);c.getBiomeState().markStorageChanged();c.setChanged();}
        for(Chunk c:chunks){
            must(c.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&c.beginGenerationPublication(),"test-only private reentry");
            c.armGenerationPublicationHold(HOLD);c.getExtraData().putString("pnx:test-private-snow-phase","PENDING");
        }
        provider.getStorage().writePrivateGenerationGroupDurable(chunks);
        long[] before=chunks.stream().mapToLong(c->c.getBiomeState().getStorageChangeVersion()).toArray();
        // Advance the actual native global climate and refresh iterator, not a fake metadata setter.
        int elapsed=0;
        for(;elapsed<20000&&snow(publicControl)==start;elapsed++)provider.tickBiomeSnowAccumulation(1f,1f);
        must(snow(publicControl)!=start,"public climate did not advance");
        for(int i=0;i<200;i++)provider.tickBiomeSnowAccumulation(1f,1f);
        int current=snow(publicControl);
        if(red){
            must(chunks.stream().allMatch(c->snow(c)==current&&snow(c)!=start),"old held metadata leak not reproduced");
            for(int i=0;i<chunks.size();i++)must(chunks.get(i).getBiomeState().getStorageChangeVersion()>before[i],"held storage version changed");
            getLogger().info("HELD_BIOME_SNOW_RED biome="+biome+" initial="+start+" current="+current+" nativeWeatherTicks="+elapsed+" all4 held modified before RUNNING");return;
        }
        must(chunks.stream().allMatch(c->snow(c)==start),"held weather leaked");
        for(int i=0;i<chunks.size();i++)must(chunks.get(i).getBiomeState().getStorageChangeVersion()==before[i],"held storage version changed");
        for(Chunk c:chunks){c.getExtraData().putString("pnx:test-private-snow-phase","SETTLED");c.setChanged();}
        provider.getStorage().writePrivateGenerationGroupDurableAndReleaseHold(chunks,HOLD);
        var tick=Level.class.getDeclaredMethod("tickChunk",IChunk.class,int.class);tick.setAccessible(true);
        for(Chunk c:chunks){must(c.confirmGenerationPublication(),"durable release");c.setAvailable(true);tick.invoke(level,c,0);}
        must(chunks.stream().allMatch(c->snow(c)==current),"deferred weather did not catch-up at ordinary public tick");
        getLogger().info("HELD_BIOME_SNOW_GREEN biome="+biome+" initial="+start+" current="+current+" nativeWeatherTicks="+elapsed+" all4 deferred then resumed");
    }
}
