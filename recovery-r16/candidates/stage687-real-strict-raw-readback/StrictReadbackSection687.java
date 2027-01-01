package org.powernukkitx.terra.crosschunk.finalize;

import io.netty.buffer.Unpooled;
import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtUtils;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.bitarray.BitArray;
import org.powernukkitx.level.format.bitarray.BitArrayVersion;
import org.powernukkitx.network.NetworkConstants;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.utils.HashUtils;

import java.io.IOException;

/**
 * Stage366-derived read-only shortcut scoped to exact canonical current native states.
 * A null result asks the caller to rerun the original strict two-pass decoder from byte zero.
 * No global tag or block-state cache. All palette slots and all entries are validated.
 */
final class StrictReadbackSection687 {
    private final RawLayer[] layers;
    private StrictReadbackSection687(RawLayer[] layers) { this.layers=layers; }
    private record RawLayer(BitArray indexes, BlockState[] palette) {
        BlockState get(int index) { return palette[indexes==null?0:indexes.get(index)]; }
    }
    BlockState get(int x,int y,int z,int layer) {
        return layer>=layers.length?BlockAir.STATE:layers[layer].get((x<<8)+(z<<4)+y);
    }
    static StrictReadbackSection687 decodeCurrent(byte[] value,int y)throws IOException {
        var buf=Unpooled.wrappedBuffer(value);
        try {
            int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),storedY=buf.readByte();
            if(version!=9||layers<1||layers>2||storedY!=y)throw new IOException("unexpected subchunk header at "+y);
            var result=new RawLayer[layers];
            for(int layer=0;layer<layers;layer++){
                int header=buf.readUnsignedByte(),bits=header>>>1;
                // Same accepted native widths as the mandatory baseline validator.
                boolean allowed=switch(bits){case 0,1,2,3,4,5,6,8,16->true;default->false;};
                if((header&1)!=0||!allowed)
                    throw new IOException("invalid persistent palette header "+header);
                var format=BitArrayVersion.get(bits,true);int count=1;BitArray indexes=null;
                if(bits!=0) {
                    int[] words=new int[format.getWordsForSize(4096)];
                    for(int i=0;i<words.length;i++)words[i]=buf.readIntLE();
                    count=buf.readIntLE();
                    if(count<1||count>format.maxEntryValue+1||count>65536)
                        throw new IOException("invalid persistent palette count");
                    indexes=format.createArray(4096,words);
                    for(int i=0;i<4096;i++)if(indexes.get(i)>=count)
                        throw new IOException("out-of-range palette slot "+i);
                }
                var palette=new BlockState[count];
                try(var nbt=NbtUtils.createReaderLE(new io.netty.buffer.ByteBufInputStream(buf))){
                    for(int i=0;i<count;i++){
                        Object obj=nbt.readTag();
                        if(!(obj instanceof NbtMap tag)||tag.getString("name").isEmpty()||!tag.containsKey("states"))
                            throw new IOException("missing palette state");
                        // Original native Palette.addBlockPalette may invoke legacy conversion;
                        // unfamiliar versions/aliases are not eligible for this shortcut.
                        if(tag.getInt("version")!=NetworkConstants.BLOCK_STATE_VERSION_NO_REVISION)return null;
                        var builder=tag.toBuilder();builder.remove("version");
                        int hash=HashUtils.fnv1a_32_nbt(builder.build());
                        BlockState state=Registries.BLOCKSTATE.get(hash);
                        if(hash==-2||state==null||state.getIdentifier().equals("minecraft:unknown")
                                ||state.blockStateHash()!=hash||!state.getBlockStateTag().equals(tag))return null;
                        palette[i]=state;
                    }
                }
                result[layer]=new RawLayer(indexes,palette);
            }
            if(buf.isReadable())throw new IOException("trailing bytes in persistent palettes");
            return new StrictReadbackSection687(result);
        }catch(RuntimeException failure){throw new IOException("cannot directly decode subchunk "+y,failure);}
        finally{buf.release();}
    }
}
