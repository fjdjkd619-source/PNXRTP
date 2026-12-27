package org.powernukkitx.terra.validation;

import org.powernukkitx.block.BlockID;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.TerraGenerator;

/** Disposable exact-seed single-request experiment. Does not install on a real server. */
public final class SmokeWetTerrainProbe extends PluginBase {
    private static final int X=-1012, Z=-585;
    @Override public void onEnable() {
        getServer().getScheduler().scheduleDelayedTask(this, () -> {
            var level=getServer().getDefaultLevel();
            if (level.getSeed()!=20261227L || !(level.getGenerator() instanceof TerraGenerator gen)) {
                getLogger().error("WET-TERRAIN FAILED wrong world/seed/generator");return;
            }
            // Keep the original three dry/cave equality controls even when the main persistence
            // cross is far away. The real terrain stage emits the assertions; never synthesize logs.
            for(int[] c:new int[][]{{0,0},{-1,0},{0,-1}}) {
                level.requestChunkGenerationToState(c[0],c[1],ChunkGenerationState.NEEDS_STRUCTURE_PP)
                    .exceptionally(t->{getLogger().error("WET-TERRAIN FAILED dry-control generation",t);return null;});
            }
            // This witness is remote from every normal spawn target in this fixture.
            if (level.getChunkIfLoaded(X,Z)!=null) {getLogger().error("WET-TERRAIN FAILED witness already loaded");return;}
            level.requestChunkGenerationToState(X,Z,ChunkGenerationState.NEEDS_STRUCTURE_PP).thenAccept(chunk -> {
                if(chunk.getGenerationState()!=ChunkGenerationState.NEEDS_STRUCTURE_PP
                        ||chunk!=level.getChunkIfLoaded(X,Z))throw new IllegalStateException("wrong native stage or identity");
                var base=gen.testOnlyBaseTerrain(X,Z); int total=0,wet0=0,wet1=0,caves=0;
                for(int lx=0;lx<16;lx++)for(int lz=0;lz<16;lz++)for(int y=-64;y<=319;y++)for(int layer=0;layer<=1;layer++){
                    var actual=chunk.getBlockState(lx,y,lz,layer);var detached=base.get(lx,y,lz,layer);
                    if(!actual.equals(detached))throw new IllegalStateException("difference at "+lx+","+y+","+lz+" layer "+layer);
                    var id=actual.getIdentifier();boolean wet=BlockID.WATER.equals(id)||BlockID.FLOWING_WATER.equals(id);
                    if(wet&&layer==0)wet0++;if(wet&&layer==1)wet1++;
                    if(y<40&&layer==0&&BlockID.AIR.equals(id))caves++;total++;
                }
                if(total!=196608 || wet0+wet1==0)throw new IllegalStateException("fixture did not exercise wet terrain");
                getLogger().info("WET-TERRAIN PASS seed=20261227 chunk=-1012,-585 cellsAndLayers="+total+" waterLayer0="+wet0+" waterLayer1="+wet1+" undergroundAir="+caves);
            }).exceptionally(t->{getLogger().error("WET-TERRAIN FAILED",t);return null;});
        },1);
    }
}
