from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage354 exact preimage mismatch: "+a[:120])
 s=s.replace(a,b)
for field in ["Path path","Path checkpointPath","Path compactionMarkerPath","Path scratchDirectory","Path indexDirectory","FileChannel channel","FileLock processLock","ReadOnlyMount readOnlyMount"]:
 once("    private final "+field+";","    private "+field+";")
once("    private boolean closed;","    private boolean closed;\n    private boolean nativeResourcesOpen=true;")
once("    private Path logicalWalForReceiptAndInventory(){","""    /** Explicit fixture-only same-instance rollover. Production orchestration,
     * automatic byte threshold and background budget admission are not selected.
     * Keep the logical epoch lock while active native file/scratch handles move. */
    void rolloverCompositeInPlaceForFixture()throws IOException{
        Path maintenancePath=logicalWalForReceiptAndInventory();
        try(var maintenance=JournalMaintenanceGate.acquire(maintenancePath)){
            lock.lock();
            try{
                ensureOpen();if(readOnlyMount==null||readOnlyMount.composite()==null||!readOnlyMount.composite().session().nativeLeaseValid()||channel.size()==0)
                    throw new IOException("No active native composite rollover authority");
                var c=readOnlyMount.composite();var state=mountedStateForRolloverFixture();Path overlay=mountedOverlayForFixture();
                poisoned=true;nativeResourcesOpen=false;
                // Existing full native history spool is derived only. Preserve
                // authoritative active WAL and all native index rows for COW.
                try{closeResources(()->channel.force(true),history::close,placementStore::close,processLock::release,channel::close);}
                finally{JournalCommittedDiskUsage.unregisterActiveScratch(scratchDirectory);}
                JournalCommittedDiskUsage.reconcileRoot();
                try(var scope=maintenance.borrowForRecovery()){
                    Objects.requireNonNull(scope);
                    c.session().refreshNativeAfterClose();
                    if(c.session().last()!=state.sequence())throw new IOException("Native rollover watermark changed");
                    c.session().advanceNative(IncrementalEpoch.NONE,(previous,segment,sha)->CompositeEpoch.prepare(c.authority(),previous,segment,sha,overlay,state));
                    var next=c.session().current();
                    if(next.sealedFrames()!=state.sequence()||!state.equals(next.projection().nativeState()))throw new IOException("Native rollover selected state mismatch");
                    var roots=CompositeEpoch.open(c.authority(),next);
                    var prefix=new PrefixState(state.sequence(),state.events(),state.placements(),state.owners(),state.started(),state.completed(),state.applied(),state.targetEntries(),state.identityBytes(),state.dedup());
                    readOnlyMount=new ReadOnlyMount(c.authority(),null,prefix,next.world(),null,-1,-1,true,null,new CompositeMount(c.logicalWal(),c.authority(),c.session(),roots));
                    path=c.session().activePath().toAbsolutePath().normalize();
                    checkpointPath=path.resolveSibling(path.getFileName()+".checkpoint");
                    compactionMarkerPath=path.resolveSibling(path.getFileName()+".compact");
                    scratchDirectory=path.resolveSibling(path.getFileName()+".scratch");
                    indexDirectory=path.resolveSibling(path.getFileName()+".indexes");
                    FileChannel nc=null;FileLock nl=null;JournalShardedIndex ns=null;JournalEventSpool nh=null;
                    try{
                        verifyPolicyReceipt();
                        nc=FileChannel.open(path,READ,WRITE,LinkOption.NOFOLLOW_LINKS);nl=nc.tryLock();
                        if(nl==null||nc.size()!=0||Files.exists(checkpointPath,LinkOption.NOFOLLOW_LINKS)||Files.exists(compactionMarkerPath,LinkOption.NOFOLLOW_LINKS))
                            throw new IOException("Next active native tail is not a fresh owned file");
                        clearScratchDirectory(scratchDirectory);clearDerivedIndexDirectory(indexDirectory);
                        JournalCommittedDiskUsage.registerActiveScratch(scratchDirectory);
                        JournalCommittedDiskUsage.reconcileRoot();
                        ns=JournalShardedIndex.openRebuildableWalLive(indexDirectory,nl);
                        ns.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.historicalIndexBytes());
                        nh=createHistorySpool();
                        channel=nc;processLock=nl;placementStore=ns;history=nh;targetIndex=new JournalTargetIndex(ns);
                        checkpointWatermark=state.sequence();if(nextSequence!=state.sequence()+1)throw new IOException("Native rollover sequence mismatch");
                        nativeResourcesOpen=true;poisoned=false;
                    }catch(IOException|RuntimeException|Error failure){
                        cleanupFailedOpen(failure,nh,ns,nl,nc);JournalCommittedDiskUsage.unregisterActiveScratch(scratchDirectory);throw failure;
                    }
                }
            }finally{lock.unlock();}
        }
    }
    private Path logicalWalForReceiptAndInventory(){""")
once("            if (closed) return;\n            closed = true;\n            closeResources(","            if (closed) return;\n            closed = true;\n            if(!nativeResourcesOpen)return;nativeResourcesOpen=false;\n            closeResources(")
p.write_text(s)
