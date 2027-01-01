package org.powernukkitx.terra.bench;

import org.powernukkitx.Player;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.command.ConsoleCommandSender;
import org.powernukkitx.event.EventHandler;
import org.powernukkitx.event.Listener;
import org.powernukkitx.event.player.PlayerLoginEvent;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.plugin.PluginBase;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.nio.file.*;
import java.util.*;

/** Read-only, bounded host benchmark. Never logs identities, addresses or absolute positions. */
public final class NexuzBench extends PluginBase implements Listener {
    private static final String MARKER="PNXRTP-NEXUZ-BENCH-v1\n";
    private static final Set<String> PHASES=Set.of("join","idle","walk","sprint","flight","rejoin");
    private static final long MAX_NS=600_000_000_000L;
    private static final int MAX_SAMPLES=600,MAX_SESSIONS=8,MAX_USED=4096,MAX_SEEN=8192;
    private final Map<Player,Track> tracks=new IdentityHashMap<>();
    private boolean armed,active;
    private long runStart,phaseStart,lastSample,seq;
    private int samples,phaseNo,phaseSamples;
    private String phase="join";
    private Cgroup cg;
    private static final class Track {
        final String id;
        final long loginNs;
        boolean spawnSeen;
        int phaseNo=-1,firstSent,lastSent,newUnique;
        boolean originSet;
        Level originLevel;
        double x,z;
        final LongOpenHashSet seen=new LongOpenHashSet();
        Track(String id,long loginNs){this.id=id;this.loginNs=loginNs;}
    }
    private static long ms(long n){return Math.max(0,n/1_000_000);}
    private static String yn(boolean x){return x?"true":"false";}
    private void out(String event,String fields) {
        System.out.println("NEXUZ_BENCH event="+event+" seq="+(++seq)+" elapsedMs="+ms(System.nanoTime()-runStart)+" "+fields);
    }
    @Override public void onEnable(){
        try{
            Path root=Path.of(".").toRealPath();
            armed=Boolean.getBoolean("pnxterra.nexuz.measure")
                &&root.getFileName().toString().matches("nexuz-bench-[A-Za-z0-9_-]+")
                &&root.getParent().getFileName().toString().equals("pnx.fix")
                &&Files.isRegularFile(root.resolve(".pnxterra-nexuz-bench"),LinkOption.NOFOLLOW_LINKS)
                &&Files.readString(root.resolve(".pnxterra-nexuz-bench")).equals(MARKER);
        }catch(Exception e){armed=false;}
        if(!armed){getLogger().warning("NEXUZ_BENCH not armed; no observation or commands");return;}
        cg=Cgroup.find();
        getServer().getPluginManager().registerEvents(this,this);
        getServer().getScheduler().scheduleRepeatingTask(this,this::sample,20);
        getLogger().info("NEXUZ_BENCH ready; console command nexuzbench start join; 600-second limit");
    }
    @Override public synchronized boolean onCommand(CommandSender sender,Command command,String label,String[] args){
        if(!armed||!(sender instanceof ConsoleCommandSender))return false;
        if(args.length==1&&args[0].equals("stop")){
            if(active)finish("operator");
            sender.sendMessage("NexuzBench stopped");return true;
        }
        if(args.length!=2||!PHASES.contains(args[1]))return false;
        if(args[0].equals("start")&&!active){
            // Preserve a bounded, single run. Reboot for another fresh measurement.
            if(runStart!=0){sender.sendMessage("NexuzBench already used in this process");return true;}
            active=true;runStart=System.nanoTime();phaseStart=runStart;lastSample=0;
            phase=args[1];phaseNo=1;phaseSamples=0;samples=0;seq=0;tracks.clear();
            Runtime r=Runtime.getRuntime();
            out("START","phase="+phase+" phaseNo="+phaseNo+" cpus="+r.availableProcessors()+" maxHeap="+r.maxMemory()+" "+cg.fields());
        }else if(args[0].equals("phase")&&active){
            if(System.nanoTime()-runStart>=MAX_NS||phaseNo>=32){finish("time_or_phase_limit");return true;}
            phase=args[1];phaseNo++;phaseStart=System.nanoTime();lastSample=0;phaseSamples=0;
            out("PHASE","phase="+phase+" phaseNo="+phaseNo);
        }else return false;
        sender.sendMessage("NexuzBench phase "+phase);return true;
    }
    @EventHandler public synchronized void login(PlayerLoginEvent e){
        if(!active)return;
        track(e.getPlayer(),System.nanoTime());
    }
    private Track track(Player p,long loginNs){
        Track t=tracks.get(p);
        if(t!=null)return t;
        if(tracks.size()>=MAX_SESSIONS){finish("session_limit");return null;}
        t=new Track("P"+(tracks.size()+1),loginNs);tracks.put(p,t);
        out("SESSION","id="+t.id+" loginEvent="+yn(loginNs>=0));
        return t;
    }
    private void finish(String reason){
        if(!active)return;
        active=false;
        out("STOP","reason="+reason+" samples="+samples+" "+cg.fields());
        tracks.clear();
    }
    @Override public synchronized void onDisable(){if(active)finish("server_disable");}
    private synchronized void sample(){
        if(!active)return;
        long now=System.nanoTime();
        if(now-runStart>=MAX_NS||samples>=MAX_SAMPLES){finish("time_limit");return;}
        var connected=new ArrayList<Player>();
        for(var p:getServer().getOnlinePlayers().values())if(p.isConnected())connected.add(p);
        if(connected.size()>2){finish("more_than_two_players");return;}
        try{
            long begin=System.nanoTime();
            samples++;phaseSamples++;
            StringBuilder rows=new StringBuilder();
            double separation=-1,direction=-2;
            if(connected.size()==2&&connected.get(0).getLevel()==connected.get(1).getLevel())
                separation=Math.hypot(connected.get(0).getX()-connected.get(1).getX(),connected.get(0).getZ()-connected.get(1).getZ());
            // Serialize the short snapshot on the original manager monitor; no reflection or extra generation.
            for(Player p:connected){
                Track t=track(p,-1); if(t==null)return;
                String line=(p.getLevel()==null||p.getPlayerChunkManager()==null)?"id="+t.id+" waiting=true":playerRow(p,t,now);
                if(line==null){finish("used_set_limit_or_counter_reset");return;}
                rows.append(line).append('\n');
            }
            if(connected.size()==2){
                Player a=connected.get(0),b=connected.get(1);
                Track ca=tracks.get(a),cb=tracks.get(b);
                if(ca!=null&&cb!=null&&ca.originSet&&cb.originSet&&a.getLevel()==b.getLevel()){
                    double ax=a.getX()-ca.x,az=a.getZ()-ca.z,bx=b.getX()-cb.x,bz=b.getZ()-cb.z;
                    double denom=Math.hypot(ax,az)*Math.hypot(bx,bz);
                    if(denom>=1)direction=Math.max(-1,Math.min(1,(ax*bx+az*bz)/denom));
                }
            }
            Runtime r=Runtime.getRuntime();
            String cgFields=cg.fields();
            long interval=lastSample==0?0:ms(now-lastSample);
            out("SAMPLE",String.format(Locale.ROOT,"phase=%s phaseNo=%d index=%d phaseIndex=%d phaseMs=%d intervalMs=%d online=%d tps=%.3f serverTick=%d workers=%d activeWorkers=%d queuedWorkers=%d heapUsed=%d separation=%.3f direction=%.6f probeMs=%.3f %s",
                phase,phaseNo,samples,phaseSamples,ms(now-phaseStart),interval,connected.size(),getServer().getTicksPerSecondAverage(),getServer().getTick(),
                getServer().getComputeThreadPool().getParallelism(),getServer().getComputeThreadPool().getActiveThreadCount(),getServer().getComputeThreadPool().getQueuedSubmissionCount(),
                r.totalMemory()-r.freeMemory(),separation,direction,(System.nanoTime()-begin)/1e6,cgFields));
            for(String line:rows.toString().split("\n"))if(!line.isEmpty())out("PLAYER","phase="+phase+" phaseNo="+phaseNo+" index="+samples+" "+line);
            lastSample=now;
        }catch(RuntimeException e){
            // Exception type only. Never leak player data, paths or stack trace.
            out("ERROR","type="+e.getClass().getSimpleName());finish("sample_error");
        }
    }
    private String playerRow(Player p,Track t,long now){
        var pm=p.getPlayerChunkManager();
        LongOpenHashSet used;
        int total;
        synchronized(pm){
            if(pm.getUsedChunks().size()>MAX_USED)return null;
            used=new LongOpenHashSet(pm.getUsedChunks());total=pm.getLevelChunksSentSinceStart();
        }
        Level level=p.getLevel();
        if(level==null)return null;
        if(t.phaseNo!=phaseNo){
            t.phaseNo=phaseNo;t.firstSent=total;t.lastSent=total;t.newUnique=0;t.seen.clear();t.seen.addAll(used);
            t.originSet=p.spawned;t.originLevel=level;t.x=p.getX();t.z=p.getZ();
        }
        if(total<t.lastSent||t.originLevel!=level)return null;
        int sentDelta=total-t.lastSent;t.lastSent=total;
        if(!t.originSet&&p.spawned){t.originSet=true;t.x=p.getX();t.z=p.getZ();}
        for(long key:used){
            if(!t.seen.contains(key)){
                if(t.seen.size()>=MAX_SEEN)return null;
                t.seen.add(key);t.newUnique++;
            }
        }
        if(!t.spawnSeen&&p.spawned){
            t.spawnSeen=true;
            out("SPAWN","id="+t.id+" loginToObservedSpawnMs="+(t.loginNs<0?-1:ms(now-t.loginNs))+" health="+p.getHealth()+" inDimension="+yn(level.isYInRange(p.getFloorY())));
        }
        int cx=p.getChunkX(),cz=p.getChunkZ(),ready=0,nearUsed=0,demand=0;
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            int x=cx+dx,z=cz+dz;long key=Level.chunkHash(x,z);
            if(used.contains(key))nearUsed++;
            if(level.hasCompleteChunkGenerationDemand(x,z))demand++;
            var physical=level.getPhysicalChunkIfLoaded(x,z);
            if(physical instanceof Chunk c&&c.isStorageResolved()&&c.isInitiated()&&c.isGenerationComplete()
                &&c.isAvailable()&&c.isLightingReady()&&!c.isGenerationPublicationPending()&&!c.isDiscarded())ready++;
        }
        var d=level.getChunkGenerationDiagnostic(cx,cz);
        double net=t.originSet?Math.hypot(p.getX()-t.x,p.getZ()-t.z):0;
        return String.format(Locale.ROOT,
            "id=%s spawned=%s alive=%s inDimension=%s survival=%s fly=%s grounded=%s sprint=%s health=%.3f net=%.3f nearReady=%d nearUsed=%d nearDemand=%d sentTotal=%d sentDelta=%d phaseSent=%d distinctLower=%d pending=%d suspended=%d inFlight=%d levelTps=%.3f levelMs=%.3f",
            t.id,yn(p.spawned),yn(p.getHealth()>0),yn(level.isYInRange(p.getFloorY())),yn(p.isSurvival()),
            yn(p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING)),yn(p.isOnGround()),yn(p.isSprinting()),(double)p.getHealth(),net,
            ready,nearUsed,demand,total,sentDelta,total-t.firstSent,t.newUnique,d.pendingCount(),d.suspended(),d.inFlightCount(),level.getMeasuredTps(),level.tickRateTimeNanos/1e6);
    }
    /** Exact process cgroup v2 only; unavailable or v1 stays explicitly unknown. */
    private static final class Cgroup {
        final Path path;
        Cgroup(Path path){this.path=path;}
        static String unescape(String s){return s.replace("\\040"," ").replace("\\011","\t").replace("\\134","\\");}
        static Cgroup find(){
            try{
                String c=null;
                for(String l:Files.readAllLines(Path.of("/proc/self/cgroup")))if(l.startsWith("0::"))c=l.substring(3);
                if(c==null||!c.startsWith("/"))return new Cgroup(null);
                Path cp=Path.of(c).normalize();
                for(String l:Files.readAllLines(Path.of("/proc/self/mountinfo"))){
                    String[] halves=l.split(" - ",2);
                    if(halves.length!=2||!halves[1].startsWith("cgroup2 "))continue;
                    String[] cols=halves[0].split(" ");
                    if(cols.length<6)continue;
                    Path root=Path.of(unescape(cols[3])).normalize(),mount=Path.of(unescape(cols[4])).normalize();
                    Path p=cp.equals(Path.of("/"))?mount:cp.startsWith(root)?mount.resolve(root.relativize(cp)):null;
                    if(p!=null&&Files.isReadable(p.resolve("memory.current"))&&Files.isReadable(p.resolve("cpu.max")))return new Cgroup(p);
                }
            }catch(Exception ignored){}
            return new Cgroup(null);
        }
        String scalar(String name){try{
            String s=Files.readString(path.resolve(name)).strip();return s.matches("[0-9]+|max")?s:"unknown";
        }catch(Exception e){return "unknown";}}
        String stat(String name,String key){try{
            for(String l:Files.readAllLines(path.resolve(name))){String[] s=l.split(" ");if(s.length==2&&s[0].equals(key)&&s[1].matches("[0-9]+"))return s[1];}
        }catch(Exception ignored){}return "unknown";}
        String fields(){
            String quota="unknown",period="unknown";
            if(path!=null)try{
                String[] p=Files.readString(path.resolve("cpu.max")).strip().split(" ");
                if(p.length==2&&p[0].matches("max|[0-9]+")&&p[1].matches("[0-9]+")){quota=p[0];period=p[1];}
            }catch(Exception ignored){}
            return "cgMemory="+scalar("memory.current")+" cgMax="+scalar("memory.max")+" cgCpuQuota="+quota+" cgCpuPeriod="+period
                +" cgUsageUs="+stat("cpu.stat","usage_usec")+" cgThrottleUs="+stat("cpu.stat","throttled_usec")+" cgOomKill="+stat("memory.events","oom_kill");
        }
    }
}
