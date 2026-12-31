from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
a='''    @Override public void close() throws IOException {
        if(!ownsCompositeSession){closeNative();return;}'''
b='''    /** Fixture-only actual dual-player shutdown witness. Resource pressure is
     * introduced only after native runtime has drained, through the normal
     * independent heap admission, and is retained through close. */
    private JournalHeapBudget.Lease forceFinalSealPressureFixture()throws IOException{
        if(!Boolean.getBoolean("pnxterra.fixture.forceFinalSealPressure")||closed||poisoned
           ||!nativeResourcesOpen)return null;
        try{
        if(channel.size()==0)return null;
        Path root=Path.of(".").toRealPath(),marker=root.resolve(".pnxterra-local-protocol-fixture");
        if(!Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)||Files.size(marker)>=4096
           ||!Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))return null;
        // A low pre-GC observation alone doesn't force pressure: maintenance
        // may reclaim the heap. Charge an independent reservation against the
        // absolute post-GC maximum, so even zero used heap cannot grant the
        // seal while this lease is held. Test fixture only, same heap cap.
        long maximum=java.lang.management.ManagementFactory.getMemoryMXBean().getHeapMemoryUsage().getMax();
        if(maximum<=0||maximum>2560L*1024*1024
           ||System.getProperty("pnxterra.journal.heap.nonJournalFloorBytes")!=null)return null;
        long upper=Math.max(0,maximum-Math.max(256L*1024*1024,maximum/3));
        long extra=upper-900L*1024*1024;
        if(extra<=0)return null;
        System.gc();
        try{Thread.sleep(100);}catch(InterruptedException interrupted){Thread.currentThread().interrupt();return null;}
        JournalHeapBudget.Lease competing;
        try{competing=JournalHeapBudget.tryRetainThinEnvelope(extra);}
        catch(JournalHeapBudget.HeapAdmissionDeniedException denied){return null;}
        boolean keep=false;try{
            long actual=JournalHeapBudget.availableBytesForTest();
            if(actual>=1060L*1024*1024-80L*1024*1024)return null;
            System.out.printf("P121_ACTUAL_FORCED_CLOSE_PRESSURE retained=%d available=%d tail=%d seq=%d%n",extra,actual,channel.size(),nextSequence-1);
            keep=true;return competing;
        }finally{if(!keep)competing.close();}
        }catch(IOException unavailable){System.out.println("P121_ACTUAL_FORCED_CLOSE_SKIPPED");return null;}
    }
    @Override public void close() throws IOException {
        if(!ownsCompositeSession){closeNative();return;}'''
assert s.count(a)==1;s=s.replace(a,b)
a='''        // authoritative and the original tail recoverable; always close both leases.
        try{
            closeResources(()->{'''
b='''        // authoritative and the original tail recoverable; always close both leases.
        try(var forcedClosePressure=forceFinalSealPressureFixture()){
            closeResources(()->{'''
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
