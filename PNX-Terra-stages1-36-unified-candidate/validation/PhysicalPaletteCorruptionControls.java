package org.powernukkitx.terra.crosschunk.journal;
import io.netty.buffer.Unpooled;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.registry.Registries;
import java.io.IOException;
import java.util.Arrays;
public final class PhysicalPaletteCorruptionControls {
    static void refuse(byte[] data,String label)throws Exception{
        try{VerifySmokePersistence.decodePhysicalSection(data,0);throw new AssertionError("accepted "+label);}
        catch(IOException expected){System.out.println("REJECT "+label+" "+expected.getMessage());}
    }
    public static void main(String[] args)throws Exception{
        Registries.BLOCK.init();var section=new ChunkSection((byte)0);
        var b=Unpooled.buffer();try{
            b.writeByte(9);b.writeByte(1);b.writeByte(0);section.blockLayer()[0].writeToStoragePersistent(b,BlockState::getBlockStateTag);
            byte[] good=new byte[b.readableBytes()];b.readBytes(good);VerifySmokePersistence.decodePhysicalSection(good,0);
            if(good[3]!=4)throw new AssertionError("expected native 2bit indexed test fixture");
            byte[] invalid=good.clone();invalid[4]=3;refuse(invalid,"index 3 into single-entry native palette");
            refuse(Arrays.copyOf(good,good.length-1),"truncated final palette NBT terminator");
            refuse(Arrays.copyOf(good,good.length+1),"trailing zero");
            invalid=good.clone();invalid[1]=0;refuse(invalid,"zero layers");
            System.out.println("PASS physical palette controls valid native section + four corruptions");
        }finally{b.release();}
    }
}
