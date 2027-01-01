package org.powernukkitx.level.generator;

import org.powernukkitx.level.Level;
import java.util.Set;

/** Optional ordering-only hint. It owns no demand, chunk or publication permission. */
public interface CertifiedSourcePriority {
    Set<Long> certifiedSourcePriority(Level level,int targetX,int targetZ);
    /** Optional live barrier hint, no requests or progress authority; null if unavailable. */
    default Long soleAcceptedMissingSource(Level level,int targetX,int targetZ){return null;}
}
