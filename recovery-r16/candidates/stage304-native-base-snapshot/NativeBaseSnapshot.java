package org.powernukkitx.terra;

import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.IChunk;

/** Detached immutable references to unmodifiable native block states. Does not
 * retain the live chunk, section, provider, lock, or mutable palette.
 * Exactly two layers of the untouched native terrain.
 */
final class NativeBaseSnapshot implements TerraGenerator.BaseTerrain {
    private final int min,max;
    private final BlockState[] cells;
    private NativeBaseSnapshot(int min,int max,BlockState[] cells){
        this.min=min;this.max=max;this.cells=cells;
    }
    static NativeBaseSnapshot capture(IChunk chunk){
        int min=chunk.getDimensionData().getMinHeight(),max=chunk.getDimensionData().getMaxHeight();
        int count=Math.multiplyExact(Math.addExact(Math.subtractExact(max,min),1),512);
        if(count>512*512)throw new IllegalStateException("Native terrain snapshot exceeds bounded dimension");
        BlockState[] cells=chunk.readBlockStates(reader->{
            BlockState[] result=new BlockState[count];int i=0;
            for(int y=min;y<=max;y++)for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int l=0;l<2;l++)
                result[i++]=reader.getBlockState(x,y,z,l);
            return result;
        });
        return new NativeBaseSnapshot(min,max,cells);
    }
    public BlockState get(int x,int y,int z,int layer){
        if(y<min||y>max)return BlockAir.STATE;
        if(x<0||x>=16||z<0||z>=16||layer<0||layer>1)throw new IllegalArgumentException("Invalid native snapshot coordinate");
        return cells[((y-min)*256+x*16+z)*2+layer];
    }
    int verify(IChunk other){
        return other.readBlockStates(reader->{
            int i=0;
            for(int y=min;y<=max;y++)for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int l=0;l<2;l++){
                if(!cells[i].equals(reader.getBlockState(x,y,z,l)))
                    throw new IllegalStateException("Native snapshot independent terrain mismatch x="+x+" y="+y+" z="+z+" layer="+l);
                i++;
            }
            return i;
        });
    }
}
