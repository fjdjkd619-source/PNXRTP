package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.identity.GenerationPolicyReceipt;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Ordinary explicit bound immutable grouping has no dependence on fixture flags.
 * Kill an actual process after a flushed 32-root batch while root 32 is only staged;
 * recover, replay all ordinals from zero, and retain exactly one copy of each. */
public final class BoundImmutableGroupingRecoveryTest {
    private static final String WORLD="world|42|dimension=0";
    private static final ChunkPos ANCHOR=new ChunkPos(0,0);
    static String h(String s)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));}
    static GenerationPolicyReceipt.Identity identity()throws Exception{return new GenerationPolicyReceipt.Identity(h(WORLD),h("pack"),h("addons"),h("config"),h("engine"));}
    static PlacementRecord record(long ordinal,int value){return new PlacementRecord(new PlacementKey(WORLD,42,ANCHOR,"test","group",0,70,0,0,ordinal),
            List.of(new BlockWrite(0,70+(int)ordinal,0,0,new byte[]{(byte)value})));}
    static void require(boolean good,String msg){if(!good)throw new AssertionError(msg);}
    interface Operation{void run()throws Exception;}
    static void refuse(Operation op)throws Exception{try{op.run();}catch(IOException|IllegalStateException expected){return;}throw new AssertionError("expected refusal");}
    static void stage(CrossChunkDependencyScheduler.AnchorSession session,int n)throws Exception{
        for(int i=0;i<n;i++)try(var ticket=session.beginPlacement()){int ord=i;require(ticket.ordinal()==ord,"ordinal");ticket.stageDiagnostic(record(ord,1));}
    }
    public static void main(String[] args)throws Exception{
        var id=identity();
        if(args.length==1){
            Path wal=Path.of(args[0]);
            try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id);var s=new CrossChunkDependencyScheduler(WORLD,j);
                    var anchor=s.openAnchor(ANCHOR)){
                anchor.enableBoundImmutableGrouping();stage(anchor,33);
                require(j.lastSequence()==33,"32 roots plus started marker");
                require(!j.isAnchorCompleted(WORLD,ANCHOR),"premature completion");
                System.out.println("PARTIAL_GROUP_DURABLE 32; staged=1");System.out.flush();
                Thread.sleep(120000);
            }
            throw new AssertionError("child should have been killed");
        }
        Path root=Files.createTempDirectory("bound-immutable-group"),dir=Files.createDirectory(root.resolve("new"));
        Path wal=dir.resolve(id.worldKeySha256()+".pnxterra.wal");
        require(GenerationPolicyReceipt.bind(wal,id,true)==GenerationPolicyReceipt.Result.CREATED,"new receipt");
        Path receipt=Path.of(wal+".generation-policy");byte[] receiptBefore=Files.readAllBytes(receipt);
        var log=root.resolve("child.log");
        String cp=Arrays.stream(System.getProperty("java.class.path").split(java.util.regex.Pattern.quote(File.pathSeparator)))
                .map(p->Path.of(p).toAbsolutePath().normalize().toString()).reduce((a,b)->a+File.pathSeparator+b).orElseThrow();
        Process child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
                "-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true","-cp",cp,BoundImmutableGroupingRecoveryTest.class.getName(),wal.toString())
                .redirectErrorStream(true).redirectOutput(log.toFile()).start();
        try{
            long deadline=System.nanoTime()+TimeUnit.SECONDS.toNanos(30);
            while(child.isAlive()&&System.nanoTime()<deadline&&!Files.readString(log).contains("PARTIAL_GROUP_DURABLE"))Thread.sleep(50);
            require(child.isAlive()&&Files.readString(log).contains("PARTIAL_GROUP_DURABLE"),"child never reached durable boundary: "+Files.readString(log));
        }finally{child.destroyForcibly();require(child.waitFor(15,TimeUnit.SECONDS),"child not reaped");}
        require(child.exitValue()!=0,"not actually killed");
        byte[] partial=Files.readAllBytes(wal);
        try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id);var s=new CrossChunkDependencyScheduler(WORLD,j)){
            require(j.lastSequence()==33&&j.placementsFor(ANCHOR).size()==32&&!j.isAnchorCompleted(WORLD,ANCHOR),"partial recovery");
            try(var anchor=s.openAnchor(ANCHOR)){anchor.enableBoundImmutableGrouping();refuse(anchor::requireDiagnosticReadyForApply);refuse(anchor::finishPopulation);stage(anchor,34);
                require(j.lastSequence()==33,"replaying durable roots must not append");
                anchor.drainDiagnosticGrouping();anchor.requireDiagnosticReadyForApply();require(j.lastSequence()==35,"only missing two roots written");
                anchor.finishPopulation();}
            require(j.lastSequence()==36&&j.placementsFor(ANCHOR).size()==34&&j.isAnchorCompleted(WORLD,ANCHOR),"complete");
        }
        byte[] completed=Files.readAllBytes(wal);require(Arrays.equals(partial,Arrays.copyOf(completed,partial.length)),"authoritative prefix changed");
        try(var j=PlacementJournal.openNewWorldImmutableBound(wal,id)){
            require(j.isAnchorCompleted(WORLD,ANCHOR)&&j.placementsFor(ANCHOR).size()==34,"cold complete");
            for(long i=0;i<34;i++)require(j.placementsFor(ANCHOR).contains(record(i,1)),"cold record "+i);
        }
        require(Arrays.equals(completed,Files.readAllBytes(wal))&&Arrays.equals(receiptBefore,Files.readAllBytes(receipt)),"cold raw WAL or receipt changed");
        refuse(()->{try(var old=new PlacementJournal(wal)){throw new AssertionError("legacy bound open");}});
        try(var j=PlacementJournal.openPolicyBound(wal,id)){refuse(()->DiagnosticAnchorPlacementBuffer.openBoundImmutable(j,WORLD,new ChunkPos(1,0)));}
        JournalCommittedDiskUsage.resetForTest();Path legacy=Files.createDirectory(root.resolve("legacy")).resolve("legacy.wal");
        try(var j=new PlacementJournal(legacy)){refuse(()->DiagnosticAnchorPlacementBuffer.openBoundImmutable(j,WORLD,ANCHOR));}
        System.out.println("BOUND_IMMUTABLE_GROUPING_RECOVERY_PASS killed="+child.exitValue()+" durableBefore=32 stagedLost=1 recovered=34 prefixExact=1 receiptExact=1 legacyAndDiagnosticRefused=1");
    }
}
