from pathlib import Path
from hashlib import sha256
import subprocess,sys,re,json,zipfile
BASE=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    assert s.count(a)==1,("Stage661 exact anchor",s.count(a),a)
    return s.replace(a,b)
def pin(p,expected):
    got=subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
    assert got==expected,(p,got,expected)
if "--class-proof" in sys.argv:
    # Newly compiled class was not overlaid by the earlier fixture. Prove its
    # ORIGINAL source semantics match the hash-pinned frozen jar first.
    jar=Path("ready/plugins/PNX-Terra-1.0.0.jar")
    built=Path("build-candidate/target-directory-original")
    names=["JournalTargetIndex","JournalTargetIndex$IndexReader","JournalTargetIndex$IdConsumer"]
    def disassembly(cp,cls):
        normal=subprocess.check_output(["javap","-classpath",str(cp),"-p","-c","-s","-constants",cls],text=True)
        verbose=subprocess.check_output(["javap","-classpath",str(cp),"-v","-p",cls],text=True)
        bootstrap=re.search(r"(?m)^BootstrapMethods:\n(?:[ \t].*\n)*",verbose)
        # Keep symbolic instructions, method/field descriptors, exception
        # handlers, constants and lambda/string-concat bootstrap arguments;
        # only compiler constant-pool index labels are normalized.
        return re.sub(r"#\d+","#CP",normal+(bootstrap.group(0) if bootstrap else ""))
    proof={}
    with zipfile.ZipFile(jar) as z:
        for name in names:
            cls="org.powernukkitx.terra.crosschunk.journal."+name
            entry=cls.replace(".","/")+".class"
            old=z.read(entry);fresh=(built/entry).read_bytes()
            a,b=disassembly(jar,cls),disassembly(built,cls)
            if a!=b:
                import difflib
                print("".join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile="frozen",tofile="original-source")))
                raise SystemExit("Stage661 original frozen class semantic preimage mismatch "+cls)
            proof[name]={"actualFrozenSha256":sha256(old).hexdigest(),"compiledOriginalSha256":sha256(fresh).hexdigest(),"exactNormalizedCodeSha256":sha256(a.encode()).hexdigest()}
    Path("build-candidate/target-directory-class-proof.json").write_text(json.dumps(proof,indent=2))
    print("P121_STAGE661_DIRECTORY_CLASS_PREIMAGE",json.dumps(proof,sort_keys=True))
elif "--fixture" in sys.argv:
    p=Path("network-exp/run.py");s=p.read_text()
    a="'-Dpnxterra.fixture.ownerPersistTrace=true',"
    assert s.count(a)==2,s.count(a)
    p.write_text(s.replace(a,a+"'-Dpnxterra.fixture.singleDigestDirectory='+os.environ['PNX_DIGEST_DIRECTORY'],"))
elif "--pins" in sys.argv:
    pin(BASE/"JournalTargetIndex.java","5edf4c0d8c6e4e315536766155541dcea3966296")
    pin(BASE/"PlacementJournal.java","eb02198f1c46933a9561bc710f9e398052304d29")
    pin(Path("recovery-r16/candidates/stage658-owner-persist-attribution/transform.py"),"bddddbfcfbeef4403bd01df649e0a1c426f3e432")
else:
    # Must follow exact Stage658 source overlays, including native owner timing.
    p=BASE/"JournalTargetIndex.java";pin(p,"5edf4c0d8c6e4e315536766155541dcea3966296")
    s=p.read_text();before=sha256(s.encode()).hexdigest()
    a="""    void forEach(ChunkPos target, IdConsumer consumer) throws IOException {
        int[] counts = directory(target);
        for (int page = 0; page < PAGE_COUNT; page++) {"""
    b="""    void forEach(ChunkPos target, IdConsumer consumer) throws IOException {
        forEachDirectory(target, directory(target), consumer, null);
    }

    // One fresh validated directory inside the caller's synchronous journal-lock
    // scope. No target state escapes (even a retained callback cannot replay),
    // no directory/placement cache and no state reused by the post-save ACK.
    record DigestVisit<T>(T value, int expected, int rows, int pageReads, int directoryReads) {}
    @FunctionalInterface interface IdSource {void forEach(IdConsumer consumer)throws IOException;}
    @FunctionalInterface interface DigestComputer<T>{T compute(int count,IdSource source)throws IOException;}
    private static final class VisitStats {int rows,pages,dirs; boolean entered,active=true;}
    <T> DigestVisit<T> digestVisit(ChunkPos target,boolean singleDirectory,DigestComputer<T> computer)throws IOException {
        final int[] counts=directory(target);
        final int expected=total(counts);
        final VisitStats stats=new VisitStats();stats.dirs=1;
        final Thread owner=Thread.currentThread();
        try {
            T value=computer.compute(expected, consumer -> {
                if(Thread.currentThread()!=owner||!stats.active||stats.entered) throw new IOException("Target digest directory callback lifecycle");
                stats.entered=true;
                final int[] scan;
                if(singleDirectory) scan=counts;
                else {scan=directory(target);stats.dirs++;}
                // Every nonempty page is still read and validated by readPage.
                forEachDirectory(target,scan,consumer,stats);
            });
            if(!stats.entered||stats.rows!=expected) throw new IOException("Target digest directory count mismatch");
            return new DigestVisit<>(value,expected,stats.rows,stats.pages,stats.dirs);
        }finally{stats.active=false;}
    }

    private void forEachDirectory(ChunkPos target,int[] counts,IdConsumer consumer,VisitStats stats)throws IOException {
        for (int page = 0; page < PAGE_COUNT; page++) {"""
    s=once(s,a,b)
    s=once(s,"""            if (encoded == null) continue;
            // Keep this page accounted""","""            if (encoded == null) continue;
            if(stats!=null)stats.pages++;
            // Keep this page accounted""")
    s=once(s,"""                for (int offset = Integer.BYTES; offset < encoded.length; offset += ID_BYTES)
                    consumer.accept(HexFormat.of().formatHex(encoded, offset, offset + ID_BYTES));""","""                for (int offset = Integer.BYTES; offset < encoded.length; offset += ID_BYTES) {
                    consumer.accept(HexFormat.of().formatHex(encoded, offset, offset + ID_BYTES));
                    if(stats!=null)stats.rows++;
                }""")
    p.write_text(s);print("P121_STAGE661_DIRECTORY_SOURCE",p,before,sha256(s.encode()).hexdigest())
    p=BASE/"PlacementJournal.java";s=p.read_text();before=sha256(s.encode()).hexdigest()
    assert before=="36da404baaccd1e269f9a586d1499e6109d25a84fe680f39d2b61ede17bf7e8d",("Stage661 exact transformed journal preimage",before)
    a="""    private String computeRawTargetDigest(ChunkPos target)throws IOException{
        return PlacementDigest.computeStreamingRaw(target,targetIndex.count(target),consumer->
            targetIndex.forEach(target,id->{
                byte[] raw=readPlacementBytes(id);
                if(raw==null)throw new IOException("Target placement index references a missing placement: "+id);
                try(var lease=JournalHeapBudget.targetDigestPhase(JournalHeapBudget.estimateWeight(raw.length,2L,64L*1024L))){
                    Objects.requireNonNull(lease);consumer.accept(id,raw);
                }
            }));
    }"""
    b="""    private static final java.util.concurrent.atomic.AtomicLong FIXTURE_DIGEST_DIR_COUNT=new java.util.concurrent.atomic.AtomicLong();
    private String computeRawTargetDigest(ChunkPos target)throws IOException{
        if(!lock.isHeldByCurrentThread())throw new IOException("Target digest directory used outside journal lock");
        boolean single=Boolean.getBoolean("pnxterra.fixture.singleDigestDirectory");
        long started=System.nanoTime();
        long[] observed={0L,0L,0L}; // actual selected reads, lookup wall ns, digest-consumer wall ns
        var visit=targetIndex.digestVisit(target,single,(count,source)->
            PlacementDigest.computeStreamingRaw(target,count,consumer->
                source.forEach(id->{
                    long lookup=System.nanoTime();
                    byte[] raw=readPlacementBytes(id);
                    observed[1]+=System.nanoTime()-lookup;
                    observed[0]++;
                    if(raw==null)throw new IOException("Target placement index references a missing placement: "+id);
                    try(var lease=JournalHeapBudget.targetDigestPhase(JournalHeapBudget.estimateWeight(raw.length,2L,64L*1024L))){
                        Objects.requireNonNull(lease);
                        long hash=System.nanoTime();
                        consumer.accept(id,raw);
                        observed[2]+=System.nanoTime()-hash;
                    }
                })));
        if(visit.rows()!=observed[0]||visit.directoryReads()!=(single?1:2))throw new IOException("Target digest directory traversal witness mismatch");
        long elapsed=System.nanoTime()-started;
        System.out.println("P121_STAGE661_DIGEST_DIR n="+FIXTURE_DIGEST_DIR_COUNT.incrementAndGet()+" tid="+Thread.currentThread().threadId()+" single="+single+" x="+target.x()+" z="+target.z()+
                " count="+visit.expected()+" rows="+visit.rows()+" pages="+visit.pageReads()+" dirs="+visit.directoryReads()+
                " lookups="+observed[0]+" lookupNs="+observed[1]+" hashNs="+observed[2]+" elapsedNs="+elapsed);
        return visit.value();
    }"""
    s=once(s,a,b);p.write_text(s)
    print("P121_STAGE661_DIRECTORY_SOURCE",p,before,sha256(s.encode()).hexdigest())
