package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.lang.management.*;

/** Actual archived journal record replay only; never opens a game world, LevelDB, or native server. */
public final class Stage795ActualWalReplay {
 static final String WORLD="world|999|dimension=0", WAL="b04bc1c0bb92d9f1f8c250b13c543560cafcde27c7fda1b6b34baf76666a1968",
   POLICY="fe12bb22923b896d2d2bc6bb66d42d81068fef17570cbc16e0be9112ef9369bf";
 static final long originalSequence=450021,targetAvailable=1047776137L,tolerance=16L*1024*1024;
 static final ChunkPos diagnosticStart=new ChunkPos(1000000,1000000);
 static final boolean ON=CanonicalCompactionAdmission794.ENABLED;
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 static String sha(Path p)throws Exception{
    var md=MessageDigest.getInstance("SHA-256");try(var in=new DigestInputStream(Files.newInputStream(p),md)){in.transferTo(OutputStream.nullOutputStream());}
    return HexFormat.of().formatHex(md.digest());
 }
 static GenerationPolicyReceipt.Identity exactIdentity(Path receipt)throws Exception{
    req(sha(receipt).equals(POLICY),"actual policy hash");
    var l=Files.readAllLines(receipt);req(l.size()==7&&l.get(0).equals("pnxterra-generation-policy-v1")&&l.get(1).equals("immutable-base-v1"),"policy format");
    var id=new GenerationPolicyReceipt.Identity(l.get(2),l.get(3),l.get(4),l.get(5),l.get(6));
    req(id.worldKeySha256().equals("3dc527de56b0b5c2f3e7925c5edd5de85fdf79ff931a36ce64f256ed2be90c84"),"policy actual world hash");
    return id;
 }
 static void allAcks(PlacementJournal j,List<String> rows)throws Exception{
    req(rows.size()==1405,"ACK rows");
    for(String line:rows){String[] s=line.split("\\t",-1);req(s.length==4,"ACK row");
      ChunkPos pos=new ChunkPos(Integer.parseInt(s[0]),Integer.parseInt(s[1]));
      req(j.appliedDigestFor(WORLD,pos).orElseThrow().equals(s[3]),"actual ACK index differs "+pos);}
 }
 static final class Sample implements AutoCloseable {
    private final Path cg;private final Thread sampler;private final AtomicBoolean stop=new AtomicBoolean();
    private final ConcurrentHashMap<String,AtomicLong[]> peaks=new ConcurrentHashMap<>();
    private volatile String phase="startup";private final AtomicReference<Throwable> error=new AtomicReference<>();
    Sample(Path cg)throws Exception{
      this.cg=cg;req(Files.readString(cg.resolve("cpu.max")).strip().equals("300000 100000"),"cpu cap");
      req(Files.readString(cg.resolve("memory.max")).strip().equals("6442450944"),"memory cap");
      req(Files.readString(cg.resolve("memory.swap.max")).strip().equals("0"),"swap cap");
      req(Files.readString(Path.of("/proc/self/cgroup")).strip().equals("0::/"+cg.getFileName()),"actual cgroup membership");
      sampler=new Thread(()->{try{
        while(!stop.get()){
          long heap=ManagementFactory.getMemoryMXBean().getHeapMemoryUsage().getUsed();
          long current=Long.parseLong(Files.readString(cg.resolve("memory.current")).strip());
          var p=peaks.computeIfAbsent(phase,k->new AtomicLong[]{new AtomicLong(),new AtomicLong(),new AtomicLong()});
          p[0].accumulateAndGet(heap,Math::max);p[1].accumulateAndGet(current,Math::max);p[2].incrementAndGet();
          Thread.sleep(250);
        }
      }catch(InterruptedException x){if(!stop.get())error.set(x);}catch(Throwable x){error.set(x);}},"stage795-memory-sample");
      sampler.setDaemon(true);sampler.start();
    }
    void phase(String p){phase=p;System.out.println("STAGE795_PHASE "+p+" heapUsed="+ManagementFactory.getMemoryMXBean().getHeapMemoryUsage().getUsed()+" gcCount="+gcCount()+" gcMillis="+gcMillis());}
    static long gcCount(){return ManagementFactory.getGarbageCollectorMXBeans().stream().mapToLong(x->Math.max(0,x.getCollectionCount())).sum();}
    static long gcMillis(){return ManagementFactory.getGarbageCollectorMXBeans().stream().mapToLong(x->Math.max(0,x.getCollectionTime())).sum();}
    public void close()throws Exception{
      stop.set(true);sampler.interrupt();sampler.join(10000);req(!sampler.isAlive()&&error.get()==null,"memory sampler failed "+error.get());
      for(var e:new TreeMap<>(peaks).entrySet()){var v=e.getValue();System.out.println("STAGE795_SAMPLE phase="+e.getKey()+" heapPeakSample="+v[0].get()+" cgroupPeakSample="+v[1].get()+" samples="+v[2].get());}
      System.out.println("STAGE795_CGROUP_PEAK bytes="+Files.readString(cg.resolve("memory.peak")).strip()+" gcCount="+gcCount()+" gcMillis="+gcMillis());
    }
 }
 public static void main(String[] args)throws Exception{
    req(args.length==4&&Set.of("off","on","cold").contains(args[3])&&(!args[3].equals("off"))==ON,"mode");
    boolean cold=args[3].equals("cold");
    Path wal=Path.of(args[0]).toRealPath(),acksPath=Path.of(args[1]).toRealPath(),cg=Path.of(args[2]).toRealPath();
    req(wal.getFileName().toString().equals("3dc527de56b0b5c2f3e7925c5edd5de85fdf79ff931a36ce64f256ed2be90c84.pnxterra.wal"),"actual bound name");
    if(!cold)req(Files.size(wal)==186107690L&&sha(wal).equals(WAL),"exact archived WAL");
    Path receipt=wal.resolveSibling(wal.getFileName()+".generation-policy"),checkpoint=wal.resolveSibling(wal.getFileName()+".checkpoint"),
      marker=wal.resolveSibling(wal.getFileName()+".compact"),coldExport=wal.resolveSibling("stage795-cold-logical-export.checkpoint");
    var id=exactIdentity(receipt);var rows=Files.readAllLines(acksPath);
    req(!Files.exists(marker)&&!Files.exists(coldExport)&&(cold?Files.isRegularFile(checkpoint)&&Files.size(wal)<1024:!Files.exists(checkpoint)),"record copy phase state");
    req(Runtime.getRuntime().maxMemory()==2684354560L,"exact JVM max heap");
    try(var sample=new Sample(cg)){
      if(cold){
        String originalCheckpoint=sha(checkpoint),tail=sha(wal);
        sample.phase("cold-recover");
        try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
          req(j.lastSequence()==450022&&j.isAnchorStarted(WORLD,diagnosticStart)&&!j.requiresMaintenance(),"cold sequence/start");
          allAcks(j,rows);System.out.println("STAGE795_COLD_ACK_EXACT count=1405");
          sample.phase("cold-export");j.writeCheckpoint(coldExport);
          req(sha(checkpoint).equals(originalCheckpoint)&&sha(wal).equals(tail)&&sha(receipt).equals(POLICY),"cold export changed authority");
        }
        req(sha(checkpoint).equals(originalCheckpoint)&&sha(wal).equals(tail)&&!Files.exists(marker),"cold close changed authority");
        req(JournalHeapBudget.reservedBytesForTest()==0&&!JournalMaintenanceGate.isHeldByCurrentThread(),"cold final lease leak");
        System.out.println("STAGE795_RECORD_ONLY_COLD_PASS sameCopiedAuthority=true newProcess=true notNative=true");return;
      }
      sample.phase("recover");
      try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
        req(j.lastSequence()==originalSequence&&!j.isAnchorStarted(WORLD,diagnosticStart)&&!j.requiresMaintenance(),"recovered original sequence/absent diagnostic start");
        allAcks(j,rows);req(sha(wal).equals(WAL)&&sha(receipt).equals(POLICY),"recovery changed original authority");
        System.out.println("STAGE795_RECOVERED seq=450021 ack=1405");
        System.gc();
        long available=JournalHeapBudget.availableBytesForTest();req(available>targetAvailable+32L*1024*1024,"initial available cannot reproduce pressure "+available);
        long held=available-targetAvailable;
        sample.phase("automatic-compaction");
        try(var pressure=JournalHeapBudget.reserve(held)){
          long actual=JournalHeapBudget.availableBytesForTest();
          req(Math.abs(actual-targetAvailable)<=tolerance&&actual<1111490560L&&actual>82718528L,"measured pressure out of bound "+actual);
          System.out.println("STAGE795_PRESSURE initial="+available+" held="+held+" actual="+actual+" target="+targetAvailable+" gcCount="+Sample.gcCount()+" gcMillis="+Sample.gcMillis());
          if(ON){
            long seq=j.appendAnchorStarted(WORLD,diagnosticStart);
            req(seq==originalSequence+1&&j.lastSequence()==seq&&j.isAnchorStarted(WORLD,diagnosticStart),"actual automatic append");
            req(Files.isRegularFile(checkpoint)&&!Files.exists(marker)&&Files.size(wal)<1024,"checkpoint rotation + single real diagnostic tail");
            allAcks(j,rows);System.out.println("STAGE795_ON_AUTOMATIC_COMPLETE seq=450022 ack=1405");
          }else{
            IOException denial=null;try{j.appendAnchorStarted(WORLD,diagnosticStart);}catch(IOException e){denial=e;}
            req(denial!=null&&denial.getMessage().contains("requested=1111490560"),"original fixed gate did not reproduce "+denial);
            req(j.lastSequence()==originalSequence&&!j.isAnchorStarted(WORLD,diagnosticStart)&&!j.requiresMaintenance()&&!Files.exists(checkpoint)&&!Files.exists(marker),"pre-I/O refusal changed authority/latch");
            req(sha(wal).equals(WAL)&&sha(receipt).equals(POLICY),"OFF WAL/policy changed");allAcks(j,rows);
            System.out.println("STAGE795_OFF_AUTOMATIC_REFUSED "+denial.getMessage());
          }
        }
        req(JournalHeapBudget.reservedBytesForTest()==0&&!JournalMaintenanceGate.isHeldByCurrentThread(),"compaction/pressure lease leak");
      }
      req(JournalHeapBudget.reservedBytesForTest()==0&&!JournalMaintenanceGate.isHeldByCurrentThread(),"final lease leak");
      System.out.println("STAGE795_RECORD_ONLY_PASS enabled="+ON+" notNative=true");
    }
 }
}
