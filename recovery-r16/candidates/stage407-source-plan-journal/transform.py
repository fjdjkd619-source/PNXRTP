from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
    if s.count(a)!=1:raise SystemExit("Stage407 exact preimage mismatch: "+a[:180]+" count="+str(s.count(a)))
    return s.replace(a,b)
p=S/"JournalEvent.java";s=p.read_text()
s=once(s,"JournalEvent.AnchorCompleted, JournalEvent.ChunkApplied", "JournalEvent.AnchorCompleted, JournalEvent.ChunkApplied, JournalEvent.AnchorPlanReady")
s=once(s,"    record ChunkApplied",'''    /** Distinct immutable source proof. Not a physical completion or a target ACK. */
    record AnchorPlanReady(long sequence,String worldKey,ChunkPos anchor,long startSequence,long rootCount,long lastOrdinal,String transcriptSha256,String localSha256) implements JournalEvent {
        public AnchorPlanReady {
            if(worldKey==null||worldKey.isBlank()||anchor==null||startSequence<=0||sequence<=startSequence
                ||rootCount<0||rootCount>Integer.MAX_VALUE||(rootCount==0?lastOrdinal!=-1:lastOrdinal<rootCount-1)
                ||transcriptSha256==null||!transcriptSha256.matches("[0-9a-f]{64}")||localSha256==null||!localSha256.matches("[0-9a-f]{64}"))
                throw new IllegalArgumentException("invalid immutable source plan proof");
        }
    }
    record ChunkApplied''')
p.write_text(s)
p=S/"JournalCheckpoint.java";s=p.read_text()
s=once(s,"    private static final int ANCHOR_STARTED = 3;","    private static final int ANCHOR_STARTED = 3;\n    private static final int ANCHOR_PLAN_READY = 5;")
s=once(s,"        } else if (event instanceof JournalEvent.ChunkApplied applied) {\n            output.writeByte",'''        } else if(event instanceof JournalEvent.AnchorPlanReady plan){
            output.writeByte(ANCHOR_PLAN_READY);output.writeLong(plan.sequence());
            writeWorldKey(output,plan.worldKey());output.writeInt(plan.anchor().x());output.writeInt(plan.anchor().z());
            output.writeLong(plan.startSequence());output.writeLong(plan.rootCount());output.writeLong(plan.lastOrdinal());
            writeString(output,plan.transcriptSha256());writeString(output,plan.localSha256());
        } else if (event instanceof JournalEvent.ChunkApplied applied) {
            output.writeByte''')
s=once(s,"            case CHUNK_APPLIED -> {",'''            case ANCHOR_PLAN_READY -> {
                try{yield new JournalEvent.AnchorPlanReady(sequence,readWorldKey(input),new ChunkPos(input.readInt(),input.readInt()),input.readLong(),input.readLong(),input.readLong(),readString(input),readString(input));}
                catch(IllegalArgumentException invalid){throw new IOException("Invalid source plan checkpoint event",invalid);}
            }
            case CHUNK_APPLIED -> {''')
s=once(s,"        } else if (event instanceof JournalEvent.ChunkApplied applied) {\n            validateWorldKey",'''        } else if(event instanceof JournalEvent.AnchorPlanReady plan){
            validateWorldKey(plan.worldKey());
        } else if (event instanceof JournalEvent.ChunkApplied applied) {
            validateWorldKey''')
s=once(s,"        if (event instanceof JournalEvent.ChunkApplied applied) return applied.sequence();","        if(event instanceof JournalEvent.AnchorPlanReady plan)return plan.sequence();\n        if (event instanceof JournalEvent.ChunkApplied applied) return applied.sequence();")
p.write_text(s)
p=S/"JournalEventExternalCompactor.java";s=p.read_text()
s=once(s,"        if (event instanceof JournalEvent.ChunkApplied applied)\n",'''        if(event instanceof JournalEvent.AnchorPlanReady plan)
            return "R|"+plan.worldKey().length()+"|"+plan.worldKey()+"|"+plan.anchor().x()+"|"+plan.anchor().z();
        if (event instanceof JournalEvent.ChunkApplied applied)
''')
s=once(s,"        if (event instanceof JournalEvent.ChunkApplied value) return value.sequence();","        if(event instanceof JournalEvent.AnchorPlanReady plan)return plan.sequence();\n        if (event instanceof JournalEvent.ChunkApplied value) return value.sequence();")
p.write_text(s)
p=Path("recovery-r16/candidates/stage297-region-routing/RegionalEventRouting.java");s=p.read_text()
s=once(s,"            case JournalEvent.AnchorCompleted e -> point(e.sequence(),e.worldKey(),e.anchor());","            case JournalEvent.AnchorCompleted e -> point(e.sequence(),e.worldKey(),e.anchor());\n            case JournalEvent.AnchorPlanReady e -> point(e.sequence(),e.worldKey(),e.anchor());")
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,"ANCHOR_STARTED = 3, CHUNK_APPLIED = 4;","ANCHOR_STARTED = 3, CHUNK_APPLIED = 4, ANCHOR_PLAN_READY = 5;")
s=once(s,"    private final GenerationPolicyReceipt.Identity boundPolicy;",'''    // Only the explicitly selected source-plan journal fixture uses these paths.
    // No source-ready predicate is consumed by the live generation scheduler.
    private final boolean sourcePlanFixture=Boolean.getBoolean("pnxterra.fixture.sourcePlanV1");
    private final Map<AnchorId,FreshSourcePlan> freshSourcePlans=new HashMap<>();
    static final class FreshSourcePlan {
        final AnchorId id;final long start;final Thread owner=Thread.currentThread();
        final java.security.MessageDigest digest;
        long count,last=-1;boolean frozen;
        FreshSourcePlan(AnchorId id,long start){
            this.id=id;this.start=start;
            try{digest=java.security.MessageDigest.getInstance("SHA-256");}
            catch(java.security.NoSuchAlgorithmException impossible){throw new AssertionError(impossible);}
        }
        void requireOwner(){if(owner!=Thread.currentThread()||frozen)throw new IllegalStateException("source plan owner/frozen");}
        void add(long ordinal,byte[] payload){
            if(ordinal<=last||count==Integer.MAX_VALUE||payload.length<10)throw new IllegalStateException("invalid committed source ordinal");
            digest.update(ByteBuffer.allocate(4).putInt(payload.length).array());
            digest.update(payload,0,2);digest.update(ByteBuffer.allocate(8).putLong(1).array());digest.update(payload,10,payload.length-10);
            last=ordinal;count++;
        }
    }
    private final GenerationPolicyReceipt.Identity boundPolicy;''')
# Existing lookup is kept exact and indexed; no global journal materialization.
s=once(s,"    public long appendAnchorStarted(String worldKey, ChunkPos anchor) throws IOException {",'''    private void requireSourcePlanFixture()throws IOException{
        if(!sourcePlanFixture||boundPolicy==null||!useRebuildableWalLive)throw new IOException("source plan requires explicit bound immutable fixture");
    }
    private JournalEvent.AnchorPlanReady readSourcePlanUnsafe(AnchorId id)throws IOException{
        byte[] raw=placementStore.get("source-plans",anchorIndexKey(id));if(raw==null)return null;
        JournalEvent event=decode(raw);
        if(!(event instanceof JournalEvent.AnchorPlanReady plan)||!plan.worldKey().equals(id.worldKey())||!plan.anchor().equals(id.anchor()))
            throw new IOException("source plan index identity mismatch");
        return plan;
    }
    JournalEvent.AnchorPlanReady sourcePlanFixture(String world,ChunkPos anchor)throws IOException{
        lock.lock();try{ensureOpen();requireSourcePlanFixture();requirePolicyWorld(world);return readSourcePlanUnsafe(new AnchorId(world,anchor));}
        finally{lock.unlock();}
    }
    FreshSourcePlan beginFreshSourcePlanFixture(String world,ChunkPos anchor)throws IOException{
        lock.lock();try{
            ensureOpen();requireSourcePlanFixture();requirePolicyWorld(world);
            var id=new AnchorId(world,anchor);
            if(freshSourcePlans.size()>=2||readAnchorSequence("started-anchors",id)!=null||readSourcePlanUnsafe(id)!=null)
                throw new IOException("source plan requires a fresh unclaimed anchor");
            long seq=appendAnchorStarted(world,anchor);
            var token=new FreshSourcePlan(id,seq);freshSourcePlans.put(id,token);return token;
        }finally{lock.unlock();}
    }
    void abortFreshSourcePlanFixture(FreshSourcePlan token)throws IOException{
        lock.lock();try{ensureOpen();requireSourcePlanFixture();token.requireOwner();if(!freshSourcePlans.remove(token.id,token))throw new IOException("foreign source plan token");token.frozen=true;}
        finally{lock.unlock();}
    }
    private FreshSourcePlan guardSourcePlacement(PlacementKey key)throws IOException{
        if(!sourcePlanFixture)return null;
        requireSourcePlanFixture();var id=new AnchorId(key.worldKey(),key.anchor());
        if(readSourcePlanUnsafe(id)!=null)throw new IOException("source plan sealed; no new placement permitted");
        if(readAnchorSequence("started-anchors",id)==null)throw new IOException("source fixture placement requires durable start");
        var active=freshSourcePlans.get(id);if(active!=null)active.requireOwner();return active;
    }
    JournalEvent.AnchorPlanReady finishFreshSourcePlanFixture(FreshSourcePlan token,String stagedLocalSha)throws IOException{
        lock.lock();try{
            ensureOpen();requireSourcePlanFixture();token.requireOwner();
            var id=token.id;
            if(freshSourcePlans.get(id)!=token||!Objects.equals(readAnchorSequence("started-anchors",id),token.start)
                 ||readAnchorSequence("completed-anchors",id)!=null||readSourcePlanUnsafe(id)!=null)throw new IOException("source plan ownership lost");
            if(!isLowerHexSha256(stagedLocalSha))throw new IOException("invalid local map digest");
            ensureEventCapacity();long sequence=nextSequence;token.frozen=true;
            try{
                var plan=new JournalEvent.AnchorPlanReady(sequence,id.worldKey(),id.anchor(),token.start,token.count,token.last,
                    java.util.HexFormat.of().formatHex(token.digest.digest()),stagedLocalSha);
                byte[] payload=encodeCurrentEvent(plan);
                placementStore.preflightBatch(List.of(new JournalShardedIndex.Mutation("source-plans",anchorIndexKey(id),payload,false)));
                appendFrame(payload);appendEncodedToHistory(payload);
                try{placementStore.put("source-plans",anchorIndexKey(id),payload);}
                catch(IOException|RuntimeException|Error failed){poisoned=true;throw failed;}
                nextSequence++;return plan;
            }finally{freshSourcePlans.remove(id,token);}
        }finally{lock.unlock();}
    }
    public long appendAnchorStarted(String worldKey, ChunkPos anchor) throws IOException {''')
# Single placement: guard before existing check, proof only after durable + derived publication.
s=once(s,"            String id = record.key().stableId();\n            PlacementRecord old = loadPlacement(id);","            FreshSourcePlan sourceToken=guardSourcePlacement(record.key());\n            if(sourceToken!=null&&(record.key().placementOrdinal()<=sourceToken.last||sourceToken.count==Integer.MAX_VALUE))throw new IOException(\"source ordinal must increase\");\n            String id = record.key().stableId();\n            PlacementRecord old = loadPlacement(id);")
s=once(s,"                if (sameRecord(old, record)) return sequenceOfPlacement(id);","                if(sourceToken!=null)throw new IOException(\"fresh source encountered prior placement\");\n                if (sameRecord(old, record)) return sequenceOfPlacement(id);")
s=once(s,"                publishTargetPlacementIndexes(indexMutations);\n            } catch","                publishTargetPlacementIndexes(indexMutations);\n                if(sourceToken!=null)sourceToken.add(record.key().placementOrdinal(),payload);\n            } catch")
# Group: validates entire order first, only updates based on successfully forced records.
s=once(s,"            requirePolicyWorld(first.worldKey());ensureEventCapacity();","""            requirePolicyWorld(first.worldKey());ensureEventCapacity();
            FreshSourcePlan sourceToken=guardSourcePlacement(first);
            if(sourceToken!=null){
                long ordinal=sourceToken.last;
                if(records.size()>Integer.MAX_VALUE-sourceToken.count)throw new IOException("source proof count");
                for(var r:records){if(r.key().placementOrdinal()<=ordinal)throw new IOException("source ordinal must increase");ordinal=r.key().placementOrdinal();}
            }""")
s=once(s,"                    if(prior!=null) {\n                        if(!sameRecord","                    if(prior!=null) {\n                        if(sourceToken!=null)throw new IOException(\"fresh source duplicate group placement\");\n                        if(!sameRecord")
s=once(s,"                    if(old!=null) {\n                        if(!sameRecord","                    if(old!=null) {\n                        if(sourceToken!=null)throw new IOException(\"fresh source encountered prior group placement\");\n                        if(!sameRecord")
s=once(s,"                        else publishLastTargetPlacementIndexes(item.mutations,finalTargets);","                        else publishLastTargetPlacementIndexes(item.mutations,finalTargets);\n                        if(sourceToken!=null)sourceToken.add(item.record.key().placementOrdinal(),item.payload);")
# Completion can never be claimed while a plan still owns the anchor.
s=once(s,"            Long completedSequence = readAnchorSequence(\"completed-anchors\", id);\n            if (completedSequence != null) return completedSequence;","            if(sourcePlanFixture&&freshSourcePlans.containsKey(id))throw new IOException(\"active source plan is not physical completion\");\n            Long completedSequence = readAnchorSequence(\"completed-anchors\", id);\n            if (completedSequence != null) return completedSequence;")
# Replay recognizes the new frame; no source mutation after any published proof.
s=once(s,"            case JournalEvent.AnchorCompleted a -> a.worldKey();","            case JournalEvent.AnchorCompleted a -> a.worldKey();\n            case JournalEvent.AnchorPlanReady a -> a.worldKey();")
s=once(s,"            worldKeyBytes(p.record().key().worldKey());\n            String id = p.record().key().stableId();",'''            worldKeyBytes(p.record().key().worldKey());
            if(sourcePlanFixture){
                var a=new AnchorId(p.record().key().worldKey(),p.record().key().anchor());
                if(readSourcePlanUnsafe(a)!=null||readAnchorSequence("started-anchors",a)==null)throw new IOException("late or orphan source placement during recovery");
            }
            String id = p.record().key().stableId();''')
s=once(s,"        } else if (event instanceof JournalEvent.ChunkApplied a) {\n            int identityBytes",'''        } else if(event instanceof JournalEvent.AnchorPlanReady plan){
            requireSourcePlanFixture();var id=new AnchorId(plan.worldKey(),plan.anchor());
            if(!Objects.equals(readAnchorSequence("started-anchors",id),plan.startSequence())
                ||readAnchorSequence("completed-anchors",id)!=null||readSourcePlanUnsafe(id)!=null)
                throw new IOException("source plan marker without prior exact incomplete start");
            placementStore.put("source-plans",anchorIndexKey(id),encodeCurrentEvent(plan));
        } else if (event instanceof JournalEvent.ChunkApplied a) {
            int identityBytes''')
s=once(s,"            } else if (type == CHUNK_APPLIED) {",'''            } else if(type==ANCHOR_PLAN_READY){
                if(version!=4)throw new IOException("source plan requires current frame version");
                try{result=new JournalEvent.AnchorPlanReady(seq,readWorldKey(in),new ChunkPos(in.readInt(),in.readInt()),in.readLong(),in.readLong(),in.readLong(),readString(in),readString(in));}
                catch(IllegalArgumentException invalid){throw new IOException("Invalid source plan event",invalid);}
            } else if (type == CHUNK_APPLIED) {''')
s=once(s,"        return ((JournalEvent.ChunkApplied)e).sequence();","        if(e instanceof JournalEvent.AnchorPlanReady a)return a.sequence();\n        return ((JournalEvent.ChunkApplied)e).sequence();")
p.write_text(s)

p=S/"JournalEventSpool.java";s=p.read_text()
s=once(s,"|| frame[1] < 1 || frame[1] > 4)","|| frame[1] < 1 || frame[1] > 5)")
p.write_text(s)
