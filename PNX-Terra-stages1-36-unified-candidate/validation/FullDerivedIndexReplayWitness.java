package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.CRC32C;

/** Full read-only replay of one already-accepted disposable v4 WAL to a separate
 * experimental derived index. Native sync batches; preserves the existing planner
 * and shadow-checks exact old logical shard quotas. NOT a live backend or complete
 * physical disk/compaction reservation mechanism. No authoritative WAL writes. */
public final class FullDerivedIndexReplayWitness {
    private static final long MIB=1024L*1024L, TOTAL_CAP=320*MIB, SHARD_CAP=80*MIB;
    private static final long FREE_FLOOR=3758096384L;
    private static final List<String> FAMILIES=List.of("placements","entity-owners","target-pages","target-directory","started-anchors","completed-anchors","applied-chunks");
    private static final String WORLD="world|20261228|dimension=0";
    private record Row(String family,String id,byte[] value,boolean absent){}
    private static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    private static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());}
    private static byte[] key(String family,String id){return (family+"\0"+id).getBytes(StandardCharsets.UTF_8);}
    private static String positionKey(String world,ChunkPos pos)throws IOException{
        require(WORLD.equals(world),"unsupported world identity");byte[] name=world.getBytes(StandardCharsets.UTF_8);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(ByteBuffer.allocate(12+name.length).putInt(name.length).put(name).putInt(pos.x()).putInt(pos.z()).array());
    }
    private static Options options(boolean create){return new Options().createIfMissing(create).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW).cacheSize(8*MIB).writeBufferSize(4*1024*1024);}
    private static long physical(Path dir)throws IOException{
        try(var stream=Files.list(dir)){long result=0;for(Path p:stream.toList()){require(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected DB entry");result=Math.addExact(result,Files.size(p));}return result;}
    }
    private static final class Replay implements AutoCloseable {
        private final Path dir;private final DB db;private final JournalTargetIndex planner;
        private final MessageDigest sharder;private final long[][] bytes=new long[FAMILIES.size()][4096];private final int[][] counts=new int[FAMILIES.size()][4096];
        private final ReadOptions reads=new ReadOptions().verifyChecksums(true);
        private long logical,peakLogical,peakObservedPhysical,keys,eventCount,placements,owners,started,completed,applied,maxPayload;
        private final long[] familyCounts=new long[FAMILIES.size()];
        Replay(Path dir)throws Exception{this.dir=dir;sharder=MessageDigest.getInstance("SHA-256");db=new Iq80DBFactory().open(dir.toFile(),options(true));planner=new JournalTargetIndex(this::get);}
        byte[] get(String family,String id){return db.get(key(family,id),reads);}
        void publish(List<Row> rows)throws IOException{
            if(rows.isEmpty())return;
            // Single writer, with a logical shadow of the original encoded shard
            // sizes/counts, including its conservative old+new replacement peak.
            // A rejected diagnostic batch aborts the entire witness, hence no
            // continuation on partially advanced shadow accounting.
            long batchValue=0;Set<String> seen=new HashSet<>();
            for(Row r:rows){
                int f=FAMILIES.indexOf(r.family);require(f>=0,"family");byte[] id=r.id.getBytes(StandardCharsets.UTF_8);byte[] encoded=key(r.family,r.id);
                require(id.length>0&&id.length<=4096&&r.value.length<=64*MIB&&r.id.indexOf('\0')<0,"key/value bounds");require(seen.add(r.family+'\0'+r.id),"duplicate mutation in one event");
                byte[] old=get(r.family,r.id);if(r.absent)require(old==null,"unexpected existing identity");
                byte[] hash=sharder.digest(encoded);int h=((hash[0]&255)<<4)|((hash[1]&240)>>>4);
                long oldSize=bytes[f][h],newSize=oldSize+(old==null?8L+id.length+(oldSize==0?20:0):-(long)old.length)+r.value.length;
                int newCount=counts[f][h]+(old==null?1:0);
                require(newCount<=4096&&newSize<=SHARD_CAP&&newSize<=TOTAL_CAP-logical&&oldSize<=logical,"old shard logical/peak quota exceeded");
                logical=logical-oldSize+newSize;peakLogical=Math.max(peakLogical,logical);bytes[f][h]=newSize;counts[f][h]=newCount;
                if(old==null){keys++;familyCounts[f]++;}
                batchValue=Math.addExact(batchValue,encoded.length+(long)r.value.length);
            }
            // Explicit bounded diagnostic reservation. Production LevelDB needs
            // complete compaction space and native allocation accounting, not
            // this sampled physical tree check. Retain the old floor.
            require(batchValue<=80*MIB,"test batch bytes");
            if((eventCount&127)==0){long now=physical(dir);peakObservedPhysical=Math.max(peakObservedPhysical,now);require(now<=TOTAL_CAP&&Files.getFileStore(dir).getUsableSpace()>FREE_FLOOR+320*MIB,"sampled physical headroom gate");}
            var lease=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(batchValue,4L,1*MIB));
            try(WriteBatch b=db.createWriteBatch()){
                for(Row r:rows)b.put(key(r.family,r.id),r.value);
                db.write(b,new WriteOptions().sync(true));
            }finally{lease.close();}
        }
        void accept(JournalEvent ev,byte[] payload)throws IOException{
            List<Row> rows=new ArrayList<>();
            switch(ev){
                case JournalEvent.PlacementCommitted p -> {
                    var record=p.record();require(WORLD.equals(record.key().worldKey()),"placement world");String id=record.key().stableId();require(get("placements",id)==null,"duplicate unsupported in exact fixture");
                    rows.add(new Row("placements",id,payload,true));
                    for(var spawn:record.entitySpawns()){String owner=spawn.stableUuid().toString();require(owners++<100_000,"owner quota");rows.add(new Row("entity-owners",owner,id.getBytes(StandardCharsets.UTF_8),true));}
                    var plan=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(JournalTargetIndex.MAX_MUTATION_BYTES,3L,64L*1024L));
                    try{for(var m:planner.plan(id,record.targetChunks()))rows.add(new Row(m.family(),m.key(),m.value(),m.onlyIfAbsent()));publish(rows);}finally{plan.close();}
                    placements++;return;
                }
                case JournalEvent.AnchorStarted a -> {
                    String id=positionKey(a.worldKey(),a.anchor());require(started++<100_000&&get("started-anchors",id)==null,"anchor starts");rows.add(new Row("started-anchors",id,ByteBuffer.allocate(8).putLong(a.sequence()).array(),true));
                }
                case JournalEvent.AnchorCompleted a -> {
                    String id=positionKey(a.worldKey(),a.anchor());require(completed++<100_000&&get("started-anchors",id)!=null&&get("completed-anchors",id)==null,"anchor completion");rows.add(new Row("completed-anchors",id,ByteBuffer.allocate(8).putLong(a.sequence()).array(),true));
                }
                case JournalEvent.ChunkApplied a -> {
                    String id=positionKey(a.worldKey(),a.target());require(applied++<100_000&&get("applied-chunks",id)==null&&PlacementJournal.isLowerHexSha256(a.digest()),"ACK");rows.add(new Row("applied-chunks",id,ByteBuffer.allocate(72).put(a.digest().getBytes(StandardCharsets.US_ASCII)).putLong(a.sequence()).array(),true));
                }
            }
            publish(rows);
        }
        void replay(Path wal)throws IOException{
            var crc=new CRC32C();
            try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
                for(int first;(first=in.read())!=-1;){
                    require(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"magic");int n=in.readInt();require(n>=10&&n<=64*MIB,"length");maxPayload=Math.max(maxPayload,n);
                    var lease=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(n,6L,64L*1024));
                    try{byte[] p=in.readNBytes(n);require(p.length==n,"short frame");crc.reset();crc.update(p);require((int)crc.getValue()==in.readInt(),"CRC");require(p[0]==4&&ByteBuffer.wrap(p,2,8).getLong()==++eventCount,"sequence/version");accept(PlacementJournal.decode(p),p);}finally{lease.close();}
                    if(eventCount%25_000==0)System.out.printf("FULL_DERIVED_REPLAY_PROGRESS %d logical=%d sampledPhysical=%d%n",eventCount,logical,peakObservedPhysical);
                }
            }
            require(eventCount==325487&&placements==322752&&started==1365&&completed==1365&&applied==5,"exact fixture totals differ");
        }
        @Override public void close()throws IOException{db.close();}
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=4)throw new IllegalArgumentException("exact WAL expectedSHA baselineReadyDir newCandidateDir");
        Path wal=Path.of(args[0]).toRealPath(),reference=Path.of(args[2]).toRealPath(),dir=Path.of(args[3]).toAbsolutePath();require(!Files.exists(dir)&&!dir.startsWith(reference)&&sha(wal).equals(args[1]),"fresh exact fixture required");
        require(reference.endsWith("fixture.wal.indexes/.ready")&&sha(reference.getParent().getParent().resolve("fixture.wal")).equals(args[1]),"exact native reference copy required");
        long start=System.nanoTime();Replay r=new Replay(dir);try(r){r.replay(wal);}long elapsed=(System.nanoTime()-start)/1_000_000;long finalPhysical=physical(dir);require(finalPhysical<=TOTAL_CAP,"final physical cap");
        // Reopened candidate and closed native reference: no materialization of
        // the complete key set in heap. Every reference row is read and compared,
        // then iterator counts confirm candidate has no extra keys.
        JournalCommittedDiskUsage.registerRoot(reference.getParent().getParent());
        long[] checked={0};
        try(DB restored=new Iq80DBFactory().open(dir.toFile(),options(false));JournalShardedIndex nativeIndex=new JournalShardedIndex(reference)){
            for(String family:FAMILIES){long before=checked[0];nativeIndex.forEach(family,(id,value)->{byte[] v=restored.get(key(family,id),new ReadOptions().verifyChecksums(true));require(Arrays.equals(v,value),"exact derived mismatch "+family+"/"+id);checked[0]++;});require(checked[0]-before==r.familyCounts[FAMILIES.indexOf(family)],"family count");System.out.println("FULL_DERIVED_FAMILY_PASS "+family+" keys="+(checked[0]-before));}
            long actual=0;try(DBIterator it=restored.iterator(new ReadOptions().verifyChecksums(true))){it.seekToFirst();while(it.hasNext()){it.next();actual++;}}
            require(actual==checked[0]&&actual==r.keys,"extra candidate rows");
        }
        require(sha(wal).equals(args[1]),"source WAL changed");System.out.printf("FULL_DERIVED_REPLAY_EXACT_PASS events=%d placements=%d keys=%d owners=%d logical=%d peakLogical=%d observedPhysical=%d finalPhysical=%d maxFrame=%d replayMillis=%d%n",r.eventCount,r.placements,r.keys,r.owners,r.logical,r.peakLogical,r.peakObservedPhysical,finalPhysical,r.maxPayload,elapsed);
        System.out.println("Diagnostic only: no production adoption, no live quota/compaction guarantee, authoritative WAL unchanged.");
    }
}
