package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import java.io.*;
import java.nio.*;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.lang.reflect.*;

public final class Stage794Contracts {
 static final String WORLD="stage794-fixture|999|dimension=0";
 static final ChunkPos TARGET=new ChunkPos(0,0);
 static final long M=1024L*1024L;
 static final boolean ON=CanonicalCompactionAdmission794.ENABLED;
 static void require(boolean b,String m){if(!b)throw new AssertionError(m);}
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
 static GenerationPolicyReceipt.Identity identity(String world)throws Exception{
    return new GenerationPolicyReceipt.Identity(sha(world.getBytes(StandardCharsets.UTF_8)),
      "a".repeat(64),"b".repeat(64),"c".repeat(64),"d".repeat(64));
 }
 static Path bound(Path root,String world)throws Exception{
    var id=identity(world);Path p=root.resolve(id.worldKeySha256()+".pnxterra.wal");
    require(GenerationPolicyReceipt.bind(p,id,true)==GenerationPolicyReceipt.Result.CREATED,"fresh synthetic binding");
    return p;
 }
 static byte[] payload(int size,int seed){byte[] b=new byte[size];for(int i=0;i<size;i++)b[i]=(byte)(i*31+seed);return b;}
 static PlacementKey key(String world,int ordinal){return new PlacementKey(world,999L,TARGET,"stage794:feature","stage794:structure",0,70,0,0,ordinal);}
 static PlacementRecord record(String world,int ordinal,boolean big){
    List<BlockWrite> writes=new ArrayList<>();
    if(big){for(int i=0;i<4;i++)writes.add(new BlockWrite(i,70+i,0,0,payload(60000+i,ordinal+i)));}
    else writes.add(new BlockWrite(ordinal&15,70,0,0,payload(16,ordinal)));
    return new PlacementRecord(key(world,ordinal),writes,
      List.of(new BlockEntityIntent(0,70,0,"minecraft:chest",payload(17,ordinal))),
      List.of(new PhysicsIntent(0,70,0,true)),
      List.of(new EntitySpawnIntent(new UUID(17L,ordinal+1),"minecraft:villager",0,70,0,0,0,payload(13,ordinal))));
 }
 static long append(PlacementJournal j,String world,PlacementRecord record)throws Exception{
    j.appendAnchorStarted(world,TARGET);
    long seq=j.appendPlacement(record);
    require(j.appendPlacement(record)==seq,"exact retransmit changed sequence");
    j.appendAnchorCompleted(world,TARGET);
    j.appendChunkApplied(world,TARGET,j.placementDigestFor(TARGET));
    return seq;
 }
 static long pressure(long leave)throws Exception{
    System.gc();long available=JournalHeapBudget.availableBytesForTest();
    require(available>CanonicalCompactionAdmission794.ORIGINAL+64*M,"fixture needs old envelope initially available "+available);
    return available-leave;
 }
 static IOException denied(Action a)throws Exception {
    try{a.run();}catch(IOException e){return e;}
    throw new AssertionError("expected resource refusal");
 }
 @FunctionalInterface interface Action{void run()throws Exception;}
 static boolean fieldBool(Object o,String n)throws Exception{
    Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.getBoolean(o);
 }
 static Object field(Object o,String n)throws Exception{
    Field f=o.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(o);
 }
 static int tracked(JournalEventSpool spool)throws Exception{
    Method getter=JournalEventSpool.class.getDeclaredMethod("stage794MaxFrameBytes");getter.setAccessible(true);
    return (Integer)getter.invoke(spool);
 }
 static int exactMax(JournalCheckpoint.Snapshot snap)throws Exception{
    int max=0;for(var ev:snap.events()){
      var bytes=new ByteArrayOutputStream();try(var out=new DataOutputStream(bytes)){JournalCheckpoint.writeEvent(out,ev);}
      max=Math.max(max,bytes.size());
    }return max;
 }
 // Exercise the real private automatic method under its ordinary lock without falsifying
 // the 450000 threshold/nextSequence/checkpoint watermark. Threshold bytecode is untouched.
 static void automatic(PlacementJournal j)throws Exception {
    var lock=(java.util.concurrent.locks.ReentrantLock)field(j,"lock");
    Method m=PlacementJournal.class.getDeclaredMethod("compact",boolean.class);m.setAccessible(true);
    lock.lock();try{m.invoke(j,true);}catch(InvocationTargetException e){
      if(e.getCause() instanceof Exception x)throw x;
      if(e.getCause() instanceof Error x)throw x;throw e;
    }finally{lock.unlock();}
 }
 static String canonical(Path root)throws Exception{
    Path p=bound(root,WORLD);var id=identity(WORLD);
    Path cp=p.resolveSibling(p.getFileName()+".checkpoint"),marker=p.resolveSibling(p.getFileName()+".compact");
    String hash;JournalCheckpoint.Snapshot snap;String ack;
    try(var j=PlacementJournal.openNewWorldImmutableBound(p,id)){
      j.appendAnchorStarted(WORLD,TARGET);
      PlacementRecord first=record(WORLD,0,true);
      long firstSeq=j.appendPlacement(first);
      require(j.appendPlacement(first)==firstSeq,"exact retransmit changed sequence");
      for(int i=1;i<5;i++)j.appendPlacement(record(WORLD,i,false));
      j.appendAnchorCompleted(WORLD,TARGET);
      j.appendChunkApplied(WORLD,TARGET,j.placementDigestFor(TARGET));
      require(!fieldBool(j,"historyNeedsIdentityDedup"),"canonical fixture unexpectedly deduplicates");
      snap=j.checkpointSnapshot();
      ack=j.placementDigestFor(TARGET);int exact=exactMax(snap);
      require(exact>240000 && exact<250000,"unexpected test frame size "+exact);
      JournalEventSpool spool=(JournalEventSpool)field(j,"history");
      require(tracked(spool)==(ON?exact:0),"tracked committed maximum mismatch");
      long weight=CanonicalCompactionAdmission794.canonicalBytes(exact,snap.events().size());
      require(weight==CanonicalCompactionAdmission794.FIXED+64L*exact,"small-frame bound requires default HotSpot object alignment");
      require(weight<128*M,"observed-size envelope should be far below legacy");
      byte[] before=Files.readAllBytes(p);long oldReservations=JournalHeapBudget.reservedBytesForTest();
      try(var held=JournalHeapBudget.reserve(pressure(256*M))){
        long a=JournalHeapBudget.availableBytesForTest();
        require(a<CanonicalCompactionAdmission794.ORIGINAL&&a>weight+32*M,"pressure witness "+a);
        if(ON)automatic(j);
        else {
          IOException e=denied(()->automatic(j));
          require(e.getMessage().contains("requested="+CanonicalCompactionAdmission794.ORIGINAL),"legacy failure "+e);
          require(Arrays.equals(before,Files.readAllBytes(p))&&!Files.exists(cp)&&!Files.exists(marker),"legacy failed admission modified authority");
          require(field(j,"automaticCompactionFailure")==null,"pre-I/O refusal became permanent in legacy");
        }
      }
      require(JournalHeapBudget.reservedBytesForTest()==oldReservations,"compaction reservation leak");
      if(!ON) j.compact();
      require(Files.size(p)==0&&Files.isRegularFile(cp)&&!Files.exists(marker),"marker/rotation incorrect");
      require(j.checkpointSnapshot().equals(snap),"canonical compaction changed logical history");
      hash=sha(Files.readAllBytes(cp));require(JournalCheckpoint.read(cp).equals(snap),"checkpoint read parity");
      require(!fieldBool(j,"historyNeedsIdentityDedup"),"canonical path did not preserve ordered identity");
      require(j.lastSequence()==snap.lastSequence(),"watermark changed");
    }
    try(var j=PlacementJournal.openNewWorldImmutableBound(p,id)){
      require(j.checkpointSnapshot().equals(snap)&&j.lastSequence()==snap.lastSequence(),"cold exact history changed");
      require(j.placementDigestFor(TARGET).equals(ack)&&j.isChunkApplied(WORLD,TARGET,ack),"cold current projection/ACK differs");
      require(sha(Files.readAllBytes(cp)).equals(hash)&&Files.size(p)==0,"cold modified authoritative bytes");
      require(!fieldBool(j,"historyNeedsIdentityDedup"),"cold unexpectedly needs dedup");
      var seq=j.appendPlacement(record(WORLD,77,false));require(seq==snap.lastSequence()+1,"tail sequence");
      long exactNow=exactMax(j.checkpointSnapshot());
      require(tracked((JournalEventSpool)field(j,"history"))==(ON?exactNow:0),"recovered spool maximum not rebuilt");
      // A true pre-I/O refusal under even the small envelope must not set the permanent latch.
      byte[] tail=Files.readAllBytes(p),check=Files.readAllBytes(cp);
      try(var held=JournalHeapBudget.reserve(pressure(24*M))){
        IOException e=denied(()->automatic(j));
        require(e.getMessage().contains("Process-wide journal heap admission denied"),"unexpected severe pressure refusal "+e);
        require(field(j,"automaticCompactionFailure")==null,"pre-I/O resource refusal incorrectly latched");
        require(Arrays.equals(tail,Files.readAllBytes(p))&&Arrays.equals(check,Files.readAllBytes(cp))&&!Files.exists(marker),"severe refusal changed authority");
      }
      require(JournalHeapBudget.reservedBytesForTest()==0,"severe denial leaked reservation");
      j.compact(); // explicit ordinary path still usable
    }
    return hash;
 }
 static void legacyAndDedup(Path root)throws Exception{
    // Bound but repeated target ACK = real legacy/external-sort branch selection.
    String world=WORLD+"-dedup";Path p=bound(root,world);var id=identity(world);
    try(var j=PlacementJournal.openNewWorldImmutableBound(p,id)){
      append(j,world,record(world,0,false));
      j.appendPlacement(record(world,1,false));
      j.appendChunkApplied(world,TARGET,j.placementDigestFor(TARGET));
      require(fieldBool(j,"historyNeedsIdentityDedup"),"expected actual repeated ACK branch");
      byte[] before=Files.readAllBytes(p);
      try(var held=JournalHeapBudget.reserve(pressure(256*M))){
        IOException e=denied(()->automatic(j));
        require(e.getMessage().contains("requested="+CanonicalCompactionAdmission794.ORIGINAL),"dedup path must retain old cap "+e);
        require(field(j,"automaticCompactionFailure")==null&&Arrays.equals(before,Files.readAllBytes(p)),"dedup admission failure changed state");
      }
      require(JournalHeapBudget.reservedBytesForTest()==0,"dedup admission leaked");
      j.compact();require(!fieldBool(j,"historyNeedsIdentityDedup"),"external-sort remained broken");
    }
    Path legacy=root.resolve("legacy-test.wal");
    try(var j=new PlacementJournal(legacy)){
      append(j,"legacy-test",record("legacy-test",0,false));
      byte[] before=Files.readAllBytes(legacy);
      try(var held=JournalHeapBudget.reserve(pressure(256*M))){
        IOException e=denied(()->automatic(j));
        require(e.getMessage().contains("requested="+CanonicalCompactionAdmission794.ORIGINAL),"unbound path must retain old cap");
        require(field(j,"automaticCompactionFailure")==null&&Arrays.equals(before,Files.readAllBytes(legacy)),"legacy admission mutated authority");
      }
    }
 }
 static void gateClone(Path root)throws Exception{
    long initialHeap=JournalHeapBudget.reservedBytesForTest(),initialDisk=JournalDiskBudget.reservedBytesForTest(root);
    try(var held=JournalHeapBudget.reserve(pressure(256*M))){
      long heap=JournalHeapBudget.reservedBytesForTest(),disk=JournalDiskBudget.reservedBytesForTest(root);
      // The historical "test-only" tryAcquire() actually reserves the old full
      // heap even with null path. It must still be denied, not silently changed.
      try(var old=JournalMaintenanceGate.tryAcquire()){
        throw new AssertionError("existing tryAcquire unexpectedly bypassed original heap cap");
      }catch(IllegalStateException expected){
        require(expected.getCause() instanceof IOException&&expected.getCause().getMessage().contains("requested="+CanonicalCompactionAdmission794.ORIGINAL),
            "old tryAcquire semantics changed "+expected);
      }
      require(!JournalMaintenanceGate.isHeldByCurrentThread()&&JournalHeapBudget.reservedBytesForTest()==heap
          &&JournalDiskBudget.reservedBytesForTest(root)==disk,"old denial leaked gate/resources");
      // Even if a caller supplies a Path, the dedicated clone explicitly replaces
      // argument0 with null before the untouched gate body. It cannot reserve disk.
      try(var lease=JournalMaintenanceGate.stage794TryAcquireLockOnly(root)){
        require(lease!=null&&JournalMaintenanceGate.isHeldByCurrentThread(),"dedicated lock-only refused");
        require(JournalHeapBudget.reservedBytesForTest()==heap&&JournalDiskBudget.reservedBytesForTest(root)==disk,
            "dedicated gate acquired resources before predicate");
        require(JournalMaintenanceGate.stage794TryAcquireLockOnly(null)==null,"dedicated nested busy gate");
      }
      require(!JournalMaintenanceGate.isHeldByCurrentThread()&&JournalHeapBudget.reservedBytesForTest()==heap
          &&JournalDiskBudget.reservedBytesForTest(root)==disk,"dedicated gate release leak");
    }
    require(initialHeap==JournalHeapBudget.reservedBytesForTest()&&initialDisk==JournalDiskBudget.reservedBytesForTest(root),"gate clone pressure cleanup");
 }
 static void genuineFailure(Path root)throws Exception{
    String world=WORLD+"-crc";Path p=bound(root,world);var id=identity(world);
    try(var j=PlacementJournal.openNewWorldImmutableBound(p,id)){
      append(j,world,record(world,0,false));
      byte[] before=Files.readAllBytes(p);
      var held=new java.util.concurrent.CountDownLatch(1);
      var release=new java.util.concurrent.CountDownLatch(1);
      var failure=new java.util.concurrent.atomic.AtomicReference<Throwable>();
      Thread owner=new Thread(()->{
        try(var lease=JournalMaintenanceGate.acquire()){held.countDown();release.await();}
        catch(Throwable e){failure.set(e);held.countDown();}
      });
      owner.start();
      try{
        require(held.await(10,java.util.concurrent.TimeUnit.SECONDS)&&failure.get()==null,"fixture lock holder");
        IOException busy=denied(()->automatic(j));
        require(busy.getMessage().contains("maintenance is already active")&&field(j,"automaticCompactionFailure")==null,
                "busy gate changed permanent failure semantics");
      }finally{release.countDown();owner.join(10000);require(!owner.isAlive()&&failure.get()==null,"gate holder stuck");}
      var spool=(JournalEventSpool)field(j,"history");
      Path sp=(Path)field(spool,"path");
      try(var channel=FileChannel.open(sp,StandardOpenOption.READ,StandardOpenOption.WRITE)){
        ByteBuffer b=ByteBuffer.allocate(1);require(channel.read(b,8)==1,"scratch corruption location");
        b.flip();byte corrupt=(byte)(b.get()^1);b.clear().put(corrupt).flip();
        require(channel.write(b,8)==1,"scratch corruption write");channel.force(true);
      }
      IOException crc=denied(()->automatic(j));
      require(crc.getMessage().contains("CRC32C")&&field(j,"automaticCompactionFailure")!=null,"real compaction corruption was not latched "+crc);
      require(Arrays.equals(before,Files.readAllBytes(p))&&!Files.exists(p.resolveSibling(p.getFileName()+".checkpoint"))&&!Files.exists(p.resolveSibling(p.getFileName()+".compact")),
          "CRC failure published authority");
      require(JournalHeapBudget.reservedBytesForTest()==0,"CRC failure reservation leak");
    }
 }
 static void spoolBounds(Path root)throws Exception{
    Path p=root.resolve("spool-negative.scratch");
    try(var spool=new JournalEventSpool(p)){
      spool.append(new JournalEvent.AnchorStarted(1,WORLD,TARGET));
      int actual=tracked(spool);
      require(ON?actual>0:actual==0,"append tracking");
      try(var f=FileChannel.open(p,StandardOpenOption.WRITE)){
        ByteBuffer b=ByteBuffer.allocate(4).putInt(100000).flip();while(b.hasRemaining())f.write(b,b.position());f.force(true);
      }
      IOException e=denied(()->spool.forEach(ev->{}));
      require(ON?e.getMessage().contains("tracked committed-record maximum"):e.getMessage().contains("Truncated"),"wrong corrupted-length outcome "+e);
    }
    // CRC-valid but semantically truncated placement; path still reaches original
    // checkpoint decoder (large legal count, no write bytes), never accepts it.
    Path q=root.resolve("spool-malformed.scratch");
    try(var spool=new JournalEventSpool(q)){
      var bytes=new ByteArrayOutputStream();try(var out=new DataOutputStream(bytes)){
        out.writeByte(4);out.writeByte(1);out.writeLong(1);utf(out,WORLD);out.writeLong(999);
        out.writeInt(0);out.writeInt(0);utf(out,"stage794:feature");utf(out,"stage794:structure");
        out.writeInt(0);out.writeInt(70);out.writeInt(0);out.writeInt(0);out.writeLong(0);out.writeInt(2_000_000);
      }
      byte[] frame=bytes.toByteArray();spool.appendEncodedCurrentV4(frame);
      int bound=ON?tracked(spool):frame.length-1;
      require(bound==frame.length-1,"raw frame max length");
      require(CanonicalCompactionAdmission794.canonicalBytes(bound,1)>=64*M,"fixed malformed count admission");
      IOException e=denied(()->spool.forEach(ev->{}));require(!e.getMessage().contains("tracked committed-record maximum"),"semantic decoder was skipped");
    }
    // Large valid bounded list and non-ASCII UTF8 are streamed through original read/write.
    Path h=root.resolve("spool-fanout.scratch");
    try(var spool=new JournalEventSpool(h)){
      List<PhysicsIntent> physics=new ArrayList<>();
      for(int i=0;i<65536;i++)physics.add(new PhysicsIntent(i&15,70,i>>4,true));
      PlacementKey k=new PlacementKey(WORLD,999,TARGET,"stage794:фэнтези","stage794:𐐷",0,70,0,0,99);
      PlacementRecord r=new PlacementRecord(k,List.of(),List.of(),physics,List.of());
      var event=new JournalEvent.PlacementCommitted(1,r);spool.append(event);
      int max=ON?tracked(spool):exactMax(new JournalCheckpoint.Snapshot(1,List.of(event)));
      require(max>850000&&max<860000,"fanout frame size");
      List<JournalEvent> events=new ArrayList<>();spool.forEach(events::add);require(events.equals(List.of(event)),"large list streaming parity");
      require(CanonicalCompactionAdmission794.canonicalBytes(max,1)>64*M,"large list estimate");
    }
    require(CanonicalCompactionAdmission794.canonicalBytes(64*1024*1024,1)==CanonicalCompactionAdmission794.ORIGINAL,"large records preserve old budget");
 }
 static void utf(DataOutputStream out,String s)throws Exception{byte[] b=s.getBytes(StandardCharsets.UTF_8);out.writeInt(b.length);out.write(b);}
 public static void main(String[] args)throws Exception{
    require(args.length==1&&Boolean.parseBoolean(args[0])==ON,"mode");
    Path root=Files.createTempDirectory("stage794-actual-donor-contract-").toRealPath();
    try{
      gateClone(root);String hash=canonical(root);legacyAndDedup(root);genuineFailure(root);spoolBounds(root);
      require(JournalHeapBudget.reservedBytesForTest()==0&&!JournalMaintenanceGate.isHeldByCurrentThread(),"operation leaked process reservations/maintenance gate");
      System.out.println("P121_STAGE794_CONTRACTS_PASS enabled="+ON+" checkpointSha="+hash+" exactCold=true fallback=true preIoNonLatching=true realFailureLatched=true dedicatedLockOnly=true noNative=true");
    }finally{
      try(var paths=Files.walk(root)){for(Path p:paths.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}
    }
 }
}
