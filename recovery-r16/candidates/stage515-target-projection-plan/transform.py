from pathlib import Path
P=Path("recovery-r16/candidates");S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage515 exact preimage "+a[:140]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"journal/PlacementDigest.java";s=p.read_text()
s=once(s,"    private static boolean affectsTarget(PlacementRecord record, ChunkPos target) {","    static boolean affectsTarget(PlacementRecord record, ChunkPos target) {")
s=once(s,'''    private static void writeRecord(DataOutputStream out, PlacementRecord record, ChunkPos target)
            throws IOException {
        out.writeUTF(record.key().stableId());''','''    private static void writeRecord(DataOutputStream out, PlacementRecord record, ChunkPos target)
            throws IOException {
        writeRecord(out,record,target,record.key().stableId());
    }
    static void writeRecord(DataOutputStream out,PlacementRecord record,ChunkPos target,String id)throws IOException{
        out.writeUTF(id);''')
p.write_text(s)
p=S/"finalize/ChunkFinalizationCoordinator.java";s=p.read_text()
s=once(s,"public final class ChunkFinalizationCoordinator<C extends ChunkFinalizationCoordinator.ChunkHandle> {","public final class ChunkFinalizationCoordinator<C extends ChunkFinalizationCoordinator.ChunkHandle> {\n    private static final boolean ONE_PLAN=Boolean.getBoolean(\"pnxterra.fixture.targetProjectionPlan\");")
s=once(s,'''        String digest = PlacementDigest.compute(records, target);
        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, target, digest))) {''','''        if(ONE_PLAN){
            var plan=new org.powernukkitx.terra.crosschunk.journal.TargetProjectionPlan(records,target);
            String digest=plan.digest();
            if(journalRead(journal,()->journal.isChunkApplied(worldKey,target,digest)))throw new FinalizationException("Refusing to regenerate an acknowledged target without storage: "+target);
            var blocks=plan.blocks();plan.shadow(records,digest,blocks,null,null,null);
            try{chunk.applyProjection(blocks);}catch(Exception failure){throw new FinalizationException("Could not apply block projection to "+target,failure);}
            return digest;
        }
        String digest = PlacementDigest.compute(records, target);
        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, target, digest))) {''')
s=once(s,'''            String digest = PlacementDigest.compute(records, target);
            if (projectedDigest != null && !projectedDigest.equals(digest)) {''','''            if(ONE_PLAN){
                var plan=new org.powernukkitx.terra.crosschunk.journal.TargetProjectionPlan(records,target);
                String digest=plan.digest();
                if(projectedDigest!=null&&!projectedDigest.equals(digest))throw new FinalizationException("Projection changed before lighting promotion: "+target);
                boolean applied=journalRead(journal,()->journal.isChunkApplied(worldKey,target,digest));
                if(applied){plan.shadow(records,digest,null,null,null,null);return new Pending<>(worldKey,target,digest,chunk,true,java.util.Collections.emptyNavigableMap(),List.of(),List.of());}
                var blocks=plan.blocks();var tiles=plan.tiles();var spawns=plan.spawns();var physics=plan.physics();
                plan.shadow(records,digest,blocks,tiles,spawns,physics);
                if(projectedDigest==null)try{chunk.applyProjection(blocks);}catch(Exception failure){throw new FinalizationException("Could not apply block projection to "+target,failure);}
                chunk.rememberProjectedBaseWrites(records,blocks);
                return new Pending<>(worldKey,target,digest,chunk,false,tiles,spawns,physics);
            }
            String digest = PlacementDigest.compute(records, target);
            if (projectedDigest != null && !projectedDigest.equals(digest)) {''')
s=once(s,'''        default void rememberProjectedBaseWrites(List<PlacementRecord> records) { }''','''        default void rememberProjectedBaseWrites(List<PlacementRecord> records) { }
        default void rememberProjectedBaseWrites(List<PlacementRecord> records,NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> blocks){rememberProjectedBaseWrites(records);}''')
p.write_text(s)
p=P/"stage366-single-pass-readback/PnxChunkHandle.java";s=p.read_text()
a="    static boolean requiresDurableProjectionReadback(boolean boundImmutable, boolean diagnostic, boolean isolated) {"
s=once(s,a,'''    private static final java.util.concurrent.atomic.AtomicLong TARGET_MASK_SHADOWS=new java.util.concurrent.atomic.AtomicLong();
    @Override public void rememberProjectedBaseWrites(List<org.powernukkitx.terra.crosschunk.journal.PlacementRecord> records,
            NavigableMap<PlacementProjection.Position,PlacementProjection.Winner> blocks){
        projectedBaseCells.clear();diagnosticDurableProjection=null;
        Level level=chunk.getLevel();
        boolean boundImmutable=level!=null&&level.getGenerator() instanceof TerraGenerator terra&&terra.usesScopedPlayerViewStages();
        if(requiresDurableProjectionReadback(boundImmutable,Boolean.getBoolean("pnxterra.testOnly.verifyDurableProjection"),Boolean.getBoolean("pnxterra.journal.heap.testOnlyAllowHeapOnly"))){
            diagnosticDurableProjection=PnxDurableProjectionReadback.capture(position(),chunk.getDimensionData().getMinHeight(),chunk.getDimensionData().getMaxHeight(),blocks);
        }
        for(var p:blocks.keySet()){
            if(!position().equals(ChunkPos.fromBlock(p.x(),p.z())))throw new IllegalArgumentException("Projection write outside target");
            if(p.layer()!=0)continue;
            if(p.y()<chunk.getDimensionData().getMinHeight()||p.y()>chunk.getDimensionData().getMaxHeight())throw new IllegalArgumentException("Projection write outside declared height");
            projectedBaseCells.set(index(p.x(),p.y(),p.z()));
        }
        if(Boolean.getBoolean("pnxterra.fixture.targetProjectionPlanShadow")&&TARGET_MASK_SHADOWS.getAndIncrement()<128){
            var expected=new java.util.BitSet();
            for(var record:records)for(var w:record.writes())if(w.layer()==0&&(w.x()>>4)==chunk.getX()&&(w.z()>>4)==chunk.getZ())expected.set(index(w.x(),w.y(),w.z()));
            if(!expected.equals(projectedBaseCells))throw new IllegalStateException("Target projection base mask differs");
        }
    }
'''+a)
p.write_text(s)
