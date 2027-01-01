from pathlib import Path
from hashlib import sha256
p=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java")
s=p.read_text()
expected="1d4a2cfb5fbe38e23bb8d76fd49a8b9dec5174b6d22ca3810d70b534ce5c2718"
assert sha256(s.encode()).hexdigest()==expected,("journal exact post629 preimage",sha256(s.encode()).hexdigest())
def replace_once(a,b):
 global s
 assert s.count(a)==1,("exact anchor",a,s.count(a))
 s=s.replace(a,b)
replace_once("""            Long existingSequence = readAnchorSequence("started-anchors", id);
            if (existingSequence != null) return existingSequence;
            ensureAnchorCapacity(id);""","""            Long existingSequence = readAnchorSequence("started-anchors", id);
            if (existingSequence != null) return existingSequence;
            ensureAnchorCapacityFromLockedObservation(id,true,false);""")
replace_once("""            boolean newIdentity = readAnchorSequence("started-anchors", id) == null;
            ensureAnchorCapacity(id);""","""            boolean newIdentity = readAnchorSequence("started-anchors", id) == null;
            ensureAnchorCapacityFromLockedObservation(id,newIdentity,true);""")
# Exact method-local finally; no change to unrelated append/replay paths.
for name in ("appendAnchorStarted","appendAnchorCompleted"):
 start=s.index("    public long "+name+"(")
 end=s.index("\n    }",start)
 part=s[start:end]
 a="        } finally { lock.unlock(); }"
 assert part.count(a)==1,(name,"exact finally",part.count(a))
 s=s[:start]+part.replace(a,"""        } finally {
            lock.unlock();
            if(!lock.isHeldByCurrentThread()) AnchorCapacityReuseTrace.afterUnlock();
        }""")+s[end:]
old="""    private void ensureAnchorCapacity(AnchorId id) throws IOException {
        if (readAnchorSequence("started-anchors", id) == null && startedAnchorCount >= MAX_RETAINED_ANCHORS)
            throw capacityExceeded("started-anchor index", startedAnchorCount, MAX_RETAINED_ANCHORS);
    }"""
replace_once(old,old+"""
    /** Only the two live append call sites: same journal lock, same AnchorId,
     * no intervening publication or maintenance. Replay continues the old method.
     * The primary native row read and actual retained-capacity check are mandatory. */
    private void ensureAnchorCapacityFromLockedObservation(AnchorId id,boolean observedNew,boolean completing) throws IOException {
        if(!lock.isHeldByCurrentThread())throw new IllegalStateException("anchor capacity observation outside journal lock");
        if(!AnchorCapacityReuseTrace.ENABLED&&!AnchorCapacityReuseTrace.TRACE){
            ensureAnchorCapacity(id);
            return;
        }
        // Never reuse across journal calls, epochs, or unlocked boundaries.
        boolean verify=!AnchorCapacityReuseTrace.ENABLED||AnchorCapacityReuseTrace.shadowThisCall();
        if(verify){
            boolean second=readAnchorSequence("started-anchors",id)==null;
            if(second!=observedNew)throw new IOException("Started-anchor index changed under exclusive journal lock");
        }
        AnchorCapacityReuseTrace.record(completing,observedNew,verify);
        if(observedNew&&startedAnchorCount>=MAX_RETAINED_ANCHORS)
            throw capacityExceeded("started-anchor index",startedAnchorCount,MAX_RETAINED_ANCHORS);
    }
""")
p.write_text(s)
print("P121_ANCHOR_CAPACITY_SOURCE",expected,sha256(s.encode()).hexdigest())
