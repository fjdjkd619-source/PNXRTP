package org.powernukkitx.level.generator.populator.generic;

import org.powernukkitx.block.*;
import org.powernukkitx.item.Item;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.Position;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerateContext;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.level.generator.object.RandomizableContainer;
import org.powernukkitx.level.generator.object.structures.utils.BoundingBox;
import org.powernukkitx.level.generator.object.structures.utils.StructureAabbVolumes;
import org.powernukkitx.level.generator.populator.Populator;
import org.powernukkitx.level.generator.populator.PopulatorStructure;
import org.powernukkitx.level.generator.populator.placement.StructureRandomSpreadPlacement;
import org.powernukkitx.level.generator.populator.placement.StructurePlacement;
import org.powernukkitx.level.structure.PNXStructure;
import org.powernukkitx.math.BlockFace;
import org.powernukkitx.math.BlockVector3;
import org.powernukkitx.math.NukkitMath;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.tags.BiomeTags;
import org.powernukkitx.utils.random.RandomSourceProvider;
import org.powernukkitx.utils.random.Xoroshiro128;

import java.util.List;

import static org.powernukkitx.level.generator.stages.normal.NormalTerrainStage.SEA_LEVEL;

public class PopulatorRuinedPortal extends Populator implements PopulatorStructure {

    public static final String NAME = "generic_ruined_portal";

    private static final BlockState NETHERRACK = BlockNetherrack.PROPERTIES.getDefaultState();
    private static final BlockState CRYING_OBSIDIAN = BlockCryingObsidian.PROPERTIES.getDefaultState();
    private static final BlockState POLISHED_BLACKSTONE_BRICKS = BlockPolishedBlackstoneBricks.PROPERTIES.getDefaultState();
    private static final BlockState POLISHED_BLACKSTONE_BRICK_SLAB = BlockPolishedBlackstoneBrickSlab.PROPERTIES.getDefaultState();
    private static final BlockState POLISHED_BLACKSTONE_BRICK_STAIRS = BlockPolishedBlackstoneBrickStairs.PROPERTIES.getDefaultState();
    private static final BlockState CHISELED_POLISHED_BLACKSTONE = BlockChiseledPolishedBlackstone.PROPERTIES.getDefaultState();
    private static final BlockState POLISHED_BLACKSTONE_WALL = BlockPolishedBlackstoneWall.PROPERTIES.getDefaultState();
    private static final BlockState CRACKED_POLISHED_BLACKSTONE_BRICKS = BlockCrackedPolishedBlackstoneBricks.PROPERTIES.getDefaultState();

    private static final ChestPopulator CHEST_POPULATOR = new ChestPopulator();

    public static final StructurePlacement PLACEMENT = new StructureRandomSpreadPlacement(StructurePlacement.PlacementSettings.builder()
            .salt(40552231L)
            .minDistance(15)
            .maxDistance(40)
            .build(), StructureRandomSpreadPlacement.SpreadType.LINEAR);

    private static final StructurePlacement NETHER_PLACEMENT = new StructureRandomSpreadPlacement(StructurePlacement.PlacementSettings.builder()
            .salt(40552231L)
            .minDistance(10)
            .maxDistance(25)
            .build(), StructureRandomSpreadPlacement.SpreadType.LINEAR);

    /**
     * Returns the ruined-portal placement for the dimension.
     */
    public static StructurePlacement getPlacement(int dimension) {
        return switch (dimension) {
            case Level.DIMENSION_OVERWORLD -> PLACEMENT;
            case Level.DIMENSION_NETHER -> NETHER_PLACEMENT;
            default -> null;
        };
    }

    private static final String[] PORTALS = new String[]{
            "ruined_portal/portal_1",
            "ruined_portal/portal_2",
            "ruined_portal/portal_3",
            "ruined_portal/portal_4",
            "ruined_portal/portal_5",
            "ruined_portal/portal_6",
            "ruined_portal/portal_7",
            "ruined_portal/portal_8",
            "ruined_portal/portal_9",
            "ruined_portal/portal_10"
    };
    private static final String[] GIANT_PORTALS = new String[]{
            "ruined_portal/giant_portal_1",
            "ruined_portal/giant_portal_2",
            "ruined_portal/giant_portal_3"
    };

    @Override
    public void apply(ChunkGenerateContext context) {
        if(!shouldGenerateStructures(context)) return;
        if(context.getGenerator().usesScopedPlayerViewStages()
                && context.getGenerator() instanceof org.powernukkitx.level.generator.NativeTerrainAccess access){
            applyTargetLocal(context,access);return;
        }

        IChunk chunk = context.getChunk();
        int chunkX = chunk.getX();
        int chunkZ = chunk.getZ();
        Level level = chunk.getLevel();
        int biome = chunk.getBiomeId(7, SEA_LEVEL, 7);
        StructurePlacement placement = getPlacement(level.getDimension());
        if(placement != null && placement.canGenerate(level.getSeed(), random, chunkX, chunkZ, biome)) {
            random.setSeed(level.getSeed() ^ Level.chunkHash(chunkX, chunkZ));
            int x = (chunkX << 4) + 7;
            int z = (chunkZ << 4) + 7;
            List<String> tags = Registries.BIOME.getTags(chunk.getBiomeId(7, SEA_LEVEL, 7));
            PortalHeight height = null;
            if(tags.contains(BiomeTags.DESERT)) height = PortalHeight.PARTLY_BURIED;
            else if(tags.contains(BiomeTags.JUNGLE) || tags.contains(BiomeTags.SWAMP)) height = PortalHeight.ON_LAND_SURFACE;
            else if(tags.contains(BiomeTags.MOUNTAINS)) height = random.nextBoolean() ? PortalHeight.ON_LAND_SURFACE : PortalHeight.IN_MOUNTAIN;
            else if(tags.contains(BiomeTags.OCEAN)) height = PortalHeight.ON_OCEAN_FLOOR;
            else if(tags.contains(BiomeTags.NETHER)) height = PortalHeight.IN_NETHER;
            else height = random.nextBoolean() ? PortalHeight.ON_LAND_SURFACE : PortalHeight.UNDERGROUND;
            boolean big = random.nextBoundedInt(20) == 0;
            PNXStructure structure = (PNXStructure) Registries.STRUCTURE.get(big ? GIANT_PORTALS[random.nextInt(GIANT_PORTALS.length)] : PORTALS[random.nextInt(PORTALS.length)]);
            boolean airPocket = height == PortalHeight.IN_NETHER && random.nextFloat() < 0.5f;
            int y = findSuitableY(random, level, x, z, height, airPocket, structure.getSizeX(), structure.getSizeY(), structure.getSizeZ());
            int aabbY = level.getDimension() == Level.DIMENSION_NETHER ? 1 : chunk.getHeightMap(0, 0);
            int structureX = chunkX << 4;
            int structureZ = chunkZ << 4;
            StructureAabbVolumes.addDynamic(
                    level,
                    "minecraft:ruined_portal",
                    List.of(new BoundingBox(structureX - 20, aabbY - 50, structureZ - 20, structureX + 20, aabbY + 50, structureZ + 20))
            );
            BlockManager manager = new BlockManager(level);
            structure.preparePlace(new Position(x, y, z), manager);
            for(Block block : manager.getBlocks()) {
                if (block.isAir() && shouldFillAirWithWater(level, block)) {
                    manager.setBlockStateAt(block, BlockWater.PROPERTIES.getDefaultState());
                    continue;
                }
                if(block instanceof BlockJigsaw) manager.setBlockStateAt(block, NETHERRACK);
                if(level.getBlock(block) instanceof BlockFlowingWater) {
                    //WaterLogging does not work with BlockManager. Therefore, we set the water in the level.
                    manager.getLevel().setBlockStateAt(block.getFloorX(), block.getFloorY(), block.getFloorZ(), 1, BlockWater.PROPERTIES.getDefaultState());
                }
                if (block instanceof BlockFlowingLava && level.getBlock(block.up()) instanceof BlockFlowingWater) {
                    manager.setBlockStateAt(block, BlockObsidian.PROPERTIES.getBlockState());
                }
                if(block instanceof BlockObsidian) {
                    if(random.nextInt(5) == 0) {
                        manager.setBlockStateAt(block, CRYING_OBSIDIAN);
                    }
                }
                if (block instanceof BlockMagma) {
                    manager.addHook(() -> {
                        level.getBlock(block).onUpdate(Level.BLOCK_UPDATE_NORMAL);
                    });
                }
                if(block instanceof BlockChest chest) {
                    BlockVector3 chestPos = chest.asBlockVector3();
                    manager.addHook(() -> {
                        Block worldBlock = level.getBlock(chestPos.getX(), chestPos.getY(), chestPos.getZ());
                        if (worldBlock instanceof BlockChest worldChest) {
                            CHEST_POPULATOR.create(worldChest.getOrCreateBlockEntity().getInventory(), createChestLootRandom(level, chestPos));
                        }
                    });
                }
                if (level.getDimension() == Level.DIMENSION_NETHER) {
                    if (block instanceof BlockChiseledStoneBricks) {
                        manager.setBlockStateAt(block, CHISELED_POLISHED_BLACKSTONE.setPropertyValues(block.getProperties()));
                    } else if (block instanceof BlockCrackedStoneBricks) {
                        manager.setBlockStateAt(block, CRACKED_POLISHED_BLACKSTONE_BRICKS.setPropertyValues(block.getProperties()));
                    } else if (block instanceof BlockMossyStoneBricks) {
                        manager.unsetBlockStateAt(block);
                    } else if (block instanceof BlockStoneBricks) {
                        manager.setBlockStateAt(block, POLISHED_BLACKSTONE_BRICKS);
                    } else if (block instanceof BlockStoneBrickSlab) {
                        manager.setBlockStateAt(block, POLISHED_BLACKSTONE_BRICK_SLAB.setPropertyValues(block.getProperties()));
                    } else if (block instanceof BlockStoneBrickStairs) {
                        manager.setBlockStateAt(block, POLISHED_BLACKSTONE_BRICK_STAIRS.setPropertyValues(block.getProperties()));
                    } else if (block instanceof BlockStoneBrickWall) {
                        manager.setBlockStateAt(block, POLISHED_BLACKSTONE_WALL.setPropertyValues(block.getProperties()));
                    }
                }
            }
            queueObject(chunk, manager);
        }
    }



    /** Detached target-local native plan. Terrain reads use the exact immutable
     * base and no generated neighbour. The structure template, origin RNG,
     * damaged obsidian and coordinate-seeded loot remain native. */
    private record PortalWrite(int x,int y,int z,BlockState primary,boolean water,boolean magma,boolean chest){}
    private record PortalPlan(int ox,int oz,int x,int y,int z,int sx,int sy,int sz,List<PortalWrite> writes){
        BoundingBox bounds(){return new BoundingBox(x,y,z,x+sx-1,y+sy-1,z+sz-1);}
    }
    private static final com.github.benmanes.caffeine.cache.Cache<org.powernukkitx.level.generator.Generator,
            com.github.benmanes.caffeine.cache.Cache<Long,java.util.Optional<PortalPlan>>> PORTAL_PLANS=
            com.github.benmanes.caffeine.cache.Caffeine.newBuilder().weakKeys().maximumSize(8).executor(Runnable::run).build();
    private static final boolean PORTAL_TRACE=Boolean.getBoolean("pnxterra.fixture.portalTargetLocalTrace");
     private static int maxTemplateRadius(){
        int width=1;
        for(String[] ids:new String[][]{PORTALS,GIANT_PORTALS})for(String id:ids){
            if(!(Registries.STRUCTURE.get(id) instanceof PNXStructure t))throw new IllegalStateException("Missing native portal "+id);
            width=Math.max(width,Math.max(t.getSizeX(),t.getSizeZ()));
        }
        return PortalTargetGeometry.radius(width);
    }
    private static final class TerrainRead{
        final org.powernukkitx.level.generator.NativeTerrainAccess access;
        final java.util.Map<Long,org.powernukkitx.level.generator.NativeTerrainAccess.Terrain> chunks=new java.util.HashMap<>();
        TerrainRead(org.powernukkitx.level.generator.NativeTerrainAccess access){this.access=access;}
        org.powernukkitx.level.generator.NativeTerrainAccess.Terrain chunk(int cx,int cz){
            return chunks.computeIfAbsent(Level.chunkHash(cx,cz),k->access.nativeTerrainForPlacement(cx,cz));
        }
        BlockState state(int x,int y,int z){
            var t=chunk(x>>4,z>>4);
            if(y<t.minY()||y>t.maxY())return BlockAir.STATE;
            return t.get(x&15,y,z&15,0);
        }
        boolean water(int x,int y,int z){return state(x,y,z).toBlock() instanceof BlockFlowingWater;}
        int height(int x,int z){var t=chunk(x>>4,z>>4);return Math.min(t.maxY(),t.height(x&15,z&15));}
        boolean ground(int x,int y,int z){return isOpaqueGround(state(x,y,z).toBlock());}
        boolean fillAirWithWater(int x,int y,int z){
            if(y>=SEA_LEVEL)return false;
            if(water(x,y,z))return true;
            for(BlockFace face:BlockFace.values())if(water(x+face.getXOffset(),y+face.getYOffset(),z+face.getZOffset()))return true;
            return false;
        }
    }
    private static java.util.Optional<PortalPlan> plan(Level level,org.powernukkitx.level.generator.Generator generator,
            org.powernukkitx.level.generator.NativeTerrainAccess access,int ox,int oz){
        var placement=getPlacement(level.getDimension());
        if(!(placement instanceof StructureRandomSpreadPlacement spread)||!spread.isCandidateChunk(level.getSeed(),ox,oz))return java.util.Optional.empty();
        var per=PORTAL_PLANS.get(generator,k->com.github.benmanes.caffeine.cache.Caffeine.newBuilder().maximumSize(32).executor(Runnable::run).build());
        return per.get(Level.chunkHash(ox,oz),k->createPlan(level,access,ox,oz));
    }
    private static java.util.Optional<PortalPlan> createPlan(Level level,org.powernukkitx.level.generator.NativeTerrainAccess access,int ox,int oz){
        TerrainRead read=new TerrainRead(access);var origin=read.chunk(ox,oz);
        int biome=origin.biome(7,Math.max(origin.minY(),Math.min(origin.maxY(),SEA_LEVEL)),7);
        long seed=level.getSeed();
        var random=new Xoroshiro128(seed^Level.chunkHash(ox,oz));var placement=getPlacement(level.getDimension());
        if(placement==null||!placement.canGenerate(seed,random,ox,oz,biome))return java.util.Optional.empty();
        random.setSeed(seed^Level.chunkHash(ox,oz));
        int x=(ox<<4)+7,z=(oz<<4)+7;
        List<String> tags=Registries.BIOME.getTags(biome);
        PortalHeight height;
        if(tags.contains(BiomeTags.DESERT))height=PortalHeight.PARTLY_BURIED;
        else if(tags.contains(BiomeTags.JUNGLE)||tags.contains(BiomeTags.SWAMP))height=PortalHeight.ON_LAND_SURFACE;
        else if(tags.contains(BiomeTags.MOUNTAINS))height=random.nextBoolean()?PortalHeight.ON_LAND_SURFACE:PortalHeight.IN_MOUNTAIN;
        else if(tags.contains(BiomeTags.OCEAN))height=PortalHeight.ON_OCEAN_FLOOR;
        else if(tags.contains(BiomeTags.NETHER))height=PortalHeight.IN_NETHER;
        else height=random.nextBoolean()?PortalHeight.ON_LAND_SURFACE:PortalHeight.UNDERGROUND;
        boolean big=random.nextBoundedInt(20)==0;
        var ids=big?GIANT_PORTALS:PORTALS;
        var structure=(PNXStructure)Registries.STRUCTURE.get(ids[random.nextInt(ids.length)]);
        int sx=structure.getSizeX(),sy=structure.getSizeY(),sz=structure.getSizeZ();
        if(sx<=0||sy<=0||sz<=0||sx>128||sz>128||sy>384||(long)sx*sy*sz>262144)throw new IllegalStateException("unsupported portal template");
        boolean airPocket=height==PortalHeight.IN_NETHER&&random.nextFloat()<0.5f;
        int y=detachedSuitableY(random,read,origin.minY(),x,z,height,airPocket,sx,sy,sz);
        if(y<origin.minY()||(long)y+sy-1>origin.maxY())return java.util.Optional.empty();
        var template=new BlockManager(level);
        structure.preparePlace(new Position(x,y,z,level),template);
        var writes=new java.util.ArrayList<PortalWrite>();
        // Same deterministic native BlockManager enumeration and RNG sequence.
        // Only base queries change from mutable live neighbours to detached terrain.
        for(Block block:template.getBlocks()){
            int bx=block.getFloorX(),by=block.getFloorY(),bz=block.getFloorZ();
            if(bx<x||bx>=x+sx||bz<z||bz>=z+sz||by<y||by>=y+sy)throw new IllegalStateException("native portal escaped exact template");
            BlockState state=block.getBlockState();boolean water=false,magma=false,chest=false;
            if(block.isAir()&&read.fillAirWithWater(bx,by,bz)){
                writes.add(new PortalWrite(bx,by,bz,BlockWater.PROPERTIES.getDefaultState(),false,false,false));continue;
            }
            if(block instanceof BlockJigsaw)state=NETHERRACK;
            if(read.water(bx,by,bz))water=true;
            if(block instanceof BlockFlowingLava&&read.water(bx,by+1,bz))state=BlockObsidian.PROPERTIES.getBlockState();
            if(block instanceof BlockObsidian&&random.nextInt(5)==0)state=CRYING_OBSIDIAN;
            magma=block instanceof BlockMagma;chest=block instanceof BlockChest;
            if(level.getDimension()==Level.DIMENSION_NETHER){
                if(block instanceof BlockChiseledStoneBricks)state=CHISELED_POLISHED_BLACKSTONE.setPropertyValues(block.getProperties());
                else if(block instanceof BlockCrackedStoneBricks)state=CRACKED_POLISHED_BLACKSTONE_BRICKS.setPropertyValues(block.getProperties());
                else if(block instanceof BlockMossyStoneBricks)state=null;
                else if(block instanceof BlockStoneBricks)state=POLISHED_BLACKSTONE_BRICKS;
                else if(block instanceof BlockStoneBrickSlab)state=POLISHED_BLACKSTONE_BRICK_SLAB.setPropertyValues(block.getProperties());
                else if(block instanceof BlockStoneBrickStairs)state=POLISHED_BLACKSTONE_BRICK_STAIRS.setPropertyValues(block.getProperties());
                else if(block instanceof BlockStoneBrickWall)state=POLISHED_BLACKSTONE_WALL.setPropertyValues(block.getProperties());
            }
            writes.add(new PortalWrite(bx,by,bz,state,water,magma,chest));
        }
        return java.util.Optional.of(new PortalPlan(ox,oz,x,y,z,sx,sy,sz,List.copyOf(writes)));
    }
    private static int detachedSuitableY(RandomSourceProvider random,TerrainRead read,int ymin,int x,int z,PortalHeight mode,boolean airPocket,int w,int h,int d){
        int minY=ymin+15,centerX=x+(w>>1),centerZ=z+(d>>1);
        int surface=read.height(centerX,centerZ);
        if(mode==PortalHeight.ON_OCEAN_FLOOR)while(surface>ymin&&read.water(centerX,surface,centerZ))surface--;
        int i;
        if(mode==PortalHeight.IN_NETHER){
            if(airPocket)i=NukkitMath.randomRange(random,32,100);
            else if(random.nextBoolean())i=NukkitMath.randomRange(random,27,29);
            else i=NukkitMath.randomRange(random,29,100);
        }else if(mode==PortalHeight.IN_MOUNTAIN)i=getRandomWithinInterval(random,70,surface-h);
        else if(mode==PortalHeight.UNDERGROUND)i=getRandomWithinInterval(random,minY,surface-h);
        else if(mode==PortalHeight.PARTLY_BURIED)i=surface-h+NukkitMath.randomRange(random,2,8);
        else i=surface;
        int y;for(y=i;y>minY;y--){
            int corners=0;
            if(read.ground(x,y,z))corners++;
            if(read.ground(x+w-1,y,z))corners++;
            if(read.ground(x,y,z+d-1))corners++;
            if(read.ground(x+w-1,y,z+d-1))corners++;
            if(corners>=3)return y;
        }
        return y;
    }
    private static List<PortalPlan> targetPlans(Level level,org.powernukkitx.level.generator.Generator generator,
            org.powernukkitx.level.generator.NativeTerrainAccess access,int cx,int cz){
        int r=maxTemplateRadius();
        org.powernukkitx.level.generator.object.structures.utils.NativeReservationGeometry.requireSafeChunk(cx,cz,r+1);
        var result=new java.util.ArrayList<PortalPlan>();
        for(int ox=cx-r;ox<=cx;ox++)for(int oz=cz-r;oz<=cz;oz++)
            plan(level,generator,access,ox,oz).ifPresent(p->{if(PortalTargetGeometry.intersects(p.ox,p.oz,p.sx,p.sz,cx,cz))result.add(p);});
        return List.copyOf(result);
    }
    public static List<BoundingBox> protectedPieceBounds(Level level,org.powernukkitx.level.generator.Generator generator,int cx,int cz){
        if(!generator.usesScopedPlayerViewStages()||!(generator instanceof org.powernukkitx.level.generator.NativeTerrainAccess access))return List.of();
        var boxes=targetPlans(level,generator,access,cx,cz).stream().map(PortalPlan::bounds).toList();
        if(PORTAL_TRACE&&cx==17&&cz==4)System.out.printf("P121_PORTAL_RESERVATION target=17,4 boxes=%d%n",boxes.size());
        return boxes;
    }
    private void applyTargetLocal(ChunkGenerateContext context,org.powernukkitx.level.generator.NativeTerrainAccess access){
        var chunk=context.getChunk();var level=context.getLevel();int cx=chunk.getX(),cz=chunk.getZ();
        for(var p:targetPlans(level,context.getGenerator(),access,cx,cz)){
            var target=new BlockManager(level);int count=0,water=0,loot=0;
            for(var w:p.writes){
                if((w.x>>4)!=cx||(w.z>>4)!=cz)continue;
                if(w.primary!=null){target.setBlockStateAt(w.x,w.y,w.z,w.primary);count++;}
                if(w.water){target.setBlockStateAt(w.x,w.y,w.z,1,BlockWater.PROPERTIES.getDefaultState());water++;}
                if(w.magma)target.queueTickAfterApply(w.x,w.y,w.z,1);
                if(w.chest){
                    loot++;
                    target.addHook(()->{
                        if(level.getBlock(w.x,w.y,w.z) instanceof BlockChest c&&c.getBlockEntity()==null)
                            CHEST_POPULATOR.create(c.getOrCreateBlockEntity().getInventory(),createChestLootRandom(level,new BlockVector3(w.x,w.y,w.z)));
                    });
                }
            }
            StructureAabbVolumes.addDynamic(chunk,"minecraft:ruined_portal",List.of(p.bounds()));
            if(PORTAL_TRACE)System.out.printf("P121_PORTAL_TARGET_LOCAL source=%d,%d target=%d,%d writes=%d water=%d loot=%d bounds=%d,%d,%d:%d,%d,%d%n",
                    p.ox,p.oz,cx,cz,count,water,loot,p.x,p.y,p.z,p.x+p.sx-1,p.y+p.sy-1,p.z+p.sz-1);
            queueObject(chunk,target);
        }
    }

    private static int findSuitableY(
            RandomSourceProvider random,
            Level level,
            int worldX,
            int worldZ,
            PortalHeight portalHeight,
            boolean airPocket,
            int structureWidth,
            int structureHeight,
            int structureDepth) {
        int minY = level.getMinHeight() + 15;
        int centerX = worldX + (structureWidth >> 1);
        int centerZ = worldZ + (structureDepth >> 1);
        int surfaceYAtCenter = getSurfaceY(level, centerX, centerZ, portalHeight);
        int i;
        if (portalHeight == PortalHeight.IN_NETHER) {
            if (airPocket) {
                i = NukkitMath.randomRange(random, 32, 100);
            } else if (random.nextBoolean()) {
                i = NukkitMath.randomRange(random, 27, 29);
            } else {
                i = NukkitMath.randomRange(random, 29, 100);
            }
        } else if (portalHeight == PortalHeight.IN_MOUNTAIN) {
            int k = surfaceYAtCenter - structureHeight;
            i = getRandomWithinInterval(random, 70, k);
        } else if (portalHeight == PortalHeight.UNDERGROUND) {
            int j1 = surfaceYAtCenter - structureHeight;
            i = getRandomWithinInterval(random, minY, j1);
        } else if (portalHeight == PortalHeight.PARTLY_BURIED) {
            i = surfaceYAtCenter - structureHeight + NukkitMath.randomRange(random, 2, 8);
        } else {
            i = surfaceYAtCenter;
        }

        int minCornerX = worldX;
        int minCornerZ = worldZ;
        int maxCornerX = worldX + structureWidth - 1;
        int maxCornerZ = worldZ + structureDepth - 1;

        int y;
        for (y = i; y > minY; y--) {
            int cornersOnSolidGround = 0;
            if (isOpaqueGround(level.getBlock(minCornerX, y, minCornerZ))) cornersOnSolidGround++;
            if (isOpaqueGround(level.getBlock(maxCornerX, y, minCornerZ))) cornersOnSolidGround++;
            if (isOpaqueGround(level.getBlock(minCornerX, y, maxCornerZ))) cornersOnSolidGround++;
            if (isOpaqueGround(level.getBlock(maxCornerX, y, maxCornerZ))) cornersOnSolidGround++;
            if (cornersOnSolidGround >= 3) {
                return y;
            }
        }
        return y;
    }

    private static int getSurfaceY(Level level, int x, int z, PortalHeight portalHeight) {
        int y = level.getHeightMap(x, z);
        if (portalHeight != PortalHeight.ON_OCEAN_FLOOR) {
            return y;
        }
        while (y > level.getMinHeight() && isWater(level.getBlock(x, y, z))) {
            y--;
        }
        return y;
    }

    private static boolean isWater(Block block) {
        return block instanceof BlockFlowingWater;
    }

    private static boolean shouldFillAirWithWater(Level level, Block block) {
        if (block.getFloorY() >= SEA_LEVEL) {
            return false;
        }
        if (isWater(level.getBlock(block))) {
            return true;
        }
        for (BlockFace face : BlockFace.values()) {
            if (isWater(level.getBlock(block.getSide(face)))) {
                return true;
            }
        }
        return false;
    }

    private static RandomSourceProvider createChestLootRandom(Level level, BlockVector3 pos) {
        long seed = level.getSeed();
        seed ^= 0x9E3779B97F4A7C15L * pos.getX();
        seed ^= 0xC2B2AE3D27D4EB4FL * pos.getY();
        seed ^= 0x165667B19E3779F9L * pos.getZ();
        return new Xoroshiro128(seed);
    }

    private static boolean isOpaqueGround(Block block) {
        return block.isSolid() && !block.canBeReplaced() && !block.isTransparent();
    }

    private static int getRandomWithinInterval(RandomSourceProvider random, int start, int end) {
        return start < end ? NukkitMath.randomRange(random, start, end) : end;
    }

    @Override
    public String name() {
        return NAME;
    }

    protected static class ChestPopulator extends RandomizableContainer {

        public ChestPopulator() {
            PoolBuilder pool1 = new PoolBuilder()
                    .register(new ItemEntry(Block.OBSIDIAN, 0, 2, 1, 40))
                    .register(new ItemEntry(Item.FLINT, 0, 4, 1, 40))
                    .register(new ItemEntry(Item.IRON_NUGGET, 0, 18, 9, 40))
                    .register(new ItemEntry(Item.FLINT_AND_STEEL, 40))
                    .register(new ItemEntry(Item.FIRE_CHARGE, 40))
                    .register(new ItemEntry(Item.GOLDEN_APPLE, 15))
                    .register(new ItemEntry(Item.GOLD_NUGGET, 0, 24, 4, 15))
                    .register(new ItemEntry(Item.GOLDEN_SWORD, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_AXE, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_HOE, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_SHOVEL, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_PICKAXE, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_BOOTS, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_CHESTPLATE, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_HELMET, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GOLDEN_LEGGINGS, 0, 1, 1, 15, getDefaultEnchantments()))
                    .register(new ItemEntry(Item.GLISTERING_MELON_SLICE, 0, 12, 4, 5))
                    .register(new ItemEntry(Item.GOLDEN_HORSE_ARMOR, 5))
                    .register(new ItemEntry(Block.LIGHT_WEIGHTED_PRESSURE_PLATE, 5))
                    .register(new ItemEntry(Item.GOLDEN_CARROT, 0, 12, 4, 5))
                    .register(new ItemEntry(Item.CLOCK, 5))
                    .register(new ItemEntry(Item.GOLD_INGOT, 0, 8, 2, 5))
                    .register(new ItemEntry(Block.BELL, 1))
                    .register(new ItemEntry(Item.ENCHANTED_GOLDEN_APPLE, 1))
                    .register(new ItemEntry(Block.GOLD_BLOCK, 0, 2, 1, 1));

            this.pools.put(pool1.build(), new RollEntry(8, 4, pool1.getTotalWeight()));

            PoolBuilder pool2 = new PoolBuilder()
                    .register(new ItemEntry(Block.AIR, 1))
                    .register(new ItemEntry(Block.LODESTONE, 0, 2, 1, 2));

            this.pools.put(pool2.build(), new RollEntry(1, pool2.getTotalWeight()));
        }
    }

    protected enum PortalHeight {
        ON_LAND_SURFACE,
        PARTLY_BURIED,
        ON_OCEAN_FLOOR,
        IN_MOUNTAIN,
        UNDERGROUND,
        IN_NETHER
    }
}
