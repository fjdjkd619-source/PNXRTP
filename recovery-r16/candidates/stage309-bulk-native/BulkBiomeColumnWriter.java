package org.powernukkitx.level.format;
import java.util.concurrent.atomic.AtomicReference;
import it.unimi.dsi.fastutil.ints.IntOpenHashSet;

/** Exact private-generation biome palette write; same IDs and snow-state set,
 * but updates distinct biome state once per ID and invalidates once per batch.
 */
public final class BulkBiomeColumnWriter {
    private BulkBiomeColumnWriter(){}
    public static void apply(Chunk chunk,int min,int max,int[] data){
        int height=max-min+1;
        if(height<=0||height>512||data.length!=256*height)throw new IllegalArgumentException("invalid biome batch");
        var failure=new AtomicReference<Throwable>();
        chunk.batchProcess(unsafe->{
            try {
                var sections=unsafe.getBiomeSections();var seen=new IntOpenHashSet();
                int minSection=unsafe.getDimensionData().getMinSectionY();
                for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++){
                    int id=data[(x*16+z)*height+y-min];
                    if(id==Integer.MIN_VALUE)continue;
                    int section=(y>>4)-minSection;
                    if(section<0||section>=sections.length)continue;
                    sections[section].set(IChunk.index(x,y&15,z),ChunkSection.boxBiomeId(id));
                    if(seen.add(id))unsafe.getBiomeState().updateBiome(id);
                }
            }catch(Throwable t){failure.set(t);}
        });
        chunk.setChanged();
        Throwable t=failure.get();
        if(t instanceof Error error)throw error;
        if(t instanceof RuntimeException runtime)throw runtime;
        if(t!=null)throw new IllegalStateException("Private biome batch failed",t);
    }
}
