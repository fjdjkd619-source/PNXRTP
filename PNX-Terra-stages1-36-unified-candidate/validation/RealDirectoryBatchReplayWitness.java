package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Replay a completed, CRC-verified real anchor through the ordinary public
 * appendPlacement API. Run in separate JVMs with baseline/candidate adapters.
 * The source WAL is read-only and the new fixture path must not exist. */
public final class RealDirectoryBatchReplayWitness {
    static void must(boolean condition,String reason){if(!condition)throw new AssertionError(reason);}
    static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)if(n>0)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());}
    public static void main(String[] args)throws Exception{
        if(args.length!=5)throw new IllegalArgumentException("source WAL, exact SHA, anchor X/Z, fresh output directory");
        Path input=Path.of(args[0]),out=Path.of(args[4]);String expectedHash=args[1];
        must(sha(input).equals(expectedHash),"exact source identity");
        ChunkPos anchor=new ChunkPos(Integer.parseInt(args[2]),Integer.parseInt(args[3]));
        Files.createDirectory(out);
        List<PlacementRecord> records=new ArrayList<>();String world=null;boolean done=false;long seq=0,consumed=0,length=Files.size(input);
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(input)))){
            while(consumed<length){
                must(in.readInt()==0x50584A31,"magic");int n=in.readInt();must(n>=10&&n<=64*1024*1024&&n<=length-consumed-12,"frame bounds");
                byte[] bytes=in.readNBytes(n);var crc=new CRC32C();crc.update(bytes);
                must(bytes.length==n&&(int)crc.getValue()==in.readInt()&&bytes[0]==4&&ByteBuffer.wrap(bytes,2,8).getLong()==++seq,"CRC/version/sequence");
                consumed+=12L+n;
                var e=PlacementJournal.decode(bytes);
                if(e instanceof JournalEvent.AnchorStarted a&&a.anchor().equals(anchor)){
                    must(world==null&&!done,"duplicate chosen anchor start");world=a.worldKey();
                }
                if(e instanceof JournalEvent.PlacementCommitted c&&c.record().key().anchor().equals(anchor)){
                    must(world!=null&&c.record().key().worldKey().equals(world)&&!done,"placement outside chosen session");
                    records.add(c.record());must(records.size()<=5000,"bounded records");
                }
                if(e instanceof JournalEvent.AnchorCompleted a&&a.anchor().equals(anchor)){
                    must(world!=null&&a.worldKey().equals(world)&&!done,"invalid chosen completion");done=true;
                }
            }
        }
        must(done&&records.size()>32,"complete real anchor required");
        var targets=new TreeSet<ChunkPos>();for(var r:records)targets.addAll(r.targetChunks());
        Path wal=out.resolve("world.wal");var expected=new TreeMap<ChunkPos,String>();long nanos;
        try(var journal=new PlacementJournal(wal)){
            must(journal.appendAnchorStarted(world,anchor)==1,"start");
            long start=System.nanoTime();for(var r:records)journal.appendPlacement(r);nanos=System.nanoTime()-start;
            must(journal.appendAnchorCompleted(world,anchor)==records.size()+2L,"completion");
            for(var t:targets)expected.put(t,journal.placementDigestFor(t));
        }
        String finalHash=sha(wal);
        try(var journal=new PlacementJournal(wal)){
            must(journal.isAnchorCompleted(world,anchor),"cold completion");
            for(var t:targets)must(journal.placementDigestFor(t).equals(expected.get(t)),"cold target digest "+t);
        }
        must(sha(wal).equals(finalHash)&&sha(input).equals(expectedHash),"WAL identity changed");
        try(var w=Files.newBufferedWriter(out.resolve("targets.tsv"))){
            for(var e:expected.entrySet())w.write(e.getKey().x()+"\t"+e.getKey().z()+"\t"+e.getValue()+"\n");
        }
        System.out.printf("REAL_DIRECTORY_BATCH_REPLAY_PASS anchor=%s records=%d targets=%d WAL=%s appendMillis=%.3f%n",anchor,records.size(),targets.size(),finalHash,nanos/1e6);
    }
}
