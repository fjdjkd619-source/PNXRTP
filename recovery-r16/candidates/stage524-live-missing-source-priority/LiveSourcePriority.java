package org.powernukkitx.level.generator;
import java.util.Set;
import org.powernukkitx.level.Level;
/** Read-only live missing-source snapshot from an existing barrier only;
 * null is unavailable and empty is all satisfied. Never owns demand. */
public interface LiveSourcePriority extends CertifiedSourcePriority {
 Set<Long> liveMissingSourcePriority(Level level,int x,int z);
}
