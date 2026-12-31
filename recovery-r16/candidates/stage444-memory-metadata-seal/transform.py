from pathlib import Path
S=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal")
def once(s,a,b):
 if s.count(a)!=1:raise SystemExit("Stage444 exact preimage "+a[:160]+" count="+str(s.count(a)))
 return s.replace(a,b)
p=S/"JournalShardedIndex.java";s=p.read_text()
s=once(s,"import java.util.Map;","import java.util.Map;\nimport java.util.NavigableMap;")
s=once(s,"    private boolean thinMemory;","    private boolean thinMemory;\n    private final boolean fullTailMemory=Boolean.getBoolean(\"pnxterra.fixture.fullTailMemory\");")
s=once(s,"            thinLimit=THIN_CAP;","            thinLimit=fullTailMemory?64L*1024*1024:THIN_CAP;")
s=once(s,'thinMemory=true;System.out.printf("P121_THIN_MEMORY_ADMITTED weight=%d%n",thinLimit);','thinMemory=true;System.out.printf("P121_THIN_MEMORY_ADMITTED weight=%d%n",thinLimit);if(fullTailMemory)System.out.printf("P121_FULL_TAIL_ADMITTED weight=%d%n",thinLimit);')
s=once(s,'private boolean thinPath(Path p){return thinMemory&&root.relativize(p).getName(0).toString().equals("placements");}','private boolean thinPath(Path p){return thinMemory&&(fullTailMemory||root.relativize(p).getName(0).toString().equals("placements"));}')
s=once(s,"        if(family.equals(\"placements\")){\n            lock.lock();","        if(fullTailMemory||family.equals(\"placements\")){\n            lock.lock();")
s=once(s,'''        for(var e:rows.entrySet()){
            String id=e.getKey();byte[] value=e.getValue();''','''        if(root.relativize(path).getName(0).toString().equals("placements"))for(var e:rows.entrySet()){
            String id=e.getKey();byte[] value=e.getValue();''')
s=once(s,"    private long logicalShardBytes(Path p)throws IOException{",'''    /** A one-owner detached map of exact live, WAL-derived metadata. Its
     * existing independently admitted lease follows the rows until the COW
     * transaction exits; no memory is borrowed from the roll recovery scope.
     * Only called under the owning composite journal lock immediately before
     * marking that instance poisoned/closing its old native resources.
     */
    static final class TailMetadataSnapshot implements AutoCloseable{
        private final NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> rows;
        private final JournalHeapBudget.Lease lease;
        private boolean closed;
        TailMetadataSnapshot(NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> rows,JournalHeapBudget.Lease lease){
            this.rows=rows;this.lease=lease;
        }
        NavigableMap<CowNativeIndex.Key,TreeMap<String,byte[]>> rows(){
            if(closed)throw new IllegalStateException("closed metadata snapshot");return rows;
        }
        @Override public void close(){if(!closed){closed=true;rows.clear();lease.close();}}
    }
    TailMetadataSnapshot detachFullMetadataForComposite()throws IOException{
        lock.lock();try{
            ensureOpen();if(!fullTailMemory||!thinMemory)return null;
            if(mountedBase==null||unpublishedRecovery||!rebuildableWalLive||thinLease==null||thinBytes!=totalBytes)
                throw new IOException("Full active metadata not exclusively memory-owned");
            if(!CowNativeIndex.files(root).isEmpty())throw new IOException("Unexpected physical shard during full memory seal");
            var result=new TreeMap<CowNativeIndex.Key,TreeMap<String,byte[]>>();
            long bytes=0L,rows=0L;
            for(var item:thinShards.entrySet()){
                Path rel=root.relativize(item.getKey());
                if(rel.getNameCount()!=3)throw new IOException("Memory shard route depth");
                String family=rel.getName(0).toString(),hi=rel.getName(1).toString(),lo=rel.getName(2).toString();
                validateFamily(family);
                if(!hi.matches("0[0-9a-f]")||!lo.matches("[0-9a-f]{2}\\\\.idx"))throw new IOException("Memory shard route name");
                int id=(Integer.parseInt(hi,16)<<8)+Integer.parseInt(lo.substring(0,2),16);
                if(family.equals("placements"))continue; // independent verified WAL stable locator
                var key=new CowNativeIndex.Key(family,id);
                var shard=item.getValue();
                if(result.put(key,shard.rows())!=null)throw new IOException("Duplicate memory shard");
                bytes=Math.addExact(bytes,shard.bytes());rows=Math.addExact(rows,shard.rows().size());
            }
            var snapshot=new TailMetadataSnapshot(result,thinLease);
            // Transfer the original rows and their lease. The old index is
            // never read again, and CURRENT has not advanced yet.
            thinMemory=false;thinLease=null;thinShards.clear();thinBytes=thinWeight=0;
            System.out.printf("P121_FULL_TAIL_SNAPSHOT shards=%d rows=%d bytes=%d%n",result.size(),rows,bytes);
            return snapshot;
        }finally{lock.unlock();}
    }
    private long logicalShardBytes(Path p)throws IOException{''')
p.write_text(s)
p=S/"PlacementJournal.java";s=p.read_text()
s=once(s,'''                var c=readOnlyMount.composite();var state=mountedStateForRolloverFixture();Path overlay=mountedOverlayForFixture();
                poisoned=true;nativeResourcesOpen=false;''','''                var c=readOnlyMount.composite();var state=mountedStateForRolloverFixture();Path overlay=mountedOverlayForFixture();
                try(var memorySnapshot=placementStore.detachFullMetadataForComposite()){
                poisoned=true;nativeResourcesOpen=false;''')
s=once(s,"c.session().advanceNative(IncrementalEpoch.NONE,(previous,segment,sha)->CompositeEpoch.prepare(c.authority(),previous,segment,sha,overlay,state));","c.session().advanceNative(IncrementalEpoch.NONE,(previous,segment,sha)->memorySnapshot==null?CompositeEpoch.prepare(c.authority(),previous,segment,sha,overlay,state):CompositeEpoch.prepareMemory(c.authority(),previous,segment,sha,memorySnapshot.rows(),state));")
s=once(s,'''                    if(deferred!=null){try{submitDerived(deferred);}catch(IOException x){poisoned=true;throw x;}}
                }
            }finally{lock.unlock();}''','''                    if(deferred!=null){try{submitDerived(deferred);}catch(IOException x){poisoned=true;throw x;}}
                }
                } // exact detached metadata lease kept through CURRENT and roll
            }finally{lock.unlock();}''')
p.write_text(s)
p=Path("recovery-r16/candidates/stage397-compact-locator-capacity/CompositeEpoch.java");s=p.read_text()
s=once(s,''' static IncrementalEpoch.Projection prepare(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta,IncrementalEpoch.NativeState nativeState)throws IOException{
  try(var packed=PackedCowObjects.begin()){''',''' static IncrementalEpoch.Projection prepare(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta,IncrementalEpoch.NativeState nativeState)throws IOException{
  return prepareSelected(dir,previous,seg,rootSha,nativeDelta,null,nativeState);
 }
 static IncrementalEpoch.Projection prepareMemory(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Map<CowNativeIndex.Key,TreeMap<String,byte[]>> memoryDelta,IncrementalEpoch.NativeState nativeState)throws IOException{
  Objects.requireNonNull(memoryDelta);req(memoryDelta.keySet().stream().noneMatch(k->k.family().equals("placements")),"Memory delta contains local spool pointers");
  return prepareSelected(dir,previous,seg,rootSha,null,memoryDelta,nativeState);
 }
 static IncrementalEpoch.Projection prepareSelected(Path dir,IncrementalEpoch.Current previous,IncrementalEpoch.Segment seg,String rootSha,Path nativeDelta,Map<CowNativeIndex.Key,TreeMap<String,byte[]>> memoryDelta,IncrementalEpoch.NativeState nativeState)throws IOException{
  try(var packed=PackedCowObjects.begin()){''')
s=once(s,'if(prior==null){m=CowNativeIndex.build(nativeDelta,dir.resolve("metadata"),id,true);l=CowNativeIndex.buildRows(delta,dir.resolve("locator"),id);}','if(prior==null){m=memoryDelta==null?CowNativeIndex.build(nativeDelta,dir.resolve("metadata"),id,true):CowNativeIndex.buildRows(memoryDelta,dir.resolve("metadata"),id);l=CowNativeIndex.buildRows(delta,dir.resolve("locator"),id);}')
s=once(s,'var mr=CowNativeIndex.merge(dir.resolve("metadata"),prior.metadata(),nativeDelta,id,true);m=mr.trust();','var mr=memoryDelta==null?CowNativeIndex.merge(dir.resolve("metadata"),prior.metadata(),nativeDelta,id,true):CowNativeIndex.mergeRows(dir.resolve("metadata"),prior.metadata(),memoryDelta,id);m=mr.trust();')
s=once(s,"  requireMountable(m.bytes(),l.bytes());","  requireMountable(m.bytes(),l.bytes());\n  if(memoryDelta!=null)System.out.printf(\"P121_FULL_TAIL_SEAL shards=%d metadata=%d locator=%d%n\",memoryDelta.size(),m.bytes(),l.bytes());")
p.write_text(s)
