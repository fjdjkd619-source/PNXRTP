package org.powernukkitx.level.generator.populator.normal;

import org.powernukkitx.level.Level;
import org.powernukkitx.level.Location;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerateContext;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.level.generator.object.structures.ObjectDesertWell;
import org.powernukkitx.level.generator.populator.Populator;
import org.powernukkitx.level.generator.populator.PopulatorStructure;
import org.powernukkitx.math.Vector3;

public class DesertWellPopulator extends Populator implements PopulatorStructure {

    public static final String NAME = "normal_desert_well";

    protected static final ObjectDesertWell WELL = new ObjectDesertWell();

    @Override
    public void apply(ChunkGenerateContext context) {
        if(!shouldGenerateStructures(context)) return;
        if(TARGET_LOCAL&&context.getGenerator().usesScopedPlayerViewStages()&&context.getGenerator() instanceof org.powernukkitx.level.generator.NativeTerrainAccess access){
            applyTargetLocal(context,access);return;
        }

        IChunk chunk = context.getChunk();
        int chunkX = chunk.getX();
        int chunkZ = chunk.getZ();
        Level level = chunk.getLevel();
        random.setSeed(level.getSeed() ^ Level.chunkHash(chunkX, chunkZ));
        int x = (chunkX << 4) + random.nextBoundedInt(15);
        int z = (chunkZ << 4) + random.nextBoundedInt(15);
        int y = level.getHeightMap(x, z) - 1;

        if(WELL.canGenerateAt(new Location(x, y, z, level))) {
            BlockManager manager = new BlockManager(level);
            WELL.generate(manager, null, new Vector3(x, y, z));
            queueObject(chunk, manager);
        }
    }


    private static final boolean TARGET_LOCAL=Boolean.getBoolean("pnxterra.fixture.targetLocalDesertWell");
    private static final boolean TRACE=Boolean.getBoolean("pnxterra.fixture.desertWellTargetTrace");
    private record WellPlan(int sx,int sz,int x,int y,int z){
        org.powernukkitx.level.generator.object.structures.utils.BoundingBox bounds(){
            return new org.powernukkitx.level.generator.object.structures.utils.BoundingBox(x-2,y-1,z-2,x+2,y+4,z+2);
        }
    }
    private record Origin(int x,int z){}
    private static final com.github.benmanes.caffeine.cache.Cache<org.powernukkitx.level.generator.Generator,
          com.github.benmanes.caffeine.cache.Cache<Long,java.util.Optional<WellPlan>>> PLANS=
          com.github.benmanes.caffeine.cache.Caffeine.newBuilder().weakKeys().maximumSize(8).executor(Runnable::run).build();
    private static Origin origin(long seed,int sx,int sz){
        var rng=new org.powernukkitx.utils.random.Xoroshiro128(seed^Level.chunkHash(sx,sz));
        return new Origin((sx<<4)+rng.nextBoundedInt(15),(sz<<4)+rng.nextBoundedInt(15));
    }
    private static java.util.Optional<WellPlan> plan(Level level,org.powernukkitx.level.generator.Generator generator,
          org.powernukkitx.level.generator.NativeTerrainAccess access,int sx,int sz,Origin origin){
        var per=PLANS.get(generator,k->com.github.benmanes.caffeine.cache.Caffeine.newBuilder().maximumSize(512).executor(Runnable::run).build());
        return per.get(Level.chunkHash(sx,sz),k->createPlan(level,access,sx,sz,origin));
    }
    private static org.powernukkitx.block.BlockState terrainState(org.powernukkitx.level.generator.NativeTerrainAccess access,int x,int y,int z){
        var t=access.nativeTerrainForPlacement(x>>4,z>>4);
        return y<t.minY()||y>t.maxY()?org.powernukkitx.block.BlockAir.STATE:t.get(x&15,y,z&15,0);
    }
    private static java.util.Optional<WellPlan> createPlan(Level level,org.powernukkitx.level.generator.NativeTerrainAccess access,int sx,int sz,Origin o){
        var terrain=access.nativeTerrainForPlacement(sx,sz);
        int x=o.x,z=o.z,y=terrain.height(x&15,z&15)-1;
        if(y<terrain.minY()||y>terrain.maxY())return java.util.Optional.empty();
        // Original ObjectDesertWell.canGenerateAt sequence and seed arithmetic
        // (x+y+z is an int addition before the long XOR). Immutable base only.
        var rng=new org.powernukkitx.utils.random.Xoroshiro128(level.getSeed()^(x+y+z));
        int biome=terrain.biome(x&15,y,z&15);
        var definition=org.powernukkitx.registry.Registries.BIOME.get(biome).second();
        if(!org.powernukkitx.registry.Registries.BIOME.containsTag(org.powernukkitx.tags.BiomeTags.DESERT,definition)||rng.nextBoundedInt(500)!=0)return java.util.Optional.empty();
        if(y>128||!terrain.get(x&15,y,z&15,0).toBlock().hasTag(org.powernukkitx.tags.BlockTags.SAND))return java.util.Optional.empty();
        for(int dx=-2;dx<=2;dx++)for(int dz=-2;dz<=2;dz++)
            if(terrainState(access,x+dx,y-1,z+dz).toBlock().isAir()&&terrainState(access,x+dx,y-2,z+dz).toBlock().isAir())return java.util.Optional.empty();
        return java.util.Optional.of(new WellPlan(sx,sz,x,y,z));
    }
    private static java.util.List<WellPlan> targetPlans(Level level,org.powernukkitx.level.generator.Generator generator,
           org.powernukkitx.level.generator.NativeTerrainAccess access,int cx,int cz){
        org.powernukkitx.level.generator.object.structures.utils.NativeReservationGeometry.requireSafeChunk(cx,cz,1);
        var out=new java.util.ArrayList<WellPlan>();
        // ±2-block native footprint, only own/adjacent source chunks.
        // The original RNG x/z alone cheaply rejects unrelated sources.
        for(int sx=cx-1;sx<=cx+1;sx++)for(int sz=cz-1;sz<=cz+1;sz++){
            var o=origin(level.getSeed(),sx,sz);
            if(!WellTargetGeometry.intersects(o.x,o.z,cx,cz))continue;
            plan(level,generator,access,sx,sz,o).ifPresent(out::add);
        }
        return java.util.List.copyOf(out);
    }
    public static java.util.List<org.powernukkitx.level.generator.object.structures.utils.BoundingBox> protectedPieceBounds(
       Level level,org.powernukkitx.level.generator.Generator generator,int cx,int cz){
        if(!TARGET_LOCAL||!generator.usesScopedPlayerViewStages()||!(generator instanceof org.powernukkitx.level.generator.NativeTerrainAccess access))return java.util.List.of();
        var plans=targetPlans(level,generator,access,cx,cz);
        return plans.stream().map(WellPlan::bounds).toList();
    }
    private void applyTargetLocal(ChunkGenerateContext context,org.powernukkitx.level.generator.NativeTerrainAccess access){
        var chunk=context.getChunk();var level=context.getLevel();int cx=chunk.getX(),cz=chunk.getZ();
        for(var p:targetPlans(level,context.getGenerator(),access,cx,cz)){
            // Invoke exact native well geometry into a detached manager; the
            // audited native generator performs only block writes, no hooks.
            var full=new BlockManager(level);
            if(!WELL.generate(full,null,new Vector3(p.x,p.y,p.z))||!full.getHooks().isEmpty())throw new IllegalStateException("native well plan contract");
            var target=new BlockManager(level);int count=0;
            for(var b:full.getBlocks()){
                int x=b.getFloorX(),y=b.getFloorY(),z=b.getFloorZ();
                if(!WellTargetGeometry.contains(p.x,p.y,p.z,x,y,z))throw new IllegalStateException("native well footprint contradiction");
                if((x>>4)!=cx||(z>>4)!=cz)continue;
                target.setBlockStateAt(x,y,z,b.layer,b.getBlockState());count++;
            }
            if(count<=0)throw new IllegalStateException("native well target slice empty");
            if(TRACE)System.out.println("P121_WELL_TARGET_LOCAL source="+p.sx+","+p.sz+" target="+cx+","+cz+" cross="+(p.sx!=cx||p.sz!=cz)+" writes="+count+" origin="+p.x+","+p.y+","+p.z);
            queueObject(chunk,target);
        }
    }

    @Override
    public String name() {
        return NAME;
    }

}
