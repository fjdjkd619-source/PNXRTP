package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.RecordedStructureWalProbe;
import java.nio.file.Path;

/** Isolated immutable input/copy experiment. Public runtime constructor never selects this mode. */
public final class BlockOnlyColdReadWitness {
    public static void main(String[] args) throws Exception {
        if(args.length!=1) throw new IllegalArgumentException("separate copied fixture directory");
        RecordedStructureWalProbe.coldRead(Path.of(args[0]), PlacementJournal::openBlockOnlyCopyForTest);
    }
}
