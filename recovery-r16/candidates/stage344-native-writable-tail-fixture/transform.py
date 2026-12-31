from pathlib import Path
import re
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage344 exact preimage mismatch: "+a[:150])
    return s.replace(a,b)
f=S/"JournalShardedIndex.java";s=f.read_text()
s=once(s,"    private MountedBase mountedBase;","    private MountedBase mountedBase;\n    private long mountedBaseBytes;")
s=once(s,"    void attachReadOnlyBaseForTest(MountedBase base)throws IOException{","    void attachReadOnlyBaseForTest(MountedBase base,long baseBytes)throws IOException{")
s=once(s,"            mountedBase=Objects.requireNonNull(base);","            if(baseBytes<0||baseBytes>MAX_TOTAL_BYTES)throw new IOException(\"Mounted base quota\");\n            mountedBaseBytes=baseBytes;mountedBase=Objects.requireNonNull(base);")
s=once(s,"newSize > MAX_TOTAL_BYTES - projectedTotal","newSize > MAX_TOTAL_BYTES - mountedBaseBytes - projectedTotal")
s=once(s,"newSize > MAX_TOTAL_BYTES - totalBytes","newSize > MAX_TOTAL_BYTES - mountedBaseBytes - totalBytes")
f.write_text(s)
f=S/"PlacementJournal.java";s=f.read_text()
s=once(s,"String world,String tailSha,long tailFrames,long tailBytes){","""String world,String tailSha,long tailFrames,long tailBytes,boolean writable){
        ReadOnlyMount(Path catalog,NativeShardCatalog.Open base,PrefixState prefix,String world,String tailSha,long tailFrames,long tailBytes){
            this(catalog,base,prefix,world,tailSha,tailFrames,tailBytes,false);
        }""")
s=once(s,"    private void refuseMountedMutation()throws IOException{","""    private boolean writableMountedTail(){return readOnlyMount!=null&&readOnlyMount.writable();}
    private void allowMountedAppend()throws IOException{
        if(readOnlyMount!=null&&!writableMountedTail())refuseMountedMutation();
    }
    private void checkMountedAppendBounds(long additionalBytes,long additionalFrames)throws IOException{
        if(!writableMountedTail())return;
        if(additionalBytes<0||additionalFrames<1||additionalBytes>8L*1024L*1024L-channel.size()||
           additionalFrames>5_000_000L-(nextSequence-1)||
           additionalFrames>COMPACTION_EVENT_INTERVAL-(nextSequence-1-checkpointWatermark))
            throw new IOException("Writable fixture tail requires an independently verified new sealed epoch before append");
    }
    private void refuseMountedMutation()throws IOException{""")
s=once(s,"           m.tailFrames()<0||m.tailBytes()<0||m.tailBytes()>8L*1024L*1024L||channel.size()!=m.tailBytes()||\n           !SealedRegionalWal.sha(path).equals(m.tailSha())||","""           channel.size()>8L*1024L*1024L||
           !Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||
           (!m.writable()&&(m.tailFrames()<0||m.tailBytes()<0||channel.size()!=m.tailBytes()||
           !SealedRegionalWal.sha(path).equals(m.tailSha())))||""")
s=once(s,"        long count=0;\n        try(var in=new DataInputStream","        if(m.writable())return; // native strict CRC/sequence replay owns the append-only active tail\n        long count=0;\n        try(var in=new DataInputStream")
s=once(s,"channel = boundPolicy==null ? FileChannel.open(path, CREATE, READ, WRITE)","channel = boundPolicy==null&&mount==null ? FileChannel.open(path, CREATE, READ, WRITE)")
s=once(s,"placementStore.attachReadOnlyBaseForTest(readOnlyMount::get);","placementStore.attachReadOnlyBaseForTest(readOnlyMount::get,readOnlyMount.base().trust().shardBytes());")
s=once(s,"if(nextSequence-1!=p.sequence()+readOnlyMount.tailFrames())","if(!writableMountedTail()&&nextSequence-1!=p.sequence()+readOnlyMount.tailFrames())")
s=once(s,"if(readOnlyMount!=null)throw corruption(validEnd,\"mounted tail changed or torn\");","if(readOnlyMount!=null&&!writableMountedTail())throw corruption(validEnd,\"mounted tail changed or torn\");")
s=once(s,"                if (sequence <= checkpointWatermark) {","""                if(writableMountedTail()&&(sequence<=checkpointWatermark||sequence>5_000_000L||
                    sequence-checkpointWatermark>COMPACTION_EVENT_INTERVAL))throw corruption(offset,"mounted active-tail sequence outside epoch");
                if (sequence <= checkpointWatermark) {""")
for name in ["appendPlacement","appendAnchorStarted","appendChunkApplied","appendSettledGroupApplied","appendSettledEnvelopeApplied","appendAnchorCompleted","appendPlacementGroupForTest"]:
    pattern=r"(^    (?:public |private )?[^\n]*\b"+name+r"\([^)]*\)[^\n{]*\s*\{\n        )refuseMountedMutation\(\);"
    s,n=re.subn(pattern,r"\1allowMountedAppend();",s,count=1,flags=re.M)
    if n!=1:raise SystemExit("Writable append guard "+name)
s=once(s,"            ensureOpen();start=channel.size();channel.position(start);","            ensureOpen();checkMountedAppendBounds(frameBytes,frames.size());start=channel.size();channel.position(start);")
# Bounds before any write; native per-event caller still owns lease on failure until appendFrame takes it.
s=once(s,"            // Write the existing payload array directly.","            checkMountedAppendBounds(frameBytes,1);\n            // Write the existing payload array directly.")
s=once(s,"            channel.force(true);\n            JournalCommittedDiskUsage.adjustCommitted(path, frameBytes);","""            channel.force(true);
            // Fixture-only crash boundary, never in a production jar.
            if(writableMountedTail()&&Boolean.getBoolean("pnxterra.fixture.haltAfterTailForce"))Runtime.getRuntime().halt(97);
            JournalCommittedDiskUsage.adjustCommitted(path, frameBytes);""")
s=once(s,"        if (nextSequence - 1L - checkpointWatermark >= COMPACTION_EVENT_INTERVAL)\n            compact(true);","""        if (nextSequence - 1L - checkpointWatermark >= COMPACTION_EVENT_INTERVAL){
            if(readOnlyMount!=null)throw new IOException("Mounted epoch rotation required before compaction");
            compact(true);
        }""")
f.write_text(s)
