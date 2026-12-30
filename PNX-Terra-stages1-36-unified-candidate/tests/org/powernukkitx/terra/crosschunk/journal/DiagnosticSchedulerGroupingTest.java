package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Test the real scheduler and its new staging API, not a second implementation. */
public final class DiagnosticSchedulerGroupingTest {
    public static void main(String[] args) throws Exception {
        if(args.length==0) {
            var dir=Files.createTempDirectory("diagnostic-scheduler-group");
            String cp=Arrays.stream(System.getProperty("java.class.path").split(java.util.regex.Pattern.quote(File.pathSeparator)))
                    .map(p->Path.of(p).toAbsolutePath().normalize().toString()).reduce((a,b)->a+File.pathSeparator+b).orElseThrow();
            var process=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
                    "-ea","-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true","-Dpnxterra.testOnly.groupedAnchorPlacement=true",
                    "-Dpnxterra.testOnly.stableAnchorTerrain=true","-Dpnx.terra.smoke.generate-neighbors=true",
                    "-cp",cp,DiagnosticSchedulerGroupingTest.class.getName(),"child").directory(dir.toFile()).inheritIO().start();
            if(!process.waitFor(90,TimeUnit.SECONDS)){process.destroyForcibly();throw new AssertionError("child timeout");}
            require(process.exitValue()==0,"child failure");
            return;
        }
        var anchor=new ChunkPos(0,0);
        var path=Path.of("group.wal");
        try (var journal=new PlacementJournal(path); var scheduler=new CrossChunkDependencyScheduler("world",journal)) {
            try(var session=scheduler.openAnchor(anchor)) {
                refuse(session::enableDiagnosticGrouping); // no marker
            }
            Files.writeString(Path.of(".pnxterra-fresh-world-diagnostic"),"pnxterra-fresh-test-v1\n"+Path.of(".").toRealPath()+"\n");
            try(var session=scheduler.openAnchor(anchor)) {
                session.enableDiagnosticGrouping();
                refuse(session::requireDiagnosticReadyForApply);
                refuse(session::finishPopulation);
                for(int i=0;i<33;i++)try(var ticket=session.beginPlacement()){
                    refuse(()->ticket.commit(record(ticket.ordinal())));
                    ticket.stageDiagnostic(record(ticket.ordinal()));
                }
                require(journal.lastSequence()==33,"32 durable roots plus start");
                refuse(session::finishPopulation);
                try(var active=session.beginPlacement()) {
                    refuse(session::drainDiagnosticGrouping);
                    active.stageDiagnostic(record(active.ordinal()));
                }
                session.drainDiagnosticGrouping();
                session.requireDiagnosticReadyForApply();
                refuse(session::beginPlacement);
                require(journal.lastSequence()==35,"final two roots durable before completion");
                session.finishPopulation();
                require(journal.lastSequence()==36,"complete sequence");
            }
        }
        try(var journal=new PlacementJournal(path)) {
            require(journal.isAnchorCompleted("world",anchor)&&journal.placementsFor(anchor).size()==34,"cold recovery");
        }
        try(var journal=new PlacementJournal(Path.of("abort.wal"));var scheduler=new CrossChunkDependencyScheduler("world",journal)) {
            try(var session=scheduler.openAnchor(anchor)) {
                session.enableDiagnosticGrouping();
                try(var ticket=session.beginPlacement()){ticket.stageDiagnostic(record(0));}
            }
            require(journal.lastSequence()==1 && !journal.isAnchorCompleted("world",anchor),"abandoned session persisted staged root");
            try(var session=scheduler.openAnchor(anchor)) {
                // Ordinary contract still returns the durable sequence and rejects diagnostic staging.
                try(var ticket=session.beginPlacement()) {
                    refuse(()->ticket.stageDiagnostic(record(0)));
                    require(ticket.commit(record(0))==2,"ordinary ticket returned non-durable sequence");
                }
                session.finishPopulation();
            }
            require(journal.lastSequence()==3,"normal complete");
        }
        System.out.println("DIAGNOSTIC_SCHEDULER_GROUPING_PASS");
    }
    private static PlacementRecord record(long i){
        var key=new PlacementKey("world",44,new ChunkPos(0,0),"test","group",0,70,0,0,i);
        return new PlacementRecord(key,List.of(new BlockWrite(0,70+(int)i,0,0,new byte[]{1})));
    }
    @FunctionalInterface interface Operation {void run()throws Exception;}
    private static void refuse(Operation action)throws Exception{
        try{action.run();}catch(IllegalStateException expected){return;}throw new AssertionError("expected refusal");
    }
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
