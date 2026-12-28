import java.util.Map;
import java.util.TreeMap;
import org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog;

/** Stable complete record dump for base/head classpath comparison. */
public final class BoundsCatalogSnapshot {
    public static void main(String[] args) {
        for (var entry : new TreeMap<>(OrigenBoundsCatalog.allProfiles()).entrySet()) {
            System.out.println(entry.getKey() + "\t" + entry.getValue());
        }
        System.out.println("FALLBACK\t" + OrigenBoundsCatalog.boundedFallbackProfile());
        System.out.println("SINGLETON\t" + OrigenBoundsCatalog.resolveRuntimeProfile(
                "f", "com.dfsek.terra.addons.palette.shortcut.block.SingletonStructure"));
        System.out.println("REACH\t" + OrigenBoundsCatalog.maxHorizontalReach());
    }
}
