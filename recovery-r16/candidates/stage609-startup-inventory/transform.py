from pathlib import Path
import hashlib

def replace_once(s,a,b):
    if s.count(a)!=1: raise RuntimeError("Stage609 exact preimage mismatch: "+a[:120])
    return s.replace(a,b)

p=Path("recovery-r16/candidates/stage373-deferred-retirement/JournalCommittedDiskUsage.java")
s=p.read_text();before=hashlib.sha256(s.encode()).hexdigest()
s=replace_once(s,"    private static final Object MONITOR = new Object();","""    private static final Object MONITOR = new Object();
    // Fixture observation only. No accounting or authority inputs depend on these fields.
    private static final boolean STARTUP_TRACE=Boolean.getBoolean("pnxterra.fixture.startupInventoryTrace");
    private static int startupTraceScans;""")
s=replace_once(s,"                Inventory inventory = new Inventory();","""                final long scanBegin=STARTUP_TRACE?System.nanoTime():0L;
                Inventory inventory = new Inventory();""")
s=replace_once(s,"                hasSnapshot = true;\n                return rootSnapshot;","""                hasSnapshot = true;
                if(STARTUP_TRACE){
                    int trace=++startupTraceScans;
                    if(trace<=512)System.out.printf(Locale.ROOT,
                        "P121_STARTUP_INVENTORY id=%d thread=%d begin=%d end=%d dirs=%d files=%d committed=%d scratch=%d bytes=%d stores=%d%n",
                        trace,Thread.currentThread().threadId(),scanBegin,System.nanoTime(),inventory.traceDirs,
                        inventory.traceFiles,inventory.traceCommitted,inventory.traceFiles-inventory.traceCommitted,
                        inventory.totalBytes,inventory.bytesByStore.size());
                    else if(trace==513)System.out.println("P121_STARTUP_INVENTORY_CAP");
                }
                return rootSnapshot;""")
s=replace_once(s,"        private long totalBytes;","""        private long totalBytes;
        private long traceDirs,traceFiles,traceCommitted;""")
s=replace_once(s,"                    return FileVisitResult.CONTINUE;\n                }\n\n                @Override\n                public FileVisitResult visitFile(Path file, BasicFileAttributes entry)","""                    if(STARTUP_TRACE)traceDirs++;
                    return FileVisitResult.CONTINUE;
                }

                @Override
                public FileVisitResult visitFile(Path file, BasicFileAttributes entry)""")
s=replace_once(s,"                    if (!activeScratch) addRegularFile(file, entry);","""                    if(STARTUP_TRACE)traceFiles++;
                    if (!activeScratch) {
                        addRegularFile(file, entry);
                        if(STARTUP_TRACE)traceCommitted++;
                    }""")
p.write_text(s);print("P121_STARTUP_INVENTORY_EXACT preimage="+before+" postimage="+hashlib.sha256(s.encode()).hexdigest())

p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text();before=hashlib.sha256(s.encode()).hexdigest()
s=replace_once(s,"    public static PlacementJournal openCompositeRuntimeFixture(Path logicalWal,GenerationPolicyReceipt.Identity policy,String world)throws IOException{\n        Path root=Path.of(\".\").toRealPath(),marker=root.resolve(\".pnxterra-local-protocol-fixture\");","""    public static PlacementJournal openCompositeRuntimeFixture(Path logicalWal,GenerationPolicyReceipt.Identity policy,String world)throws IOException{
        final boolean startupTrace=Boolean.getBoolean("pnxterra.fixture.startupInventoryTrace");
        final long startupBegin=startupTrace?System.nanoTime():0L;
        Path root=Path.of(".").toRealPath(),marker=root.resolve(".pnxterra-local-protocol-fixture");""")
s=replace_once(s,"        JournalCommittedDiskUsage.registerRoot(logicalWal.getParent());JournalCommittedDiskUsage.reconcileRoot();","""        final long startupInventoryBegin=startupTrace?System.nanoTime():0L;
        JournalCommittedDiskUsage.registerRoot(logicalWal.getParent());JournalCommittedDiskUsage.reconcileRoot();
        final long startupInventoryEnd=startupTrace?System.nanoTime():0L;""")
s=replace_once(s,"        var session=new IncrementalEpoch.Session(authority,world,receipt,true);\n        try{","""        final long startupSessionBegin=startupTrace?System.nanoTime():0L;
        var session=new IncrementalEpoch.Session(authority,world,receipt,true);
        final long startupSessionEnd=startupTrace?System.nanoTime():0L;
        try{""")
s=replace_once(s,'            System.out.printf(Locale.ROOT,"COMPOSITE_RUNTIME_OPEN epoch=%d sealed=%d total=%d mountMs=%.3f%n",session.epoch(),session.current().sealedFrames(),journal.nextSequence-1,(System.nanoTime()-begin)/1e6);',
'''            final long startupMountEnd=startupTrace?System.nanoTime():0L;
            System.out.printf(Locale.ROOT,"COMPOSITE_RUNTIME_OPEN epoch=%d sealed=%d total=%d mountMs=%.3f%n",session.epoch(),session.current().sealedFrames(),journal.nextSequence-1,(System.nanoTime()-begin)/1e6);
            if(startupTrace)System.out.printf(Locale.ROOT,
                "P121_STARTUP_OPEN thread=%d begin=%d inventoryBegin=%d inventoryEnd=%d sessionBegin=%d sessionEnd=%d mountBegin=%d end=%d epoch=%d sealed=%d total=%d%n",
                Thread.currentThread().threadId(),startupBegin,startupInventoryBegin,startupInventoryEnd,startupSessionBegin,startupSessionEnd,begin,startupMountEnd,
                session.epoch(),session.current().sealedFrames(),journal.nextSequence-1);''')
p.write_text(s);print("P121_STARTUP_OPEN_EXACT preimage="+before+" postimage="+hashlib.sha256(s.encode()).hexdigest())
