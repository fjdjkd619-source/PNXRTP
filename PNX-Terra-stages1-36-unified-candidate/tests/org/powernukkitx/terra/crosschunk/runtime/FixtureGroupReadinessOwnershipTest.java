package org.powernukkitx.terra.crosschunk.runtime;

import java.io.IOException;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.level.Level;
import org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator;
import org.powernukkitx.terra.crosschunk.journal.*;
import static org.powernukkitx.terra.crosschunk.runtime.PreparedGroupOwnershipTest.*;

/** Platform-neutral readiness ownership/close, actual WAL, no native dispatch.
 * Actual Core callback fixture is a separate real native process. */
public final class FixtureGroupReadinessOwnershipTest{
    public static void main(String[] args)throws Exception{
        var level=new Level();var dir=Files.createTempDirectory("fixture-readiness-");
        var runtime=PnxGenerationJournalRuntime.open(dir,level,0);
        var j=runtime.journal();var w=runtime.worldKey();
        var cancelled=new java.util.concurrent.atomic.AtomicBoolean();
        var fixture=new PnxGenerationJournalRuntime.FixtureGroupPublication(){
            @Override public CompletableFuture<Void> offer(org.powernukkitx.level.format.IChunk c){throw new AssertionError("stub fixture should not publish");}
            @Override public void cancelForLevelClose(){cancelled.set(true);}
        };
        reject(()->runtime.installFixtureGroupPublication(OWNERS,fixture));
        System.setProperty("pnxterra.privategroup.nativeHookTest","true");
        runtime.installFixtureGroupPublication(OWNERS,fixture);
        Map<ChunkPos,PhysicsIntent> roots=Map.of(C,new PhysicsIntent(15,100,15,true),N,new PhysicsIntent(15,100,16,true),E,new PhysicsIntent(16,100,15,true));
        var cc=new ChunkFinalizationCoordinator<Fake>(w,j,Runnable::run);
        for(var p:OWNERS){
            j.appendAnchorStarted(w,p);j.appendPlacement(record(w,p,1,roots.get(p)));j.appendAnchorCompleted(w,p);
            var f=new Fake(p);
            runtime.startTargetFinalization(p,()->cc.prepare(p,CompletableFuture.completedFuture(null),()->f)
                    .thenAccept(v->runtime.putPendingFinalization(p,v))).join();
            yes(!runtime.scheduleTargetPersistence(p),"waiting ready group accepted individual schedule");
            var prepared=runtime.<Fake>getPendingFinalization(p);
            reject(()->runtime.beginTargetPersistence(p,prepared));
        }
        reject(()->runtime.finishFixtureGroupPublication(fixture));
        level.beginClosing();runtime.close();yes(cancelled.get(),"fixture close cancellation");
        try(var reopened=PnxGenerationJournalRuntime.open(dir,new Level(),0)){
            yes(reopened.journal().stats().appliedChunkCount()==0&&reopened.journal().stats().completedAnchorCount()==4,"waiting fixture manufactured ACK on close");
        }
        System.out.println("FIXTURE_GROUP_READINESS_OWNERSHIP_PASS checks="+checks+" no individual save on group waiting close");
    }
}
