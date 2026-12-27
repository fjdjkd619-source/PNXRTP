package org.powernukkitx.terra.crosschunk.journal;

import io.netty.buffer.Unpooled;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import java.io.IOException;
import java.nio.file.*;
import java.util.Arrays;

/** Negative control. Only ever opens a NEW copy of the exact stopped seed-20261227 fixture.
 * The existing central placement must be TUFF. Change a single block to STONE without changing its receipt. */
public final class MakePhysicalWinnerNegativeCopy {
    public static void main(String[] args) throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("stopped fixture DB absent-destination");
        Path source=Path.of(args[0]).toRealPath(), out=Path.of(args[1]).toAbsolutePath().normalize();
        if(out.startsWith(source)||Files.exists(out,LinkOption.NOFOLLOW_LINKS))throw new IOException("need entirely new copy outside source");
        Files.createDirectory(out);
        try(var files=Files.list(source)){for(var f:files.toList()){
            if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS))throw new IOException("unsupported DB entry");
            Files.copy(f,out.resolve(f.getFileName()));
        }}
        Registries.BLOCK.init();
        try(DB db=new Iq80DBFactory().open(out.toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW))){
            var key=LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(0,0,-4);var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(0,0);
            var receipt=db.get(meta);if(receipt==null)throw new IOException("missing fixture marker");
            byte[] original=db.get(key);var section=VerifySmokePersistence.decodePhysicalSection(original,-4);
            var previous=section.getBlockState(0,2,10,0);
            if(!previous.getIdentifier().equals("minecraft:tuff"))throw new IOException("expected fixture tuff not "+previous);
            var stone=Registries.BLOCK.getBlockProperties("minecraft:stone").getDefaultState();
            section.setBlockState(0,2,10,stone,0);
            var buf=Unpooled.buffer();
            try{
                buf.writeByte(9);int layers=Byte.toUnsignedInt(original[1]);buf.writeByte(layers);buf.writeByte(-4);
                for(int l=0;l<layers;l++)section.blockLayer()[l].writeToStoragePersistent(buf,BlockState::getBlockStateTag);
                byte[] changed=new byte[buf.readableBytes()];buf.readBytes(changed);
                var check=VerifySmokePersistence.decodePhysicalSection(changed,-4);
                var old=VerifySmokePersistence.decodePhysicalSection(original,-4);int diff=0;
                for(int x=0;x<16;x++)for(int y=0;y<16;y++)for(int z=0;z<16;z++)for(int l=0;l<2;l++)
                    if(!check.getBlockState(x,y,z,l).equals(old.getBlockState(x,y,z,l)))diff++;
                if(diff!=1||!check.getBlockState(0,2,10,0).equals(stone))throw new IOException("negative control physical delta not one");
                db.put(key,changed,new WriteOptions().sync(true));
                if(!Arrays.equals(receipt,db.get(meta)))throw new IOException("changed chunk receipt");
                System.out.println("NEGATIVE COPY exactly one persisted cell changed: (0,-62,10,layer0) tuff -> stone; same projection metadata.");
            }finally{buf.release();}
        }
    }
}
