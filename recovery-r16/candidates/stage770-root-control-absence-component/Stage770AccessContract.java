package org.powernukkitx.terra.probe;

import com.sun.jna.Function;
import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.NativeLibrary;
import com.sun.jna.Platform;
import java.io.IOException;
import java.lang.management.ManagementFactory;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.FileSystems;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HexFormat;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;

/** Build-only native access component experiment. Never loads Server, Terra, or a world.
 * Future adapter use is NOT authorized by this source. Only immutable ASCII path bytes
 * are retained; every query executes a fresh syscall. No quota/current/absence cache.
 */
public final class Stage770AccessContract {
    private static final Path ROOT=Path.of("/sys/fs/cgroup");
    private static final Path LIMIT=ROOT.resolve("memory.max");
    private static final Path CURRENT=ROOT.resolve("memory.current");
    private static final LinkOption[] NO_OPTIONS=new LinkOption[0];
    private static final int F_OK=0, ENOENT=2, EACCES=13, ENOTDIR=20;
    private static volatile long sink;
    private record Ret(int result,int errno){boolean missing(){return result==-1&&errno==ENOENT;}}
    private static void must(boolean yes,String why){if(!yes)throw new IllegalStateException(why);}
    private static String hash(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    private static String classHash(Class<?> c)throws Exception{
        try(var in=c.getResourceAsStream(c.getSimpleName()+".class")) {
            must(in!=null,"missing class resource "+c.getName());return hash(in.readAllBytes());
        }
    }

    /** Test-only native primitive. Objects are fixed bytes, not file metadata, handles or decisions. */
    private static final class NativeAccess implements AutoCloseable {
        private final NativeLibrary libc=NativeLibrary.getInstance(Platform.C_LIBRARY_NAME);
        private final Function access=libc.getFunction("access");
        private final Memory limit=ascii(LIMIT);
        private final Memory current=ascii(CURRENT);
        NativeAccess(){
            // Direct process/libc binding; no alternate mechanism admitted in this test.
            System.out.println("P121_STAGE770_NATIVE_BIND library="+libc.getName()+" file="+String.valueOf(libc.getFile())+" function="+access.getName());
            must(access.getName().equals("access"),"native symbol");
        }
        static Memory ascii(Path p){
            String str=p.toString();
            must(p.isAbsolute()&&str.chars().allMatch(c->c>0&&c<=127),"non-ASCII path");
            byte[] b=str.getBytes(StandardCharsets.US_ASCII);
            Memory x=new Memory(b.length+1L);x.write(0,b,0,b.length);x.setByte(b.length,(byte)0);return x;
        }
        Ret raw(Memory path){
            int rc=access.invokeInt(new Object[]{path,F_OK});
            int errno=Native.getLastError(); // immediately, before any other native call
            return new Ret(rc,errno);
        }
        boolean missingOrOriginal(Path exact,Memory p){
            // Only confirmed ENOENT from a fresh default-follow libc access call
            // maps to true. Even a success/other errno gets the original predicate.
            return raw(p).missing()||Files.notExists(exact,NO_OPTIONS);
        }
        boolean eligible(Path p,LinkOption[] opts){
            return opts!=null&&opts.length==0&&p!=null
                &&p.getFileSystem()==FileSystems.getDefault()
                &&p.getClass().getName().equals("sun.nio.fs.UnixPath")
                &&(p.equals(LIMIT)||p.equals(CURRENT));
        }
        boolean candidate(Path p,LinkOption... opts){
            if(!eligible(p,opts))return Files.notExists(p,opts);
            return missingOrOriginal(p,p.equals(LIMIT)?limit:current);
        }
        // Exactly the original AND short circuit; no extra/parallel control read,
        // both absence checks run in the same order, neither is cached.
        boolean pair(){return candidate(LIMIT,NO_OPTIONS)&&candidate(CURRENT,NO_OPTIONS);}
        @Override public void close(){limit.close();current.close();libc.close();}
    }

    private static byte[] pathBytes(Path p)throws Exception{
        Method m=p.getClass().getDeclaredMethod("getByteArrayForSysCalls");
        m.setAccessible(true);return (byte[])m.invoke(p);
    }
    private static int unixConstant(String name)throws Exception{
        var f=Class.forName("sun.nio.fs.UnixConstants").getDeclaredField(name);
        f.setAccessible(true);return f.getInt(null);
    }
    private static void exactRuntime(Path expectedCore)throws Exception{
        must(Runtime.version().feature()==25&&System.getProperty("os.name").equals("Linux")
            &&System.getProperty("os.arch").equals("amd64"),"only exact Java25 Linux amd64");
        must(ROOT.getClass().getName().equals("sun.nio.fs.UnixPath"),"UnixPath");
        var provider=FileSystems.getDefault().provider();
        must(provider.getClass().getName().equals("sun.nio.fs.LinuxFileSystemProvider")
            &&provider.getClass().getMethod("checkAccess",Path.class,java.nio.file.AccessMode[].class)
                .getDeclaringClass().getName().equals("sun.nio.fs.UnixFileSystemProvider"),
            "actual default Unix provider");
        must(unixConstant("F_OK")==F_OK&&unixConstant("ENOENT")==ENOENT&&unixConstant("EACCES")==EACCES&&unixConstant("ENOTDIR")==ENOTDIR,"real JDK constants");
        must(Arrays.equals(pathBytes(LIMIT),LIMIT.toString().getBytes(StandardCharsets.US_ASCII))
            &&Arrays.equals(pathBytes(CURRENT),CURRENT.toString().getBytes(StandardCharsets.US_ASCII)),"exact path bytes");
        must(Path.of(Native.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(expectedCore.toRealPath())
            &&hash(Files.readAllBytes(expectedCore)).equals("89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02")
            &&classHash(Native.class).equals("a448b50186a15f6c15b850cde04996fa18ab544acae14d65b8835c58ad43c3af"),"frozen JNA/core");
        var peers=java.util.Map.of(
            NativeLibrary.class,"a187429b201bf7e9ad8af76d9898f63202d344dfad42ac7020166009d3a616ad",
            Function.class,"4b08f78e5f4d32eb80ffbe7c6e31dcb3c505a9477505f683fde954217e3a9d8a",
            Memory.class,"3d5a5f37cd7d73a979c04c4d6475eec94b08a0ab44bc4323232491fbfdae6703",
            Platform.class,"78fd2da3e14b120b0f72a8647f31b4321b8e4ee626c078cbc251a3963acb807e");
        for(var peer:peers.entrySet())must(peer.getKey().getClassLoader()==Native.class.getClassLoader()
            &&Path.of(peer.getKey().getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(expectedCore.toRealPath())
            &&classHash(peer.getKey()).equals(peer.getValue()),"frozen loaded JNA peer");
        for(String c:List.of("java.nio.file.Files","sun.nio.fs.LinuxFileSystemProvider","sun.nio.fs.UnixFileSystemProvider","sun.nio.fs.UnixNativeDispatcher","sun.nio.fs.UnixException","sun.nio.fs.UnixPath","sun.nio.fs.UnixConstants"))
            System.out.println("P121_STAGE770_JDK_CLASS name="+c+" sha="+classHash(Class.forName(c)));
        System.out.println("P121_STAGE770_PROVIDER_PASS feature=25 defaultUnix=true exactRootAscii=true realConstants=true frozenJna=true");
    }

    private static void cgroup(Path group)throws Exception{
        must(group.getParent().equals(ROOT)&&group.getFileName().toString().matches("pnx-stage770-[0-9]+-[0-9]+"),"disposable group name");
        String actual=Files.readString(Path.of("/proc/self/cgroup"));
        must(actual.equals("0::/"+group.getFileName()+"\n"),"actual Java member");
        must(Files.readString(group.resolve("memory.max")).trim().equals("6442450944")
            &&Files.readString(group.resolve("memory.swap.max")).trim().equals("0")
            &&Files.readString(group.resolve("cpu.max")).trim().equals("300000 100000"),"actual quota");
        must(Long.parseLong(Files.readString(group.resolve("memory.current")).trim())>0,"actual usage");
        must(Runtime.getRuntime().availableProcessors()==3,"actual 3 Java CPUs");
        System.out.println("P121_STAGE770_CGROUP_PASS actualJavaMembership=true cpu=3 memory=6442450944 swap=0");
    }

    private static void compare(NativeAccess n,Path path,int expectRc,int expectErrno,boolean expected)throws Exception {
        try(Memory p=NativeAccess.ascii(path)){
            must(Arrays.equals(pathBytes(path),path.toString().getBytes(StandardCharsets.US_ASCII)),"test path bytes");
            Ret r=n.raw(p);boolean old=Files.notExists(path,NO_OPTIONS);
            boolean expectedFast=expectRc==-1&&expectErrno==ENOENT;
            boolean candidate=n.missingOrOriginal(path,p);
            must(r.result==expectRc&&(expectRc==0||r.errno==expectErrno)&&old==expected
                &&r.missing()==expectedFast&&candidate==old,"native/JDK predicate mismatch "+path.getFileName()+" "+r+" "+old);
            if(expectErrno==ENOTDIR){
                // Actual Java25 UnixFileSystemProvider.checkAccess remaps errno20 to
                // errno2 before translating to NoSuchFileException. The native fast
                // true guard must remain false for errno20; original fallback returns true.
                try{
                    path.getFileSystem().provider().checkAccess(path,new java.nio.file.AccessMode[0]);
                    throw new IllegalStateException("ENOTDIR failed to raise reference exception");
                }catch(java.nio.file.NoSuchFileException mapped){
                    must(mapped.getClass()==java.nio.file.NoSuchFileException.class,"exact reference ENOTDIR remap");
                }
                must(!r.missing()&&old&&candidate,"ENOTDIR reference fallback only");
                System.out.println("P121_STAGE770_ENOTDIR_REFERENCE rawErrno=20 fastMissing=false referenceMissing=true candidateMissing=true mappedNoSuchFileException=true");
            }
        }
    }
    private static void functional(NativeAccess n,Path scratch)throws Exception{
        must(!Files.exists(scratch),"new scratch only");Files.createDirectory(scratch);
        Path file=scratch.resolve("regular"),link=scratch.resolve("dangling"),denied=scratch.resolve("deny");
        try{
            compare(n,file,-1,ENOENT,true);
            Files.writeString(file,"existing");
            compare(n,file,0,0,false);compare(n,file.resolve("child"),-1,ENOTDIR,true);
            Files.delete(file);compare(n,file,-1,ENOENT,true);
            Files.createSymbolicLink(link,file.getFileName());compare(n,link,-1,ENOENT,true);
            must(!Files.notExists(link,LinkOption.NOFOLLOW_LINKS)&&!n.candidate(link,LinkOption.NOFOLLOW_LINKS),"no-follow fallback");
            Files.writeString(file,"target appears");compare(n,link,0,0,false);
            Files.delete(file);compare(n,link,-1,ENOENT,true);
            Files.createDirectory(denied);Path hidden=denied.resolve("hidden");
            Files.writeString(hidden,"permission denied");
            Files.setPosixFilePermissions(denied,PosixFilePermissions.fromString("---------"));
            try{compare(n,hidden,-1,EACCES,false);}finally{Files.setPosixFilePermissions(denied,PosixFilePermissions.fromString("rwx------"));}
            Files.delete(hidden);Files.delete(denied);
            must(!n.eligible(file,NO_OPTIONS)&&!n.eligible(LIMIT, new LinkOption[]{LinkOption.NOFOLLOW_LINKS}),"narrow root path only");
            Path nonAscii=scratch.resolve("не-ASCII");
            must(!n.eligible(nonAscii,NO_OPTIONS)&&n.candidate(nonAscii,NO_OPTIONS)==Files.notExists(nonAscii,NO_OPTIONS),"non-ASCII fallback");
            Path zip=scratch.resolve("external.zip");
            try(var fs=FileSystems.newFileSystem(java.net.URI.create("jar:"+zip.toUri()),java.util.Map.of("create","true"))){
                Path foreign=fs.getPath("/sys/fs/cgroup/memory.max");
                must(!n.eligible(foreign,NO_OPTIONS)&&n.candidate(foreign,NO_OPTIONS)==Files.notExists(foreign,NO_OPTIONS),"external provider fallback");
            }
            Files.delete(zip);
            // Bad path/other errno cannot cause the fast true branch.
            for(int err:new int[]{0,1,4,5,12,13,20,22,36,40,95})must(!new Ret(-1,err).missing(),"non-ENOENT admitted");
            for(int rc:new int[]{-2,0,1,2})must(!new Ret(rc,ENOENT).missing(),"non-failure admitted");
            Path exist=scratch.resolve("stable");Files.writeString(exist,"stable");
            Path absent=scratch.resolve("absent");
            try(Memory e=NativeAccess.ascii(exist);Memory a=NativeAccess.ascii(absent);Memory en=NativeAccess.ascii(exist.resolve("child"));
                var pool=Executors.newFixedThreadPool(4)){
                List<Callable<Boolean>> fs=new ArrayList<>();
                for(int t=0;t<4;t++)fs.add(()->{
                    for(int i=0;i<10_000;i++){
                        if(n.raw(e).result!=0||!n.raw(a).missing())return false;
                        Ret r=n.raw(en);if(r.result!=-1||r.errno!=ENOTDIR||r.missing())return false;
                    }return true;
                });
                for(var future:pool.invokeAll(fs))must(future.get(),"cross-thread errno contamination");
            }
            Files.delete(exist);
            System.out.println("P121_STAGE770_NATIVE_CONTRACT_PASS dynamicTransitions=6 followSymlink=true noFollowFallback=true permissionError=true notDirReferenceTrue=true nativeFastFalse=true crossThreadTriples=40000 narrowRootOnly=true nonAsciiFallback=true providerFallback=true noCachedAbsence=true");
        }finally{
            try(var walk=Files.walk(scratch)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}
        }
    }

    private static boolean referencePair(){return Files.notExists(LIMIT,NO_OPTIONS)&&Files.notExists(CURRENT,NO_OPTIONS);}
    private record Sample(String arm,long n,long wallNs,long cpuNs,long allocatedBytes,long positives){}
    private static Sample measure(NativeAccess n,boolean on,int loops,com.sun.management.ThreadMXBean mx){
        long id=Thread.currentThread().threadId();long count=0;
        long allocated=mx.getThreadAllocatedBytes(id), cpu=mx.getCurrentThreadCpuTime(), start=System.nanoTime();
        if(on){for(int i=0;i<loops;i++)if(n.pair())count++;}
        else{for(int i=0;i<loops;i++)if(referencePair())count++;}
        long wall=System.nanoTime()-start;long cpuEnd=mx.getCurrentThreadCpuTime(),allocEnd=mx.getThreadAllocatedBytes(id);
        sink=count;
        must(wall>0&&cpuEnd>cpu&&allocEnd>=allocated,"valid actual counters");
        return new Sample(on?"on":"off",loops,wall,cpuEnd-cpu,allocEnd-allocated,count);
    }
    private static void rootScreen(NativeAccess n)throws Exception{
        must(n.eligible(LIMIT,NO_OPTIONS)&&n.eligible(CURRENT,NO_OPTIONS),"exact roots eligible");
        Ret r0=n.raw(n.limit),r1=n.raw(n.current);
        boolean a=Files.notExists(LIMIT,NO_OPTIONS),b=Files.notExists(CURRENT,NO_OPTIONS);
        boolean match=n.candidate(LIMIT,NO_OPTIONS)==a&&n.candidate(CURRENT,NO_OPTIONS)==b;
        System.out.println("P121_STAGE770_ROOT_SCREEN limitMissing="+a+" limitRc="+r0.result+" limitErrno="+r0.errno+" currentMissing="+b+" currentRc="+r1.result+" currentErrno="+r1.errno+" compared="+match);
        must(match,"actual root native/Java predicate");
        if(!(a&&b&&r0.missing()&&r1.missing())){
            System.out.println("P121_STAGE770_SCREEN_RESULT positive=false reason=actual_root_missing_pair_not_proven selected=false nativeServer=false");return;
        }
        var mx=(com.sun.management.ThreadMXBean)ManagementFactory.getThreadMXBean();
        must(mx.isThreadAllocatedMemorySupported()&&mx.isCurrentThreadCpuTimeSupported(),"actual thread counters");
        mx.setThreadAllocatedMemoryEnabled(true);mx.setThreadCpuTimeEnabled(true);
        var warm0=measure(n,false,10_000,mx);var warm1=measure(n,true,10_000,mx);
        must(warm0.positives==warm0.n&&warm1.positives==warm1.n,"root pair changed during warmup");
        // Same-process balanced ABBA with exact equal work. No inference to generator.
        Sample[] rows={measure(n,false,40_000,mx),measure(n,true,40_000,mx),measure(n,true,40_000,mx),measure(n,false,40_000,mx)};
        for(int i=0;i<rows.length;i++){
            Sample s=rows[i];must(s.positives==s.n,"actual root pair changed during timing");
            System.out.println("P121_STAGE770_ROOT_PAIR index="+i+" arm="+s.arm+" pairs="+s.n+" positives="+s.positives+" wallNs="+s.wallNs+" cpuNs="+s.cpuNs+" allocationBytes="+s.allocatedBytes);
        }
        boolean gain=rows[1].wallNs<(rows[0].wallNs*.9)&&rows[2].wallNs<(rows[3].wallNs*.9)
            &&rows[1].cpuNs<(rows[0].cpuNs*.9)&&rows[2].cpuNs<(rows[3].cpuNs*.9)
            &&rows[1].allocatedBytes<(rows[0].allocatedBytes*.9)&&rows[2].allocatedBytes<(rows[3].allocatedBytes*.9);
        System.out.println("P121_STAGE770_SCREEN_RESULT positive="+gain+" reason=actual_component_pair_only selected=false nativeServer=false");
    }

    public static void main(String[] args)throws Exception{
        must(args.length==3,"core group scratch");
        Path core=Path.of(args[0]),group=Path.of(args[1]),scratch=Path.of(args[2]);
        exactRuntime(core);cgroup(group);
        try(var nativeAccess=new NativeAccess()){functional(nativeAccess,scratch);rootScreen(nativeAccess);}
    }
}
