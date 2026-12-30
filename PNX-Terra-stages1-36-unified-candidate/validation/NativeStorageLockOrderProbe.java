package org.powernukkitx.level.format.leveldb;

import java.lang.management.ManagementFactory;
import java.nio.file.*;
import java.util.Arrays;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicReference;

/** Actual LevelDB open/close reference-count lock ordering under a controlled
 * two-thread schedule. Dedicated fresh directory, no user world or server.
 * The red process uses daemon workers so detected monitor deadlock is bounded.
 */
public final class NativeStorageLockOrderProbe extends org.powernukkitx.plugin.PluginBase {
    static void must(boolean condition,String message){if(!condition)throw new AssertionError(message);}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals(
                    "private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked fresh fixture only");
                must(getServer().getOnlinePlayers().isEmpty(),"no real players");
                String mode=System.getProperty("pnxterra.privategroup.mode","");
                must(Arrays.asList("lock-red","lock-green").contains(mode),"explicit lock mode");
                run(mode.equals("lock-red"));
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        },20);
    }
    void run(boolean red)throws Exception{
        Path root=Path.of("lock-probe-db").toAbsolutePath().normalize();
        must(!Files.exists(root),"fresh native database only");
        Files.createDirectory(root);String key=root.toString();
        LevelDBStorage storage=new LevelDBStorage(1,key);
        var field=LevelDBProvider.class.getDeclaredField("CACHE");field.setAccessible(true);
        @SuppressWarnings("unchecked") var cache=(java.util.Map<String,LevelDBStorage>)field.get(null);
        synchronized(cache){must(cache.put(key,storage)==null,"unique cache entry");}
        CountDownLatch cacheHeld=new CountDownLatch(1),enterIncrement=new CountDownLatch(1);
        AtomicReference<Throwable> error=new AtomicReference<>();
        Thread open=new Thread(()->{
            try{synchronized(cache){
                must(cache.get(key)==storage,"same cached native storage");
                cacheHeld.countDown();
                must(enterIncrement.await(10,TimeUnit.SECONDS),"increment gate timeout");
                storage.incrementRefCount();
            }}catch(Throwable failure){error.compareAndSet(null,failure);}
        },"probe-open-cached-dimension");
        Thread close=new Thread(()->{
            try{must(cacheHeld.await(10,TimeUnit.SECONDS),"cache gate");storage.close();}
            catch(Throwable failure){error.compareAndSet(null,failure);}
        },"probe-close-dimension");
        open.setDaemon(true);close.setDaemon(true);open.start();close.start();
        must(cacheHeld.await(10,TimeUnit.SECONDS),"cache owner");
        long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(10);
        while(close.getState()!=Thread.State.BLOCKED&&System.nanoTime()<deadline)Thread.sleep(5);
        must(close.getState()==Thread.State.BLOCKED,"native close must wait on held cache");
        enterIncrement.countDown();
        open.join(1000);close.join(1000);
        if(red){
            long[] dead=ManagementFactory.getThreadMXBean().findDeadlockedThreads();
            must(dead!=null&&Arrays.stream(dead).anyMatch(id->id==open.threadId())&&Arrays.stream(dead).anyMatch(id->id==close.threadId()),"expected actual monitor deadlock");
            getLogger().info("NATIVE_STORAGE_LOCK_ORDER_RED deadlocked="+open.getName()+","+close.getName());
            // Bounded external fixture kill after checked marker.
            Thread.sleep(10000);throw new AssertionError("controlled kill did not arrive");
        }
        must(!open.isAlive()&&!close.isAlive()&&error.get()==null,"workers failed or deadlocked: "+error.get());
        synchronized(cache){must(cache.get(key)==storage,"shared DB closed prematurely");}
        // Open ref survives prior close, final close releases the exact cache entry.
        storage.close();
        synchronized(cache){must(!cache.containsKey(key),"cache not removed after final close");}
        LevelDBStorage reopened=new LevelDBStorage(1,key);
        synchronized(cache){must(cache.put(key,reopened)==null,"cold cache ownership");}
        reopened.close();
        synchronized(cache){must(!cache.containsKey(key),"cold final close");}
        getLogger().info("NATIVE_STORAGE_LOCK_ORDER_GREEN both workers complete, remaining reference valid, final close and native reopen pass");
    }
}
