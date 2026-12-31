from pathlib import Path
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java")
s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage585 exact preimage "+a[:150]+" count="+str(s.count(a)))
 s=s.replace(a,b)
once('    void preflightBatch(List<Mutation> mutations) throws IOException {','''    private static final boolean INCREMENTAL_PREFLIGHT_SIZE=Boolean.getBoolean("pnxterra.fixture.incrementalPreflightSize");
    private static final java.util.concurrent.atomic.AtomicLong PREFLIGHT_SIZE_N=new java.util.concurrent.atomic.AtomicLong(),PREFLIGHT_SIZE_SHADOW=new java.util.concurrent.atomic.AtomicLong();
    /** Exact size delta only; all keys, values and initial map validated. */
    static long applySizedMutation(TreeMap<String,byte[]> shard,long payload,Mutation mutation)throws IOException{
        byte[] previous=mutation.onlyIfAbsent?shard.putIfAbsent(mutation.key,mutation.value):shard.put(mutation.key,mutation.value);
        long delta=previous==null?Integer.BYTES*2L+mutation.key.getBytes(StandardCharsets.UTF_8).length+(long)mutation.value.length:
                mutation.onlyIfAbsent?0L:(long)mutation.value.length-previous.length;
        final long next;
        try{next=Math.addExact(payload,delta);}catch(ArithmeticException overflow){throw new IOException("Journal shard encoded size overflow",overflow);}
        if(next<0)throw new IOException("Journal shard encoded size underflow");
        if(next>MAX_SHARD_BYTES-HEADER_BYTES-TRAILER_BYTES)throw new JournalCapacityException("Journal shard byte quota exceeded");
        return next;
    }
    void preflightBatch(List<Mutation> mutations) throws IOException {''')
once('''                    List<Long> sizes = new ArrayList<>(group.getValue().size());
                    for (Mutation mutation : group.getValue()) {
                        if (mutation.onlyIfAbsent) shard.putIfAbsent(mutation.key, mutation.value);
                        else shard.put(mutation.key, mutation.value);
                        if (shard.size() > MAX_SHARD_ENTRIES)
                            throw new JournalCapacityException("Journal shard entry quota exceeded during preflight");
                        long newSize = HEADER_BYTES + encodedPayloadLength(shard) + TRAILER_BYTES;''','''                    List<Long> sizes = new ArrayList<>(group.getValue().size());
                    long exactPayload=INCREMENTAL_PREFLIGHT_SIZE?encodedPayloadLength(shard):0L;
                    for (Mutation mutation : group.getValue()) {
                        if(INCREMENTAL_PREFLIGHT_SIZE){
                            exactPayload=applySizedMutation(shard,exactPayload,mutation);
                        }else{
                            if (mutation.onlyIfAbsent) shard.putIfAbsent(mutation.key, mutation.value);
                            else shard.put(mutation.key, mutation.value);
                        }
                        if (shard.size() > MAX_SHARD_ENTRIES)
                            throw new JournalCapacityException("Journal shard entry quota exceeded during preflight");
                        if(INCREMENTAL_PREFLIGHT_SIZE){
                            long n=PREFLIGHT_SIZE_N.incrementAndGet();
                            if(PREFLIGHT_SIZE_SHADOW.get()<4096||(n&65535)==0){
                                if(exactPayload!=encodedPayloadLength(shard))throw new AssertionError("exact intermediate preflight encoded size mismatch");
                                long sh=PREFLIGHT_SIZE_SHADOW.incrementAndGet();
                                if(sh<=8||(sh&511)==0)System.out.println("P121_PREFLIGHT_SIZE_SHADOW n="+sh);
                            }
                            if(n<=8||(n&4095)==0)System.out.println("P121_PREFLIGHT_SIZE_DELTA n="+n+" entries="+shard.size());
                        }
                        long newSize = HEADER_BYTES + (INCREMENTAL_PREFLIGHT_SIZE?exactPayload:encodedPayloadLength(shard)) + TRAILER_BYTES;''')
p.write_text(s)
