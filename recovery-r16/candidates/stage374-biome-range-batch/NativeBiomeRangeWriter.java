package org.powernukkitx.level.format;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import it.unimi.dsi.fastutil.ints.IntOpenHashSet;
import io.netty.buffer.Unpooled;

/** Complete native biome-id palette writes in exactly x,z,y order on the
 * verified private GENERATING chunk. Box once per contiguous run, update
 * idempotent native snow biome state once per distinct id. */
public final class NativeBiomeRangeWriter {
    private NativeBiomeRangeWriter(){}
    public static void apply(Chunk chunk,int min,int max,int[] ids){
        int h=max-min+1;
        if(h<=0||h>512||ids.length!=256*h)throw new IllegalArgumentException("invalid biome batch");
        var failure=new AtomicReference<Throwable>();boolean[] changed={false};
        chunk.batchProcess(unsafe->{
            try{
                var sections=unsafe.getBiomeSections();var seen=new IntOpenHashSet();
                int minSection=unsafe.getDimensionData().getMinSectionY();
                for(int x=0;x<16;x++)for(int z=0;z<16;z++){
                    int offset=(x*16+z)*h,indexBase=(x<<8)+(z<<4);
                    for(int i=0;i<h;){
                        int id=ids[offset+i],end=i+1;
                        while(end<h&&ids[offset+end]==id)end++;
                        if(id!=Integer.MIN_VALUE){
                            Integer boxed=ChunkSection.boxBiomeId(id);
                            for(int j=i;j<end;){
                                int y=min+j,section=(y>>4)-minSection,localY=y&15;
                                int stop=Math.min(end,j+16-localY);
                                if(section>=0&&section<sections.length){
                                    var palette=sections[section];boolean first=seen.add(id);
                                    for(int k=j;k<stop;k++){palette.set(indexBase+localY+k-j,boxed);changed[0]=true;if(first){unsafe.getBiomeState().updateBiome(id);first=false;}}
                                }
                                j=stop;
                            }
                        }
                        i=end;
                    }
                }
            }catch(Throwable t){failure.set(t);}
        });
        if(changed[0])chunk.setChanged();
        Throwable t=failure.get();if(t instanceof Error error)throw error;if(t instanceof RuntimeException runtime)throw runtime;if(t!=null)throw new IllegalStateException("Private biome range failed",t);
    }
    public static byte[][] paletteBytes(Chunk chunk){
        var out=new AtomicReference<byte[][]>();var failure=new AtomicReference<Throwable>();
        chunk.batchProcess(unsafe->{
            try{
                var sections=unsafe.getBiomeSections();byte[][] result=new byte[sections.length][];
                for(int i=0;i<sections.length;i++){
                    var buffer=Unpooled.buffer();try{
                        sections[i].writeToStorageRuntime(buffer,id->id,null);
                        byte[] data=new byte[buffer.readableBytes()];buffer.readBytes(data);result[i]=data;
                    }finally{buffer.release();}
                }
                out.set(result);
            }catch(Throwable t){failure.set(t);}
        });
        Throwable t=failure.get();if(t instanceof Error error)throw error;if(t instanceof RuntimeException runtime)throw runtime;if(t!=null)throw new IllegalStateException("Native biome palette check failed",t);
        return out.get();
    }
}
