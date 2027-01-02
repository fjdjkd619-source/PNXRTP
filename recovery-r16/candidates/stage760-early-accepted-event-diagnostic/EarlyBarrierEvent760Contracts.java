package org.powernukkitx.level.generator;

import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import java.lang.reflect.*;
import java.net.URLClassLoader;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.locks.ReentrantLock;

/** Java25 link/contract only, no Server, Level, world or native client instantiated. */
public final class EarlyBarrierEvent760Contracts {
    static void req(boolean x,String m){if(!x)throw new IllegalStateException(m);}
    static long k(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
    static void roots(){
        var view=new LongOpenHashSet();var sent=new LongOpenHashSet();var roles=new Long2IntOpenHashMap();
        long owned=k(1,2),partial=k(2,2),already=k(0,2),outside=k(3,3),unknown=k(1,3);
        view.add(owned);view.add(partial);view.add(already);view.add(outside);
        roles.put(partial,8);sent.add(already);
        long[] roots=EarlyBarrierEvent760.rootKeys(view,roles,sent,1,2);
        req(Arrays.equals(roots,new long[]{owned}),"actual view membership/partial/sent/unknown/near");
        req(Arrays.stream(roots).noneMatch(x->x==unknown),"default COMPLETE without actual view ownership");
        view.add(k(Integer.MIN_VALUE,0));view.add(k(Integer.MAX_VALUE,0));roles.clear();sent.clear();
        roots=EarlyBarrierEvent760.rootKeys(view,roles,sent,Integer.MAX_VALUE,0);
        req(Arrays.equals(roots,new long[]{k(Integer.MAX_VALUE,0)}),"offset overflow wrapped");
        Object anchor=new Object(),old=new Object(),fresh=new Object();Map<Object,Object> tokens=new HashMap<>();
        tokens.put(anchor,fresh);
        req(!EarlyBarrierEvent760.matchedToken(tokens,anchor,old)&&EarlyBarrierEvent760.matchedToken(tokens,anchor,fresh),"exact token identity");
        tokens.remove(anchor);req(!EarlyBarrierEvent760.matchedToken(tokens,anchor,null)&&!EarlyBarrierEvent760.matchedToken(tokens,anchor,fresh),"absent token");
        req(!EarlyBarrierEvent760.motionPool(false,true)&&!EarlyBarrierEvent760.motionPool(true,false)&&EarlyBarrierEvent760.motionPool(true,true),"marker and spawned required for reserved pool");
        req(!EarlyBarrierEvent760.quotaAvailable(false,8,0)&&EarlyBarrierEvent760.quotaAvailable(true,8,0)
                &&!EarlyBarrierEvent760.quotaAvailable(true,0,8)&&EarlyBarrierEvent760.quotaAvailable(false,0,8)
                &&!EarlyBarrierEvent760.quotaAvailable(false,8,8)&&!EarlyBarrierEvent760.quotaAvailable(true,8,8),"separate eight-event quotas");
        System.out.println("P121_STAGE760_ROOT_TOKEN_QUOTA_CONTRACT_PASS");
    }
    static void marker(Path root,String name,String value)throws Exception{
        Files.writeString(root.resolve(name),value+"\n"+root.toRealPath()+"\n");
    }
    static void fixtureGuard()throws Exception{
        Path parent=Files.createTempDirectory("stage760-guard-");
        try{
            Path root=Files.createDirectories(parent.resolve("build760/paired-off"));
            req(!EarlyBarrierEvent760.fixture(root,true),"missing markers");
            marker(root,".pnxterra-stage695-cloud-test","PNXRTP-STAGE695-CLOUD-TEST-v1");
            marker(root,".pnxterra-local-protocol-fixture","pnxterra-local-protocol-fixture-v1");
            Files.writeString(root.resolve("powernukkitx.jar"),"test build-link placeholder");
            req(!EarlyBarrierEvent760.fixture(root,true),"missing distinct build-link marker");
            marker(root,".pnxterra-stage760-build-link","PNXRTP-STAGE760-BUILD-LINK-v1");
            req(!EarlyBarrierEvent760.fixture(root,false)&&EarlyBarrierEvent760.fixture(root,true)
                &&EarlyBarrierEvent760.fixtureExecutable(root,true).equals(root.toRealPath().resolve("powernukkitx.jar")),"pathbound build-link guard");
            Files.createDirectories(root.resolve("engine"));
            req(!EarlyBarrierEvent760.fixture(root,true),"build-link cannot use native layout");
            Files.delete(root.resolve("engine"));
            Files.writeString(root.resolve("start.sh"),"not a launch script");
            req(!EarlyBarrierEvent760.fixture(root,true),"forbidden launcher");
            Files.delete(root.resolve("start.sh"));
            Path actual=root.resolve(".pnxterra-local-protocol-fixture"),copy=root.resolve("copy-marker");
            Files.move(actual,copy);Files.createSymbolicLink(actual,copy.getFileName());
            req(!EarlyBarrierEvent760.fixture(root,true),"symlink marker");
            Files.delete(actual);Files.move(copy,actual);
            Path wrong=Files.createDirectories(parent.resolve("build760/other"));
            marker(wrong,".pnxterra-stage695-cloud-test","PNXRTP-STAGE695-CLOUD-TEST-v1");
            marker(wrong,".pnxterra-local-protocol-fixture","pnxterra-local-protocol-fixture-v1");
            req(!EarlyBarrierEvent760.fixture(wrong,true),"wrong fixture root");

            Path nativeRoot=Files.createDirectories(parent.resolve("build705/paired-on"));
            marker(nativeRoot,".pnxterra-stage695-cloud-test","PNXRTP-STAGE695-CLOUD-TEST-v1");
            marker(nativeRoot,".pnxterra-local-protocol-fixture","pnxterra-local-protocol-fixture-v1");
            Files.writeString(nativeRoot.resolve(".pnxterra-nexuz-bench"),"PNXRTP-NEXUZ-BENCH-v1\n");
            Files.writeString(nativeRoot.resolve("powernukkitx.jar"),"test original placeholder (bytes pinned by native driver)");
            Path nativeMarker=nativeRoot.resolve(".pnxterra-stage760-native");
            Files.writeString(nativeMarker,"PNXRTP-STAGE760-NATIVE-v1\n"+nativeRoot.toRealPath()+"\n89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02\n");
            req(!EarlyBarrierEvent760.fixture(nativeRoot,true),"native executable missing");
            Path engine=Files.createDirectories(nativeRoot.resolve("engine")),executable=engine.resolve("powernukkitx.jar");
            Files.createSymbolicLink(executable,Path.of("../powernukkitx.jar"));
            req(!EarlyBarrierEvent760.fixture(nativeRoot,true),"native symlink executable");
            Files.delete(executable);Files.createLink(executable,nativeRoot.resolve("powernukkitx.jar"));
            req(!EarlyBarrierEvent760.fixture(nativeRoot,true),"native hardlink original/executable");
            Files.delete(executable);Files.writeString(executable,"test native overlay placeholder");
            req(EarlyBarrierEvent760.fixture(nativeRoot,true)&&EarlyBarrierEvent760.fixtureExecutable(nativeRoot,true).equals(executable.toRealPath()),"exact native fixture layout");
            marker(nativeRoot,".pnxterra-stage760-build-link","PNXRTP-STAGE760-BUILD-LINK-v1");
            req(!EarlyBarrierEvent760.fixture(nativeRoot,true),"mixed native/build-link marker");
            Files.delete(nativeRoot.resolve(".pnxterra-stage760-build-link"));
            Files.writeString(nativeMarker,"wrong native marker\n");
            req(!EarlyBarrierEvent760.fixture(nativeRoot,true),"wrong native marker");
            Path motion=nativeRoot.resolve(".begin-native-motion");
            req(!EarlyBarrierEvent760.motionMarker(nativeRoot),"missing motion marker");
            Files.writeString(motion,"ordinary native survival steps; no teleport\n");
            req(EarlyBarrierEvent760.motionMarker(nativeRoot),"exact driver motion marker");
            Files.writeString(motion,"ordinary native survival steps; no teleport\nextra");
            req(!EarlyBarrierEvent760.motionMarker(nativeRoot),"malformed motion marker");
            Files.delete(motion);Files.createSymbolicLink(motion,nativeMarker.getFileName());
            req(!EarlyBarrierEvent760.motionMarker(nativeRoot),"symlink motion marker");
            System.out.println("P121_STAGE760_FIXTURE_GUARD_PASS");
        }finally{try(var files=Files.walk(parent)){for(Path p:files.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}}
    }
    static Field f(Class<?> c,String n)throws Exception{Field x=c.getDeclaredField(n);x.setAccessible(true);return x;}
    static Class<?> load(ClassLoader cl,String n)throws Exception{
        Class<?> c=Class.forName(n,false,cl);c.getDeclaredFields();c.getDeclaredMethods();c.getDeclaredConstructors();return c;
    }
    static void link(Path adapter,boolean active)throws Exception{
        ClassLoader parent=EarlyBarrierEvent760.class.getClassLoader();
        Class<?> server=load(parent,"org.powernukkitx.Server");
        Class<?> jpl=load(parent,"org.powernukkitx.plugin.JavaPluginLoader");
        Class<?> pcl=load(parent,"org.powernukkitx.plugin.PluginClassLoader");
        req(pcl.getSuperclass()==URLClassLoader.class,"actual native plugin loader");
        Object javaLoader=jpl.getConstructor(server).newInstance(new Object[]{null});
        Constructor<?> ctor=pcl.getDeclaredConstructor(jpl,ClassLoader.class,java.io.File.class);ctor.setAccessible(true);
        try(URLClassLoader plugin=(URLClassLoader)ctor.newInstance(javaLoader,parent,adapter.toFile())){
            String sp="org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler";
            String rp="org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime";
            String jp="org.powernukkitx.terra.crosschunk.journal.";
            Class<?> scheduler=load(plugin,sp),barrier=load(plugin,sp+"$TargetBarrier"),env=load(plugin,sp+"$AnchorEnvelope");
            Class<?> runtime=load(plugin,rp),requester=load(plugin,rp+"$1"),pos=load(plugin,jp+"ChunkPos"),journal=load(plugin,jp+"PlacementJournal");
            Class<?> generator=load(plugin,"org.powernukkitx.terra.TerraGenerator");
            req(scheduler.getClassLoader()==plugin&&runtime.getClassLoader()==plugin&&pos.getClassLoader()==plugin
                &&Class.forName(EarlyBarrierEvent760.class.getName(),true,plugin)==EarlyBarrierEvent760.class,"actual cross-loader parent helper identity");
            for(String n:List.of("requester","lock","targets","requestedAnchors","submittingAnchors","sessions","closed","journalFailure"))f(scheduler,n);
            for(String n:List.of("target","ready","envelope","completedAnchors","completedCount"))f(barrier,n);
            f(env,"sparse");f(env,"size");f(pos,"x");f(pos,"z");
            f(runtime,"level");f(runtime,"scheduler");f(runtime,"shutdownStarted");f(requester,"this$0");f(requester,"val$level");f(generator,"journalRuntime");
            load(parent,"org.powernukkitx.level.PlayerChunkManager");load(parent,"org.powernukkitx.level.generator.ChunkGenerationManager");
            // Invoke the actual patched 3-arg scheduler constructor via its ordinary 2-arg
            // overload. Its default requester is not a runtime-owned fixture binding.
            // This executes the injected same symbolic Methodref across the actual native
            // PluginClassLoader, but creates no Level, generator or native world.
            Path tmp=Files.createTempDirectory("stage760-link-wal-");
            Object j=null,s=null;
            try{
                j=journal.getConstructor(Path.class).newInstance(tmp.resolve("journal.wal"));
                s=scheduler.getConstructor(String.class,journal).newInstance("stage760-link-contract",j);
                req(EarlyBarrierEvent760.activeForContract()==active,"constructor helper unexpectedly disabled or activated");
                // Real unchanged native exact token transitions, isolated test-only maps.
                Object anchor=pos.getConstructor(int.class,int.class).newInstance(1,2),old=new Object(),fresh=new Object();
                ReentrantLock lock=(ReentrantLock)f(scheduler,"lock").get(s);
                @SuppressWarnings("unchecked") Set<Object> requested=(Set<Object>)f(scheduler,"requestedAnchors").get(s);
                @SuppressWarnings("unchecked") Map<Object,Object> submitting=(Map<Object,Object>)f(scheduler,"submittingAnchors").get(s);
                Method finish=scheduler.getDeclaredMethod("finishSubmission",pos,Object.class,boolean.class);finish.setAccessible(true);
                lock.lock();
                try{
                    requested.add(anchor);submitting.put(anchor,fresh);
                    finish.invoke(s,anchor,old,true);
                    req(submitting.get(anchor)==fresh&&requested.contains(anchor),"old token changed lease");
                    finish.invoke(s,anchor,fresh,true);
                    req(!submitting.containsKey(anchor)&&requested.contains(anchor),"accepted token transition");
                    submitting.put(anchor,fresh);
                    finish.invoke(s,anchor,fresh,false);
                    req(!submitting.containsKey(anchor)&&!requested.contains(anchor),"rejected token transition");
                }finally{requested.clear();submitting.clear();lock.unlock();}
                System.out.println("P121_STAGE760_ACTUAL_PLUGIN_LOADER_LINK_PASS activeFixture="+active+" nativeTokenContract=true");
            }finally{
                if(s!=null)((AutoCloseable)s).close();
                if(j!=null)((AutoCloseable)j).close();
                try(var paths=Files.walk(tmp)){for(Path q:paths.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(q);}
            }
        }
    }
    public static void main(String[] args)throws Exception{
        req(args.length==2,"adapter path, active|off");
        boolean active=args[1].equals("active");req(active||args[1].equals("off"),"mode");
        roots();fixtureGuard();
        if(!active){
            // Default-OFF hooks must be inert even before initialization and with bad arguments.
            EarlyBarrierEvent760.owner(1,null,0,0);EarlyBarrierEvent760.adapter(1,null,null,null,null,true,true);
            EarlyBarrierEvent760.observe(null,null,0);EarlyBarrierEvent760.launched(null,true);EarlyBarrierEvent760.deferred(null);
        }
        EarlyBarrierEvent760.initialize();
        req(EarlyBarrierEvent760.activeForContract()==active,"fixture initialization/actual native field binding");
        link(Path.of(args[0]).toRealPath(),active);
        System.out.println("P121_STAGE760_CONTRACT_PASS Java="+System.getProperty("java.version")+" active="+active+" nativeServer=false");
    }
}
