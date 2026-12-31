package org.powernukkitx.terra;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.BulkBiomeColumnWriter;
import org.powernukkitx.terra.delegate.BulkPNXProtoChunk;
import org.powernukkitx.terra.delegate.PNXProtoChunk;
import com.dfsek.terra.api.world.chunk.generation.ChunkGenerator;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import com.dfsek.terra.api.world.info.WorldProperties;
import java.util.Arrays;
import java.util.concurrent.atomic.AtomicReference;

/** Scoped only to verified immutable P121 base terrain and private terrain stages.
 * No population, cross-chunk, actor, WAL, lighting, physics, or publication path is changed.
 */
final class BulkNativeTerrain {
    static final boolean ENABLED=Boolean.getBoolean("pnxterra.bulk.native");
    static final boolean SHADOW=Boolean.getBoolean("pnxterra.bulk.native.shadow");
    private static final java.util.concurrent.atomic.AtomicLong TERRAIN=new java.util.concurrent.atomic.AtomicLong(),BIOMES=new java.util.concurrent.atomic.AtomicLong();
    static boolean allowed(IChunk chunk,boolean immutable,boolean detached){
        return ENABLED&&immutable&&chunk instanceof Chunk c&&!c.isAvailable()&&c.getBlockEntities().isEmpty()&&c.getEntities().isEmpty()&&!c.hasPersistentGenerationPublicationHold()&&
            (detached||c.getGenerationState()==org.powernukkitx.level.generator.ChunkGenerationState.GENERATING);
    }
    static void generate(IChunk input,boolean immutable,boolean detached,ChunkGenerator generator,WorldProperties world,BiomeProvider provider,int cx,int cz){
        if(!allowed(input,immutable,detached)){
            generator.generateChunkData(new PNXProtoChunk(input),world,provider,cx,cz);return;
        }
        Chunk chunk=(Chunk)input;
        var failure=new AtomicReference<Throwable>();
        chunk.batchProcess(unsafe->{
            try {
                generator.generateChunkData(new BulkPNXProtoChunk(unsafe),world,provider,cx,cz);
            }catch(Throwable t){failure.set(t);}
        });
        chunk.setChanged();
        Throwable fail=failure.get();
        if(fail instanceof Error error)throw error;
        if(fail instanceof RuntimeException runtime)throw runtime;
        if(fail!=null)throw new IllegalStateException("Private terrain bulk failed",fail);
        long n=TERRAIN.incrementAndGet();
        if(n==1||(n&63L)==0)System.out.println("P121_BULK_TERRAIN "+n);
        if(SHADOW&&Math.floorMod(31*cx+cz,8)==0){
            Chunk reference=Chunk.builder().levelProvider(chunk.getProvider()).emptyChunk(cx,cz);
            generator.generateChunkData(new PNXProtoChunk(reference),world,provider,cx,cz);
            int count=0;
            int min=chunk.getDimensionData().getMinHeight(),max=chunk.getDimensionData().getMaxHeight();
            for(int x=0;x<16;x++)for(int z=0;z<16;z++){
                if(chunk.getHeightMap(x,z)!=reference.getHeightMap(x,z))throw new IllegalStateException("Bulk terrain height mismatch");
                for(int y=min;y<=max;y++)for(int layer=0;layer<2;layer++){
                    if(!chunk.getBlockState(x,y,z,layer).equals(reference.getBlockState(x,y,z,layer)))throw new IllegalStateException("Bulk terrain layer mismatch");
                    count++;
                }
            }
            System.out.printf("P121_BULK_TERRAIN_SHADOW x=%d z=%d layers=%d heights=256%n",cx,cz,count);
        }
    }
    static boolean biomes(IChunk input,boolean immutable,BiomeProvider provider,long seed,int cx,int cz,int min,int max){
        if(!allowed(input,immutable,false))return false;
        Chunk chunk=(Chunk)input;int h=max-min+1;
        int[] ids=new int[h*256];Arrays.fill(ids,Integer.MIN_VALUE);
        for(int x=0;x<16;x++)for(int z=0;z<16;z++){
            int offset=(x*16+z)*h;
            provider.getColumn(cx*16+x,cz*16+z,seed,min,max+1).forRanges(1,(from,to,biome)->{
                int id=(Integer)biome.getPlatformBiome().getHandle();
                for(int y=from;y<to;y++){if(y<min||y>max)throw new IllegalStateException("Biome range out of bound");ids[offset+y-min]=id;}
            });
        }
        BulkBiomeColumnWriter.apply(chunk,min,max,ids);
        long n=BIOMES.incrementAndGet();
        if(n==1||(n&63L)==0)System.out.println("P121_BULK_BIOMES "+n);
        if(SHADOW&&Math.floorMod(cx*31+cz,8)==0){
            Chunk reference=Chunk.builder().levelProvider(chunk.getProvider()).emptyChunk(cx,cz);
            for(int x=0;x<16;x++)for(int z=0;z<16;z++){
                final int lx=x,lz=z;
                provider.getColumn(cx*16+x,cz*16+z,seed,min,max+1).forRanges(1,(from,to,biome)->{
                    int id=(Integer)biome.getPlatformBiome().getHandle();
                    for(int y=from;y<to;y++)reference.setBiomeId(lx,y,lz,id);
                });
            }
            int count=0;
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++){
                if(chunk.getBiomeId(x,y,z)!=reference.getBiomeId(x,y,z))throw new IllegalStateException("Bulk biome ID mismatch");
                count++;
            }
            if(!chunk.getBiomeState().snowAccumulation().equals(reference.getBiomeState().snowAccumulation()))throw new IllegalStateException("Bulk biome snow-state mismatch");
            System.out.printf("P121_BULK_BIOME_SHADOW x=%d z=%d cells=%d snowState=exact%n",cx,cz,count);
        }
        return true;
    }
}
