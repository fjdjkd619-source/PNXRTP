from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage414 preimage "+a[:140]+" count="+str(s.count(a)))
    return s.replace(a,b)
p=S/"PlacementJournal.java";s=p.read_text()
a="    private String placementDigestForUnsafe(ChunkPos target) throws IOException {"
s=once(s,a,'''    private int fixtureRawDigestShadows;
    private String placementDigestForUnsafe(ChunkPos target) throws IOException {
        if(!Boolean.getBoolean("pnxterra.fixture.rawTargetDigest"))return placementDigestDecodedForUnsafe(target);
        String digest=PlacementDigest.computeStreamingRaw(target,targetIndex.count(target),consumer->
            targetIndex.forEach(target,id->{
                byte[] raw=readPlacementBytes(id);
                if(raw==null)throw new IOException("Target placement index references a missing placement: "+id);
                try(var lease=JournalHeapBudget.reserve(JournalHeapBudget.estimateWeight(raw.length,2L,64L*1024L))){
                    Objects.requireNonNull(lease);consumer.accept(id,raw);
                }
            }));
        if(Boolean.getBoolean("pnxterra.fixture.rawTargetDigestShadow")&&fixtureRawDigestShadows<128){
            if(!digest.equals(placementDigestDecodedForUnsafe(target)))throw new IOException("Raw target digest differs from native decoded stream");
            System.out.println("P121_RAW_TARGET_DIGEST_SHADOW n="+(++fixtureRawDigestShadows));
        }
        return digest;
    }
    private String placementDigestDecodedForUnsafe(ChunkPos target) throws IOException {''')
a="    static JournalEvent decode(byte[] payload) throws IOException {"
s=once(s,a,'''    record CurrentPlacementHeader(long sequence,PlacementKey key,int writesOffset){}
    /** Exact key and write-count offset; only for v4 placement frames after
     * native frame/segment authentication or as part of the raw full parser. */
    static CurrentPlacementHeader currentPlacementHeader(byte[] raw)throws IOException{
        try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
            if(in.readUnsignedByte()!=4||in.readUnsignedByte()!=PLACEMENT)throw new IOException("Not current placement");
            long sequence=in.readLong();if(sequence<=0)throw new IOException("Invalid placement sequence");
            String world=readWorldKey(in);
            PlacementKey key=new PlacementKey(world,in.readLong(),new ChunkPos(in.readInt(),in.readInt()),readString(in),readString(in),
                    in.readInt(),in.readInt(),in.readInt(),in.readInt(),in.readLong());
            return new CurrentPlacementHeader(sequence,key,raw.length-in.available());
        }catch(IllegalArgumentException invalid){throw new IOException("Invalid current placement key",invalid);}
    }
'''+a)
p.write_text(s)
p=S/"PlacementDigest.java";s=p.read_text()
a="    private static boolean affectsTarget(PlacementRecord record, ChunkPos target) {"
s=once(s,a,'''    private static final java.util.concurrent.atomic.AtomicLong RAW_CALLS=new java.util.concurrent.atomic.AtomicLong(),
        RAW_BLOCKS=new java.util.concurrent.atomic.AtomicLong(),RAW_COMPLEX=new java.util.concurrent.atomic.AtomicLong(),
        RAW_WRITES=new java.util.concurrent.atomic.AtomicLong();
    @FunctionalInterface interface RawSource{void forEach(RawConsumer consumer)throws IOException;}
    @FunctionalInterface interface RawConsumer{void accept(String expectedId,byte[] raw)throws IOException;}
    static String computeStreamingRaw(ChunkPos target,int expectedRecords,RawSource source)throws IOException{
        if(expectedRecords<0)throw new IOException("Negative raw record count");
        final MessageDigest digest;
        try{digest=MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new IOException(e);}
        try(var out=new DataOutputStream(new DigestOutputStream(OutputStream.nullOutputStream(),digest))){
            out.writeInt(3);out.writeInt(target.x());out.writeInt(target.z());out.writeInt(expectedRecords);
            String[] previous={null};int[] written={0};long[] stats={0,0,0};
            source.forEach((id,raw)->{
                if(previous[0]!=null&&previous[0].compareTo(id)>=0)throw new IOException("Raw target index records not unique ordered identities");
                int selected=-1;
                if(raw.length>=10&&raw[0]==4&&raw[1]==1){
                    var header=PlacementJournal.currentPlacementHeader(raw);
                    if(!header.key().stableId().equals(id))throw new IOException("Raw placement stable ID mismatch");
                    selected=RawBlockOnlyDigest.tryWrite(out,raw,header,target);
                }
                if(selected<0){
                    var event=PlacementJournal.decode(raw);
                    if(!(event instanceof JournalEvent.PlacementCommitted p)||!p.record().key().stableId().equals(id)||!affectsTarget(p.record(),target))
                        throw new IOException("Decoded raw fallback identity/target mismatch");
                    writeRecord(out,p.record(),target);stats[1]++;
                }else{stats[0]++;stats[2]+=selected;}
                previous[0]=id;written[0]++;
            });
            if(written[0]!=expectedRecords)throw new IOException("Raw target record count mismatch");
            long count=RAW_CALLS.incrementAndGet(),blocks=RAW_BLOCKS.addAndGet(stats[0]),complex=RAW_COMPLEX.addAndGet(stats[1]),writes=RAW_WRITES.addAndGet(stats[2]);
            if(count<=8||(count&63)==0)System.out.printf("P121_RAW_TARGET_DIGEST calls=%d blockOnly=%d complex=%d writes=%d%n",count,blocks,complex,writes);
        }
        return HexFormat.of().formatHex(digest.digest());
    }
'''+a)
a="    public static String compute(Collection<PlacementRecord> records, ChunkPos target) {"
s=once(s,a,a+'''
        if(Boolean.getBoolean("pnxterra.fixture.rawTargetDigest")){
            // Preserve the existing canonical dedup, target fan-out validation and order,
            // but avoid materializing the full digest input in a growing byte array.
            var ordered=PlacementProjection.orderedRecords(records).stream().filter(r->r.targetChunks().contains(target)).toList();
            try{return computeStreaming(target,ordered.size(),consumer->{for(var record:ordered)consumer.accept(record);});}
            catch(IOException failure){throw new IllegalStateException("Streaming in-memory digest failed",failure);}
        }
''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage397-compact-locator-capacity/CompositeEpoch.java");s=p.read_text()
a='''   var event=PlacementJournal.decode(Arrays.copyOfRange(raw,8,raw.length-4));req(event instanceof JournalEvent.PlacementCommitted,"selected native placement");
   var p=(JournalEvent.PlacementCommitted)event;req(p.record().key().stableId().equals(id)&&p.sequence()==l.sequence(),"stable ID/sequence mismatch");return Arrays.copyOfRange(raw,8,raw.length-4);'''
s=once(s,a,'''   byte[] payload=Arrays.copyOfRange(raw,8,raw.length-4);
   // readVerifiedFrame already fully decoded, checked world, CRC, sequence and
   // exact region routing, and semantic SHA above binds every encoded field.
   // Avoid its second full object graph only for the identity lookup.
   if(Boolean.getBoolean("pnxterra.fixture.rawTargetDigest")){
    var header=PlacementJournal.currentPlacementHeader(payload);req(header.key().stableId().equals(id)&&header.sequence()==l.sequence(),"stable ID/sequence mismatch");
   }else{
    var event=PlacementJournal.decode(payload);req(event instanceof JournalEvent.PlacementCommitted,"selected native placement");
    var p=(JournalEvent.PlacementCommitted)event;req(p.record().key().stableId().equals(id)&&p.sequence()==l.sequence(),"stable ID/sequence mismatch");
   }
   return payload;''')
p.write_text(s)
p=S.parent/"finalize"/"ChunkFinalizationCoordinator.java";s=p.read_text()
a="        String currentDigest = journalOperation(journal, () -> journal.placementDigestFor(prepared.target));"
s=once(s,a,'''        long timingBegin=System.nanoTime();
        String currentDigest = journalOperation(journal, () -> journal.placementDigestFor(prepared.target));
        long timingPreEnd=System.nanoTime();''')
a="            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));"
s=once(s,a,'''            long timingNativeEnd=System.nanoTime();
            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));
            if(Boolean.getBoolean("pnxterra.fixture.persistTiming")){
                long n=PERSIST_TIMING_COUNT.incrementAndGet();if(n<=16||(n&31)==0)System.out.printf(java.util.Locale.ROOT,"P121_PERSIST_DIGEST n=%d preMs=%.3f nativeMs=%.3f ackMs=%.3f%n",n,(timingPreEnd-timingBegin)/1e6,(timingNativeEnd-timingPreEnd)/1e6,(System.nanoTime()-timingNativeEnd)/1e6);
            }''')
a="    private final String worldKey;\n    private final PlacementJournal journal;"
s=once(s,a,"    private static final java.util.concurrent.atomic.AtomicLong PERSIST_TIMING_COUNT=new java.util.concurrent.atomic.AtomicLong();\n"+a)
p.write_text(s)

p=S.parent/"scheduler"/"CrossChunkDependencyScheduler.java";s=p.read_text()
a="                ensureOpen();\n                boolean accepted = requester.request(anchor);"
assert s.count(a)==2
s=s.replace(a,"                ensureRequestOpen();\n                boolean accepted = requester.request(anchor);")
a="    private void ensureOpen() {"
s=once(s,a,'''    private void ensureRequestOpen(){
        ensureHealthy();
        if(closed)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Cross-chunk dependency request cancelled during scheduler close");
    }
'''+a)
p.write_text(s)
p=S.parent/"runtime"/"PnxGenerationJournalRuntime.java";s=p.read_text()
s=once(s,"    private boolean requestAnchor(ChunkPos anchor){\n        ensureOpen();","""    private boolean requestAnchor(ChunkPos anchor){
        scheduler.ensureHealthy();
        if(shutdownStarted||state!=State.OPEN)throw new org.powernukkitx.level.generator.ControlledGenerationShutdownException("Source request cancelled during level close");""")
p.write_text(s)
