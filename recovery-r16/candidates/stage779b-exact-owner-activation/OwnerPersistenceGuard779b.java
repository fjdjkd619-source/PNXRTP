package org.powernukkitx.terra.crosschunk.finalize;

import java.io.InputStream;
import java.lang.ref.WeakReference;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.UUID;
import org.powernukkitx.AdventureSettings;
import org.powernukkitx.Player;
import org.powernukkitx.Server;
import org.powernukkitx.level.Level;

/** Stage779b diagnostic fixture guard. No new schedule, mutation or core/metrics overlay. */
public final class OwnerPersistenceGuard779b {
    static final String METRICS_SHA="2ef92b29a53b820031132bd81862258ba1c6cf88a29e8707ae535fe94329ce6a";
    static final String HELP_SHA="24985e0bafef4c4424402528848861b9bc69952db7bddc62f999dcf1c15da105";
    static final String MAIN_SHA="761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21";
    static final String LEVEL_SHA="1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01";
    static final String OLD_ARTIFACT="42d32eca824dc2827ca783660481524bcdd14270aef7b07f00b451d3d5db993e";
    static final String PROBE="org.powernukkitx.terra.probe.R16NetworkReadinessProbe";
    static final String HELPER="org.powernukkitx.terra.probe.Stage763OwnerPhaseProbe";
    static final UUID A=UUID.fromString("88dea874-4338-360c-bfa1-74cc12ed8faa"),B=UUID.fromString("b4a128f2-f5cf-34d1-95d5-6620ac678ebf");
    private static WeakReference<Level> ready;
    private static Thread owner;
    private static Path root;
    private static boolean armed,done;

    static boolean regular(Path p){return !Files.isSymbolicLink(p)&&Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS);}
    static String markerText(Path p){return "PNXRTP-STAGE779B-OWNER-PERSIST-v1\n"+p+"\n"+OLD_ARTIFACT+"\n"+METRICS_SHA+"\n";}
    static boolean marker(Path p,String s)throws Exception{return regular(p)&&Files.size(p)==s.getBytes(StandardCharsets.UTF_8).length&&Files.readString(p,StandardCharsets.UTF_8).equals(s);}
    static String sha(InputStream input)throws Exception{
        if(input==null)throw new IllegalStateException("resource absent");
        try(input){MessageDigest md=MessageDigest.getInstance("SHA-256");byte[] b=new byte[32768];for(int n;(n=input.read(b))!=-1;)md.update(b,0,n);return HexFormat.of().formatHex(md.digest());}
    }
    static Path source(Class<?> c)throws Exception{return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();}
    static boolean origin(Class<?> c,Path p,String h)throws Exception{
        return regular(p)&&p.equals(p.toRealPath())&&source(c).equals(p)&&h.equals(sha(c.getResourceAsStream("/"+c.getName().replace('.','/')+".class")));
    }
    static boolean exactLayout(Path p,Class<?> probe)throws Exception{
        if(!p.isAbsolute()||!p.equals(p.toRealPath())||p.getParent()==null||!p.getParent().getFileName().toString().equals("build771")||
            !java.util.Set.of("paired-on","paired-off").contains(p.getFileName().toString())||!marker(p.resolve(".pnxterra-stage779-owner-persist"),markerText(p)))return false;
        Path engine=p.resolve("engine/powernukkitx.jar"),adapter=p.resolve("plugins/PNX-Terra-1.0.0.jar"),metrics=p.resolve("plugins/NetworkReadinessProbe.jar");
        ClassLoader core=Level.class.getClassLoader(),ad=OwnerPersistence779.class.getClassLoader();
        if(core!=Server.class.getClassLoader()||ad!=PnxCrossChunkFinalizer.class.getClassLoader()||ad!=ChunkFinalizationCoordinator.class.getClassLoader()||ad!=OwnerPersistenceGuard779b.class.getClassLoader()||
           Class.forName(Level.class.getName(),false,ad)!=Level.class||!origin(Level.class,engine,LEVEL_SHA)||
           !origin(PnxCrossChunkFinalizer.class,adapter,"ecd0ed4964ec8fdacdbbda6cd07de7a706c5c11573080c8cae3ee9bc3d7d2ca5")||
           !origin(ChunkFinalizationCoordinator.class,adapter,"343d8bb53572f4f8ec74726617eb6fe6028178747b5fa6709a0fd310d3374bac")||
           !source(OwnerPersistence779.class).equals(adapter)||!source(OwnerPersistenceGuard779b.class).equals(adapter))return false;
        if(!probe.getName().equals(PROBE)||!origin(probe,metrics,MAIN_SHA)||!METRICS_SHA.equals(sha(Files.newInputStream(metrics))))return false;
        Class<?> helper=Class.forName(HELPER,false,probe.getClassLoader());
        if(helper.getClassLoader()!=probe.getClassLoader()||Class.forName(Level.class.getName(),false,probe.getClassLoader())!=Level.class||!origin(helper,metrics,HELP_SHA))return false;
        // Reuse, don't weaken or copy, both actual exact Stage775b layout & trace-image guards.
        Method l=helper.getDeclaredMethod("validLayout",Path.class,Path.class),t=helper.getDeclaredMethod("validTraceImage",Path.class);
        if(!l.trySetAccessible()||!t.trySetAccessible()||!Boolean.TRUE.equals(l.invoke(null,p,engine))||!Boolean.TRUE.equals(t.invoke(null,engine)))return false;
        return Boolean.getBoolean("pnxterra.stage763.ownerPhaseProfile")&&Boolean.getBoolean("pnxterra.stage771.prearmTrace");
    }
    static boolean sameOwner(Server server,Level level){
        return server!=null&&server.isPrimaryThread()&&!server.isLevelThreadMode()&&!server.getSettings().levelSettings().levelThread()&&
            level!=null&&!level.isClosing()&&!level.isTickedByAnotherThread()&&"world".equals(level.getName())&&
            "org.powernukkitx.terra.TerraGenerator".equals(level.getGenerator().getClass().getName())&&
            level.getGenerator().getClass().getClassLoader()==OwnerPersistence779.class.getClassLoader();
    }
    static boolean eligible(Player player,UUID uuid,Level level){
        return player!=null&&uuid.equals(player.getUniqueId())&&player.getLevel()==level&&player.isConnected()&&player.spawned&&player.isAlive()&&
            player.isSurvival()&&!player.getAdventureSettings().get(AdventureSettings.Type.FLYING);
    }
    static boolean fixtures(Server server,Level level){
        var players=server.getOnlinePlayers();if(players.size()!=2)return false;
        Player a=null,b=null;
        for(Player pl:players.values()){
            if("R16FixtureA".equals(pl.getName()))a=pl;
            if("R16FixtureB".equals(pl.getName()))b=pl;
        }
        return eligible(a,A,level)&&eligible(b,B,level);
    }
    private static boolean refuse(String why){
        if(!done){done=true;ready=null;System.out.println("P121_STAGE779B_REFUSE guard="+why);}
        return false;
    }
    static boolean permit(Level level){
        if(!OwnerPersistence779.ENABLED||done)return false;
        try{
            Server server=Server.getInstance();
            if(server==null||!server.isPrimaryThread())return false;
            if(!sameOwner(server,level))return refuse("native-owner");
            if(ready==null){
                // Expensive exact image guard must run before actual motion and before native profiler arm.
                Path p=Path.of(".").toAbsolutePath().normalize();
                if(level.isTickPhaseProfiling()||Files.exists(p.resolve(".begin-native-motion"),LinkOption.NOFOLLOW_LINKS))return refuse("late-prearm");
                var plugin=server.getPluginManager().getPlugin("R16NetworkReadinessProbe");
                if(plugin==null||!plugin.isEnabled()||!exactLayout(p,plugin.getClass()))return refuse("layout-or-loader");
                if(level.isTickPhaseProfiling()||Files.exists(p.resolve(".begin-native-motion"),LinkOption.NOFOLLOW_LINKS))return refuse("prearm-raced");
                ready=new WeakReference<>(level);root=p;owner=Thread.currentThread();
                System.out.println("P121_STAGE779B_READY atMs="+System.currentTimeMillis()+" serverTick="+server.getTick()+" exact775b=true levelOwner=true");
                return false;
            }
            if(ready.get()!=level||owner!=Thread.currentThread())return refuse("level-or-owner-changed");
            if(!level.isTickPhaseProfiling())return armed?refuse("native-profiler-ended"):false;
            if(!armed){
                if(!marker(root.resolve(".begin-native-motion"),"ordinary native survival steps; no teleport\n")||!fixtures(server,level))return refuse("motion-or-fixtures");
                armed=true;
                System.out.println("P121_STAGE779B_ARM atMs="+System.currentTimeMillis()+" serverTick="+server.getTick()+" sameLevel=true sameOwner=true actualProfiler=true");
            }
            return true;
        }catch(Exception|LinkageError failure){return refuse("observer-"+failure.getClass().getSimpleName());}
    }
}
