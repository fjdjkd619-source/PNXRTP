from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage441 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,"    /** The exact same sampled headroom decides admission AND its diagnostic.",'''    /** Independently admitted retained optional envelope. It must not borrow
     * a constructor-local recovery lease that closes while the live index stays.
     * One fresh process-wide sample, no forced GC for this optional candidate. */
    static Lease tryRetainThinEnvelope(long bytes)throws IOException{
        if(bytes<0)throw new IOException("negative retained thin envelope");
        synchronized(MONITOR){
            long available=availableBeforeReservations();Lease lease=tryReserveUnsafe(bytes,available);
            if(lease==null)throw admissionDenied(bytes,remainingUnsafe(available));return lease;
        }
    }

    /** The exact same sampled headroom decides admission AND its diagnostic.''')
p.write_text(s)
p=S/"JournalShardedIndex.java";s=p.read_text()
s=once(s,"    private long mountedBaseBytes;",'''    private long mountedBaseBytes;
    // Only receipt-bound, writable composite active tails select this fixture.
    // Historical metadata is still exact authenticated disk data. The native
    // 32-byte placement location is a derived pointer into this epoch's spool;
    // sealed composite COW intentionally omits the entire placements family.
    private static final long THIN_CAP=24L*1024*1024,THIN_HEADROOM=8L*1024*1024;
    private boolean thinMemory;
    private long thinWeight,thinBytes,thinLimit;
    private JournalHeapBudget.Lease thinLease;
    private record ThinShard(TreeMap<String,byte[]> rows,long bytes,long weight){}
    private final Map<Path,ThinShard> thinShards=new HashMap<>();
    private static final java.util.concurrent.atomic.AtomicLong THIN_GET=new java.util.concurrent.atomic.AtomicLong(),THIN_PUT=new java.util.concurrent.atomic.AtomicLong();
    void enableThinPlacementFixture()throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.thinPlacementMemory"))return;
        lock.lock();try{
            ensureOpen();
            if(mountedBase==null||!rebuildableWalLive||unpublishedRecovery||totalBytes!=0||thinLease!=null)
                throw new IOException("Thin placement fixture needs empty exclusive mounted active index");
            thinLimit=THIN_CAP;
            // Small limit only for explicit isolated spill contract.
            if(Boolean.getBoolean("pnxterra.fixture.thinPlacementSpillUnit"))thinLimit=16L*1024;
            if(JournalFileSystem.exists(root.resolve("placements")))throw new IOException("Thin placement directory not empty");
            try{thinLease=JournalHeapBudget.tryRetainThinEnvelope(thinLimit+THIN_HEADROOM);}
            catch(IOException insufficient){System.out.println("P121_THIN_MEMORY_REFUSED "+insufficient.getMessage());return;}
            thinMemory=true;System.out.printf("P121_THIN_MEMORY_ADMITTED weight=%d%n",thinLimit);
        }finally{lock.unlock();}
    }
    boolean thinPlacementActiveForTest(){lock.lock();try{return thinMemory;}finally{lock.unlock();}}
    private boolean thinPath(Path p){return thinMemory&&root.relativize(p).getName(0).toString().equals("placements");}
    private long logicalShardBytes(Path p)throws IOException{
        if(thinPath(p)){var shard=thinShards.get(p);return shard==null?0L:shard.bytes();}
        return JournalFileSystem.exists(p)?Files.size(p):0L;
    }
    private void spillThinPlacements()throws IOException{
        // Spill only the derived location cache. Source WAL is still forced
        // before all publication and will reconstruct it after any error/crash.
        if(!lock.isHeldByCurrentThread()||!thinMemory)throw new IllegalStateException("Thin spill ownership");
        thinMemory=false;totalBytes-=thinBytes;
        try{
            for(var item:thinShards.entrySet()){
                if(JournalFileSystem.exists(item.getKey()))throw new IOException("Unexpected placement index during thin spill");
                publishShard(item.getKey(),item.getValue().rows());
            }
            System.out.printf("P121_THIN_MEMORY_SPILL shards=%d bytes=%d%n",thinShards.size(),thinBytes);
        }finally{
            thinShards.clear();thinBytes=thinWeight=0;
            thinLease.close();thinLease=null;
        }
    }
    private boolean publishThinPlacement(Path path,TreeMap<String,byte[]> rows,long size,long oldSize)throws IOException{
        if(!thinPath(path))return false;
        for(var e:rows.entrySet()){
            String id=e.getKey();byte[] value=e.getValue();
            if(id.length()!=64||!id.chars().allMatch(c->c>='0'&&c<='9'||c>='a'&&c<='f')||value.length!=32)
                throw new IOException("Thin placement index requires canonical ID and exact spool location");
            var loc=JournalEventSpool.PlacementLocation.decode(value);
            if(loc.generation()<=0||loc.offset()<0||loc.payloadLength()<=0||loc.sequence()<=0)
                throw new IOException("Thin placement location bounds");
        }
        var old=thinShards.get(path);
        long weight=Math.addExact(512L+128L*rows.size(),Math.multiplyExact(size,4L));
        long projected=thinWeight-(old==null?0:old.weight())+weight;
        if(projected>thinLimit){spillThinPlacements();return false;}
        // A shallow map copy is sufficient: all existing rows are immutable
        // and original put clones caller values; reads never return backing bytes.
        thinShards.put(path,new ThinShard(new TreeMap<>(rows),size,weight));
        thinWeight=projected;thinBytes+=size-oldSize;totalBytes+=size-oldSize;
        long n=THIN_PUT.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_THIN_MEMORY_PUT n=%d weight=%d bytes=%d%n",n,thinWeight,thinBytes);
        return true;
    }''')
s=once(s,'''    byte[] getLocalForMountedFixture(String family, String key) throws IOException {
        validateIdentity(family, key);
        Path path = shardPath(family, shardId(family, key));''','''    byte[] getLocalForMountedFixture(String family, String key) throws IOException {
        validateIdentity(family, key);
        Path path = shardPath(family, shardId(family, key));
        if(family.equals("placements")){
            lock.lock();try{
                ensureOpen();
                if(thinPath(path)){
                    var shard=thinShards.get(path);byte[] value=shard==null?null:shard.rows().get(key);
                    long n=THIN_GET.incrementAndGet();if(n<=8||(n&4095)==0)System.out.printf("P121_THIN_MEMORY_GET n=%d present=%b%n",n,value!=null);
                    return value==null?null:value.clone();
                }
            }finally{lock.unlock();}
        }''')
s=once(s,"long oldSize = JournalFileSystem.exists(path) ? Files.size(path) : 0L;","long oldSize = logicalShardBytes(path);")
s=once(s,'''        long oldSize = JournalFileSystem.exists(destination) ? Files.size(destination) : 0L;
        if (oldSize > totalBytes || newSize > MAX_TOTAL_BYTES - mountedBaseBytes - totalBytes)
            throw new JournalCapacityException("Journal shard index total disk quota exceeded");

        ByteBuffer header''','''        long oldSize = logicalShardBytes(destination);
        if (oldSize > totalBytes || newSize > MAX_TOTAL_BYTES - mountedBaseBytes - totalBytes)
            throw new JournalCapacityException("Journal shard index total disk quota exceeded");
        if(publishThinPlacement(destination,entries,newSize,oldSize))return;
        // A cap-triggered spill has materialized the same old logical rows;
        // normal publication owns the exact existing physical size now.
        oldSize=logicalShardBytes(destination);

        ByteBuffer header''')
s=once(s,'''    private TreeMap<String, byte[]> readShard(Path path) throws IOException {
        TreeMap<String, byte[]> result = new TreeMap<>();''','''    private TreeMap<String, byte[]> readShard(Path path) throws IOException {
        if(thinPath(path)){
            var shard=thinShards.get(path);return shard==null?new TreeMap<>():new TreeMap<>(shard.rows());
        }
        TreeMap<String, byte[]> result = new TreeMap<>();''')
s=once(s,"        try { closed = true; scratch = null; }","        try { closed = true; scratch = null;thinMemory=false;thinShards.clear();thinWeight=thinBytes=0;if(thinLease!=null){thinLease.close();thinLease=null;} }")
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,"placementStore.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.historicalIndexBytes());","placementStore.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.historicalIndexBytes());\n                if(readOnlyMount.composite()!=null&&readOnlyMount.writable()&&spoolLocations())placementStore.enableThinPlacementFixture();")
s=once(s,"ns.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.historicalIndexBytes());","ns.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.historicalIndexBytes());\n                        if(readOnlyMount.composite()!=null&&readOnlyMount.writable()&&spoolLocations())ns.enableThinPlacementFixture();")
p.write_text(s)
