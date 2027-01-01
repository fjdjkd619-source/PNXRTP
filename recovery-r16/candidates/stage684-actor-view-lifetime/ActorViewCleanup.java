package org.powernukkitx.level;
import org.powernukkitx.Player;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.NexuzActorLifecycleTrace;
/** Viewer detachment is a client-view operation, independent of physical chunk eviction. */
public final class ActorViewCleanup {
    private ActorViewCleanup() {}
    public static void unload(PlayerChunkManager manager,Player player,long hash) {
        final Level level=player.level;
        final boolean wasSent=manager.isSentChunk(hash);
        final int x=Level.getHashX(hash),z=Level.getHashZ(hash);
        final boolean unloadAllowed=level.unregisterChunkLoader(player,x,z);
        if (!wasSent && !unloadAllowed) return;
        // Never load/generate an already out-of-view chunk merely to remove viewers.
        int detached=0;
        for (Entity entity:level.getChunkEntities(x,z,false).values()) {
            if (entity!=player && entity.getViewers().containsKey(player.getLoaderId())) {
                entity.despawnFrom(player);
                if (!entity.getViewers().containsKey(player.getLoaderId())) detached++;
            }
        }
        NexuzActorLifecycleTrace.detached(wasSent,unloadAllowed,detached);
    }
}
