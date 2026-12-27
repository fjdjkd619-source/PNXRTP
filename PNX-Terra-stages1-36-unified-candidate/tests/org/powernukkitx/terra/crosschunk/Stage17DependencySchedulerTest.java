package org.powernukkitx.terra.crosschunk;

import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicBoolean;

public final class Stage17DependencySchedulerTest {
    public static void main(String[] args) throws Exception {
        check(CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(0,0),0,0).equals(Set.of(new ChunkPos(0,0))),"zero reach anchor set");
        check(CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(0,0),256,256).size()==1089,
                "256-block runtime fallback remains within the dependency fan-out budget");
        boolean excessiveEnvelopeRejected=false;
        try {
            CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(0,0),4096,4096);
        } catch (IllegalArgumentException expectedFailure) {
            excessiveEnvelopeRejected=expectedFailure.getMessage().contains("safety limit");
        }
        check(excessiveEnvelopeRejected,"extreme dependency envelope is rejected before anchor-set allocation");
        Set<ChunkPos> neg=CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(-1,-1),16,16);
        check(neg.contains(new ChunkPos(-2,-2))&&neg.contains(new ChunkPos(-1,-1))&&neg.contains(new ChunkPos(0,0)),"negative and positive overlap envelope");
        for(int targetX=-5;targetX<=5;targetX++)for(int targetZ=-5;targetZ<=5;targetZ++)
            for(int reach:new int[]{0,1,15,16,30,46,256}){
                ChunkPos target=new ChunkPos(targetX,targetZ);
                check(CrossChunkDependencyScheduler.expectedAnchors(target,reach,reach)
                                .equals(referenceAnchors(target,reach,reach)),
                        "compact envelope preserves conservative geometry at "+target+" reach="+reach);
            }

        Path journalRoot=Files.createTempDirectory("pnx-stage17-");
        Path wal=journalRoot.resolve("world.wal");
        try(PlacementJournal journal=new PlacementJournal(wal)){
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal);
            Set<ChunkPos> expected=CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(0,0),0,0);
            CompletableFuture<Void> ready=scheduler.registerTarget(new ChunkPos(0,0),0,0);
            check(!ready.isDone(),"target initially blocked");
            CrossChunkDependencyScheduler.AnchorSession session=scheduler.openAnchor(new ChunkPos(0,0));
            var ticket=session.beginPlacement();
            var secondTicket=session.beginPlacement();
            check(ticket.ordinal()==0L && secondTicket.ordinal()==1L, "root placements receive unique per-anchor ordinals");
            secondTicket.abort();
            var mismatchedTicket=session.beginPlacement();
            long sequenceBeforeMismatch=journal.lastSequence();
            boolean ordinalMismatchRejected=false;
            try {
                PlacementKey wrongOrdinal=new PlacementKey("world",1,new ChunkPos(0,0),"feature-mismatch","structure",2,64,2,0,3);
                mismatchedTicket.commit(new PlacementRecord(wrongOrdinal,List.of()));
            } catch(IllegalArgumentException expectedFailure) {
                ordinalMismatchRejected=true;
            }
            check(ordinalMismatchRejected,"ticket rejects a journal record carrying another placement ordinal");
            check(journal.lastSequence()==sequenceBeforeMismatch,"ordinal mismatch is rejected before any WAL append");
            mismatchedTicket.abort();
            session.finishPopulation();
            check(!ready.isDone(),"population cannot complete with in-flight root placement");
            PlacementKey key=new PlacementKey("world",1,new ChunkPos(0,0),"feature","structure",1,64,1,0,0);
            ticket.commit(new PlacementRecord(key,List.of(new BlockWrite(1,64,1,0,"stone".getBytes(StandardCharsets.UTF_8)))));
            check(ready.isDone(),"target releases only after durable placement and anchor marker");
            check(scheduler.isAnchorComplete(new ChunkPos(0,0)),"anchor marker persisted");
        }
        try(PlacementJournal recovered=new PlacementJournal(wal)){
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",recovered);
            CompletableFuture<Void> ready=scheduler.registerTarget(new ChunkPos(0,0),0,0);
            check(ready.isDone(),"completed dependencies restored after restart");
        }
        Path wideWal=journalRoot.resolve("wide-world.wal");
        Set<ChunkPos> wideAnchors=CrossChunkDependencyScheduler.expectedAnchors(new ChunkPos(0,0),16,16);
        check(wideAnchors.size()==9,"wide dependency envelope includes all overlapping anchor chunks");
        try(PlacementJournal journal=new PlacementJournal(wideWal)){
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal);
            int precompleted=0;
            for(ChunkPos anchor:wideAnchors){
                if(precompleted==4)break;
                scheduler.openAnchor(anchor).finishPopulation();
                precompleted++;
            }
            check(precompleted==4,"four source anchors are durably complete before restart");
        }
        try(PlacementJournal journal=new PlacementJournal(wideWal)){
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal);
            var ready=scheduler.registerTarget(new ChunkPos(0,0),16,16,false);
            check(!ready.isDone(),"recovered completed anchors do not release an incomplete target barrier");
            int completed=4;
            for(ChunkPos anchor:wideAnchors){
                if(completed>=wideAnchors.size())break;
                if(journal.isAnchorCompleted("world",anchor))continue;
                scheduler.openAnchor(anchor).finishPopulation();
                completed++;
                if(completed<wideAnchors.size())check(!ready.isDone(),"target remains blocked until every source anchor completes");
            }
            check(ready.isDone(),"wide target barrier releases after final source anchor");
        }

        // Non-square envelope crosses multiple BitSet words. Preserve holes and row order.
        var offsetTarget = new ChunkPos(-21, 7);
        var ordered = new ArrayList<>(CrossChunkDependencyScheduler.expectedAnchors(offsetTarget, 256, 32));
        var pending = new ArrayList<>(ordered);
        List<ChunkPos> submitted = new CopyOnWriteArrayList<>();
        try (var journal = new PlacementJournal(journalRoot.resolve("holes.wal"));
             var scheduler = new CrossChunkDependencyScheduler("world", journal, anchor -> submitted.add(anchor))) {
            for (int index : new int[]{0, 4, 5, 63, 64, 65, 127, 128, 164}) {
                ChunkPos anchor = ordered.get(index);
                scheduler.openAnchor(anchor).finishPopulation();
                pending.remove(anchor);
            }
            var ready = scheduler.registerTarget(offsetTarget, 256, 32, true);
            check(submitted.equals(pending), "only clear bits requested in row order");
            scheduler.registerTarget(offsetTarget, 256, 32, true);
            check(submitted.equals(pending), "no repeated accepted requests");
            for (ChunkPos anchor : pending) {
                check(!ready.isDone(), "missing source must block asymmetric barrier");
                scheduler.openAnchor(anchor).finishPopulation();
            }
            ready.get(2, TimeUnit.SECONDS);
        }

        Path requestWal=journalRoot.resolve("request-world.wal");
        try(PlacementJournal journal=new PlacementJournal(requestWal)){
            AtomicInteger attempts=new AtomicInteger();
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal,
                    anchor -> attempts.incrementAndGet()>1);
            scheduler.registerTarget(new ChunkPos(0,0),0,0,false);
            check(attempts.get()==0,"dependency-prefetch registration does not recurse");
            scheduler.activateTarget(new ChunkPos(0,0));
            check(attempts.get()==1,"activation retries one missing source anchor");
            scheduler.activateTarget(new ChunkPos(0,0));
            check(attempts.get()==2,"queue-rejected anchor can be requested again");
        }

        Path activeWal=journalRoot.resolve("active-world.wal");
        try(PlacementJournal journal=new PlacementJournal(activeWal)){
            AtomicInteger requests=new AtomicInteger();
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal,
                    anchor -> { requests.incrementAndGet(); return true; });
            var activeSession=scheduler.openAnchor(new ChunkPos(0,0));
            CompletableFuture<Void> ready=scheduler.registerTarget(new ChunkPos(0,0),0,0,true);
            check(requests.get()==0,"currently populating target anchor is not recursively requested");
            check(!ready.isDone(),"target barrier waits for its active anchor session");
            activeSession.finishPopulation();
            check(ready.isDone(),"active anchor completion releases its own target barrier");
            scheduler.close();
        }

        Path acceptedWal=journalRoot.resolve("accepted-world.wal");
        try(PlacementJournal journal=new PlacementJournal(acceptedWal)){
            AtomicInteger acceptedCalls=new AtomicInteger();
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal,
                    anchor -> { acceptedCalls.incrementAndGet(); return true; });
            CompletableFuture<Void> ready=scheduler.registerTarget(new ChunkPos(0,0),0,0,true);
            check(acceptedCalls.get()==1,"accepted anchor request is submitted once");
            Thread.sleep(650L); // allow multiple 250 ms retry windows to elapse
            check(acceptedCalls.get()==1,"accepted in-flight anchor is not resubmitted by retry loop");
            var session=scheduler.openAnchor(new ChunkPos(0,0));
            session.finishPopulation();
            check(ready.isDone(),"accepted anchor completion releases target");
            scheduler.close();
        }


        Path failedAcceptedWal=journalRoot.resolve("failed-accepted-world.wal");
        try(PlacementJournal journal=new PlacementJournal(failedAcceptedWal)){
            AtomicInteger acceptedAttempts=new AtomicInteger();
            AtomicBoolean pnxQueueOwnsRequest=new AtomicBoolean(true);
            CountDownLatch retried=new CountDownLatch(1);
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal,
                    new CrossChunkDependencyScheduler.AnchorRequester() {
                        @Override public boolean request(ChunkPos anchor) {
                            int attempt=acceptedAttempts.incrementAndGet();
                            if(attempt==2) retried.countDown();
                            pnxQueueOwnsRequest.set(true);
                            return true;
                        }
                        @Override public boolean isInFlight(ChunkPos anchor) { return pnxQueueOwnsRequest.get(); }
                    });
            CompletableFuture<Void> ready=scheduler.registerTarget(new ChunkPos(0,0),0,0,true);
            check(acceptedAttempts.get()==1,"first accepted request is submitted once");
            Thread.sleep(350L);
            check(acceptedAttempts.get()==1,"accepted request is not duplicated while PNX queue owns it");
            pnxQueueOwnsRequest.set(false); // PNX released the slot after a failed generation attempt.
            check(retried.await(2,TimeUnit.SECONDS),"accepted-but-failed request is retried after PNX releases its queue slot");
            var recoveredSession=scheduler.openAnchor(new ChunkPos(0,0));
            recoveredSession.finishPopulation();
            check(ready.isDone(),"retried anchor completion releases target barrier");
            scheduler.close();
        }

        // A requester may dispatch and durably finish an anchor before its own retry
        // call returns. Its callback already released the lease; do not resurrect it.
        try (var journal = new PlacementJournal(journalRoot.resolve("synchronous-retry.wal"))) {
            var owner = new java.util.concurrent.atomic.AtomicReference<CrossChunkDependencyScheduler>();
            var calls = new AtomicInteger();
            var checks = new AtomicInteger();
            var requester = new CrossChunkDependencyScheduler.AnchorRequester() {
                public boolean request(ChunkPos anchor) {
                    if (calls.incrementAndGet() == 1) return false;
                    try { owner.get().openAnchor(anchor).finishPopulation(); }
                    catch (java.io.IOException failed) { throw new java.io.UncheckedIOException(failed); }
                    return true;
                }
                public boolean canObserveInFlight() { return true; }
                public boolean isInFlight(ChunkPos anchor) { checks.incrementAndGet(); return false; }
            };
            try (var scheduler = new CrossChunkDependencyScheduler("world", journal, requester)) {
                owner.set(scheduler);
                scheduler.registerTarget(new ChunkPos(0,0), 0, 0).get(4, TimeUnit.SECONDS);
            }
            check(calls.get() == 2, "one rejection followed by one synchronous durable completion");
            check(checks.get() == 0, "completed retry resurrected an outstanding source lease");
        }

        // A failed session can hand the same coordinate to a newer in-flight submit
        // before the previous requester returns false. Exercise that exact ordering.
        try (var journal = new PlacementJournal(journalRoot.resolve("concurrent-retry.wal"))) {
            var owner = new java.util.concurrent.atomic.AtomicReference<CrossChunkDependencyScheduler>();
            var calls = new AtomicInteger();
            var firstEntered = new CountDownLatch(1);
            var secondEntered = new CountDownLatch(1);
            var releaseFirst = new CountDownLatch(1);
            var releaseSecond = new CountDownLatch(1);
            try (var scheduler = new CrossChunkDependencyScheduler("world", journal, anchor -> {
                int call = calls.incrementAndGet();
                if (call == 1) {
                    var abandoned = owner.get().openAnchor(anchor);
                    abandoned.close();
                    firstEntered.countDown();
                    awaitLatch(releaseFirst);
                    return false;
                }
                if (call == 2) { secondEntered.countDown(); awaitLatch(releaseSecond); }
                return true;
            })) {
                owner.set(scheduler);
                var executor = Executors.newFixedThreadPool(2);
                var target = new ChunkPos(-3, 5);
                try {
                    var older = executor.submit(() -> scheduler.registerTarget(target, 0, 0));
                    awaitLatch(firstEntered);
                    var newer = executor.submit(() -> scheduler.registerTarget(target, 0, 0));
                    awaitLatch(secondEntered);
                    releaseFirst.countDown();
                    older.get(4, TimeUnit.SECONDS);
                    scheduler.registerTarget(target, 0, 0);
                    check(calls.get() == 2, "stale rejection discarded a newer submission lease");
                    releaseSecond.countDown();
                    var ready = newer.get(4, TimeUnit.SECONDS);
                    scheduler.openAnchor(target).finishPopulation();
                    ready.get(4, TimeUnit.SECONDS);
                } finally {
                    releaseFirst.countDown(); releaseSecond.countDown();
                    executor.shutdownNow();
                    check(executor.awaitTermination(4, TimeUnit.SECONDS), "request threads did not drain");
                }
            }
        }

        Path abortWal=journalRoot.resolve("abort-world.wal");
        try(PlacementJournal journal=new PlacementJournal(abortWal)){
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal);
            var ready=scheduler.registerTarget(new ChunkPos(0,0),0,0);
            var session=scheduler.openAnchor(new ChunkPos(0,0));
            var ticket=session.beginPlacement();ticket.abort();session.finishPopulation();
            check(ready.isDone(),"empty but successfully populated anchor can complete");
            check(journal.placementsFor(new ChunkPos(0,0)).isEmpty(),"aborted root writes absent from WAL");
        }
        Path sharedWal=journalRoot.resolve("shared-world.wal");
        try(PlacementJournal journal=new PlacementJournal(sharedWal)){
            AtomicInteger sharedRequests=new AtomicInteger();
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal,
                    anchor -> { sharedRequests.incrementAndGet(); return true; });
            ChunkPos leftTarget=new ChunkPos(0,0);
            ChunkPos rightTarget=new ChunkPos(1,0);
            Set<ChunkPos> leftAnchors=CrossChunkDependencyScheduler.expectedAnchors(leftTarget,16,16);
            Set<ChunkPos> rightAnchors=CrossChunkDependencyScheduler.expectedAnchors(rightTarget,16,16);
            Set<ChunkPos> union=new HashSet<>(leftAnchors);
            union.addAll(rightAnchors);
            scheduler.registerTarget(leftTarget,16,16,true);
            scheduler.registerTarget(rightTarget,16,16,true);
            check(sharedRequests.get()==union.size(),
                    "overlapping target barriers submit each shared source anchor only once");
            scheduler.activateTarget(leftTarget);
            scheduler.activateTarget(rightTarget);
            scheduler.close();
        }

        Path failedSharedWal=journalRoot.resolve("failed-shared-world.wal");
        try(PlacementJournal journal=new PlacementJournal(failedSharedWal)){
            AtomicInteger attempts=new AtomicInteger();
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal,
                    anchor -> {
                        if(attempts.incrementAndGet()==1) throw new IllegalStateException("simulated queue failure");
                        return true;
                    });
            ChunkPos leftTarget=new ChunkPos(0,0);
            Set<ChunkPos> leftAnchors=CrossChunkDependencyScheduler.expectedAnchors(leftTarget,16,16);
            var failed=scheduler.registerTarget(leftTarget,16,16,true);
            check(failed.isCompletedExceptionally(),"requester failure fails the affected target barrier");
            scheduler.registerTarget(leftTarget,16,16,true);
            check(attempts.get()==1+leftAnchors.size(),
                    "requester failure releases every unsent lease for a later target retry");
            scheduler.close();
        }

        Path closedWal=journalRoot.resolve("closed-world.wal");
        try(PlacementJournal journal=new PlacementJournal(closedWal)){
            CrossChunkDependencyScheduler scheduler=new CrossChunkDependencyScheduler("world",journal);
            scheduler.close();
            boolean registerRejected=false;
            try { scheduler.registerTarget(new ChunkPos(0,0),0,0,false); }
            catch(IllegalStateException expectedFailure) { registerRejected=true; }
            check(registerRejected,"target registration is rejected after scheduler close");
            boolean openRejected=false;
            try { scheduler.openAnchor(new ChunkPos(0,0)); }
            catch(IllegalStateException expectedFailure) { openRejected=true; }
            check(openRejected,"anchor sessions cannot open after scheduler close");
            boolean activateRejected=false;
            try { scheduler.activateTarget(new ChunkPos(0,0)); }
            catch(IllegalStateException expectedFailure) { activateRejected=true; }
            check(activateRejected,"target activation is rejected after scheduler close");
        }

        System.out.println("Stage17DependencySchedulerTest: PASS");
    }
    private static Set<ChunkPos> referenceAnchors(ChunkPos target,int reachX,int reachZ){
        long minX=(long)target.x()*16,maxX=minX+15,minZ=(long)target.z()*16,maxZ=minZ+15;
        int firstX=Math.toIntExact(-Math.floorDiv(-(minX-reachX-15),16));
        int lastX=Math.toIntExact(Math.floorDiv(maxX+reachX,16));
        int firstZ=Math.toIntExact(-Math.floorDiv(-(minZ-reachZ-15),16));
        int lastZ=Math.toIntExact(Math.floorDiv(maxZ+reachZ,16));
        Set<ChunkPos> anchors=new TreeSet<>();
        for(int x=firstX;x<=lastX;x++)for(int z=firstZ;z<=lastZ;z++)anchors.add(new ChunkPos(x,z));
        return anchors;
    }
    static void check(boolean value,String message){if(!value)throw new AssertionError(message);}
    private static void awaitLatch(CountDownLatch latch) {
        try {
            check(latch.await(4, TimeUnit.SECONDS), "request handoff timed out");
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(interrupted);
        }
    }
}
