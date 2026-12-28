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

/** Test-only storage-path comparison using actual checked WAL placement payloads
 * and exact existing target index mutations. Never replaces the authoritative
 * journal, never opens a world DB and does not establish production quotas. */
public final class DerivedIndexLevelDbBatchWitness {
    private static final long CAPTURE_LIMIT=32L*1024*1024;
    private static final int PREFIX_LIMIT=1024;
    private record Key(String family,String id) implements Comparable<Key> {
        @Override public int compareTo(Key o){int c=family.compareTo(o.family);return c!=0?c:id.compareTo(o.id);}
        byte[] bytes(){return (family+"\0"+id).getBytes(StandardCharsets.UTF_8);}
    }
    private record Frame(byte[] payload,PlacementRecord record){}
    private static void require(boolean ok,String message)throws IOException{if(!ok)throw new IOException(message);}
    private static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());}
    private static List<Frame> prefix(Path path,int count)throws IOException{
        var result=new ArrayList<Frame>();var crc=new CRC32C();long seq=0,bytes=0;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(path)))){
            while(result.size()<count){
                require(in.readInt()==0x50584A31,"bad frame magic");int n=in.readInt();require(n>=10&&n<=64*1024*1024,"bad frame size");
                byte[] p=in.readNBytes(n);require(p.length==n,"short frame");crc.reset();crc.update(p);require((int)crc.getValue()==in.readInt(),"CRC");
                require(p[0]==4&&ByteBuffer.wrap(p,2,8).getLong()==++seq,"version/sequence");
                if(PlacementJournal.decode(p) instanceof JournalEvent.PlacementCommitted c){bytes+=p.length;require(bytes<=CAPTURE_LIMIT,"sample payload limit");result.add(new Frame(p,c.record()));}
            }
        }return result;
    }
    private static Options options(boolean create){return new Options().createIfMissing(create).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW).cacheSize(8L*1024*1024).writeBufferSize(4*1024*1024);}
    private static void checkLevelDb(Path path,Map<Key,byte[]> expected)throws Exception{
        try(DB db=new Iq80DBFactory().open(path.toFile(),options(false));DBIterator it=db.iterator(new ReadOptions().verifyChecksums(true))){
            // Prefix-delimited key encoding uses UTF-8 ASCII families and hashed / numeric keys.
            var actual=new TreeMap<Key,byte[]>();it.seekToFirst();while(it.hasNext()){
                var e=it.next();String raw=new String(e.getKey(),StandardCharsets.UTF_8);int split=raw.indexOf('\0');require(split>0,"bad key encoding");
                var k=new Key(raw.substring(0,split),raw.substring(split+1));require(Arrays.equals(e.getKey(),k.bytes()),"noncanonical key");require(actual.put(k,e.getValue())==null,"duplicate candidate key");
            }
            require(expected.keySet().equals(actual.keySet()),"candidate keyset differs");
            for(var e:expected.entrySet())require(Arrays.equals(e.getValue(),actual.get(e.getKey())),"candidate value differs "+e.getKey());
        }
    }
    private static void writeEntry(DataOutputStream out,Key k,byte[] value)throws IOException{
        byte[] key=k.bytes();out.writeInt(key.length);out.write(key);out.writeInt(value.length);out.write(value);
    }
    private static void writeCrashFixture(Path path,List<List<JournalShardedIndex.Mutation>> ordered)throws IOException{
        var before=new TreeMap<Key,byte[]>();
        for(var batch:ordered){
            // Exercise a multi-target event with at least one replaced key, not
            // just independent inserts into an empty database.
            if(batch.size()>=5 && batch.stream().anyMatch(m->before.containsKey(new Key(m.family(),m.key())))){
                try(var out=new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(path,StandardOpenOption.CREATE_NEW)))){
                    out.writeInt(0x44494231);out.writeInt(before.size());for(var row:before.entrySet())writeEntry(out,row.getKey(),row.getValue());
                    out.writeInt(batch.size());for(var m:batch)writeEntry(out,new Key(m.family(),m.key()),m.value());
                }
                return;
            }
            for(var m:batch)before.put(new Key(m.family(),m.key()),m.value());
        }
        throw new IOException("No supported multi-target replacement event in sample");
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=4)throw new IllegalArgumentException("stopped WAL exactSha freshDir placements<=1024");
        Path wal=Path.of(args[0]).toRealPath(),out=Path.of(args[2]).toAbsolutePath();int count=Integer.parseInt(args[3]);require(count>0&&count<=PREFIX_LIMIT,"sample bound");require(sha(wal).equals(args[1]),"WAL identity");Files.createDirectory(out);
        var frames=prefix(wal,count);Path old=Files.createDirectory(out.resolve("shards"));Path level=out.resolve("batch-db");
        JournalCommittedDiskUsage.registerRoot(old);var expected=new TreeMap<Key,byte[]>();var ordered=new ArrayList<List<JournalShardedIndex.Mutation>>();long bytes=0,mutations=0,preflightNs=0,writeNs=0;int multiTargets=0;
        try(var store=new JournalShardedIndex(old)){
            var target=new JournalTargetIndex(store);
            for(Frame f:frames){
                String id=f.record.key().stableId();require(store.get("placements",id)==null,"duplicate source placement ID");
                var batch=new ArrayList<JournalShardedIndex.Mutation>();batch.add(new JournalShardedIndex.Mutation("placements",id,f.payload,false));
                for(var spawn:f.record.entitySpawns()){
                    String key=spawn.stableUuid().toString();require(store.get("entity-owners",key)==null,"nonunique source actor");
                    batch.add(new JournalShardedIndex.Mutation("entity-owners",key,id.getBytes(StandardCharsets.UTF_8),true));
                }
                var targets=f.record.targetChunks();if(targets.size()>1)multiTargets++;
                batch.addAll(target.plan(id,targets));long t=System.nanoTime();store.preflightBatch(batch);preflightNs+=System.nanoTime()-t;
                for(var m:batch){byte[] val=m.value();bytes+=val.length;require(bytes<=CAPTURE_LIMIT,"mutation capture bound");
                    var k=new Key(m.family(),m.key());if(m.onlyIfAbsent())require(!expected.containsKey(k),"unplanned duplicate");expected.put(k,val);mutations++;}
                t=System.nanoTime();for(var m:batch){if(m.onlyIfAbsent())require(store.putIfAbsent(m.family(),m.key(),m.value()),"unexpected existing key");else store.put(m.family(),m.key(),m.value());}writeNs+=System.nanoTime()-t;
                ordered.add(List.copyOf(batch));
            }
        }
        try(var restored=new JournalShardedIndex(old)){
            var actual=new TreeMap<Key,byte[]>();for(String family:List.of("placements","entity-owners","target-pages","target-directory"))restored.forEach(family,(key,value)->actual.put(new Key(family,key),value));
            require(expected.keySet().equals(actual.keySet()),"derived shard keyset differs");for(var e:expected.entrySet())require(Arrays.equals(e.getValue(),actual.get(e.getKey())),"derived shard value differs");
        }
        writeCrashFixture(out.resolve("atomic-fixture.bin"),ordered);
        long candidateNs=0;
        try(DB db=new Iq80DBFactory().open(level.toFile(),options(true))){
            for(var mutationsForEvent:ordered){long t=System.nanoTime();try(WriteBatch batch=db.createWriteBatch()){
                for(var m:mutationsForEvent)batch.put(new Key(m.family(),m.key()).bytes(),m.value());db.write(batch,new WriteOptions().sync(true));
            }candidateNs+=System.nanoTime()-t;}
        }
        checkLevelDb(level,expected);
        Path negative=out.resolve("negative-copy");Files.createDirectory(negative);
        try(var list=Files.list(level)){
            for(Path file:list.toList()){require(Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS),"unexpected candidate DB member");Files.copy(file,negative.resolve(file.getFileName()));}
        }
        var first=expected.entrySet().iterator().next();byte[] changed=first.getValue().clone();require(changed.length>0,"empty negative value");changed[0]^=1;
        try(DB db=new Iq80DBFactory().open(negative.toFile(),options(false))){db.put(first.getKey().bytes(),changed,new WriteOptions().sync(true));}
        boolean rejected=false;try{checkLevelDb(negative,expected);}catch(IOException e){require(e.getMessage().startsWith("candidate value differs"),"unexpected negative reason");rejected=true;}
        require(rejected,"negative independently mutated value was accepted");require(sha(wal).equals(args[1]),"source WAL changed");
        System.out.printf(Locale.ROOT,"DERIVED_INDEX_BATCH_DIAGNOSTIC placements=%d mutations=%d bytes=%d keys=%d multiTarget=%d shardPreflightMs=%.3f shardWriteMs=%.3f candidateSyncBatchMs=%.3f%n",count,mutations,bytes,expected.size(),multiTargets,preflightNs/1e6,writeNs/1e6,candidateNs/1e6);
        System.out.println("EXACT_KEY_VALUE_REOPEN_PASS negative_value_mutation_rejected=true; candidate batch has no production quota, crash/admission or target host proof; authoritative WAL unchanged; do not activate");
    }
}
