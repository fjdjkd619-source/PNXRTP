from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage592 exact preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalHeapBudget.java";s=p.read_text()
s=once(s,"    static Lease tryRetainThinEnvelope(long bytes)throws IOException{","    static boolean outsideRecoveryScope(){return RECOVERY_SCOPE.get()==null;}\n    static Lease tryRetainThinEnvelope(long bytes)throws IOException{")
p.write_text(s)
p=S/"JournalShardedIndex.java";s=p.read_text()
s=once(s,"    private boolean thinMemory;",r'''    private boolean thinMemory;
    private static final boolean EMPTY_TAIL_RETRY=Boolean.getBoolean("pnxterra.fixture.emptyTailReadmission");
    private boolean typedEmptyAdmissionRefused,emptyTailRetried;
    /** Exactly one retry only on a truly empty, exclusive WAL-derived active
     * index, outside the prior recovery scope. No conversion of live rows. */
    boolean retryEmptyTailAdmission()throws IOException{
        if(!EMPTY_TAIL_RETRY)return false;
        lock.lock();try{
            ensureOpen();
            if(!typedEmptyAdmissionRefused||emptyTailRetried||thinMemory||thinLease!=null||!JournalHeapBudget.outsideRecoveryScope())return false;
            emptyTailRetried=true;
            if(totalBytes!=0||mountedBase==null||!rebuildableWalLive||unpublishedRecovery)return false;
            if(!CowNativeIndex.files(root).isEmpty())throw new IOException("Empty tail re-admission found unexpected native rows");
            enableThinPlacementFixture();
            System.out.println("P121_EMPTY_TAIL_READMISSION admitted="+thinMemory+" exactEmpty=true");
            return thinMemory;
        }finally{lock.unlock();}
    }
''')
s=once(s,'catch(IOException insufficient){System.out.println("P121_THIN_MEMORY_REFUSED "+insufficient.getMessage());return;}','catch(IOException insufficient){typedEmptyAdmissionRefused=insufficient instanceof JournalHeapBudget.HeapAdmissionDeniedException;System.out.println("P121_THIN_MEMORY_REFUSED "+insufficient.getMessage());return;}')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,"        // Check the actual spool bound before any WAL append or expensive maintenance.",r'''        // Initial/rolled recovery can legitimately deny the optional tail
        // envelope while its independent recovery admission is still held.
        // Recheck once after it has exited, before the first authoritative append.
        if(ownsCompositeSession&&writableMountedTail()&&channel.size()==0&&nextSequence-1L==checkpointWatermark)
            placementStore.retryEmptyTailAdmission();
        // Check the actual spool bound before any WAL append or expensive maintenance.''')
p.write_text(s)
