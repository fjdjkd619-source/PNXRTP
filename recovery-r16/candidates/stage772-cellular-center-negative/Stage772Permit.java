package com.dfsek.terra.addons.noise.samplers.noise;

import java.nio.file.*;
import java.util.concurrent.atomic.AtomicInteger;

/** Stage772 isolated-fixture helper. No installed-world admission. */
public final class Stage772Permit {
    private static final String ADDON = "plugins/PNX-Terra/addons/Terra-config-noise-function-1.2.0-BETA+016961c19-all.jar";
    public static final boolean ENABLED = enabled();
    private static final boolean TRACE = ENABLED && Boolean.getBoolean("pnxterra.fixture.stage772.lazyCellCenterTrace");
    private static final AtomicInteger WITNESSED = new AtomicInteger();

    private Stage772Permit() {}
    public static double decode(double numeratorOrDefault, double denominator, boolean won) {
        // Original default centers are input arguments. Never divide the default!
        return won ? numeratorOrDefault / denominator : numeratorOrDefault;
    }
    private static boolean regular(Path p) throws Exception {
        return !Files.isSymbolicLink(p) && Files.isRegularFile(p, LinkOption.NOFOLLOW_LINKS)
            && p.equals(p.toRealPath()) && ((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()==1;
    }
    private static boolean exactMarker(Path root, String marker, String label) throws Exception {
        Path p=root.resolve(marker);
        return regular(p) && Files.size(p)<4096 && Files.readString(p).equals(label+"\n"+root+"\n");
    }
    private static Path origin(Class<?> type) throws Exception {
        return Path.of(type.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();
    }
    private static boolean enabled() {
        if(!Boolean.getBoolean("pnxterra.fixture.stage772.lazyCellCenter")) return false;
        try {
            Path root=Path.of("").toAbsolutePath().normalize();
            if(!root.equals(root.toRealPath()) || !root.getFileName().toString().equals("paired-on") || Files.exists(root.resolve("start.sh"))) return false;
            Path addon=root.resolve(ADDON);
            if(!regular(addon) || !origin(Stage772Permit.class).equals(addon) || !origin(CellularSampler.class).equals(addon)) return false;
            Path adapter=root.resolve("plugins/PNX-Terra-1.0.0.jar");
            if(!regular(adapter) || !origin(com.dfsek.terra.api.noise.NoiseSampler.class).equals(adapter)) return false;
            String parent=root.getParent().getFileName().toString();
            if(parent.equals("build772")) {
                return exactMarker(root,".stage772-build-only","STAGE772-BUILD-ONLY-v1")
                    && !Files.exists(root.resolve("engine")) && !Files.exists(root.resolve(".stage772-native"));
            }
            if(parent.equals("cloud-stage773")) {
                Path rootCore=root.resolve("powernukkitx.jar"), engine=root.resolve("engine/powernukkitx.jar");
                return exactMarker(root,".stage772-native","STAGE772-NATIVE-v1")
                    && exactMarker(root,".stage773-cloud-only","STAGE773-CLOUD-ONLY-v1")
                    && !Files.exists(root.resolve(".stage772-build-only"))
                    && regular(rootCore) && regular(engine) && !Files.isSameFile(rootCore,engine);
            }
            return false;
        } catch(Exception | LinkageError denied) { return false; }
    }

    /** At most one actual winner observation per worker/category; no trace when OFF. */
    public static void observe(int ordinal, boolean won) {
        if(!TRACE || !won || ordinal<0 || ordinal>14) return;
        String t=Thread.currentThread().getName();
        int worker=t.equals("ComputeThreadPool-thread-0")?0:t.equals("ComputeThreadPool-thread-1")?1:-1;
        if(worker<0) return;
        boolean center=ordinal==7 || ordinal==8 || ordinal==14;
        int bit=1<<(worker*2+(center?1:0));
        for(;;) {
            int old=WITNESSED.get(); if((old&bit)!=0) return;
            if(WITNESSED.compareAndSet(old,old|bit)) break;
        }
        System.out.println("P121_STAGE772_CELL_CENTER worker="+worker+" ordinal="+ordinal+" won=true centerUsed="+center+" wallMs="+System.currentTimeMillis());
    }
}
