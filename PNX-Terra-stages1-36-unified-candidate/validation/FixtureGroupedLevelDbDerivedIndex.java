package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** A separately built diagnostic-only adapter overlay. Never staged into a release.
 * Existing authoritative journal and all original logical quotas are unchanged.
 * A conservative dedicated disk/heap reservation bounds this disposable fixture;
 * native compaction peak is sampled, NOT a proven production limit. */
final class FixtureGroupedLevelDbDerivedIndex extends JournalShardedIndex {
    private static final long MIB=1024L*1024L, TOTAL_CAP=320*MIB, SHARD_CAP=80*MIB;
    private static final long DISK_ENVELOPE=640*MIB, NATIVE_HEAP_ENVELOPE=64*MIB;
    private static final List<String> FAMILIES=List.of("placements","entity-owners","target-pages","target-directory","started-anchors","completed-anchors","applied-chunks");
    private final Path dbPath;private final DB db;private final JournalDiskBudget.Lease disk;private final JournalHeapBudget.Lease memory;
    private final ReadOptions reads=new ReadOptions().verifyChecksums(true);
    private final long[][] bytes=new long[FAMILIES.size()][4096];private final int[][] counts=new int[FAMILIES.size()][4096];
    private final MessageDigest sharder;
    private boolean closed;private long logical,peakPhysical,batches,rows,keys,reusedPlans;
    private Prepared pending;
    private record Prepared(Thread owner,List<Mutation> input,Planned plan){}
    private record Bucket(int family,int hash){}
    private record Shadow(long bytes,int count){}
    private record Planned(List<Mutation> rows,Map<Bucket,Shadow> changes,long total,long newKeys,long weight){}
    private static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    static boolean selected(Path wal)throws IOException{
        if(!Boolean.getBoolean("pnxterra.testOnly.groupedNativeDerivedFixture"))return false;
        require(Boolean.getBoolean("pnxterra.journal.heap.testOnlyAllowHeapOnly"),"fixture backend requires explicit test-only heap admission");
        require(!Boolean.getBoolean("pnxterra.testOnly.levelDbDerivedFixture"),"cannot mix historic V4 and V5");
        Path journal=wal.toAbsolutePath().normalize().getParent();require(journal!=null&&journal.endsWith("plugins/PNX-Terra/journal"),"unexpected fixture journal root");
        Path server=journal.getParent().getParent().getParent();Path marker=server.resolve(".pnxterra-grouped-native-derived-fixture");
        require(Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.size(marker)<4096,"fresh isolated fixture marker required");
        require(Files.readString(marker).equals("pnxterra-grouped-native-derived-v1\n"+server.toRealPath()+"\n"),"fixture marker identity mismatch");return true;
    }
    FixtureGroupedLevelDbDerivedIndex(Path root)throws IOException{
        super(root.resolve("empty-shard-placeholder"));dbPath=root.resolve("fixture-leveldb");Files.createDirectory(dbPath);
        JournalDiskBudget.Lease d=null;JournalHeapBudget.Lease h=null;DB opened=null;
        try{
            sharder=MessageDigest.getInstance("SHA-256");
            // Scratch is excluded from committed inventory only while a larger
            // process-wide committed envelope is retained. Close reconciles the
            // physical files before releasing the envelope. Same FileStore.
            JournalCommittedDiskUsage.registerActiveScratch(dbPath);
            d=JournalDiskBudget.reserveCommitted(dbPath,DISK_ENVELOPE);
            h=JournalHeapBudget.reserve(NATIVE_HEAP_ENVELOPE);
            opened=new Iq80DBFactory().open(dbPath.toFile(),new Options().createIfMissing(true).paranoidChecks(true)
                    .compressionType(CompressionType.ZLIB_RAW).cacheSize(8*MIB).writeBufferSize(4*1024*1024));
            disk=d;memory=h;db=opened;checkPhysical();
            System.out.println("GROUPED_NATIVE_DERIVED_FIXTURE_ACTIVE: disposable diagnostic ONLY; disk envelope="+DISK_ENVELOPE+" heap envelope="+NATIVE_HEAP_ENVELOPE);
        }catch(Exception|Error failure){
            boolean uncertain=false;
            if(opened!=null)try{opened.close();}catch(IOException close){failure.addSuppressed(close);uncertain=true;}
            try{JournalCommittedDiskUsage.unregisterActiveScratch(dbPath);JournalCommittedDiskUsage.reconcileRoot();}catch(IOException cleanup){failure.addSuppressed(cleanup);uncertain=true;}
            if(d!=null){if(uncertain)d.retain();d.close();}if(h!=null)h.close();super.close();
            if(failure instanceof IOException io)throw io;if(failure instanceof Error err)throw err;throw new IOException("fixture DB open failed",failure);
        }
    }
    private static byte[] key(String family,String id)throws IOException{
        require(FAMILIES.contains(family)&&id!=null&&id.indexOf('\0')<0,"fixture identity");byte[] k=id.getBytes(StandardCharsets.UTF_8);require(k.length>0&&k.length<=4096,"fixture key bounds");return (family+"\0"+id).getBytes(StandardCharsets.UTF_8);
    }
    private void ensureFixtureOpen()throws IOException{require(!closed,"fixture DB closed");}
    private void checkPhysical()throws IOException{
        long n=0;try(var stream=Files.list(dbPath)){for(Path p:stream.toList()){
            try{var a=Files.readAttributes(p,java.nio.file.attribute.BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);require(a.isRegularFile()&&!a.isSymbolicLink(),"unexpected fixture DB entry");n=Math.addExact(n,a.size());}catch(NoSuchFileException compacted){/* async removal only reduces usage */}
        }}peakPhysical=Math.max(peakPhysical,n);
        require(n<=TOTAL_CAP,"sampled fixture native DB exceeds old physical index cap");
        long capacity=Files.getFileStore(dbPath).getTotalSpace(),usable=Files.getFileStore(dbPath).getUsableSpace();
        require(usable>=Math.max(2L*1024*MIB,capacity/5L)+TOTAL_CAP,"fixture DB physical headroom exhausted");
    }
    @Override byte[] get(String family,String id)throws IOException{
        ensureFixtureOpen();byte[] k=key(family,id);var lease=JournalHeapBudget.reserve(128*MIB+64*1024);
        try{byte[] value=db.get(k,reads);require(value==null||value.length<=64*MIB,"fixture value bound");return value;}finally{lease.close();}
    }
    @Override boolean contains(String family,String id)throws IOException{return get(family,id)!=null;}
    private Planned plan(List<Mutation> input)throws IOException{
        ensureFixtureOpen();Map<Bucket,Shadow> changes=new HashMap<>();Map<String,byte[]> latest=new HashMap<>();List<Mutation> actual=new ArrayList<>();long projected=logical,newKeys=0,weight=0;
        for(Mutation m:input){
            byte[] k=key(m.family(),m.key()),id=m.key().getBytes(StandardCharsets.UTF_8),value=m.value();require(value.length<=64*MIB,"fixture value cap");
            String identity=m.family()+'\0'+m.key();
            byte[] old=latest.containsKey(identity)?latest.get(identity):get(m.family(),m.key());
            if(m.onlyIfAbsent()&&old!=null)continue;
            byte[] hash=sharder.digest(k);var b=new Bucket(FAMILIES.indexOf(m.family()),((hash[0]&255)<<4)|((hash[1]&240)>>>4));
            var prior=changes.getOrDefault(b,new Shadow(bytes[b.family][b.hash],counts[b.family][b.hash]));
            long newSize=prior.bytes+(old==null?8L+id.length+(prior.bytes==0?20:0):-(long)old.length)+value.length;int newCount=prior.count+(old==null?1:0);
            if(newCount>4096||newSize>SHARD_CAP||newSize>TOTAL_CAP-projected||prior.bytes>projected)throw new JournalCapacityException("old shard logical/peak quota exceeded in fixture");
            projected=projected-prior.bytes+newSize;changes.put(b,new Shadow(newSize,newCount));if(old==null)newKeys++;
            weight=Math.addExact(weight,k.length+(long)value.length);actual.add(m);latest.put(identity,value);
        }
        require(weight<=80*MIB,"fixture native batch weight");checkPhysical();return new Planned(List.copyOf(actual),Map.copyOf(changes),projected,newKeys,weight);
    }
    void discardPrepared(){pending=null;}
    private static boolean sameObjects(List<Mutation> a,List<Mutation> b){
        if(a.size()!=b.size())return false;
        for(int i=0;i<a.size();i++)if(a.get(i)!=b.get(i))return false;
        return true;
    }
    @Override void preflightBatch(List<Mutation> input)throws IOException{
        discardPrepared();Planned p=plan(input);
        if(!input.isEmpty()&&input.getFirst().family().equals("placements"))
            pending=new Prepared(Thread.currentThread(),List.copyOf(input),p);
    }
    void commitBatch(List<Mutation> input)throws IOException{
        Prepared prepared=pending;discardPrepared();
        Planned p;
        if(prepared!=null&&prepared.owner==Thread.currentThread()&&sameObjects(prepared.input,input)){
            checkPhysical();p=prepared.plan;reusedPlans++;
        }else p=plan(input);
        if(p.rows.isEmpty())return;
        var lease=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(p.weight,4L,1*MIB));
        try(WriteBatch b=db.createWriteBatch()){
            for(var m:p.rows)b.put(key(m.family(),m.key()),m.value());
            String failure=System.getProperty("pnxterra.testOnly.fixtureBatchFailure", "");
            if(failure.equals("before"))throw new IOException("injected fixture failure before derived batch sync");
            require(failure.isEmpty()||failure.equals("after"),"invalid diagnostic failure flag");
            db.write(b,new WriteOptions().sync(true));
            if(failure.equals("after"))throw new IOException("injected fixture failure after derived batch sync");
            for(var e:p.changes.entrySet()){Bucket k=e.getKey();Shadow v=e.getValue();bytes[k.family][k.hash]=v.bytes;counts[k.family][k.hash]=v.count;}
            logical=p.total;keys+=p.newKeys;batches++;rows+=p.rows.size();checkPhysical();
        }finally{lease.close();}
    }
    @Override void put(String family,String id,byte[] value)throws IOException{commitBatch(List.of(new Mutation(family,id,value,false)));}
    @Override boolean putIfAbsent(String family,String id,byte[] value)throws IOException{if(get(family,id)!=null)return false;commitBatch(List.of(new Mutation(family,id,value,true)));return true;}
    @Override int entryCount(String family)throws IOException{int[] n={0};forEach(family,(key,value)->n[0]++);return n[0];}
    @Override void forEach(String family,EntryConsumer consumer)throws IOException{
        ensureFixtureOpen();require(FAMILIES.contains(family),"fixture family");byte[] prefix=(family+"\0").getBytes(StandardCharsets.UTF_8);var lease=JournalHeapBudget.reserve(256*MIB);
        try(DBIterator it=db.iterator(reads)){it.seek(prefix);while(it.hasNext()){
            var e=it.next();byte[] k=e.getKey();if(k.length<=prefix.length||!Arrays.equals(k,0,prefix.length,prefix,0,prefix.length))break;
            consumer.accept(new String(k,prefix.length,k.length-prefix.length,StandardCharsets.UTF_8),e.getValue());
        }}finally{lease.close();}
    }
    @Override void reset()throws IOException{throw new IOException("fixture derived backend must be discarded and rebuilt, reset unsupported");}
    @Override public void close(){
        if(closed)return;closed=true;discardPrepared();Throwable problem=null;
        try{checkPhysical();db.close();}catch(IOException|RuntimeException e){problem=e;try{db.close();}catch(IOException|RuntimeException x){e.addSuppressed(x);}}
        try{JournalCommittedDiskUsage.unregisterActiveScratch(dbPath);JournalCommittedDiskUsage.reconcileRoot();}catch(IOException|RuntimeException e){if(problem!=null)problem.addSuppressed(e);else problem=e;}
        if(problem!=null)disk.retain();disk.close();memory.close();super.close();
        System.out.printf("GROUPED_NATIVE_DERIVED_FIXTURE_CLOSED batches=%d rows=%d keys=%d logical=%d peakSampledPhysical=%d reusedPlans=%d%n",batches,rows,keys,logical,peakPhysical,reusedPlans);
        if(problem!=null)throw new IllegalStateException("fixture DB close/admission uncertainty",problem);
    }
}
