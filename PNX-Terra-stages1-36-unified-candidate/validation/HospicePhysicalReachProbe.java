package org.powernukkitx.terra;
import java.nio.file.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.PinnedPackReach;
/** Run in an isolated fresh pack directory, never in the data directory of an existing server. */
public final class HospicePhysicalReachProbe {
    public static void main(String[] args) throws Exception {
        if(args.length!=3)throw new IllegalArgumentException("direct|native expectedRadius expectedAddonIdentity");
        Path root=Path.of("terra");int expected=Integer.parseInt(args[1]);
        boolean addons=PinnedPackReach.captureAddons(root.resolve("addons")).isPresent();
        if(addons!=Boolean.parseBoolean(args[2]))throw new IllegalStateException("addon preflight mismatch: "+addons);
        int actual;
        if(args[0].equals("native")) {
            Registries.BLOCK.init();Registries.BIOME.init();
            var platform=PNXPlatform.getInstance();var entries=platform.getConfigRegistry().entries();
            if(entries.size()!=1)throw new IllegalStateException("wrong native pack count "+entries.size());
            var pack=entries.iterator().next();
            if(pack.getStages().size()!=13)throw new IllegalStateException("wrong native stages "+pack.getStages().size());
            actual=platform.dependencyReach(pack);
        } else if(args[0].equals("direct")) {
            var witness=PinnedPackReach.capture(root.resolve("packs"));
            actual=addons&&witness.isPresent()?PinnedPackReach.forPack(witness.get()):256;
        } else throw new IllegalArgumentException("unknown scope");
        if(actual!=expected)throw new AssertionError("obtained "+actual+" expected "+expected);
        System.out.println("RICH WRITE-REACH CONTROL PASS "+args[0]+" actual="+actual+" pinnedAddonFiles="+addons);
    }
}
