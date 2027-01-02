package org.powernukkitx.terra.probe;

import org.powernukkitx.AdventureSettings;
import org.powernukkitx.Player;
import org.powernukkitx.Server;
import org.powernukkitx.level.Level;

import java.io.IOException;
import java.io.InputStream;
import java.lang.ref.WeakReference;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.Map;
import java.util.UUID;

/**
 * Diagnostic-only window sampling of the already-existing native Level profiler.
 * Never starts tasks, ticks a Level, changes player work/cadence, or acquires chunks.
 * Construct during disposable POSTWORLD fixture plugin setup, before motion.
 */
final class Stage763OwnerPhaseProbe {
    static final String FLAG = "pnxterra.stage763.ownerPhaseProfile";
    static final String CORE_SHA = "89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";
    static final String LEVEL_SHA = "1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01";
    static final String[] PHASES = {"heartbeat","blockLight","timeWeather","mobSpawn","blockUpdates","entities","blockEntities","tickChunks","netSync","cleanup"};
    private static final UUID A = UUID.fromString("88dea874-4338-360c-bfa1-74cc12ed8faa");
    private static final UUID B = UUID.fromString("b4a128f2-f5cf-34d1-95d5-6620ac678ebf");
    static final int MAX_WINDOWS=80, MAX_COARSE_CALLS=200;
    static final long MAX_WINDOW_NANOS=10_000_000_000L;
    static final String MOTION_MARKER = "ordinary native survival steps; no teleport\n";

    private final Path root;
    private final Field sampleCount;
    private boolean done;
    private int calls, windows;
    private long startAtMs, startNanos;
    private int startServerTick;
    private WeakReference<Level> armed;
    private Stage763OwnerPhaseProbe(Path root, Field sampleCount) {
        this.root=root; this.sampleCount=sampleCount; this.done=root==null;
    }

    static Stage763OwnerPhaseProbe create() {
        // Default OFF performs no marker/resource/reflective reads.
        if (!Boolean.getBoolean(FLAG)) return new Stage763OwnerPhaseProbe(null,null);
        try {
            Path root=Path.of(".").toAbsolutePath().normalize();
            Path source=Path.of(Level.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();
            if (!validLayout(root,source) || Level.class.getClassLoader()!=Server.class.getClassLoader()) throw new IllegalStateException("layout");
            try (InputStream in=Level.class.getResourceAsStream("Level.class")) {
                if (in==null || !LEVEL_SHA.equals(digest(in))) throw new IllegalStateException("level-image");
            }
            Field count=Level.class.getDeclaredField("tickPhaseSampleCount");
            if (count.getType()!=long.class || !count.trySetAccessible()) throw new IllegalStateException("sample-count");
            System.out.println("P121_STAGE763_PROFILE_READY nativeLevelSHA="+LEVEL_SHA+" noCoreOverlay=true");
            return new Stage763OwnerPhaseProbe(root,count);
        } catch (Exception | LinkageError failure) {
            System.out.println("P121_STAGE763_PROFILE_REFUSE guard="+failure.getClass().getSimpleName());
            return new Stage763OwnerPhaseProbe(null,null);
        }
    }

    static boolean regular(Path path) {
        return !Files.isSymbolicLink(path) && Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS);
    }
    static boolean marker(Path path,String contents) throws IOException {
        return regular(path) && Files.size(path)==contents.getBytes(StandardCharsets.UTF_8).length &&
            Files.readString(path,StandardCharsets.UTF_8).equals(contents);
    }
    static String digest(InputStream in) throws IOException, java.security.NoSuchAlgorithmException {
        MessageDigest md=MessageDigest.getInstance("SHA-256");
        byte[] buf=new byte[32768];
        for (int n;(n=in.read(buf))!=-1;) md.update(buf,0,n);
        return HexFormat.of().formatHex(md.digest());
    }
    static boolean validLayout(Path root,Path source) throws Exception {
        if (!root.isAbsolute() || !root.equals(root.toRealPath()) || root.getParent()==null ||
            !root.getParent().getFileName().toString().equals("build705") ||
            !java.util.Set.of("paired-off","paired-on").contains(root.getFileName().toString())) return false;
        Path engine=root.resolve("engine"), frozen=root.resolve("powernukkitx.jar"), actual=engine.resolve("powernukkitx.jar");
        if (Files.isSymbolicLink(engine) || !Files.isDirectory(engine,LinkOption.NOFOLLOW_LINKS) ||
            !regular(frozen) || !regular(actual) || !source.equals(actual) || !source.equals(source.toRealPath()) ||
            Files.isSameFile(frozen,actual) || Files.size(frozen)!=96941564L) return false;
        if (!marker(root.resolve(".pnxterra-nexuz-bench"),"PNXRTP-NEXUZ-BENCH-v1\n") ||
            !marker(root.resolve(".pnxterra-stage695-cloud-test"),"PNXRTP-STAGE695-CLOUD-TEST-v1\n"+root+"\n") ||
            !marker(root.resolve(".pnxterra-stage763-owner-phase"),"PNXRTP-STAGE763-OWNER-PHASE-v1\n"+root+"\n"+CORE_SHA+"\n") ||
            Files.exists(root.resolve("start.sh"),LinkOption.NOFOLLOW_LINKS) ||
            Files.exists(root.resolve("NEXUZ-root-start.sh"),LinkOption.NOFOLLOW_LINKS)) return false;
        try (InputStream in=Files.newInputStream(frozen)) { return CORE_SHA.equals(digest(in)); }
    }

    // Build-only contract can prove exact layout/class/API accessibility without starting Server.
    boolean availableForContract() { return !done; }
    private static boolean eligible(Player player,UUID uuid) {
        return player!=null && uuid.equals(player.getUniqueId()) && player.isConnected() &&
                player.spawned && player.isAlive() && player.isSurvival() &&
                !player.getAdventureSettings().get(AdventureSettings.Type.FLYING);
    }
    private static boolean sameOwner(Server server,Level level) {
        // Shared main tick only; do not read/reset Level's non-atomic profiler arrays otherwise.
        return server.isPrimaryThread() && !server.isLevelThreadMode() &&
                !server.getSettings().levelSettings().levelThread() && level!=null &&
                !level.isClosing() && !level.isTickedByAnotherThread();
    }
    static boolean validWindow(int priorTick,int tick,long elapsedNanos,long samples,long[] avg,long[] max) {
        long span=(long)tick-priorTick;
        if (span<=0 || span>200 || elapsedNanos<=0 || elapsedNanos>MAX_WINDOW_NANOS ||
            samples<=0 || samples>span || avg.length!=PHASES.length || max.length!=PHASES.length) return false;
        for (int i=0;i<PHASES.length;i++) if (avg[i]<0 || avg[i]>max[i] || max[i]>elapsedNanos) return false;
        return true;
    }
    private static boolean zeros(long[] rows) {
        return rows.length==PHASES.length && Arrays.stream(rows).allMatch(v->v==0);
    }
    private void arm(Level level,int serverTick,long at,long nanos) throws IllegalAccessException {
        if (level.isTickPhaseProfiling() || sampleCount.getLong(level)!=0 ||
            !zeros(level.snapshotTickPhaseAvgNanos(false)) || !zeros(level.snapshotTickPhaseMaxNanos(false)) ||
            !Arrays.equals(Level.TICK_PHASE_NAMES,PHASES)) {
            refuse("existing-or-drifted-profiler");return;
        }
        armed=new WeakReference<>(level);startAtMs=at;startNanos=nanos;startServerTick=serverTick;
        level.setTickPhaseProfiling(true);
        System.out.println("P121_STAGE763_PROFILE_ARM atMs="+at+" serverTick="+serverTick);
    }
    private static String csv(long[] vals) {
        return String.join(",",Arrays.stream(vals).mapToObj(Long::toString).toList());
    }

    /** Called once from existing 20-server-tick metrics callback. No new schedule. */
    void observe(Server server,Map<String,Player> fixtures) {
        if (done) return;
        try {
            if (++calls>MAX_COARSE_CALLS || !server.isPrimaryThread() || server.isLevelThreadMode() ||
                server.getSettings().levelSettings().levelThread()) { refuse("owner-or-coarse-cap");return; }
            Player a=fixtures.get("R16FixtureA"),b=fixtures.get("R16FixtureB");
            Level level=a==null?null:a.getLevel();
            boolean eligible=fixtures.size()==2 && server.getOnlinePlayers().size()==2 &&
                    eligible(a,A) && eligible(b,B) && level!=null && b.getLevel()==level &&
                    "world".equals(level.getName()) && "org.powernukkitx.terra.TerraGenerator".equals(level.getGenerator().getClass().getName()) &&
                    sameOwner(server,level);
            if (!eligible) {
                if (armed!=null) refuse("owner-or-player-ended");
                return;
            }
            if (!marker(root.resolve(".begin-native-motion"),MOTION_MARKER)) {
                if (armed!=null) refuse("motion-marker-ended");
                return;
            }
            int tick=server.getTick();
            long at=System.currentTimeMillis(), nanos=System.nanoTime();
            if (armed==null) { arm(level,tick,at,nanos);return; }
            if (armed.get()!=level || !level.isTickPhaseProfiling()) { refuse("profile-or-level-changed");return; }
            // Same owner thread, before its current doTick; each reset uses the original public APIs.
            long count=sampleCount.getLong(level);
            long[] avg=level.snapshotTickPhaseAvgNanos(false), max=level.snapshotTickPhaseMaxNanos(false);
            if (!validWindow(startServerTick,tick,nanos-startNanos,count,avg,max) || at<startAtMs) {
                refuse("window-drift");return;
            }
            // No Level tick can interleave these reads/resets on the guarded shared primary owner.
            if (!Arrays.equals(avg,level.snapshotTickPhaseAvgNanos(true)) ||
                !Arrays.equals(max,level.snapshotTickPhaseMaxNanos(true)) || sampleCount.getLong(level)!=0) {
                refuse("reset-drift");return;
            }
            System.out.println("P121_STAGE763_PROFILE_WINDOW n="+(++windows)+" startAtMs="+startAtMs+
                " endAtMs="+at+" elapsedNs="+(nanos-startNanos)+" firstServerTick="+startServerTick+
                " endServerTick="+tick+" ownerSamples="+count+" lastOwnerTickNs="+level.tickRateTimeNanos+
                " rate="+level.getTickRate()+" phases="+String.join(",",PHASES)+" avgNs="+csv(avg)+" maxNs="+csv(max));
            startAtMs=at;startNanos=nanos;startServerTick=tick;
            if (windows>=MAX_WINDOWS) close();
        } catch (Exception | LinkageError failure) {
            refuse("observer-"+failure.getClass().getSimpleName());
        }
    }
    private void refuse(String reason) {
        if (!done) System.out.println("P121_STAGE763_PROFILE_REFUSE guard="+reason);
        close();
    }
    void close() {
        Level level=armed==null?null:armed.get();
        // The native setter is only a volatile flag store. On owner change/close it is
        // safe to disarm; NEVER read/reset profiler arrays outside its shared owner path.
        if (level!=null) level.setTickPhaseProfiling(false);
        armed=null;done=true;
    }
}
