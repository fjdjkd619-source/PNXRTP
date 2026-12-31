from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage430 preimage "+a[:120]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalShardedIndex.java";s=p.read_text()
s=once(s,"    void put(String family, String key, byte[] value) throws IOException {",'''    /**
     * WAL-first derived publication only. Caller already forced complete
     * group and holds PlacementJournal ownership; no intermediate row is
     * observable. Original ordered preflight is mandatory at caller.
     * Materialize one shard at a time and publish its exact final rows once.
     * The original per-shard physical admission, CRC and atomic move remain.
     */
    void publishWalBlockOnlyBatch(List<Mutation> mutations)throws IOException{
        if(!rebuildableWalLive||unpublishedRecovery)throw new IOException("Rebuildable live WAL ownership required");
        Objects.requireNonNull(mutations,"mutations");
        if(mutations.isEmpty())return;
        Map<Path,List<Mutation>> groups=new java.util.LinkedHashMap<>();
        Map<Path,Long> incoming=new HashMap<>();
        for(Mutation m:mutations){
            if(m.onlyIfAbsent()||!m.family().equals("placements")&&!JournalTargetIndex.isMutation(m))
                throw new IOException("Unsupported block-only live batch mutation");
            validateIdentity(m.family,m.key);validateValue(m.value);
            Path path=shardPath(m.family,shardId(m.family,m.key));
            groups.computeIfAbsent(path,k->new ArrayList<>()).add(m);
            long bytes=8L+m.key.getBytes(StandardCharsets.UTF_8).length+m.value.length;
            try{incoming.merge(path,bytes,Math::addExact);}
            catch(ArithmeticException overflow){throw new IOException("Live batch shard estimate overflow",overflow);}
        }
        try(var shardLease=JournalShardGate.acquireForBatch(incoming)){
            Objects.requireNonNull(shardLease);
            lock.lock();
            try{
                ensureOpen();
                for(var group:groups.entrySet()){
                    Path path=group.getKey();validateShardPath(path);
                    var shard=readShard(path);
                    for(Mutation m:group.getValue())shard.put(m.key,m.value.clone());
                    publishShard(path,shard);
                }
                long n=LIVE_BLOCK_BATCH.incrementAndGet();
                if(n<=16||(n&127)==0)System.out.printf("P121_WAL_BLOCK_BATCH n=%d mutations=%d shards=%d%n",n,mutations.size(),groups.size());
            }finally{lock.unlock();}
        }
    }
    private static final java.util.concurrent.atomic.AtomicLong LIVE_BLOCK_BATCH=new java.util.concurrent.atomic.AtomicLong();
    void put(String family, String key, byte[] value) throws IOException {''')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
a=s.index("    List<Long> appendPlacementGroupForTest(");b=s.index("    /** Bounded group frame write",a);x=s[a:b]
old='''                    for(var item:prepared) {
                        String id=item.record.key().stableId();
                        appendToPlacementStore(id,appendPlacementToHistory(item.payload,item.storedValue));
                        placementCount++;
                        publishEntitySpawnOwners(id,item.record);
                        if (finalTargets == null) publishTargetPlacementIndexes(item.mutations);
                        else publishLastTargetPlacementIndexes(item.mutations,finalTargets);
                    }'''
new='''                    boolean batch=Boolean.getBoolean("pnxterra.fixture.walBlockBatch")&&finalTargets!=null
                            &&prepared.stream().allMatch(item->item.record.blockEntities().isEmpty()&&item.record.physics().isEmpty()&&item.record.entitySpawns().isEmpty());
                    if(batch){
                        // Complete authoritative group already forced above. No external reader
                        // can observe partial derived rows; any failure poisons until recovery.
                        List<JournalShardedIndex.Mutation> finalRows=new ArrayList<>();
                        long links=0;
                        for(var item:prepared){
                            String id=item.record.key().stableId();
                            byte[] actual=appendPlacementToHistory(item.payload,item.storedValue);
                            finalRows.add(new JournalShardedIndex.Mutation("placements",id,actual,false));
                            for(var m:item.mutations){
                                if(!JournalTargetIndex.isMutation(m))continue;
                                if(finalTargets.get(new GroupIndexKey(m.family(),m.key()))==m)finalRows.add(m);
                                if(JournalTargetIndex.isLinkMutation(m))links++;
                            }
                        }
                        placementStore.publishWalBlockOnlyBatch(finalRows);
                        placementCount=Math.addExact(placementCount,prepared.size());
                        retainedTargetIndexEntries=Math.addExact(retainedTargetIndexEntries,links);
                    }else '''+old.strip()
x=once(x,old,new);s=s[:a]+x+s[b:];p.write_text(s)
