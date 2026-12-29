package org.powernukkitx.terra.crosschunk.journal;
import java.nio.file.Path;
/** Read-only, stopped disposable copy inspection. Deliberately never promises ACK acceptance. */
public final class InspectUnacknowledgedTarget {
    public static void main(String[] args)throws Exception {
        if(args.length!=8)throw new IllegalArgumentException("WAL world centerX centerZ reach targetX targetZ stopped-db");
        VerifySmokePersistence.inspectUnacknowledgedTarget(Path.of(args[0]),args[1],Integer.parseInt(args[2]),Integer.parseInt(args[3]),Integer.parseInt(args[4]),
            new ChunkPos(Integer.parseInt(args[5]),Integer.parseInt(args[6])),Path.of(args[7]));
    }
}
