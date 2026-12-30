package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

/** Real WAL and atomic shard files, not a mock of the durability path. */
public final class PlacementDirectoryBatchTest {
    private static final String WORLD="directory-batch";
    private static final ChunkPos ANCHOR=new ChunkPos(0,0);
    private static final List<ChunkPos> TARGETS=java.util.stream.IntStream.range(0,25).mapToObj(i->new ChunkPos(i/5,i%5)).toList();
    private static void must(boolean condition,String reason){if(!condition)throw new AssertionError(reason);}
    private static PlacementRecord record(){
        var key=new PlacementKey(WORLD,77,ANCHOR,"test:four_targets","test:directory_batch",1,65,1,0,0);
        var spawn=new EntitySpawnIntent(EntitySpawnIntent.deterministicUuid(key.stableId(),0),
                "minecraft:zombie",1.5,65,1.5,0,0,new byte[0]);
        return new PlacementRecord(key,TARGETS.stream().map(t->new BlockWrite(t.x()*16+1,65,t.z()*16+1,0,new byte[]{1})).toList(),
                List.of(),List.of(),List.of(spawn));
    }
    private static byte[] successful(Path wal)throws Exception{
        var item=record();byte[] image;
        try(var journal=new PlacementJournal(wal)){
            must(journal.appendAnchorStarted(WORLD,ANCHOR)==1,"start");
            var entered=new CountDownLatch(1);var permit=new CountDownLatch(1);var reading=new CountDownLatch(1);
            var dirs=new LinkedHashSet<Path>();
            var executor=Executors.newFixedThreadPool(2);
            try{
                var writer=executor.submit(()->journal.appendPlacementWithDirectoryBarrier(item,dir->{
                    must(dirs.add(dir),"duplicate directory force");
                    if(dirs.size()==1){
                        entered.countDown();
                        try{if(!permit.await(10,TimeUnit.SECONDS))throw new IOException("test permit timed out");}
                        catch(InterruptedException e){Thread.currentThread().interrupt();throw new IOException(e);}
                    }
                    JournalShardedIndex.DURABLE_DIRECTORY_BARRIER.force(dir);
                }));
                must(entered.await(10,TimeUnit.SECONDS),"no actual directory barrier");
                var reader=executor.submit(()->{reading.countDown();return journal.placementsFor(TARGETS.getFirst());});
                must(reading.await(5,TimeUnit.SECONDS),"reader not started");
                try{reader.get(150,TimeUnit.MILLISECONDS);throw new AssertionError("partial derived index escaped live lock");}
                catch(TimeoutException expected){ }
                permit.countDown();
                must(writer.get(10,TimeUnit.SECONDS)==2,"placement sequence");
                must(reader.get(10,TimeUnit.SECONDS).equals(List.of(item)),"bad visible projection");
                must(dirs.stream().map(p->p.getParent().getFileName().toString()).collect(java.util.stream.Collectors.toSet())
                        .equals(Set.of("placements","entity-owners","target-pages","target-directory")),"unexpected forced directories "+dirs);
                must(dirs.size()<2*TARGETS.size()+2,"no repeated parent barriers coalesced");
                System.out.printf("PLACEMENT_DIRECTORY_BARRIERS ordered_mutations=%d unique_parent_forces=%d%n",2*TARGETS.size()+2,dirs.size());
            }finally{permit.countDown();executor.shutdownNow();must(executor.awaitTermination(10,TimeUnit.SECONDS),"workers did not stop");}
            for(var target:TARGETS)must(journal.placementsFor(target).equals(List.of(item)),"target read "+target);
            must(journal.appendPlacement(item)==2,"idempotence");
            image=Files.readAllBytes(wal);
        }
        try(var journal=new PlacementJournal(wal)){
            for(var target:TARGETS)must(journal.placementsFor(target).equals(List.of(item)),"reopened target "+target);
            must(Arrays.equals(image,Files.readAllBytes(wal)),"cold index rewrite changed WAL");
        }
        return image;
    }
    private static void failure(Path wal,byte[] baseline,boolean error)throws Exception{
        var item=record();
        try(var journal=new PlacementJournal(wal)){
            journal.appendAnchorStarted(WORLD,ANCHOR);
            boolean threw=false;
            try{journal.appendPlacementWithDirectoryBarrier(item,dir->{
                if(error)throw new AssertionError("injected post-WAL directory barrier Error");
                throw new IOException("injected post-WAL directory barrier IOException");
            });}
            catch(IOException e){must(!error&&e.getMessage().contains("injected"),"wrong IOException "+e);threw=true;}
            catch(AssertionError e){must(error&&e.getMessage().contains("injected"),"wrong Error "+e);threw=true;}
            must(threw,"barrier failure swallowed");
            must(Arrays.equals(baseline,Files.readAllBytes(wal)),"authoritative forced frame was lost or altered");
            try{journal.placementsFor(TARGETS.getFirst());throw new AssertionError("poisoned projection exposed");}
            catch(IllegalStateException expected){must(expected.getCause() instanceof IOException&&expected.getCause().getMessage().contains("poisoned"),"wrong failure "+expected);}
            try{journal.appendPlacement(item);throw new AssertionError("poisoned append allowed");}
            catch(IOException expected){must(expected.getMessage().contains("poisoned"),"wrong append failure "+expected);}
        }
        try(var journal=new PlacementJournal(wal)){
            must(Arrays.equals(baseline,Files.readAllBytes(wal)),"recovery changed intact WAL");
            for(var target:TARGETS)must(journal.placementsFor(target).equals(List.of(item)),"recovered target "+target);
            must(journal.appendPlacement(item)==2,"recovered idempotence");
            must(journal.appendAnchorCompleted(WORLD,ANCHOR)==3,"completion after recovery");
        }
    }
    public static void main(String[] args)throws Exception{
        JournalCommittedDiskUsage.resetForTest();
        Path dir=Files.createTempDirectory("placement-directory-batch");
        byte[] baseline=successful(dir.resolve("success.wal"));
        failure(dir.resolve("io.wal"),baseline,false);
        failure(dir.resolve("error.wal"),baseline,true);
        System.out.println("PLACEMENT_DIRECTORY_BATCH_PASS ordered file forces preserved; unique parent directory barriers; blocked reader; IO/Error recovery exact");
    }
}
