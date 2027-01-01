from pathlib import Path
from hashlib import sha256
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
expected="22852e3ca8a152b424578aa115f01689844eef81cbf2c864c98be7251647f9aa"
if sha256(s.encode()).hexdigest()!=expected:raise SystemExit("Stage621 exact full PlacementJournal preimage mismatch: "+sha256(s.encode()).hexdigest())
def once(a,b):
 global s
 if s.count(a)!=1:raise SystemExit("Stage621 exact anchor mismatch: "+a[:160])
 s=s.replace(a,b)
once("    private boolean closed;\n    private boolean nativeResourcesOpen=true;",
"""    private volatile boolean closed;
    private volatile boolean nativeResourcesOpen=true;
    // Never resets on this journal instance, even during close-time rollover.
    private volatile boolean anchorReceiptClosing;
    private volatile AnchorCompletionReceiptCache anchorReceipts;
    private void activateAnchorReceipts(){
        if(anchorReceipts!=null&&!anchorReceiptClosing&&!closed&&!poisoned&&
           nativeResourcesOpen&&derivedRetirementFailure.get()==null)
            anchorReceipts.activate(readOnlyMount.world(),channel,processLock);
    }
    private void retireAnchorReceipts(){if(anchorReceipts!=null)anchorReceipts.retire();}
    private boolean anchorReceiptHealthy(AnchorCompletionReceiptCache cache,AnchorCompletionReceiptCache.Generation generation){
        return generation!=null&&!anchorReceiptClosing&&!closed&&!poisoned&&nativeResourcesOpen&&
               derivedRetirementFailure.get()==null&&generation.open()&&cache.current()==generation;
    }""")
once("    private boolean poisoned;","    private volatile boolean poisoned;")
once("            journal.runtimeRollBytes=limit;journal.ownsCompositeSession=true;",
"""            journal.runtimeRollBytes=limit;journal.ownsCompositeSession=true;
            if(AnchorCompletionReceiptCache.ENABLED){
                journal.anchorReceipts=new AnchorCompletionReceiptCache();
                journal.activateAnchorReceipts();
            }
            if(AnchorCompletionReceiptCache.TRACE)
                AnchorCompletionReceiptCache.marker("P121_ANCHOR_RECEIPT_EFFECTIVE enabled="+(journal.anchorReceipts!=null));""")
once("                try(var memorySnapshot=placementStore.detachFullMetadataForComposite()){\n                poisoned=true;nativeResourcesOpen=false;",
"""                // Invalidate before any ownership/detachment. No old generation can
                // become current again, including a failed roll before publication.
                retireAnchorReceipts();
                try(var memorySnapshot=placementStore.detachFullMetadataForComposite()){
                poisoned=true;nativeResourcesOpen=false;""")
once("                } // exact detached metadata lease kept through CURRENT and roll\n            }finally{lock.unlock();}",
"""                } // exact detached metadata lease kept through CURRENT and roll
                activateAnchorReceipts(); // only fully successful new epoch, never close
            }finally{lock.unlock();}""")
# Prepare before durability; publish only after successful native projection/counters.
once("""            AnchorId id = new AnchorId(worldKey, anchor);
            Long completedSequence = readAnchorSequence("completed-anchors", id);
            if (completedSequence != null) return completedSequence;
            boolean newIdentity = readAnchorSequence("started-anchors", id) == null;""",
"""            AnchorId id = new AnchorId(worldKey, anchor);
            Long completedSequence = readAnchorSequence("completed-anchors", id);
            if (completedSequence != null) return completedSequence;
            boolean receiptOwner=lock.getHoldCount()==1;
            boolean newIdentity = readAnchorSequence("started-anchors", id) == null;""")
once("            byte[] payload = encodeCurrentEvent(new JournalEvent.AnchorCompleted(sequence, worldKey, anchor));\n            appendFrame(payload);",
"""            byte[] payload = encodeCurrentEvent(new JournalEvent.AnchorCompleted(sequence, worldKey, anchor));
            var receiptCache=receiptOwner?anchorReceipts:null;
            var positiveReceipt=receiptCache==null?null:receiptCache.prepare(worldKey,anchor,sequence);
            appendFrame(payload);""")
needle="""            if (newIdentity) retainedIdentityBytes += identityBytes;
            nextSequence++;
            return sequence;
        } finally { lock.unlock(); }
    }

    /**
     * Compatibility/test snapshot materializer"""
once(needle,"""            if (newIdentity) retainedIdentityBytes += identityBytes;
            nextSequence++;
            // WAL force, history append and exact completed index/counters all
            // finished before release-publication. Nothing speculative or negative.
            if(receiptCache!=null)receiptCache.publish(positiveReceipt);
            return sequence;
        } finally { lock.unlock(); }
    }

    /**
     * Compatibility/test snapshot materializer""")
once("""    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {
        lock.lock();
        try {
            ensureOpen(); return readAnchorSequence("completed-anchors", new AnchorId(worldKey, anchor)) != null; }
        catch (IOException failure) { throw new IllegalStateException("Could not read completed-anchor index", failure); }
        finally { lock.unlock(); }
    }""",
"""    public boolean isAnchorCompleted(String worldKey, ChunkPos anchor) {
        var trace=AnchorCompletionReceiptCache.trace();
        long start=trace==null?0:System.nanoTime();
        var cache=anchorReceipts;
        var generation=cache==null?null:cache.current();
        AnchorCompletionReceiptCache.Entry hit=null;
        if(cache!=null&&!lock.isHeldByCurrentThread()&&anchorReceiptHealthy(cache,generation)){
            hit=cache.exact(generation,worldKey,anchor);
            // Revalidate after acquiring the immutable receipt. Poison/close are
            // volatile, failure latch monotonic, generation reference never ABA.
            if(hit!=null&&anchorReceiptHealthy(cache,generation)){
                if(trace==null||!trace.shadowHit()){
                    if(trace!=null)trace.record(start,0,true,true,false);
                    return true;
                }
            }else hit=null;
        }
        long waitStart=trace==null?0:System.nanoTime();
        lock.lock();
        long wait=trace==null?0:System.nanoTime()-waitStart;
        boolean completed,shadow;
        try {
            ensureOpen();
            Long actual=readAnchorSequence("completed-anchors", new AnchorId(worldKey, anchor));
            shadow=hit!=null&&anchorReceiptHealthy(cache,generation);
            if(shadow&&(actual==null||actual.longValue()!=hit.sequence())){
                retireAnchorReceipts();poisoned=true;
                throw new IOException("Stage621 authoritative completion receipt differs from exact native index");
            }
            completed=actual!=null;
        }catch(IOException failure){throw new IllegalStateException("Could not read completed-anchor index",failure);}
        finally{lock.unlock();}
        // Measurement output is not part of journal lock ownership in either arm.
        if(trace!=null)trace.record(start,wait,false,completed,shadow);
        return completed;
    }""")
once("    @Override public void close() throws IOException {\n        if(!ownsCompositeSession){closeNative();return;}",
"""    @Override public void close() throws IOException {
        anchorReceiptClosing=true;retireAnchorReceipts();
        if(!ownsCompositeSession){closeNative();return;}""")
once("            closed = true;\n            if(!nativeResourcesOpen)return;nativeResourcesOpen=false;",
"""            closed = true;retireAnchorReceipts();
            if(!nativeResourcesOpen)return;nativeResourcesOpen=false;""")
actual=sha256(s.encode()).hexdigest()
if actual!="0d3532a667eaf6fe7b969e62fc80b195520c6393a548e688f769628cb18a6347":raise SystemExit("Stage621 exact postimage mismatch: "+actual)
p.write_text(s)
print("P121_ANCHOR_RECEIPT_SOURCE_SHA",actual)
