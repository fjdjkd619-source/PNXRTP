package org.powernukkitx.terra.crosschunk.journal;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.Locale;
import java.util.Map;

/** Synthetic metadata traversal scaling only; no generated chunks or WAL records. */
final class StartupInventoryScaleContracts {
    private static void require(boolean valid,String message)throws IOException {
        if(!valid)throw new IOException(message);
    }
    private static void cleanup(Path root)throws IOException {
        try(var stream=Files.walk(root)){
            for(Path path:stream.sorted(Comparator.reverseOrder()).toList())Files.delete(path);
        }
    }
    public static void main(String[] args)throws Exception {
        require(Boolean.getBoolean("pnxterra.fixture.startupInventoryTrace"),"trace required");
        for(int count:new int[]{256,4096,16384}){
            Path root=Files.createTempDirectory(Path.of(".").toAbsolutePath(),"inventory-scale-");
            try{
                byte[] bytes=new byte[64];Path[] dirs=new Path[64];
                for(int n=0;n<dirs.length;n++)dirs[n]=Files.createDirectory(root.resolve("dir-"+n));
                for(int n=0;n<count;n++)Files.write(dirs[n%dirs.length].resolve("file-"+n),bytes);
                Path scratch=Files.createDirectory(root.resolve("scratch"));
                Files.write(scratch.resolve("excluded"),new byte[128]);
                JournalCommittedDiskUsage.resetForTest();
                JournalCommittedDiskUsage.registerRoot(root);
                JournalCommittedDiskUsage.registerActiveScratch(scratch);
                String dev=JournalCommittedDiskUsage.storeKey(root);
                for(int pass=0;pass<2;pass++){
                    long start=System.nanoTime();
                    var snapshot=JournalCommittedDiskUsage.reconcileRoot();
                    long elapsed=System.nanoTime()-start;
                    require(snapshot.totalBytes()==count*64L&&snapshot.bytesByStore().equals(Map.of(dev,count*64L)),"exact file count/bytes");
                    System.out.printf(Locale.ROOT,"P121_STARTUP_SCALE files=%d repeat=%d bytes=%d elapsedNs=%d%n",count,pass,snapshot.totalBytes(),elapsed);
                }
                // Refuse rather than skip a symlink/non-regular entry; invalidate stale snapshot.
                if(count==256){
                    Path link=root.resolve("bad-link");Files.createSymbolicLink(link,dirs[0]);
                    try{JournalCommittedDiskUsage.reconcileRoot();throw new IllegalStateException("symlink accepted");}
                    catch(IOException expected){require(expected.getMessage().contains("symbolic links"),"wrong symlink failure");}
                    require(JournalCommittedDiskUsage.snapshot(root.resolve("dummy.wal"))==null,"stale inventory survived refusal");
                    Files.delete(link);
                    Path fifo=root.resolve("bad-fifo");
                    require(new ProcessBuilder("mkfifo",fifo.toString()).start().waitFor()==0,"fixture FIFO create");
                    try{JournalCommittedDiskUsage.reconcileRoot();throw new IllegalStateException("nonregular accepted");}
                    catch(IOException expected){require(expected.getMessage().contains("non-regular"),"wrong FIFO failure");}
                    require(JournalCommittedDiskUsage.snapshot(root.resolve("dummy.wal"))==null,"stale inventory survived refusal");
                    Files.delete(fifo);
                }
            }finally{JournalCommittedDiskUsage.resetForTest();cleanup(root);}
        }
        System.out.println("P121_STARTUP_SCALE_CONTRACT_PASS syntheticFiles=256,4096,16384 guards=symlink,nonregular,exactDevice,scratch");
    }
}
