package org.powernukkitx.terra;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.IChunk;
import java.util.Arrays;

/** Exact, immutable two-layer vertical runs. No retained live chunk/palette.
 * Identity-based runs preserve every native state reference and geometry.
 */
final class RleBaseTerrain implements TerraGenerator.BaseTerrain {
    private static final boolean CURSOR=Boolean.getBoolean("pnxterra.rle.cursor");
    private static final boolean CURSOR_SHADOW=Boolean.getBoolean("pnxterra.rle.cursor.shadow");
    private static final java.util.concurrent.atomic.AtomicLong REPLAYS=new java.util.concurrent.atomic.AtomicLong();
    private final int min,max;
    private final int[] starts;
    private final short[] ends;
    private final BlockState[] states;
    private RleBaseTerrain(int min,int max,int[] starts,short[] ends,BlockState[] states){
        this.min=min;this.max=max;this.starts=starts;this.ends=ends;this.states=states;
    }
    static RleBaseTerrain capture(IChunk chunk){
        int min=chunk.getDimensionData().getMinHeight(),max=chunk.getDimensionData().getMaxHeight();
        if(max<min||max-min>=512)throw new IllegalStateException("RLE height out of bound");
        return chunk.readBlockStates(reader->{
            int[] starts=new int[513];short[] ends=new short[4096];BlockState[] states=new BlockState[4096];int n=0,k=0;
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int layer=0;layer<2;layer++){
                starts[k++]=n;
                var current=reader.getBlockState(x,min,z,layer);
                for(int y=min+1;y<=max+1;y++){
                    BlockState next=y<=max?reader.getBlockState(x,y,z,layer):null;
                    if(y<=max&&next==current)continue;
                    if(n==states.length){ends=Arrays.copyOf(ends,n*2);states=Arrays.copyOf(states,n*2);}
                    ends[n]=(short)(y-min-1);states[n++]=current;current=next;
                }
            }
            starts[512]=n;
            return new RleBaseTerrain(min,max,starts,Arrays.copyOf(ends,n),Arrays.copyOf(states,n));
        });
    }
    long retainedBytes(){return 512L+starts.length*4L+ends.length*2L+states.length*8L;}
    public BlockState get(int x,int y,int z,int layer){
        if(y<min||y>max)return BlockAir.STATE;
        if(x<0||x>15||z<0||z>15||layer<0||layer>1)throw new IllegalArgumentException("RLE read coordinate");
        int column=(x*16+z)*2+layer,rel=y-min;
        int lo=starts[column],hi=starts[column+1]-1;
        while(lo<hi){int mid=(lo+hi)>>>1;if(ends[mid]>=rel)hi=mid;else lo=mid+1;}
        return states[lo];
    }
    int verify(IChunk other){
        return other.readBlockStates(reader->{
            int n=0;
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++)for(int layer=0;layer<2;layer++){
                if(!get(x,y,z,layer).equals(reader.getBlockState(x,y,z,layer)))throw new IllegalStateException("RLE native terrain mismatch");
                n++;
            }
            return n;
        });
    }
    private void replayCursor(IChunk target){
        int checked=0;
        for(int x=0;x<16;x++)for(int z=0;z<16;z++){
            int column=(x*16+z)*2;
            int baseStart=starts[column],fluidStart=starts[column+1];
            int bi=fluidStart-1,fi=starts[column+2]-1;
            for(int y=max;y>=min;y--){
                int rel=y-min;
                while(bi>baseStart&&ends[bi-1]>=rel)bi--;
                while(fi>fluidStart&&ends[fi-1]>=rel)fi--;
                BlockState base=states[bi],fluid=states[fi];
                if(CURSOR_SHADOW){if(base!=get(x,y,z,0)||fluid!=get(x,y,z,1))throw new IllegalStateException("RLE cursor exact state identity mismatch");checked+=2;}
                // Preserve native order: y descending, then layer0 then layer1.
                if(!BlockAir.STATE.equals(base))target.setBlockState(x,y,z,base,0);
                if(!BlockAir.STATE.equals(fluid))target.setBlockState(x,y,z,fluid,1);
            }
        }
        long n=REPLAYS.incrementAndGet();if(n==1||(n&31)==0||CURSOR_SHADOW)System.out.printf("P121_RLE_CURSOR replays=%d exactCells=%d shadow=%b%n",n,checked,CURSOR_SHADOW);
    }
    boolean replayIntoIfEmpty(IChunk target){
        if(target.getDimensionData().getMinHeight()!=min||target.getDimensionData().getMaxHeight()!=max)return false;
        boolean empty=target.readBlockStates(reader->{
            for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=min;y<=max;y++)for(int layer=0;layer<2;layer++)
                if(!BlockAir.STATE.equals(reader.getBlockState(x,y,z,layer)))return false;
            return true;
        });
        if(!empty)return false;
        if(CURSOR){replayCursor(target);return true;}
        // Same immutable base block states on the private GENERATING chunk only.
        // Setting layer zero first in each column matches the normal terrain layout.
        for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int y=max;y>=min;y--)for(int layer=0;layer<2;layer++){
            BlockState state=get(x,y,z,layer);
            if(!BlockAir.STATE.equals(state))target.setBlockState(x,y,z,state,layer);
        }
        return true;
    }
}
