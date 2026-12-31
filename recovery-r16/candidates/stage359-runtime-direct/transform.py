from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage356 exact preimage mismatch: "+a[:140])
    return s.replace(a,b)
p=S/"journal"/"PlacementJournal.java";s=p.read_text()
s=once(s,"    private boolean nativeResourcesOpen=true;","    private boolean nativeResourcesOpen=true;\n    private boolean ownsCompositeSession;\n    private long runtimeRollBytes=8L*1024L*1024L;")
s=once(s,"    record CompositeMount(Path logicalWal,Path authority,IncrementalEpoch.Session session,CompositeEpoch.Roots roots){}","""    record CompositeMount(Path logicalWal,Path authority,IncrementalEpoch.Session session,CompositeEpoch.Roots roots){}
    /** Explicitly isolated runtime fixture, never selected for normal server boot.
     * No migration, deletion or adoption of a preexisting native WAL. */
    public static PlacementJournal openCompositeRuntimeFixture(Path logicalWal,GenerationPolicyReceipt.Identity policy,String world)throws IOException{
        Path root=Path.of(".").toRealPath(),marker=root.resolve(".pnxterra-local-protocol-fixture");
        if(!Boolean.getBoolean("pnxterra.fixture.compositeJournal")||!Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)||Files.size(marker)>4096||
           !Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\\n"+root+"\\n"))
            throw new IOException("Composite runtime requires explicit local fixture authority");
        logicalWal=logicalWal.toAbsolutePath().normalize();
        GenerationPolicyReceipt.verifyBound(logicalWal,policy);
        if(!SealedRegionalWal.hex(SealedRegionalWal.digest().digest(world.getBytes(StandardCharsets.UTF_8))).equals(policy.worldKeySha256())||
           (Files.exists(logicalWal,LinkOption.NOFOLLOW_LINKS)&&Files.size(logicalWal)!=0)||
           Files.exists(Path.of(logicalWal+".checkpoint"),LinkOption.NOFOLLOW_LINKS)||Files.exists(Path.of(logicalWal+".compact"),LinkOption.NOFOLLOW_LINKS))
            throw new IOException("Composite runtime refuses legacy or mismatched world");
        long limit=Long.getLong("pnxterra.fixture.rollBytes",8L*1024L*1024L);
        if(limit<1L*1024L*1024L||limit>8L*1024L*1024L)throw new IOException("Composite fixture roll threshold out of range");
        Path authority=Path.of(logicalWal+".epochs");String receipt=SealedRegionalWal.sha(Path.of(logicalWal+".generation-policy"));
        JournalCommittedDiskUsage.registerRoot(logicalWal.getParent());JournalCommittedDiskUsage.reconcileRoot();
        if(!Files.exists(authority,LinkOption.NOFOLLOW_LINKS)){
            try(var admission=JournalMaintenanceGate.acquire(logicalWal);var scope=EpochPublicationBudget.activate()){
                Objects.requireNonNull(admission);Objects.requireNonNull(scope);
                if(!Files.exists(logicalWal,LinkOption.NOFOLLOW_LINKS)){
                    Files.createFile(logicalWal);try(var f=FileChannel.open(logicalWal,WRITE,LinkOption.NOFOLLOW_LINKS)){f.force(true);}
                    SealedRegionalWal.forceDirectory(logicalWal.getParent());
                }
                CompositeEpoch.initializeFresh(authority,world,receipt);
            }
        }
        if(!Files.isRegularFile(logicalWal,LinkOption.NOFOLLOW_LINKS)||Files.size(logicalWal)!=0)
            throw new IOException("Composite logical sentinel absent or modified");
        var session=new IncrementalEpoch.Session(authority,world,receipt,true);
        try{
            long begin=System.nanoTime();
            var journal=openCompositeBoundTailForFixture(logicalWal,authority,session,policy);
            journal.runtimeRollBytes=limit;journal.ownsCompositeSession=true;
            System.out.printf(Locale.ROOT,"COMPOSITE_RUNTIME_OPEN epoch=%d sealed=%d total=%d mountMs=%.3f%n",session.epoch(),session.current().sealedFrames(),journal.nextSequence-1,(System.nanoTime()-begin)/1e6);
            return journal;
        }catch(IOException|RuntimeException|Error failure){try{session.close();}catch(IOException e){failure.addSuppressed(e);}throw failure;}
    }""")
s=once(s,"p.projection()==null||p.projection().nativeState()==null||p.sealedFrames()==0)","p.projection()==null||p.projection().nativeState()==null||(p.sealedFrames()==0&&(p.epoch()!=0||p.projection().nativeState().sequence()!=0)))")
s=once(s,"               channel.size()>8L*1024L*1024L||!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||","               channel.size()>IncrementalEpoch.MAX_TAIL||!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||")
s=once(s,"additionalBytes>8L*1024L*1024L-channel.size()","additionalBytes>(readOnlyMount.composite()==null?8L*1024L*1024L:IncrementalEpoch.MAX_TAIL)-channel.size()")
s=once(s,"        try(var maintenance=JournalMaintenanceGate.acquire(maintenancePath)){\n            lock.lock();","""        boolean alreadyLocked=lock.isHeldByCurrentThread();
        JournalMaintenanceGate.Lease admitted=alreadyLocked?JournalMaintenanceGate.tryAcquire(maintenancePath):JournalMaintenanceGate.acquire(maintenancePath);
        if(admitted==null)return; // bounded append checks still fail closed at the hard limit
        try(var maintenance=admitted){
            lock.lock();""")
s=once(s,"                var c=readOnlyMount.composite();var state=mountedStateForRolloverFixture();Path overlay=mountedOverlayForFixture();","                long start=System.nanoTime(),oldBytes=channel.size();\n                var c=readOnlyMount.composite();var state=mountedStateForRolloverFixture();Path overlay=mountedOverlayForFixture();")
s=once(s,"                try(var scope=maintenance.borrowForRecovery()){\n                    Objects.requireNonNull(scope);","                try(var scope=maintenance.borrowForRecovery();var publication=EpochPublicationBudget.activate()){\n                    Objects.requireNonNull(scope);Objects.requireNonNull(publication);")
s=once(s,"                        nativeResourcesOpen=true;poisoned=false;","                        nativeResourcesOpen=true;poisoned=false;\n                        System.out.printf(Locale.ROOT,\"COMPOSITE_RUNTIME_ROLL epoch=%d sealed=%d tailBytes=%d ms=%.3f%n\",next.epoch(),next.sealedFrames(),oldBytes,(System.nanoTime()-start)/1e6);")
s=once(s,"        // Check the actual spool bound before any WAL append or expensive maintenance.","""        if(ownsCompositeSession&&writableMountedTail()&&
           (channel.size()>=runtimeRollBytes||nextSequence-1L-checkpointWatermark>=COMPACTION_EVENT_INTERVAL-512)){
            try{rolloverCompositeInPlaceForFixture();}
            catch(JournalCapacityException denied){if(poisoned)throw denied;}
        }
        // Check the actual spool bound before any WAL append or expensive maintenance.""")
s=once(s,"            // Fixture-only crash boundary, never in a production jar.\n            if(writableMountedTail()&&Boolean.getBoolean(\"pnxterra.fixture.haltAfterTailForce\"))Runtime.getRuntime().halt(97);\n","")
s=once(s,"    @Override public void close() throws IOException {\n        lock.lock();","""    @Override public void close() throws IOException {
        if(!ownsCompositeSession){closeNative();return;}
        var session=readOnlyMount.composite().session();
        // Runtime is drained before this close. A failed seal leaves CURRENT
        // authoritative and the original tail recoverable; always close both leases.
        try{
            closeResources(()->{if(!closed&&!poisoned&&nativeResourcesOpen&&channel.size()>0)rolloverCompositeInPlaceForFixture();},
                this::closeNative,()->{System.out.printf(Locale.ROOT,"COMPOSITE_DIRECT_LOOKUP reads=%d segmentVerifications=%d%n",session.directReads(),session.segmentVerifications());session.close();});
        }finally{ownsCompositeSession=false;}
    }
    private void closeNative()throws IOException{
        lock.lock();""")
p.write_text(s)
p=S/"runtime"/"PnxGenerationJournalRuntime.java";s=p.read_text()
s=once(s,"PlacementJournal journal=identity==null?new PlacementJournal(wal):newWorldImmutable?PlacementJournal.openNewWorldImmutableBound(wal,identity):PlacementJournal.openPolicyBound(wal,identity);","""PlacementJournal journal=identity==null?new PlacementJournal(wal):newWorldImmutable?
                (Boolean.getBoolean("pnxterra.fixture.compositeJournal")?PlacementJournal.openCompositeRuntimeFixture(wal,identity,worldKey):PlacementJournal.openNewWorldImmutableBound(wal,identity)):PlacementJournal.openPolicyBound(wal,identity);""")
p.write_text(s)
