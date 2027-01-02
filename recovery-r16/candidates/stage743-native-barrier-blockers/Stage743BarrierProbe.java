package org.powernukkitx.terra.probe;

import org.powernukkitx.Player;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.generator.ChunkGenerationState;

import java.lang.reflect.Field;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.HexFormat;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.locks.ReentrantLock;
import java.util.jar.JarFile;
import java.util.regex.Pattern;

/** Fixture-only read-only snapshot of a genuine state-5 blocker of a retained near state-8 hole.
 * Copy exact membership under a nonblocking tryLock, release before ANY native queue diagnostics.
 * No acquisition, generation, completion, rank, barrier, permission or persistence mutation.
 */
final class Stage743BarrierProbe {
    private static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage743.blockers");
    private static final Pattern HOLE=Pattern.compile("(-?\\d+),(-?\\d+):NEEDS_LIGHTING/r11/d0/s0/qnull/queuedfalse/drive-1/wait(-?\\d+),(-?\\d+)@5/8/age0");
    private static final int MAX_ATTEMPTS=32, MAX_ENVELOPE=128, MAX_INCOMPLETE=64;
    private static final long MIN_INTERVAL=2_000_000_000L;
    private int attempts;
    private long lastAttempt;
    private boolean disabled;
    private Bind binding;

    private record Pos(int x,int z) {}
    private record Focus(int rootX,int rootZ,int targetX,int targetZ) {}
    private record Anchor(Pos pos,boolean complete,boolean requested,boolean submitting,boolean session) {}
    private record Copy(int expected,int completed,long polls,List<Anchor> anchors,int missing) {}

    private static final Map<String,String> ADAPTER_CLASSES=Map.of(
       "org.powernukkitx.terra.TerraGenerator","1cfca3ddaa55a671cc2526c7923251470e7889ef62a8fda34252f0a6c80fcac1",
       "org.powernukkitx.terra.TerraGenerator$CrossChunkApplyStage","747b1501f6017ee4a3d48fd53ddf6a8436ae8aca31babe33ea381cd2c6e8b480",
       "org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime","b00e63edfae06e3437b807639e68540a04c614557bfd3d3da7b658abed3e0d94",
       "org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime$1","1f7ca3a45afd45d92e4c9f09512ab5651032c7b24b5201a09947f9f5c6625ef8",
       "org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler","fc916edd914b025b1e8e4bd1298519cf79c4fdfc9c911936794e245fbe7b79b6",
       "org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler$TargetBarrier","54884e73879dff8107680394b21e14e770ddbe3e158e50716c08b2b41b576944",
       "org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler$AnchorEnvelope","f8ec0e5ff095d762faa098f5d7d5d57cb89888a1d31dd5479c0bd93b5fffe006",
       "org.powernukkitx.terra.crosschunk.journal.ChunkPos","7afb5acedf359a0f31a475ef991b34807feb9d0f650636ff5e4da55c575926a3");
    private static final Map<String,String> CORE_CLASSES=Map.of(
       "org.powernukkitx.level.generator.ChunkGenerationManager","af42f0a83ed0e783b3ed4c0eb3e46f1c029ed5ae09b955729b25c54f0ac24e35",
       "org.powernukkitx.level.generator.ChunkGenerationManager$GenerationDiagnostic","a05d63b341678b58e683a650eb392034f23d4393b2248c943602d5a33dc89356",
       "org.powernukkitx.level.generator.ChunkGenerationState","4011fa46661dfe979092f6974169a12c6824505a3cbd72d2d4dae1f4e755451a",
       "org.powernukkitx.level.generator.NearHolePriority","01c16d52b6fc946a12ceff823e33925222116f5c7db1eb3e7c84c46b997709d7",
       "org.powernukkitx.level.generator.ScopedViewReadinessPriority$Snapshot","c64a81fe235ece0ec74b3da8f360c6b1ed92697a32341539702c175e7919222c",
       "org.powernukkitx.level.generator.ScopedViewReadinessPriority","63c8123e2ef91dd38e9901045924ced2e34b188caf6ab0bbb17b5d09b05c4f4d");

    private static void require(boolean yes,String why) {
        if(!yes)throw new IllegalStateException(why);
    }
    private static Field f(Class<?> c,String n)throws ReflectiveOperationException{
        var v=c.getDeclaredField(n);v.setAccessible(true);return v;
    }
    private static Path fixtureRoot()throws Exception{
        Path root=Path.of(".").toRealPath();
        require(root.getParent().getFileName().toString().equals("build705")&&Set.of("paired-off","paired-on").contains(root.getFileName().toString()),"fixture-root");
        Path cloud=root.resolve(".pnxterra-stage695-cloud-test");
        Path local=root.resolve(".pnxterra-local-protocol-fixture");
        require(Files.isRegularFile(cloud,LinkOption.NOFOLLOW_LINKS)&&Files.readString(cloud).equals("PNXRTP-STAGE695-CLOUD-TEST-v1\n"+root+"\n"),"cloud-marker");
        require(Files.isRegularFile(local,LinkOption.NOFOLLOW_LINKS)&&Files.readString(local).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n"),"local-marker");
        require(!Files.exists(root.resolve("start.sh"))&&!Files.exists(root.resolve("NEXUZ-root-start.sh")),"host-launcher");
        return root;
    }

    private static void exactClasses(ClassLoader loader,Path expected,Map<String,String> specs)throws Exception{
        require(Files.isRegularFile(expected,LinkOption.NOFOLLOW_LINKS),"jar-file");
        try(var jar=new JarFile(expected.toFile())){
            for(var e:specs.entrySet()){
                Class<?> c=Class.forName(e.getKey(),false,loader);
                require(c.getClassLoader()==loader,"classloader");
                require(Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(expected.toRealPath()),"class-source");
                String name=e.getKey().replace('.','/')+".class";
                byte[] bytes;
                try(var in=jar.getInputStream(jar.getJarEntry(name))){bytes=in.readAllBytes();}
                require(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes)).equals(e.getValue()),"class-sha");
            }
        }
    }

    private static final class Bind {
        final Level level;
        final Object generator,runtime,scheduler;
        final Field generatorRuntime,runtimeScheduler,runtimeLevel,runtimeShutdown,schedulerClosed,schedulerFailure;
        final Field targets,requested,submitting,sessions,barrierTarget,barrierEnvelope,barrierCompleted,barrierCount,barrierPolls,barrierReady;
        final Field envelopeSize,envelopeSparse;
        final ReentrantLock lock;
        final Constructor<?> coord;
        final Method x,z;
        final Class<?> posClass,barrierClass,envelopeClass;

        Bind(Level level)throws Exception {
            this.level=level;generator=level.getGenerator();
            Class<?> gc=generator.getClass();ClassLoader cl=gc.getClassLoader();
            require(gc.getName().equals("org.powernukkitx.terra.TerraGenerator"),"generator");
            Path root=fixtureRoot();
            exactClasses(cl,root.resolve("plugins/PNX-Terra-1.0.0.jar"),ADAPTER_CLASSES);
            exactClasses(Level.class.getClassLoader(),root.resolve("engine/powernukkitx.jar"),CORE_CLASSES);
            generatorRuntime=f(gc,"journalRuntime");runtime=generatorRuntime.get(generator);
            require(runtime!=null&&runtime.getClass().getName().equals("org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime")&&runtime.getClass().getClassLoader()==cl,"runtime");
            runtimeScheduler=f(runtime.getClass(),"scheduler");runtimeLevel=f(runtime.getClass(),"level");runtimeShutdown=f(runtime.getClass(),"shutdownStarted");
            scheduler=runtimeScheduler.get(runtime); Class<?> sc=scheduler.getClass();
            require(sc.getName().equals("org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler")&&sc.getClassLoader()==cl,"scheduler");
            require(runtimeLevel.get(runtime)==level,"runtime-level");
            schedulerClosed=f(sc,"closed");schedulerFailure=f(sc,"journalFailure");
            lock=(ReentrantLock)f(sc,"lock").get(scheduler);
            targets=f(sc,"targets");requested=f(sc,"requestedAnchors");submitting=f(sc,"submittingAnchors");sessions=f(sc,"sessions");
            barrierClass=Class.forName(sc.getName()+"$TargetBarrier",false,cl);
            envelopeClass=Class.forName(sc.getName()+"$AnchorEnvelope",false,cl);
            barrierTarget=f(barrierClass,"target");barrierEnvelope=f(barrierClass,"envelope");barrierCompleted=f(barrierClass,"completedAnchors");
            barrierCount=f(barrierClass,"completedCount");barrierPolls=f(barrierClass,"retryPolls");barrierReady=f(barrierClass,"ready");
            envelopeSize=f(envelopeClass,"size");envelopeSparse=f(envelopeClass,"sparse");
            posClass=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,cl);
            coord=posClass.getConstructor(int.class,int.class);x=posClass.getMethod("x");z=posClass.getMethod("z");
            System.out.println("P121_STAGE743_BIND classes=14 exact=true owner=true levelIdentity="+System.identityHashCode(level));
        }

        boolean current(Level l)throws Exception{
            return l==level&&l.getGenerator()==generator&&owned();
        }
        boolean owned()throws Exception{
            return generatorRuntime.get(generator)==runtime&&runtimeScheduler.get(runtime)==scheduler&&runtimeLevel.get(runtime)==level
                    &&!runtimeShutdown.getBoolean(runtime)&&!schedulerClosed.getBoolean(scheduler)&&schedulerFailure.get(scheduler)==null;
        }

        Pos position(Object o)throws Exception {
            require(o!=null&&o.getClass()==posClass,"anchor-coord-type");
            return new Pos((Integer)x.invoke(o),(Integer)z.invoke(o));
        }

        /** Caller holds existing scheduler lock. Copy the exact immutable sparse list, completed
         * bitset state and bounded membership only. Never invoke Level/manager/journal methods here. */
        Copy copy(int tx,int tz)throws Exception{
            Object key=coord.newInstance(tx,tz);
            Object t=((Map<?,?>)targets.get(scheduler)).get(key);
            if(t==null)return null;
            require(t.getClass()==barrierClass&&position(barrierTarget.get(t)).equals(new Pos(tx,tz)),"barrier-target");
            if(((CompletableFuture<?>)barrierReady.get(t)).isDone())return null;
            Object env=barrierEnvelope.get(t);require(env.getClass()==envelopeClass,"envelope");
            int size=envelopeSize.getInt(env),complete=barrierCount.getInt(t);
            BitSet done=(BitSet)barrierCompleted.get(t);
            require(size>0&&complete>=0&&complete<=size&&done.cardinality()==complete&&done.length()<=size,"barrier-bitcount");
            List<?> actual=(List<?>)envelopeSparse.get(env);
            if(size>MAX_ENVELOPE||size-complete>MAX_INCOMPLETE||actual==null)return new Copy(size,complete,barrierPolls.getLong(t),List.of(),size-complete);
            require(actual.size()==size,"sparse-size");
            Set<?> req=(Set<?>)requested.get(scheduler);Map<?,?> sub=(Map<?,?>)submitting.get(scheduler),sess=(Map<?,?>)sessions.get(scheduler);
            var anchors=new ArrayList<Anchor>(size);var seen=new HashSet<Pos>();
            for(int i=0;i<size;i++){
                Object a=actual.get(i);Pos pos=position(a);
                require(seen.add(pos),"duplicate-required-anchor");
                anchors.add(new Anchor(pos,done.get(i),req.contains(a),sub.containsKey(a),sess.containsKey(a)));
            }
            return new Copy(size,complete,barrierPolls.getLong(t),List.copyOf(anchors),size-complete);
        }
    }

    void sample(Player p,Level level,int cx,int cz,List<String> holes){
        if(!ENABLED||disabled||attempts>=MAX_ATTEMPTS||!p.spawned||!p.isConnected()||!p.isSurvival()
                ||!p.isAlive()||p.getAdventureSettings().get(org.powernukkitx.AdventureSettings.Type.FLYING)
                ||!Set.of("R16FixtureA","R16FixtureB").contains(p.getName())
                ||!Files.isRegularFile(Path.of(".begin-native-motion"),LinkOption.NOFOLLOW_LINKS))return;
        if(!level.getServer().isPrimaryThread()||level.getServer().isLevelThreadMode()||level.isClosing()||!level.getName().equals("world")||p.getLevel()!=level)return;
        long now=System.nanoTime();if(attempts>0&&now-lastAttempt<MIN_INTERVAL)return;
        Focus target=null;
        for(String h:holes){
            var m=HOLE.matcher(h);
            if(!m.matches())continue;
            int dx=Integer.parseInt(m.group(1)),dz=Integer.parseInt(m.group(2));
            if(Math.abs(dx)>1||Math.abs(dz)>1)continue;
            long lx=(long)cx+dx,lz=(long)cz+dz;
            if(lx<Integer.MIN_VALUE||lx>Integer.MAX_VALUE||lz<Integer.MIN_VALUE||lz>Integer.MAX_VALUE)continue;
            int x=(int)lx,z=(int)lz,tx=Integer.parseInt(m.group(3)),tz=Integer.parseInt(m.group(4));
            if(Math.max(Math.abs((long)x-tx),Math.abs((long)z-tz))!=1)continue;
            target=new Focus(x,z,tx,tz);break;
        }
        if(target==null)return;
        lastAttempt=now;int id=++attempts;
        String prefix="P121_STAGE743_BARRIER id="+id+" name="+p.getName()+" center="+cx+","+cz+
                " root="+target.rootX()+","+target.rootZ()+" target="+target.targetX()+","+target.targetZ()+" atMs="+System.currentTimeMillis();
        try{
            if(binding==null)binding=new Bind(level);
            Bind b=binding;require(b.current(level),"bound-runtime");
            var ch=level.getPhysicalChunkIfLoaded(target.targetX(),target.targetZ());
            if(!(ch instanceof Chunk original)||original.isDiscarded()||original.getGenerationState()!=ChunkGenerationState.POPULATING){
                System.out.println(prefix+" status=target-raced-before");return;
            }
            if(!b.lock.tryLock()){System.out.println(prefix+" status=lock-busy");return;}
            Copy snap;long copyMs;
            try{
                require(b.owned(),"closed-runtime");
                snap=b.copy(target.targetX(),target.targetZ());
                copyMs=System.currentTimeMillis();
            }finally{b.lock.unlock();}
            if(snap==null){System.out.println(prefix+" status=barrier-raced");return;}
            if(snap.anchors().isEmpty()){System.out.println(prefix+" status=envelope-cap expected="+snap.expected()+" completed="+snap.completed());return;}
            require(snap.missing()>0,"empty-pending");
            // No scheduler lock held across Level.native diagnostic (which acquires the native queue lock).
            var line=new StringBuilder(prefix).append(" status=snapshot copyMs=").append(copyMs).append(" expected=").append(snap.expected())
                    .append(" completed=").append(snap.completed()).append(" retryPolls=").append(snap.polls())
                    .append(" required=");
            boolean first=true;
            for(Anchor a:snap.anchors()){
                if(!first)line.append(';');first=false;
                line.append(a.pos().x()).append(',').append(a.pos().z()).append(':')
                    .append(a.complete()?1:0).append(a.requested()?1:0).append(a.submitting()?1:0).append(a.session()?1:0);
            }
            line.append(" incomplete=");
            first=true;
            for(Anchor a:snap.anchors()){
                if(a.complete())continue;
                if(!first)line.append(';');first=false;
                int x=a.pos().x(),z=a.pos().z();
                var d=level.getChunkGenerationDiagnostic(x,z);
                int ceiling=level.getChunkViewProgressCeiling(Level.chunkHash(x,z));
                line.append(x).append(',').append(z).append(':').append(d.chunkState()).append('/').append(d.demandTarget()).append('/')
                    .append(d.requestState()).append('/').append(d.queued()).append('/').append(d.driveScheduled()).append('/')
                    .append(d.view()).append('/').append(ceiling).append('/').append(d.drivenCeiling()).append('/')
                    .append(d.drivenChunkCount()).append('/').append(d.ageMillis()).append('/').append(d.deferrals()).append('/').append(d.dependency().replace('/','~')).append('/')
                    .append(d.pendingCount()).append('/').append(d.inFlightCount()).append('/').append(d.suspended()).append('/').append(System.currentTimeMillis());
            }
            var after=level.getPhysicalChunkIfLoaded(target.targetX(),target.targetZ());
            boolean same=after==original&&!original.isDiscarded()&&original.getGenerationState()==ChunkGenerationState.POPULATING&&b.current(level);
            line.append(" sameActiveAfter=").append(same).append(" endMs=").append(System.currentTimeMillis());
            System.out.println(line);
        }catch(Exception e){
            disabled=true;System.out.println(prefix+" status=error type="+e.getClass().getSimpleName()+" reason="+sanitize(e.getMessage()));
        }
    }

    private static String sanitize(String reason) {
        if(reason==null)return "none";
        String clean=reason.replaceAll("[^A-Za-z0-9._-]","_");return clean.substring(0,Math.min(clean.length(),100));
    }
}
