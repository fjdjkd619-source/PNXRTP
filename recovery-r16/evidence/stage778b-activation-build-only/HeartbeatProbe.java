package stage778;

import java.lang.management.ManagementFactory;
import java.lang.management.ThreadMXBean;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.UUID;
import org.powernukkitx.Server;
import org.powernukkitx.Player;
import org.powernukkitx.AdventureSettings;
import org.powernukkitx.level.Level;
import org.powernukkitx.scheduler.ServerScheduler;
import org.powernukkitx.scheduler.TaskHandler;
import org.powernukkitx.scheduler.AsyncTask;

/** Diagnostic-only. Default OFF. No task/queue change, callback attribution is inclusive. */
public final class HeartbeatProbe {
    private static final boolean ENABLED = Boolean.getBoolean("pnx.stage778.heartbeatProbe");
    private static volatile Session session;
    private static final int CAP = 32, STRIDE = 32;
    private static volatile Path preparedRoot;
    private static final UUID A=UUID.fromString("88dea874-4338-360c-bfa1-74cc12ed8faa"), B=UUID.fromString("b4a128f2-f5cf-34d1-95d5-6620ac678ebf");
    private static final String CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";
    private static final String ARTIFACT="02a22c138bcdcfaf94cd1a3285e40bbaca8be758028f8b07b2c42417494d9270";
    private static final String MARKER=".pnxterra-stage778-heartbeat";
    private static final StackWalker CALLER=ENABLED?StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE):null;
    private HeartbeatProbe() {}
    private static final class Session {
        final Level level;
        final ServerScheduler scheduler;
        final Thread owner;
        final int stride, count;
        int invocations;
        volatile boolean closed;
        final ThreadMXBean cpu;
        final long[][] rows;
        // Only owner writes these. completed is a release publication of finished rows.
        volatile int completed;
        boolean active, invalid, inBucket;
        long syncWall, syncCpu, collectWall, collectCpu;
        int syncCount, collectCount;
        boolean cpuValid;
        Session(Level l, ServerScheduler s, Thread o, int stride, int n) {
            level=l; scheduler=s; owner=o; this.stride=stride; count=n;
            rows=new long[n][10];
            ThreadMXBean c=null;
            try {
                ThreadMXBean b=ManagementFactory.getThreadMXBean();
                if (b.isCurrentThreadCpuTimeSupported() && b.isThreadCpuTimeEnabled()) c=b;
            } catch (RuntimeException ignored) {}
            cpu=c;
        }
        long cpuNow() {
            if (cpu==null || !cpuValid) return -1;
            try { long v=cpu.getCurrentThreadCpuTime(); if (v>=0) return v; }
            catch(RuntimeException ignored) {}
            cpuValid=false; return -1;
        }
        boolean selected(int ordinal) {return ordinal>=0 && ordinal%stride==0 && ordinal/stride<count;}
    }
    private static boolean regular(Path p){return !Files.isSymbolicLink(p)&&Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS);}
    private static boolean marker(Path p,String exact)throws Exception{return regular(p)&&Files.size(p)==exact.getBytes(java.nio.charset.StandardCharsets.UTF_8).length&&Files.readString(p).equals(exact);}
    private static String hash(Path p)throws Exception{
        var md=MessageDigest.getInstance("SHA-256");
        try(var in=Files.newInputStream(p)){byte[] b=new byte[32768];for(int n;(n=in.read(b))!=-1;)md.update(b,0,n);}
        return HexFormat.of().formatHex(md.digest());
    }
    private static boolean caller(Class<?> c,Path root)throws Exception{
        Path p=root.resolve("plugins/NetworkReadinessProbe.jar");
        return c.getName().equals("org.powernukkitx.terra.probe.Stage763OwnerPhaseProbe")&&regular(p)&&!Files.isSymbolicLink(p.getParent())&&
          p.equals(p.toRealPath())&&Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(p)&&
          c.getClassLoader()!=HeartbeatProbe.class.getClassLoader()&&Class.forName(HeartbeatProbe.class.getName(),false,c.getClassLoader())==HeartbeatProbe.class;
    }
    /** Setup only, before motion. Existing exact composition helper supplies the actual caller. */
    public static synchronized boolean prepare(){
        if(!ENABLED||preparedRoot!=null||session!=null)return false;
        try{
            Class<?> c=CALLER.getCallerClass();Path root=Path.of("").toRealPath(),engine=root.resolve("engine/powernukkitx.jar"),frozen=root.resolve("powernukkitx.jar");
            if(root.getParent()==null||!root.getParent().getFileName().toString().equals("build771")||!root.getFileName().toString().equals("paired-on")||
              !caller(c,root)||!regular(engine)||!regular(frozen)||Files.isSymbolicLink(engine.getParent())||Files.isSameFile(engine,frozen)||
              Files.exists(root.resolve("start.sh"),LinkOption.NOFOLLOW_LINKS)||Files.exists(root.resolve("NEXUZ-root-start.sh"),LinkOption.NOFOLLOW_LINKS)||
              !Boolean.getBoolean("pnxterra.stage771.prearmTrace")||!Boolean.getBoolean("pnxterra.stage763.ownerPhaseProfile")||
              !marker(root.resolve(".pnxterra-stage771-prearm"),"PNXRTP-STAGE771-PREARM-v1\n"+root+"\n"+CORE+"\n")||
              !marker(root.resolve(".pnxterra-stage763-owner-phase"),"PNXRTP-STAGE763-OWNER-PHASE-v1\n"+root+"\n"+CORE+"\n")||
              !marker(root.resolve(MARKER),"PNXRTP-STAGE778-HEARTBEAT-v1\n"+root+"\n"+CORE+"\n"+ARTIFACT+"\n")||
              !CORE.equals(hash(frozen)))return false;
            for(Class<?> k:new Class<?>[]{HeartbeatProbe.class,Session.class,Level.class,ServerScheduler.class,Server.class,Player.class}){
                if(k.getClassLoader()!=HeartbeatProbe.class.getClassLoader()||!engine.equals(Path.of(k.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath()))return false;
            }
            preparedRoot=root;return true;
        }catch(Exception|LinkageError failure){return false;}
    }
    private static boolean eligible(Player p,UUID id,String name){
        return p!=null&&id.equals(p.getUniqueId())&&name.equals(p.getName())&&p.isConnected()&&p.spawned&&p.isAlive()&&p.isSurvival()&&
          !p.getAdventureSettings().get(AdventureSettings.Type.FLYING);
    }
    /** No arbitrary Level/scheduler/thread prearm: derive all three from actual singleton and online UUIDs. */
    public static synchronized boolean armVerified(Server server){
        Path root=preparedRoot;
        if(!ENABLED||root==null||session!=null)return false;
        try{
            if(!caller(CALLER.getCallerClass(),root)||server==null||server!=Server.getInstance()||
              !server.isPrimaryThread()||server.isLevelThreadMode()||server.getSettings().levelSettings().levelThread()||
              !marker(root.resolve(".begin-native-motion"),"ordinary native survival steps; no teleport\n"))return false;
            var online=server.getOnlinePlayers();if(online.size()!=2)return false;
            Player a=online.get(A),b=online.get(B);
            if(!eligible(a,A,"R16FixtureA")||!eligible(b,B,"R16FixtureB"))return false;
            Level l=a.getLevel();
            if(l==null||b.getLevel()!=l||!"world".equals(l.getName())||l.isClosing()||l.isTickedByAnotherThread()||
              !"org.powernukkitx.terra.TerraGenerator".equals(l.getGenerator().getClass().getName()))return false;
            var ownerField=Level.class.getDeclaredField("tickingThread");
            if(ownerField.getType()!=Thread.class||!ownerField.trySetAccessible()||ownerField.get(l)!=Thread.currentThread())return false;
            ServerScheduler scheduler=l.getScheduler();
            if(scheduler==null||scheduler==server.getScheduler())return false;
            session=new Session(l,scheduler,Thread.currentThread(),STRIDE,CAP);
            return true;
        }catch(Exception|LinkageError failure){return false;}
    }
    public static void stop(){
        Session s=session;if(s!=null)s.closed=true;
    }
    /** Returns stable copied rows only. Never called by the hot path. Each row:
      tick, total wall, total CPU or -1, sync wall, sync CPU or -1,
      collect wall, collect CPU or -1, sync count, collect count, actual invocation ordinal.
      Invalid scope or conservation is marked by negative total wall. */
    public static long[][] snapshot() {
        Session s=session;
        if(s==null)return new long[0][];
        int n=s.completed;
        long[][] copy=new long[n][];
        for(int i=0;i<n;i++)copy[i]=s.rows[i].clone();
        return copy;
    }
    /** One arm per process; no mid-sample disarming or mutable schedule. */
    public static void ownerHeartbeat(ServerScheduler scheduler, int tick, Level level) {
        Session s=ENABLED?session:null;
        if(s!=null && !s.closed && s.owner==Thread.currentThread() && s.active) {
            s.invalid=true; scheduler.mainThreadHeartbeat(tick);return;
        }
        if(s==null || s.closed || s.owner!=Thread.currentThread() || s.level!=level || s.scheduler!=scheduler) {
            scheduler.mainThreadHeartbeat(tick);return;
        }
        int i=s.completed;
        if(i>=s.count) {scheduler.mainThreadHeartbeat(tick);return;}
        int ordinal=s.invocations++;
        if(!s.selected(ordinal)){scheduler.mainThreadHeartbeat(tick);return;}
        s.invalid=false;
        s.syncWall=s.syncCpu=s.collectWall=s.collectCpu=0;
        s.syncCount=s.collectCount=0; s.inBucket=false; s.cpuValid=s.cpu!=null; s.active=true;
        long c0=s.cpuNow(), w0=System.nanoTime();
        boolean returned=false;
        try { scheduler.mainThreadHeartbeat(tick); returned=true; }
        finally {
            long wall=System.nanoTime()-w0, c1=s.cpuNow();
            s.active=false;
            long totalCpu=s.cpuValid && c0>=0 && c1>=c0?c1-c0:-1;
            if(totalCpu>=0 && (s.syncCpu<0 || s.collectCpu<0 || s.syncCpu>totalCpu || s.collectCpu>totalCpu-s.syncCpu)) totalCpu=-1;
            long[] row=s.rows[i]; row[0]=tick;
            row[1]=!returned || s.invalid || wall<0 || s.syncWall<0 || s.collectWall<0 ||
                    s.syncWall>wall || s.collectWall>wall-s.syncWall ? -1:wall;
            row[2]=totalCpu; row[3]=s.syncWall; row[4]=totalCpu<0?-1:s.syncCpu;
            row[5]=s.collectWall; row[6]=totalCpu<0?-1:s.collectCpu; row[7]=s.syncCount;row[8]=s.collectCount;row[9]=ordinal;
            s.completed=i+1;
        }
    }
    private static Session active(ServerScheduler scheduler) {
        Session s=ENABLED?session:null;
        return s!=null && s.owner==Thread.currentThread() && s.active && !s.invalid && s.scheduler==scheduler?s:null;
    }
    public static void sync(TaskHandler handler,int tick,ServerScheduler scheduler) {
        Session s=active(scheduler);
        if(s==null){handler.run(tick);return;}
        if(s.inBucket){s.invalid=true;handler.run(tick);return;}
        s.inBucket=true;
        long c=s.cpuNow(), w=System.nanoTime();
        try { handler.run(tick); }
        finally {
            s.syncWall+=System.nanoTime()-w; long end=s.cpuNow();
            if(c>=0 && end>=c)s.syncCpu+=end-c;else s.cpuValid=false;
            s.syncCount++;s.inBucket=false;
        }
    }
    public static void collect(ServerScheduler scheduler) {
        Session s=active(scheduler);
        if(s==null){AsyncTask.collectTask();return;}
        if(s.inBucket){s.invalid=true;AsyncTask.collectTask();return;}
        s.inBucket=true;
        long c=s.cpuNow(), w=System.nanoTime();
        try { AsyncTask.collectTask(); }
        finally {
            s.collectWall+=System.nanoTime()-w; long end=s.cpuNow();
            if(c>=0 && end>=c)s.collectCpu+=end-c;else s.cpuValid=false;
            s.collectCount++;s.inBucket=false;
        }
    }
}
