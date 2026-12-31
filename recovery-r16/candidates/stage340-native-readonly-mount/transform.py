from pathlib import Path
import re
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage340 exact preimage mismatch: "+a[:120])
    return s.replace(a,b)
f=S/"JournalShardedIndex.java";s=f.read_text()
s=once(s,"    private final Path root;","""    private final Path root;
    @FunctionalInterface interface MountedBase { byte[] get(String family,String key)throws IOException; }
    private MountedBase mountedBase;
    void attachReadOnlyBaseForTest(MountedBase base)throws IOException{
        lock.lock();try{ensureOpen();if(mountedBase!=null||totalBytes!=0||unpublishedRecovery||!rebuildableWalLive)
            throw new IOException("Mount requires a fresh private overlay");
            mountedBase=Objects.requireNonNull(base);
        }finally{lock.unlock();}
    }
    private void refuseWholeIndexMount()throws IOException{
        if(mountedBase!=null)throw new IOException("Whole-index operation requires durable merged history; read-only mount refuses");
    }""")
a="""    byte[] get(String family, String key) throws IOException {
        validateIdentity(family, key);
        Path path = shardPath(family, shardId(family, key));
        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path);
        try {
            lock.lock();
            try {
                ensureOpen();
                byte[] value = readShard(path).get(key);
                return value == null ? null : value.clone();
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
    }"""
b="""    byte[] get(String family, String key) throws IOException {
        validateIdentity(family, key);
        Path path = shardPath(family, shardId(family, key));
        JournalShardGate.Lease shardLease = JournalShardGate.acquire(path);
        byte[] local;
        try {
            lock.lock();
            try {
                ensureOpen();
                byte[] value = readShard(path).get(key);
                local=value==null?null:value.clone();
            } finally {
                lock.unlock();
            }
        } finally {
            shardLease.close();
        }
        // No global overlay shard lease is held while reading the separately
        // admitted, immutable base shard.
        return local!=null||mountedBase==null?local:mountedBase.get(family,key);
    }"""
s=once(s,a,b)
s=once(s,"""    boolean putIfAbsent(String family, String key, byte[] value) throws IOException {
        validateIdentity(family, key);
        validateValue(value);""","""    boolean putIfAbsent(String family, String key, byte[] value) throws IOException {
        validateIdentity(family, key);
        validateValue(value);
        if(mountedBase!=null&&mountedBase.get(family,key)!=null)return false;""")
for signature in ["int entryCount(String family) throws IOException {","void forEach(String family, EntryConsumer consumer) throws IOException {","void reset() throws IOException {"]:
    s=once(s,signature,signature+"\n        refuseWholeIndexMount();")
f.write_text(s)
f=S/"PlacementJournal.java";s=f.read_text()
s=once(s,"    private final boolean useRebuildableWalLive;","""    private final boolean useRebuildableWalLive;
    private final ReadOnlyMount readOnlyMount;
    record PrefixState(long sequence,long events,int placements,int owners,int started,int completed,int applied,
                       long targetEntries,long identityBytes,boolean dedup){}
    record ReadOnlyMount(Path catalog,NativeShardCatalog.Open base,PrefixState prefix,String world,String tailSha,long tailFrames,long tailBytes){
        byte[] get(String family,String key)throws IOException{
            int id=NativeShardCatalog.shard(family,key);
            Path file=NativeShardCatalog.path(catalog.resolve("shards"),family,id);
            try(var lease=JournalShardGate.acquire(file)){return NativeShardCatalog.get(catalog,base,family,key);}
        }
    }
    PrefixState readOnlyPrefixStateForTest()throws IOException{
        lock.lock();try{
            ensureOpen();
            if(readOnlyMount!=null||boundPolicy!=null||checkpointWatermark!=0||history.eventCount()!=nextSequence-1)
                throw new IOException("Only independent ordinary WAL-only native prefix export is supported");
            return new PrefixState(nextSequence-1,history.eventCount(),placementCount,retainedEntityOwnerCount,startedAnchorCount,
                  completedAnchorCount,appliedChunkCount,retainedTargetIndexEntries,retainedIdentityBytes,historyNeedsIdentityDedup);
        }finally{lock.unlock();}
    }
    static PlacementJournal openReadOnlyTailForTest(Path path,ReadOnlyMount mount)throws IOException{
        return new PlacementJournal(path,false,JournalShardedIndex.RecoveryBarrierObserver.NONE,false,null,false,Objects.requireNonNull(mount));
    }
    private void refuseMountedMutation()throws IOException{
        if(readOnlyMount!=null)throw new IOException("Read-only fixture mount cannot append or compact missing prefix history");
    }
    private void validateMountUnderLock()throws IOException{
        if(readOnlyMount==null)return;
        var m=readOnlyMount;var p=m.prefix();var id=m.base().trust().identity();
        if(!id.world().equals(m.world())||id.frames()!=p.sequence()||p.events()!=p.sequence()||p.sequence()<=0||
           m.tailFrames()<0||m.tailBytes()<0||m.tailBytes()>8L*1024L*1024L||channel.size()!=m.tailBytes()||
           !SealedRegionalWal.sha(path).equals(m.tailSha())||
           Files.exists(checkpointPath,LinkOption.NOFOLLOW_LINKS)||Files.exists(compactionMarkerPath,LinkOption.NOFOLLOW_LINKS))
            throw new IOException("Read-only mount authority or bounds mismatch");
        long count=0;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)))){
            for(SealedRegionalWal.Frame frame;(frame=SealedRegionalWal.next(in,p.sequence()+count+1,m.world()))!=null;)count++;
        }
        if(count!=m.tailFrames()||p.events()+count>5_000_000L)throw new IOException("Read-only mount tail sequence/count mismatch");
    }""")
a="""    private PlacementJournal(Path path,boolean groupedDerivedRecovery,
                     JournalShardedIndex.RecoveryBarrierObserver recoveryObserver, boolean blockOnly,
                     GenerationPolicyReceipt.Identity boundPolicy,boolean newWorldImmutable) throws IOException {"""
b="""    private PlacementJournal(Path path,boolean groupedDerivedRecovery,
                     JournalShardedIndex.RecoveryBarrierObserver recoveryObserver, boolean blockOnly,
                     GenerationPolicyReceipt.Identity boundPolicy,boolean newWorldImmutable) throws IOException {
        this(path,groupedDerivedRecovery,recoveryObserver,blockOnly,boundPolicy,newWorldImmutable,null);
    }
    private PlacementJournal(Path path,boolean groupedDerivedRecovery,
                     JournalShardedIndex.RecoveryBarrierObserver recoveryObserver, boolean blockOnly,
                     GenerationPolicyReceipt.Identity boundPolicy,boolean newWorldImmutable,ReadOnlyMount mount) throws IOException {
        this.readOnlyMount=mount;"""
s=once(s,a,b)
s=once(s,"            verifyPolicyReceipt();\n            // Recovery may replay","            verifyPolicyReceipt();\n            validateMountUnderLock();\n            // Recovery may replay")
s=once(s,"""            history = createHistorySpool();
            if (blockOnly) {""","""            history = createHistorySpool();
            if(readOnlyMount!=null){
                var p=readOnlyMount.prefix();
                placementStore.attachReadOnlyBaseForTest(readOnlyMount::get);
                placementCount=p.placements();retainedEntityOwnerCount=p.owners();startedAnchorCount=p.started();
                completedAnchorCount=p.completed();appliedChunkCount=p.applied();
                retainedTargetIndexEntries=p.targetEntries();retainedIdentityBytes=p.identityBytes();historyNeedsIdentityDedup=p.dedup();
                nextSequence=p.sequence()+1;checkpointWatermark=p.sequence();
                recover();
                if(nextSequence-1!=p.sequence()+readOnlyMount.tailFrames())throw new IOException("mounted native recovery watermark");
            } else if (blockOnly) {""")
s=once(s,"    private void requirePolicyWorld(String worldKey)throws IOException{\n        if(boundPolicy==null)return;","    private void requirePolicyWorld(String worldKey)throws IOException{\n        if(readOnlyMount!=null&&!readOnlyMount.world().equals(worldKey))throw new IOException(\"foreign world in mounted journal\");\n        if(boundPolicy==null)return;")
s=once(s,"            if (incompleteTail) {\n                recoveredTailBytes","            if (incompleteTail) {\n                if(readOnlyMount!=null)throw corruption(validEnd,\"mounted tail changed or torn\");\n                recoveredTailBytes")
for name in ["appendPlacement","appendAnchorStarted","appendChunkApplied","appendSettledGroupApplied","appendSettledEnvelopeApplied","appendAnchorCompleted","appendPlacementGroupForTest","checkpointSnapshot","writeCheckpoint","compact"]:
    pattern=r"(^    (?:public |private )?[^\n]*\b"+name+r"\([^)]*\)[^\n{]*\s*\{)"
    s,n=re.subn(pattern,r"\1\n        refuseMountedMutation();",s,count=1,flags=re.M)
    if n!=1:raise SystemExit("Mount guard method preimage "+name)
s=once(s,"    public List<JournalEvent> events() {","    public List<JournalEvent> events() {\n        if(readOnlyMount!=null)throw new IllegalStateException(\"Mounted prefix history is not materialized\");")
s=once(s,"return new JournalStats(channel.size(), history.eventCount(), placementCount, startedAnchorCount,","return new JournalStats(channel.size()+(readOnlyMount==null?0:readOnlyMount.base().trust().identity().walBytes()), history.eventCount()+(readOnlyMount==null?0:readOnlyMount.prefix().events()), placementCount, startedAnchorCount,")
f.write_text(s)
