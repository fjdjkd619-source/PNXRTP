package com.dfsek.terra.addons.chunkgenerator.generation.math.interpolation;

import com.dfsek.terra.addons.chunkgenerator.config.noise.BiomeNoiseProperties;
import com.dfsek.terra.api.properties.Context;
import com.dfsek.terra.api.util.Column;
import com.dfsek.terra.api.world.biome.Biome;
import com.dfsek.terra.api.world.biome.generation.BiomeProvider;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;

/** Fixture-only, exact provider/class admission. Never retains world/provider/column values. */
final class CenterRead724 {
    private static final String PROVIDER="com.dfsek.terra.addons.biome.extrusion.BiomeExtrusionProvider";
    private static final String COLUMN="com.dfsek.terra.addons.biome.extrusion.BaseBiomeColumn";
    private static final boolean CLOUD=cloudMarker();
    private static volatile boolean reported;
    static final boolean ENABLED=CLOUD && Boolean.getBoolean("pnxterra.stage724.centerReuse");
    static final boolean SHADOW=ENABLED && Boolean.getBoolean("pnxterra.stage724.centerShadow");
    private static final Long SEED=Long.getLong("pnxterra.stage724.seed");
    private static final boolean API_PINS=ENABLED
        && exact(BiomeProvider.class,"4c08764aeb8a3cf522848994571a829b425b8bd994dc38015af25120028d5b71")
        && exact(Column.class,"33ece596c82c5c99e31b8f84550672ebe572680e26418658c26fa9c4eabfbb90")
        && exact(Biome.class,"dd9cd4979094a7116054aac168d725a4a68948a16314ffe2729c8876b4d09e62")
        && exact(Context.class,"e44bf6489ddc55bcc1e7e38ef06a5fd5d3dfc6d6b18debb887790253e8cbb5cc")
        && exact(BiomeNoiseProperties.class,"43f391286b822924fc4d579865e3f948eb45d60d49e60faf3b12e814e7317b42");

    private static boolean cloudMarker() {
        if(!Boolean.getBoolean("pnxterra.stage724.cloudOnly"))return false;
        try {
            Path root=Path.of("").toRealPath();
            Path marker=root.resolve(".stage724-cloud-only");
            return root.getParent().getFileName().toString().equals("build705")
                && root.getFileName().toString().equals(Boolean.getBoolean("pnxterra.stage724.centerReuse") ? "paired-on" : "paired-off")
                && !Boolean.getBoolean("pnxterra.stage724.centerShadow")
                && Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)
                && Files.readString(marker).equals("stage724-local-center-v1\n"+root+"\n");
        } catch(Exception e) {return false;}
    }
    private static boolean exact(Class<?> c,String hash) {
        try(var in=c.getResourceAsStream("/"+c.getName().replace('.','/')+".class")) {
            return in!=null && HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                .digest(in.readAllBytes())).equals(hash);
        } catch(Exception e){return false;}
    }
    private static final ClassValue<Boolean> CLASS_PIN=new ClassValue<>() {
        @Override protected Boolean computeValue(Class<?> c) {
            if(c.getName().equals(PROVIDER))
                return exact(c,"45f2750e55746a2407264d26d900447a5d934c6f5bf6cf37a48034cfb64e2b63");
            if(c.getName().equals(COLUMN))
                return exact(c,"f3c26db1a3c0dcc0983a27b9016bb79d505df5e549772a1d6f8ec9a206a8d62f");
            return false;
        }
    };
    static boolean admit(BiomeProvider provider,long seed) {
        // The fixture driver pins the full pack and both exact addons, creates
        // new immutable-base-v1 receipt before native startup, and uses the
        // same exact files on every arm. Unknown provider/seed falls back.
        return ENABLED && API_PINS && SEED!=null && seed==SEED.longValue()
            && provider!=null && CLASS_PIN.get(provider.getClass());
    }
    static boolean admitColumn(BiomeProvider provider,Column<Biome> column) {
        // Exact provider's getColumn builds BaseBiomeColumn(this,base,...);
        // exact class plus same defining classloader excludes a generic column.
        return column!=null && column.getClass().getClassLoader()==provider.getClass().getClassLoader()
            && CLASS_PIN.get(column.getClass());
    }
    static void same(BiomeNoiseProperties old,BiomeNoiseProperties observed) {
        if(old!=observed)throw new IllegalStateException("Stage724 actual center identity mismatch");
    }
    static void report(boolean certified,int reuse,int shadows,int skipped,long seed) {
        // Atomic one-line actual operation witness, diagnostic only.
        if(!CLOUD || reported || (ENABLED && (!certified || skipped <= 0)))return;
        synchronized(CenterRead724.class) {
            if(reported)return;
            reported=true;
        }
        System.out.println("P121_STAGE724_CENTER enabled="+ENABLED+" shadow="+SHADOW+
             " certified="+certified+" seed="+seed+" reuse="+reuse+
             " shadows="+shadows+" skipped="+skipped);
    }
}
