package org.powernukkitx.terra.crosschunk.journal.pnx;

import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;

import java.io.IOException;
import java.util.Objects;

/** Narrow bridge: called by Stage15 root commit before writes are merged into the live PNX batch. */
public final class PnxPlacementCommitter {
    private PnxPlacementCommitter() {}
    public static long commit(CrossChunkDependencyScheduler.PlacementTicket ticket,
                              PlacementKey key,BlockManager staged)throws IOException{
        return commit(ticket,key,staged,java.util.List.of(),java.util.List.of());
    }
    public static long commit(CrossChunkDependencyScheduler.PlacementTicket ticket, PlacementKey key,
                              BlockManager staged, java.util.List<org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent> entities,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.PhysicsIntent> physics)throws IOException{
        return commit(ticket,key,staged,entities,physics,java.util.List.of());
    }
    public static long commit(CrossChunkDependencyScheduler.PlacementTicket ticket, PlacementKey key,
                              BlockManager staged, java.util.List<org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent> entities,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.PhysicsIntent> physics,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent> entitySpawns)throws IOException{
        Objects.requireNonNull(ticket,"ticket");
        return ticket.commit(PnxPlacementRecordFactory.fromBlockManager(key, staged, entities, physics, entitySpawns));
    }
    public static long commit(CrossChunkDependencyScheduler.PlacementTicket ticket, PlacementKey key,
                              BlockManager staged, java.util.List<org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent> entities,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.PhysicsIntent> physics,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent> entitySpawns,
                              int dependencyReach)throws IOException{
        Objects.requireNonNull(ticket,"ticket");
        var record = PnxPlacementRecordFactory.fromBlockManager(key, staged, entities, physics, entitySpawns);
        record.verifyDependencyReach(dependencyReach);
        return ticket.commit(record);
    }
    /** Diagnostic root staging is intentionally void. The anchor must drain before applying. */
    public static void stageDiagnostic(CrossChunkDependencyScheduler.PlacementTicket ticket, PlacementKey key,
                              BlockManager staged, java.util.List<org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent> entities,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.PhysicsIntent> physics,
                              java.util.List<org.powernukkitx.terra.crosschunk.journal.EntitySpawnIntent> entitySpawns,
                              int dependencyReach)throws IOException{
        var record = PnxPlacementRecordFactory.fromBlockManager(key, staged, entities, physics, entitySpawns);
        record.verifyDependencyReach(dependencyReach);
        ticket.stageDiagnostic(record);
    }
}
