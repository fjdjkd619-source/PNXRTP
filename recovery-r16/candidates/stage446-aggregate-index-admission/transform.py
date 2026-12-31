from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage446 exact preimage "+a[:140]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once("    void preflightBatch(List<Mutation> mutations) throws IOException {",'''    private static final boolean AGGREGATE_PREFLIGHT=Boolean.getBoolean("pnxterra.fixture.aggregateIndexAdmission");
    private static final java.util.concurrent.atomic.AtomicLong AGGREGATE_N=new java.util.concurrent.atomic.AtomicLong(),AGGREGATE_FALLBACK=new java.util.concurrent.atomic.AtomicLong();
    // Original preflight holds every positive committed growth reservation
    // until the end; transient replacement is checked one at a time. For one
    // verified FileStore, sum(growth) plus max(cumulative growth+temp)-sum
    // exactly equals that original highest physical reservation peak.
    record AdmissionPeak(long growth,long peak){
        AdmissionPeak add(long oldSize,long newSize)throws IOException{
            if(oldSize<0||newSize<0)throw new IOException("negative admission size");
            try{long total=Math.addExact(growth,Math.max(0L,newSize-oldSize));
                return new AdmissionPeak(total,Math.max(peak,Math.addExact(total,newSize)));
            }catch(ArithmeticException overflow){throw new IOException("aggregate admission overflow",overflow);}
        }
        long transientExtra(){return peak-growth;}
    }
    private boolean aggregatePreflight(List<Path> paths,Map<Path,List<Long>> intermediate,Map<Path,Long> initial)throws IOException{
        if(!AGGREGATE_PREFLIGHT||!rebuildableWalLive||unpublishedRecovery||mountedBase==null)return false;
        if(!lock.isHeldByCurrentThread())throw new IllegalStateException("aggregate index preflight ownership");
        // Same actual backing device, no assumed path identity or cached quota.
        String store=JournalCommittedDiskUsage.storeKey(root);
        var parents=new java.util.HashSet<Path>();
        for(Path path:paths)if(parents.add(path.getParent())){
            Files.createDirectories(path.getParent());
            if(!store.equals(JournalCommittedDiskUsage.storeKey(path.getParent())))return false;
        }
        long projectedTotal=totalBytes;
        Map<Path,Long> current=new HashMap<>(initial);
        Map<Path,Integer> positions=new HashMap<>();
        AdmissionPeak peak=new AdmissionPeak(0,0);
        for(Path path:paths){
            int i=positions.getOrDefault(path,0);long next=intermediate.get(path).get(i);positions.put(path,i+1);
            long old=current.get(path);
            if(old>projectedTotal||next>MAX_TOTAL_BYTES-mountedBaseBytes-projectedTotal)
                throw new JournalCapacityException("Journal shard index replacement peak quota exceeded during preflight");
            peak=peak.add(old,next);projectedTotal=projectedTotal-old+next;current.put(path,next);
        }
        try(var committed=JournalDiskBudget.reserveCommitted(root,peak.growth());
            var transientLease=JournalDiskBudget.reserveTransient(root,peak.transientExtra())){
            Objects.requireNonNull(committed);Objects.requireNonNull(transientLease);
            long n=AGGREGATE_N.incrementAndGet();if(n<=8||(n&127)==0)System.out.printf("P121_AGG_PREFLIGHT n=%d mutations=%d parents=%d growth=%d peak=%d fallback=%d%n",n,paths.size(),parents.size(),peak.growth(),peak.peak(),AGGREGATE_FALLBACK.get());
            return true;
        }catch(IOException denied){
            // Re-run the original exact ordered preflight on denial, not a
            // permissive fallback. Actual physical publication still performs
            // its own normal fresh committed/transient admission.
            AGGREGATE_FALLBACK.incrementAndGet();return false;
        }
    }
    void preflightBatch(List<Mutation> mutations) throws IOException {''')
once("        Map<Path, Long> incomingBytesByShard = new HashMap<>();\n        for (Mutation mutation : mutations) {","        Map<Path, Long> incomingBytesByShard = new HashMap<>();\n        var mutationPaths=new ArrayList<Path>(mutations.size());\n        for (Mutation mutation : mutations) {")
once("            byShard.computeIfAbsent(path, ignored -> new ArrayList<>()).add(mutation);","            mutationPaths.add(path);byShard.computeIfAbsent(path, ignored -> new ArrayList<>()).add(mutation);")
once("                // Replay the exact mutation order because every actual put creates a temporary","                if(aggregatePreflight(mutationPaths,intermediateShardSizes,initialShardSizes))return;\n                // Replay the exact mutation order because every actual put creates a temporary")
# The ordinary fallback is identical to original, including fresh physical
# samples and each committed reservation, but reuses the exact paths already
# computed for the same mutations (avoids repeated SHA and Path allocations).
once('''                    for (Mutation mutation : mutations) {
                        Path path = shardPath(mutation.family, shardId(mutation.family, mutation.key));
                        int position''','''                    for (Path path : mutationPaths) {
                        int position''')
p.write_text(s)
