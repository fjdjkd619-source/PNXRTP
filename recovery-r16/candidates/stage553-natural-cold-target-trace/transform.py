from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage530 exact preimage "+a[:100]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=Path("recovery-r16/candidates/stage366-single-pass-readback/PnxDurableProjectionReadback.java");s=p.read_text()
a='''        if(!exact){if(proof.details!=null)System.out.printf("P121_PROJECTION_RAW_MISMATCH chunk=%d,%d cells=%d mismatches=%d%n",proof.chunk.x(),proof.chunk.z(),proof.cells(),mismatch);throw new IOException("Durable prephysics projected-cell hash mismatch "+proof.chunk+" cells="+proof.cells());}'''
s=once(s,a,a+'''
        if(Boolean.getBoolean("pnxterra.fixture.refinedRootCompare")&&Math.abs((long)proof.chunk.x())<=4&&Math.abs((long)proof.chunk.z())<=4)
            System.out.printf("P121_REFINED_RAW_PROOF x=%d z=%d cells=%d sha=%s%n",proof.chunk.x(),proof.chunk.z(),proof.cells(),proof.sha256());''')
p.write_text(s)
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.java");s=p.read_text()
a='''            journalOperation(journal, () -> journal.appendChunkApplied(worldKey, prepared.target, prepared.digest));'''
s=once(s,a,a+'''
            if(Boolean.getBoolean("pnxterra.fixture.refinedRootCompare")&&Math.abs((long)prepared.target.x())<=4&&Math.abs((long)prepared.target.z())<=4)
                System.out.printf("P121_REFINED_ACK_PROOF x=%d z=%d sha=%s%n",prepared.target.x(),prepared.target.z(),prepared.digest);''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage366-single-pass-readback/PnxChunkHandle.java");s=p.read_text()
s=once(s,'''        List<DecodedWrite> decoded = new ArrayList<>(projection.size());''','''        traceProjectionLifecycle("apply-start",projection.size());
        List<DecodedWrite> decoded = new ArrayList<>(projection.size());''')
s=once(s,'''        chunk.recalculateHeightMap();
        chunk.setLightPopulated(false);''','''        traceProjectionLifecycle("apply-verified",decoded.size());
        chunk.recalculateHeightMap();
        chunk.setLightPopulated(false);''')
s=once(s,'''        projectedBaseCells.clear();
        diagnosticDurableProjection = null;''','''        traceProjectionLifecycle("remember",records.size());
        projectedBaseCells.clear();
        diagnosticDurableProjection = null;''')
s=once(s,'''    @Override
    public void saveDurably() throws IOException {''','''    private void traceProjectionLifecycle(String phase,int size) {
        if(Boolean.getBoolean("pnxterra.fixture.projectionDetails")&&chunk.getX()==17&&chunk.getZ()==4)
            System.out.printf("P121_TARGET_PROJECTION_LIFECYCLE chunk=17,4 phase=%s size=%d identity=%d native=%s marker=%s thread=%s%n",
                phase,size,System.identityHashCode(chunk),chunk.getGenerationState(),
                chunk.getExtraData().contains("pnxterra:projection-v1"),Thread.currentThread().getName());
    }
    @Override
    public void saveDurably() throws IOException {
        traceProjectionLifecycle("durable-start",diagnosticDurableProjection==null?0:diagnosticDurableProjection.cells());''')
p.write_text(s)
