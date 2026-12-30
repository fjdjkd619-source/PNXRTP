package org.powernukkitx.terra.validation;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.registry.Registries;
import java.nio.file.*;
import java.util.Comparator;

/** Offline independent native DB readback; never opens original stopped DB. */
public final class InspectPrivateGroupCheckpoint {
    public static void main(String[] args)throws Exception{
        if(args.length!=2||!java.util.Set.of("old","new").contains(args[1]))throw new IllegalArgumentException("stopped db old|new");
        Path source=Path.of(args[0]).toRealPath(),tmp=Files.createTempDirectory("pnx-private-group-read-");
        try{
            try(var fs=Files.list(source)){for(Path p:fs.toList()){
                if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS))throw new IllegalArgumentException("unexpected DB entry");
                Files.copy(p,tmp.resolve(p.getFileName()));
            }}
            Registries.BLOCK.init();
            try(DB db=new Iq80DBFactory().open(tmp.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
                NativePrivateGroupCheckpointProbe.verifyRaw(db,DimensionEnum.OVERWORLD.getDimensionData(),args[1]);
            }
            System.out.printf("PRIVATE_GROUP_RAW_OFFLINE_PASS phase=%s chunks=6 markers=6 chestInventories=6 actorDigests=6%n",args[1]);
        }finally{try(var files=Files.walk(tmp)){for(Path f:files.sorted(Comparator.reverseOrder()).toList())Files.delete(f);}}
    }
}
