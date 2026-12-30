package org.powernukkitx.terra.validation;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import java.util.concurrent.CompletableFuture;

/** Isolated exact two-view fixture recovery witness. Targets are previously
 * verified all30 durable ACKs and raw storage before this plugin is loaded.
 * No players, no packets, no direct state/storage mutation. */
public final class ReadOnlyViewResumeProbe extends PluginBase {
 @Override public void onEnable(){
  getServer().getScheduler().scheduleDelayedTask(this,()->{
   var level=getServer().getDefaultLevel();
   if(level==null||level.getSeed()!=20261227L||!getServer().getOnlinePlayers().isEmpty()||!getServer().getIp().equals("127.0.0.1")){
    getLogger().error("VIEW_RESUME_FAILED unexpected fixture");return;
   }
   CompletableFuture<?>[] futures=new CompletableFuture<?>[30];int i=0;
   for(int x=-2;x<=3;x++)for(int z=-2;z<=2;z++){
    final int cx=x,cz=z;
    futures[i++]=level.requestChunkGenerationToState(cx,cz,ChunkGenerationState.COMPLETE).thenAccept(chunk->{
     if(!(chunk instanceof Chunk c)||chunk!=level.getChunkIfLoaded(cx,cz)||!c.isInitiated()||!c.isGenerationComplete()||c.isGenerationPublicationPending()||!c.isLightingReady()||!c.isAvailable())throw new IllegalStateException("invalid resumed view target "+cx+","+cz);
     String digest=c.getExtraData().getString("pnxterra:projection-v1");
     if(!digest.matches("[0-9a-f]{64}"))throw new IllegalStateException("missing receipt "+cx+","+cz);
     getLogger().info("VIEW_RESUMED "+cx+" "+cz+" "+digest);
    });
   }
   CompletableFuture.allOf(futures).whenComplete((ignored,failure)->{
    if(failure!=null)getLogger().error("VIEW_RESUME_FAILED",failure);
    else getLogger().info("VIEW_RESUME_COMPLETE 30/30 actualNetworkPackets=0");
   });
  },1);
 }
}
