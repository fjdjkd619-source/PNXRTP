from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage353 exact preimage mismatch: "+a[:140])
    return s.replace(a,b)
f=S/"PlacementJournal.java";s=f.read_text()
s=once(s,"String world,String tailSha,long tailFrames,long tailBytes,boolean writable,DurablePlacementLocator.Reader stablePlacements){","""String world,String tailSha,long tailFrames,long tailBytes,boolean writable,DurablePlacementLocator.Reader stablePlacements,CompositeMount composite){
        ReadOnlyMount(Path catalog,NativeShardCatalog.Open base,PrefixState prefix,String world,String tailSha,long tailFrames,long tailBytes,boolean writable,DurablePlacementLocator.Reader stablePlacements){
            this(catalog,base,prefix,world,tailSha,tailFrames,tailBytes,writable,stablePlacements,null);
        }
        long historicalBytes(){return composite==null?base.trust().identity().walBytes():composite.session().current().sealedBytes();}
        long historicalIndexBytes(){return composite==null?base.trust().shardBytes():Math.addExact(composite.roots().metadata().trust().bytes(),composite.roots().locator().trust().bytes());}""")
s=once(s,"        byte[] get(String family,String key)throws IOException{\n            if(stablePlacements!=null&&family.equals(\"placements\")){","""        byte[] get(String family,String key)throws IOException{
            if(composite!=null){
                try(var lease=JournalHeapBudget.reserve(192L*1024L*1024L)){
                    Objects.requireNonNull(lease);
                    if(family.equals("placements"))return CompositeEpoch.readStablePayload(composite.authority(),composite.session(),composite.roots(),key);
                    return CowNativeIndex.get(composite.authority().resolve("metadata"),composite.roots().metadata(),family,key);
                }
            }
            if(stablePlacements!=null&&family.equals("placements")){""")
s=once(s,"    private boolean writableMountedTail(){","""    record CompositeMount(Path logicalWal,Path authority,IncrementalEpoch.Session session,CompositeEpoch.Roots roots){}
    static PlacementJournal openCompositeBoundTailForFixture(Path logicalWal,Path authority,IncrementalEpoch.Session session,GenerationPolicyReceipt.Identity policy)throws IOException{
        logicalWal=logicalWal.toAbsolutePath().normalize();authority=authority.toAbsolutePath().normalize();
        GenerationPolicyReceipt.verifyBound(logicalWal,policy);
        var p=session.current();Path actual=session.activePath().toAbsolutePath().normalize();
        if(!session.nativeLeaseValid()||!actual.getParent().equals(authority)||!authority.startsWith(logicalWal.getParent())||
            !SealedRegionalWal.sha(Path.of(logicalWal+".generation-policy")).equals(p.receipt())||
            p.projection()==null||p.projection().nativeState()==null||p.sealedFrames()==0)throw new IOException("Invalid composite native lifecycle authority");
        var state=p.projection().nativeState();
        var prefix=new PrefixState(state.sequence(),state.events(),state.placements(),state.owners(),state.started(),state.completed(),state.applied(),state.targetEntries(),state.identityBytes(),state.dedup());
        var roots=CompositeEpoch.open(authority,p);
        var composite=new CompositeMount(logicalWal,authority,session,roots);
        return new PlacementJournal(actual,false,JournalShardedIndex.RecoveryBarrierObserver.NONE,false,policy,true,new ReadOnlyMount(authority,null,prefix,p.world(),null,-1,-1,true,null,composite));
    }
    IncrementalEpoch.NativeState mountedStateForRolloverFixture()throws IOException{
        lock.lock();try{
            ensureOpen();if(readOnlyMount==null||readOnlyMount.composite()==null||!readOnlyMount.composite().session().nativeLeaseValid())
                throw new IOException("Exact native mount authority required");
            long events=Math.addExact(readOnlyMount.prefix().events(),history.eventCount());
            if(events!=nextSequence-1L)throw new IOException("Combined history sequence mismatch");
            return new IncrementalEpoch.NativeState(nextSequence-1,events,placementCount,retainedEntityOwnerCount,startedAnchorCount,
                completedAnchorCount,appliedChunkCount,retainedTargetIndexEntries,retainedIdentityBytes,historyNeedsIdentityDedup);
        }finally{lock.unlock();}
    }
    Path mountedOverlayForFixture()throws IOException{
        lock.lock();try{ensureOpen();if(readOnlyMount==null||readOnlyMount.composite()==null)throw new IOException("No composite overlay");
            Path ready=indexDirectory.resolve(".ready");return Files.isDirectory(ready,LinkOption.NOFOLLOW_LINKS)?ready:indexDirectory;
        }finally{lock.unlock();}
    }
    private Path logicalWalForReceiptAndInventory(){return readOnlyMount==null||readOnlyMount.composite()==null?path:readOnlyMount.composite().logicalWal();}
    private boolean writableMountedTail(){""")
s=once(s,"        var m=readOnlyMount;var p=m.prefix();var id=m.base().trust().identity();","""        var m=readOnlyMount;var p=m.prefix();
        if(m.composite()!=null){
            var c=m.composite();var epoch=c.session().current();
            if(!c.session().nativeLeaseValid()||!c.session().activePath().toAbsolutePath().normalize().equals(path.toAbsolutePath().normalize())||
               p.sequence()!=epoch.sealedFrames()||p.events()!=p.sequence()||!epoch.world().equals(m.world())||
               channel.size()>8L*1024L*1024L||!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||
               Files.exists(checkpointPath,LinkOption.NOFOLLOW_LINKS)||Files.exists(compactionMarkerPath,LinkOption.NOFOLLOW_LINKS))
                throw new IOException("Composite mount lifecycle or native tail bounds mismatch");
            return;
        }
        var id=m.base().trust().identity();""")
s=once(s,"        JournalCommittedDiskUsage.registerRoot(parent);","        JournalCommittedDiskUsage.registerRoot(logicalWalForReceiptAndInventory().toAbsolutePath().normalize().getParent());")
s=once(s,"if(boundPolicy==null)GenerationPolicyReceipt.requireLegacyUnbound(path);\n        else GenerationPolicyReceipt.verifyBound(path,boundPolicy);","if(boundPolicy==null)GenerationPolicyReceipt.requireLegacyUnbound(path);\n        else GenerationPolicyReceipt.verifyBound(logicalWalForReceiptAndInventory(),boundPolicy);")
s=once(s,"placementStore.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.base().trust().shardBytes());","placementStore.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.historicalIndexBytes());")
s=once(s,"JournalCommittedDiskUsage.reconcile(path, checkpointPath, compactionMarkerPath,","JournalCommittedDiskUsage.reconcile(logicalWalForReceiptAndInventory(), checkpointPath, compactionMarkerPath,")
s=once(s,"readOnlyMount.base().trust().identity().walBytes()), history.eventCount()","readOnlyMount.historicalBytes()), history.eventCount()")
f.write_text(s)
