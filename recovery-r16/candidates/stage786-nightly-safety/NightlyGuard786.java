package ru.leshaxarisha.pnxrtp;

import java.io.IOException;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributeView;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.concurrent.*;

/** Explicit offline admission only. No chunk, journal or provider operations. */
final class NightlyGuard786 implements AutoCloseable {
    static final long DEFAULT_BUDGET=20_000_000_000L, DEFAULT_RESERVE=2_000_000_000L;
    static final long MAX_AGE=TimeUnit.SECONDS.toNanos(60), REFRESH=TimeUnit.SECONDS.toNanos(30);
    private static final long MAX_SCAN=TimeUnit.SECONDS.toNanos(10);
    private static final int MAX_ENTRIES=500_000, MAX_DEPTH=64;
    record Config(Path root,Path runtime,long budget,long reserve) {
        Config {
            if(root==null||runtime==null||!root.isAbsolute()||root.getNameCount()==0
                    ||!root.equals(root.normalize())||!runtime.isAbsolute()||!runtime.equals(runtime.normalize())
                    ||!runtime.startsWith(root)||budget<=reserve||budget>DEFAULT_BUDGET||reserve<1_000_000_000L)
                throw new IllegalArgumentException("nightly config");
        }
        static Config fromProperties(){
            String raw=System.getProperty("pnxrtp.nightly.root","");
            Path root=Path.of(raw);
            if(!raw.equals(root.toString()))throw new IllegalArgumentException("canonical root spelling");
            return new Config(root,Path.of(System.getProperty("user.dir")).toAbsolutePath().normalize(),
                    Long.parseLong(System.getProperty("pnxrtp.nightly.softBytes",Long.toString(DEFAULT_BUDGET))),
                    Long.parseLong(System.getProperty("pnxrtp.nightly.reserveBytes",Long.toString(DEFAULT_RESERVE))));
        }
    }
    record Sample(long started,long used,long usable,int entries,String error){}
    private record Pending(long epoch,CompletableFuture<Sample> future){}
    private static final class Scan {
        final long started=System.nanoTime(); int entries; long used;
        void bound(int depth)throws IOException{
            if(Thread.currentThread().isInterrupted()||System.nanoTime()-started>=MAX_SCAN
                    ||depth>MAX_DEPTH||++entries>MAX_ENTRIES)throw new IOException("scan-bound");
        }
    }
    private final Config config;
    private ExecutorService scanner;
    private Pending pending; // producer thread only
    private long epoch,lastScan;
    private boolean scheduled,closed;
    private volatile Sample sample;
    NightlyGuard786(Config config){this.config=config;}
    static NightlyGuard786 configured(){
        try{return new NightlyGuard786(Config.fromProperties());}
        catch(RuntimeException e){return new NightlyGuard786(null);}
    }
    /** Producer only. Never waits for disk or for a pending snapshot. */
    void poll(long now){
        if(config==null||closed)return;
        if(pending!=null&&pending.future().isDone()){
            Pending done=pending;pending=null;
            Sample result;
            try{result=done.future().getNow(null);}
            catch(RuntimeException ex){result=new Sample(now,0,0,0,"scan-task-error");}
            if(done.epoch()==epoch)sample=result;
        }
        if(pending!=null||scheduled&&now-lastScan<REFRESH)return;
        scheduled=true;lastScan=now;
        if(scanner==null)scanner=Executors.newSingleThreadExecutor(r->{
            Thread t=new Thread(r,"PNXRTP-nightly-disk");t.setDaemon(true);return t;
        });
        try{pending=new Pending(epoch,CompletableFuture.supplyAsync(()->scan(config),scanner));}
        catch(RuntimeException ex){sample=new Sample(now,0,0,0,"scan-submit-error");}
    }
    /** No stale evidence carried across explicit stop/new start, even with an old read in flight. */
    void reset(){epoch++;sample=null;scheduled=false;}
    String reason(boolean spawn,boolean empty,long now){return admission(sample,config,spawn,empty,now);}
    static String admission(Sample sample,Config config,boolean spawn,boolean empty,long now){
        if(!spawn)return "nightly-spawn-only";
        if(!empty)return "nightly-players-online";
        if(config==null)return "nightly-config-invalid";
        return evaluate(sample,config,now);
    }
    static String evaluate(Sample s,Config c,long now){
        if(s==null)return "nightly-disk-awaiting";
        if(s.error()!=null)return "nightly-disk-"+s.error();
        long age=now-s.started();
        if(age<0||age>=MAX_AGE)return "nightly-disk-stale";
        if(s.used()<0||s.usable()<0)return "nightly-disk-invalid";
        // Separate soft allocation headroom and physical usable-space reserve.
        // This is a conservative snapshot threshold, NOT a filesystem or panel quota.
        if(s.used()>=c.budget()-c.reserve())return "nightly-soft-budget";
        if(s.usable()<c.reserve())return "nightly-physical-reserve";
        return null;
    }
    String status(long now){
        Sample s=sample;
        return s==null?"без снимка":("used="+s.used()+" usable="+s.usable()+" entries="+s.entries()
                +" ageSec="+TimeUnit.NANOSECONDS.toSeconds(now-s.started())+" error="+s.error());
    }
    @Override public void close(){
        closed=true;reset();
        if(scanner!=null)scanner.shutdownNow();
    }
    // Open every path component relative to an anchored directory descriptor.
    // No directory symlink can be followed even if swapped between attributes and open.
    private static SecureDirectoryStream<Path> open(Path path)throws IOException{
        DirectoryStream<Path> first=Files.newDirectoryStream(path.getRoot());
        if(!(first instanceof SecureDirectoryStream<Path> secure)){
            first.close();throw new IOException("secure-directory-required");
        }
        SecureDirectoryStream<Path> current=secure;
        try{
            for(Path part:path){
                SecureDirectoryStream<Path> next=current.newDirectoryStream(part,LinkOption.NOFOLLOW_LINKS);
                try{current.close();}catch(IOException e){next.close();throw e;}
                current=next;
            }
            return current;
        }catch(IOException|RuntimeException ex){
            try{current.close();}catch(IOException e){ex.addSuppressed(e);}
            throw ex;
        }
    }
    private static Object identity(SecureDirectoryStream<Path> dir)throws IOException{
        BasicFileAttributes a=dir.getFileAttributeView(BasicFileAttributeView.class).readAttributes();
        if(!a.isDirectory()||a.fileKey()==null)throw new IOException("identity-unavailable");
        return a.fileKey();
    }
    private static void walk(SecureDirectoryStream<Path> dir,Scan s,int depth)throws IOException{
        for(Path entry:dir){
            s.bound(depth);Path name=entry.getFileName();
            if(name==null||name.getNameCount()!=1||name.toString().equals(".")||name.toString().equals(".."))
                throw new IOException("invalid-entry");
            BasicFileAttributes a=dir.getFileAttributeView(name,BasicFileAttributeView.class,
                    LinkOption.NOFOLLOW_LINKS).readAttributes();
            if(a.size()<0||!(a.isRegularFile()||a.isDirectory()||a.isSymbolicLink()))
                throw new IOException("unsupported-entry");
            s.used=Math.addExact(s.used,a.size());
            if(a.isDirectory()){
                if(depth>=MAX_DEPTH)throw new IOException("scan-depth-bound");
                try(var child=dir.newDirectoryStream(name,LinkOption.NOFOLLOW_LINKS)){
                    if(a.fileKey()==null||!a.fileKey().equals(identity(child)))throw new IOException("entry-changed");
                    walk(child,s,depth+1);
                }
            }
        }
    }
    static Sample scan(Config config){
        Scan s=new Scan();
        try{
            // Secure relative opens reject every symbolic path component, not merely
            // the final root. Do not resolve symlinks in an attempted canonicalization.
            Object rootIdentity,runtimeIdentity;
            try(var dir=open(config.root());var runtime=open(config.runtime())){
                rootIdentity=identity(dir);runtimeIdentity=identity(runtime);
                walk(dir,s,0);
            }
            if(System.nanoTime()-s.started>=MAX_SCAN)throw new IOException("scan-bound");
            long usable=Math.min(Files.getFileStore(config.root()).getUsableSpace(),
                    Files.getFileStore(config.runtime()).getUsableSpace());
            try(var root=open(config.root());var runtime=open(config.runtime())){
                if(!rootIdentity.equals(identity(root))||!runtimeIdentity.equals(identity(runtime)))
                    throw new IOException("root-changed");
            }
            if(System.nanoTime()-s.started>=MAX_SCAN)throw new IOException("scan-bound");
            return new Sample(s.started,s.used,usable,s.entries,null);
        }catch(IOException|RuntimeException ex){
            return new Sample(s.started,0,0,s.entries,"scan-error");
        }
    }
}
