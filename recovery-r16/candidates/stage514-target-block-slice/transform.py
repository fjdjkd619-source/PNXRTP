from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage514 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"journal/PlacementJournal.java";s=p.read_text()
a="    public List<PlacementRecord> placementsFor(ChunkPos target) {"
s=once(s,a,'''    private static final boolean TARGET_BLOCK_SLICE=Boolean.getBoolean("pnxterra.fixture.targetBlockSlice");
    private static final java.util.concurrent.atomic.AtomicLong TARGET_SLICE_N=new java.util.concurrent.atomic.AtomicLong(),TARGET_SLICE_REMOTE=new java.util.concurrent.atomic.AtomicLong(),TARGET_SLICE_SHADOW=new java.util.concurrent.atomic.AtomicLong();
    /** Internal finalization-only view: records may contain only this target's
     * writes, retaining exact stable key. Never returned to external WAL API
     * or used to append/reconstruct complete historical records. */
    public List<PlacementRecord> placementsForProjection(ChunkPos target){
        if(!TARGET_BLOCK_SLICE)return placementsFor(target);
        lock.lock();
        try{
            ensureOpen();
            var ids=readTargetPlacementIds(target);if(ids.isEmpty())return List.of();
            var result=new ArrayList<PlacementRecord>(ids.size());
            for(String id:ids){
                byte[] raw=readPlacementBytes(id);if(raw==null)continue; // original list contract
                boolean shadow=Boolean.getBoolean("pnxterra.fixture.targetBlockSliceShadow")&&raw.length<=65536&&TARGET_SLICE_SHADOW.get()<128;
                try(var reservation=spoolLocations()?JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(raw.length,shadow?3L:2L,shadow?128L*1024L:64L*1024L)):null){
                    if(spoolLocations())Objects.requireNonNull(reservation,"placement decode reservation");
                    var slice=raw.length>=8192?TargetBlockSlice.select(raw,target):null;
                    if(slice!=null){
                        var record=slice.record();
                        if(!record.key().stableId().equals(id))throw new IOException("Disk-backed placement index identity mismatch: "+id);
                        long n=TARGET_SLICE_N.incrementAndGet();
                        long remote=TARGET_SLICE_REMOTE.addAndGet(slice.totalWrites()-slice.localWrites());
                        if(shadow&&TARGET_SLICE_SHADOW.get()<128){
                            var event=decode(raw);
                            if(!(event instanceof JournalEvent.PlacementCommitted committed)||!record.equals(TargetBlockSlice.shadow(committed.record(),target)))throw new IOException("Target block slice shadow mismatch");
                            long sh=TARGET_SLICE_SHADOW.incrementAndGet();if(sh<=8||sh==128)System.out.printf("P121_TARGET_BLOCK_SLICE_SHADOW n=%d%n",sh);
                        }
                        if(n<=8||(n&255L)==0)System.out.printf("P121_TARGET_BLOCK_SLICE n=%d remoteWrites=%d total=%d local=%d%n",n,remote,slice.totalWrites(),slice.localWrites());
                        result.add(record);
                    }else{
                        JournalEvent event=decode(raw);
                        if(!(event instanceof JournalEvent.PlacementCommitted committed)||!committed.record().key().stableId().equals(id))throw new IOException("Disk-backed placement index identity mismatch: "+id);
                        result.add(committed.record());
                    }
                }
            }
            result.sort(Comparator.comparing(r->r.key().stableId()));return List.copyOf(result);
        }catch(IOException failure){throw new IllegalStateException("Placement journal is not readable",failure);}
        finally{lock.unlock();}
    }
'''+a)
p.write_text(s)
p=S/"finalize/ChunkFinalizationCoordinator.java";s=p.read_text()
a="journalRead(journal, () -> journal.placementsFor(target))"
assert s.count(a)==2
s=s.replace(a,"journalRead(journal, () -> journal.placementsForProjection(target))")
p.write_text(s)
