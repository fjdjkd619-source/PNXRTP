from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage450 exact preimage "+a[:140]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once("    private long logicalShardBytes(Path p)throws IOException{",'''    private static final boolean FAST_SMALL_MEMORY=Boolean.getBoolean("pnxterra.fixture.fastSmallMemory");
    private static final long SMALL_ROW=128L*1024,SMALL_EXISTING_WEIGHT=1024L*1024,SMALL_BATCH_INPUT=1024L*1024;
    private static final java.util.concurrent.atomic.AtomicLong MEM_DIRECT_PUT=new java.util.concurrent.atomic.AtomicLong(),MEM_DIRECT_PREFLIGHT=new java.util.concurrent.atomic.AtomicLong();
    /** This fast branch never spills or touches physical shard files. The
     * retained full-memory envelope includes 8 MiB exclusive scratch beyond
     * its row cap. Only bounded small copies under the index lock enter.
     * A cap/large value/fallback invokes the entire original global shard gate.
     */
    private Boolean directSmallMemoryPut(Path path,String key,byte[] value,boolean absentOnly)throws IOException{
        if(!FAST_SMALL_MEMORY||!fullTailMemory||value.length>SMALL_ROW)return null;
        lock.lock();try{
            ensureOpen();if(!thinPath(path)||thinLease==null)return null;
            var prior=thinShards.get(path);
            if(prior!=null&&(prior.weight()>SMALL_EXISTING_WEIGHT||prior.rows().size()>1024))return null;
            byte[] oldValue=prior==null?null:prior.rows().get(key);
            if(absentOnly&&oldValue!=null)return false;
            long oldSize=prior==null?0:prior.bytes();
            int count=(prior==null?0:prior.rows().size())+(oldValue==null?1:0);
            long newSize=(prior==null?HEADER_BYTES+TRAILER_BYTES:oldSize)+
                (oldValue==null?8L+key.getBytes(StandardCharsets.UTF_8).length+value.length:(long)value.length-oldValue.length);
            if(count>MAX_SHARD_ENTRIES||newSize>MAX_SHARD_BYTES||oldSize>totalBytes||newSize>MAX_TOTAL_BYTES-mountedBaseBytes-totalBytes)
                throw new JournalCapacityException("Journal shard index total disk quota exceeded");
            long weight=Math.addExact(512L+128L*count,Math.multiplyExact(newSize,4L));
            if(thinWeight-(prior==null?0:prior.weight())+weight>thinLimit)return null;
            var rows=prior==null?new TreeMap<String,byte[]>():new TreeMap<>(prior.rows());
            rows.put(key,value.clone());
            if(HEADER_BYTES+TRAILER_BYTES+encodedPayloadLength(rows)!=newSize)throw new IOException("small memory logical size differs");
            if(!publishThinPlacement(path,rows,newSize,oldSize))throw new IOException("small memory publication unexpectedly spilled");
            long n=MEM_DIRECT_PUT.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_MEM_DIRECT_PUT n=%d weight=%d%n",n,thinWeight);
            return true;
        }finally{lock.unlock();}
    }
    /** On success leaves the index lock acquired for the exact existing
     * preflight body; on refusal releases it before original shard gate order.
     * Preflight materializes at most one existing map at a time and incoming
     * mutation values are immutable. 1 MiB input + 1 MiB max old weight plus
     * bounded 256-path lists fit the separately retained 8 MiB scratch.
     */
    private boolean lockSmallMemoryPreflight(Map<Path,Long> incoming,int count)throws IOException{
        if(!FAST_SMALL_MEMORY||!fullTailMemory||count>256||incoming.size()>256)return false;
        lock.lock();boolean admitted=false;
        try{
            ensureOpen();if(!thinMemory||thinLease==null)return false;
            long sum=0;
            for(var e:incoming.entrySet()){
                if(!thinPath(e.getKey())||e.getValue()<0||e.getValue()>SMALL_BATCH_INPUT-sum)return false;
                sum+=e.getValue();var old=thinShards.get(e.getKey());
                if(old!=null&&old.weight()>SMALL_EXISTING_WEIGHT)return false;
            }
            long n=MEM_DIRECT_PREFLIGHT.incrementAndGet();if(n<=8||(n&1023)==0)System.out.printf("P121_MEM_DIRECT_PREFLIGHT n=%d count=%d input=%d%n",n,count,sum);
            admitted=true;return true;
        }finally{if(!admitted)lock.unlock();}
    }
    private long logicalShardBytes(Path p)throws IOException{''')
# Distinguish exact putIfAbsent vs ordinary put by method body scope
start=s.index("    boolean putIfAbsent(");end=s.index("    /**",start);x=s[start:end]
a="        Path path = shardPath(family, shardId(family, key));\n        JournalShardGate.Lease shardLease ="
b="        Path path = shardPath(family, shardId(family, key));\n        Boolean memory=directSmallMemoryPut(path,key,value,true);if(memory!=null)return memory;\n        JournalShardGate.Lease shardLease ="
if x.count(a)!=1:raise SystemExit("conditional memory preimage")
s=s[:start]+x.replace(a,b)+s[end:]
start=s.index("    void put(String family, String key, byte[] value)");end=s.index("    int entryCount(",start);x=s[start:end]
a="        Path path = shardPath(family, shardId(family, key));\n        JournalShardGate.Lease shardLease ="
b="        Path path = shardPath(family, shardId(family, key));\n        if(directSmallMemoryPut(path,key,value,false)!=null)return;\n        JournalShardGate.Lease shardLease ="
if x.count(a)!=1:raise SystemExit("ordinary memory preimage")
s=s[:start]+x.replace(a,b)+s[end:]
start=s.index("    void preflightBatch(");end=s.index("    static final class Mutation",start);x=s[start:end]
a="""        JournalShardGate.Lease shardLease = JournalShardGate.acquireForBatch(incomingBytesByShard);
        try {
            lock.lock();"""
b="""        boolean memoryFast=lockSmallMemoryPreflight(incomingBytesByShard,mutations.size());
        JournalShardGate.Lease shardLease = memoryFast?null:JournalShardGate.acquireForBatch(incomingBytesByShard);
        try {
            if(!memoryFast)lock.lock();"""
if x.count(a)!=1 or x.count("            shardLease.close();")!=1:raise SystemExit("preflight memory preimage")
x=x.replace(a,b).replace("            shardLease.close();","            if(shardLease!=null)shardLease.close();")
s=s[:start]+x+s[end:];p.write_text(s)
