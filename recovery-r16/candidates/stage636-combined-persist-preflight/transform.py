from pathlib import Path
from hashlib import sha256
base=Path("PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk")
def change(path,expected,changes):
 p=base/path;s=p.read_text()
 if expected: assert sha256(s.encode()).hexdigest()==expected,(path,"exact preimage",sha256(s.encode()).hexdigest(),expected)
 before=sha256(s.encode()).hexdigest()
 for old,new in changes:
  assert s.count(old)==1,(path,"exact anchor",s.count(old))
  s=s.replace(old,new)
 p.write_text(s)
 print("P121_PERSIST_PREFLIGHT_SOURCE",path,before,sha256(s.encode()).hexdigest())

oldDigest="""    public String placementDigestFor(ChunkPos target) throws IOException {
        lock.lock();
        try {
            ensureOpen();
            return placementDigestForUnsafe(target);
        } finally {
            lock.unlock();
        }
    }"""
newDigest="""    public String placementDigestFor(ChunkPos target) throws IOException {
        long before=PersistPreflightTrace.beforeLock();
        lock.lock();
        long entered=PersistPreflightTrace.acquired(before);
        try {
            ensureOpen();
            PersistPreflightTrace.digest();
            return placementDigestForUnsafe(target);
        } finally {
            long end=before==0?0:System.nanoTime();
            lock.unlock();
            PersistPreflightTrace.afterUnlock(before,entered,end);
        }
    }

    /** One exact pre-save snapshot. Does NOT authorize publication after native save.
     * Same digest calculation and applied-index read as separate calls, same order;
     * skip ACK lookup on stale digest just as the caller did before. */
    public enum PreparedPersistenceCheck { STALE, ALREADY_APPLIED, READY }
    public PreparedPersistenceCheck checkPreparedPersistence(String worldKey,ChunkPos target,String expectedDigest)throws IOException{
        long before=PersistPreflightTrace.beforeLock();
        lock.lock();
        long entered=PersistPreflightTrace.acquired(before);
        try {
            ensureOpen();
            PersistPreflightTrace.digest();
            String currentDigest=placementDigestForUnsafe(target);
            if(!currentDigest.equals(expectedDigest))return PreparedPersistenceCheck.STALE;
            // Keep the original isChunkApplied ensureOpen/index-failure contract.
            try {
                ensureOpen();
                PersistPreflightTrace.ack();
                AppliedChunkState state=readAppliedChunkState(new ChunkId(worldKey,target));
                return state!=null&&expectedDigest.equals(state.digest())?PreparedPersistenceCheck.ALREADY_APPLIED:PreparedPersistenceCheck.READY;
            }catch(IOException failure){throw new IllegalStateException("Could not read applied-chunk index",failure);}
        } finally {
            long end=before==0?0:System.nanoTime();
            lock.unlock();
            PersistPreflightTrace.afterUnlock(before,entered,end);
        }
    }"""
oldAck="""    public boolean isChunkApplied(String worldKey, ChunkPos target, String digest) {
        lock.lock();
        try {
            ensureOpen();
            AppliedChunkState state = readAppliedChunkState(new ChunkId(worldKey, target));
            return state != null && digest.equals(state.digest());
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read applied-chunk index", failure);
        } finally { lock.unlock(); }
    }"""
newAck="""    public boolean isChunkApplied(String worldKey, ChunkPos target, String digest) {
        long before=PersistPreflightTrace.beforeLock();
        lock.lock();
        long entered=PersistPreflightTrace.acquired(before);
        try {
            ensureOpen();
            PersistPreflightTrace.ack();
            AppliedChunkState state = readAppliedChunkState(new ChunkId(worldKey, target));
            return state != null && digest.equals(state.digest());
        } catch (IOException failure) {
            throw new IllegalStateException("Could not read applied-chunk index", failure);
        } finally {
            long end=before==0?0:System.nanoTime();
            lock.unlock();
            PersistPreflightTrace.afterUnlock(before,entered,end);
        }
    }"""
change("journal/PlacementJournal.java","1d4a2cfb5fbe38e23bb8d76fd49a8b9dec5174b6d22ca3810d70b534ce5c2718",[(oldDigest,newDigest),(oldAck,newAck)])
# Exact post-stage414 timing anchor. Leave post-native save appendChunkApplied untouched.
old="""        long timingBegin=System.nanoTime();
        String currentDigest = journalOperation(journal, () -> journal.placementDigestFor(prepared.target));
        long timingPreEnd=System.nanoTime();
        if (!currentDigest.equals(prepared.digest))
            throw new IOException("Projection changed after prepare; refusing to publish stale target " + prepared.target);
        if (journalRead(journal, () -> journal.isChunkApplied(worldKey, prepared.target, prepared.digest))) return;"""
new="""        long timingBegin=System.nanoTime();
        try (var trace=org.powernukkitx.terra.crosschunk.journal.PersistPreflightTrace.begin()) {
            PlacementJournal.PreparedPersistenceCheck checked;
            if(org.powernukkitx.terra.crosschunk.journal.PersistPreflightTrace.ENABLED) {
                checked=journalOperation(journal,()->journal.checkPreparedPersistence(worldKey,prepared.target,prepared.digest));
            } else {
                String currentDigest=journalOperation(journal,()->journal.placementDigestFor(prepared.target));
                checked=!currentDigest.equals(prepared.digest)?PlacementJournal.PreparedPersistenceCheck.STALE
                    :journalRead(journal,()->journal.isChunkApplied(worldKey,prepared.target,prepared.digest))
                    ?PlacementJournal.PreparedPersistenceCheck.ALREADY_APPLIED:PlacementJournal.PreparedPersistenceCheck.READY;
            }
            if(checked==PlacementJournal.PreparedPersistenceCheck.STALE){
                if(trace!=null)trace.result("stale");
                // Same original checked exception, outside journal failure classification.
                throw new IOException("Projection changed after prepare; refusing to publish stale target " + prepared.target);
            }
            if(checked==PlacementJournal.PreparedPersistenceCheck.ALREADY_APPLIED){
                if(trace!=null)trace.result("applied");
                return;
            }
            if(trace!=null)trace.result("ready");
        }
        // Both fixture arms report preMs for the entire exact pre-save snapshot now,
        // nativeMs no longer includes the separate applied-index read.
        long timingPreEnd=System.nanoTime();"""
change("finalize/ChunkFinalizationCoordinator.java",None,[(old,new)])
