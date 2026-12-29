package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Isolated v5 direct API cross-check using a real completed anchor selected from
 * a read-only, strict SHA-pinned stopped runtime WAL. */
public final class RealGroupedNativeAnchorWitness {
    record Identity(String world,ChunkPos anchor){}
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
    public static void main(String[] args)throws Exception {
        Path input=Path.of(args[0]);String expectedHash=args[1];
        require(hash(input).equals(expectedHash),"exact stopped WAL identity");
        Identity chosen=null;var records=new ArrayList<PlacementRecord>();boolean complete=false;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(input)))){
            long consumed=0,length=Files.size(input);
            while(consumed<length&&!complete){
                require(in.readInt()==0x50584A31,"magic");int n=in.readInt();require(n>=11&&n<=64*1024*1024&&n<=length-consumed-12,"frame");
                byte[] data=in.readNBytes(n);var crc=new CRC32C();crc.update(data);require(data.length==n&&(int)crc.getValue()==in.readInt(),"CRC");consumed+=12L+n;
                JournalEvent event=PlacementJournal.decode(data);
                if(chosen==null&&event instanceof JournalEvent.AnchorStarted a)chosen=new Identity(a.worldKey(),a.anchor());
                if(event instanceof JournalEvent.PlacementCommitted c&&chosen!=null&&c.record().key().worldKey().equals(chosen.world)&&c.record().key().anchor().equals(chosen.anchor)){
                    records.add(c.record());require(records.size()<=5000,"bounded single anchor");
                }
                if(event instanceof JournalEvent.AnchorCompleted a&&chosen!=null&&chosen.equals(new Identity(a.worldKey(),a.anchor())))complete=true;
            }
        }
        require(complete&&chosen!=null&&records.size()>32,"real complete multi-group anchor required");
        var root=Files.createTempDirectory("real-v5-anchor");
        var dir=Files.createDirectories(root.resolve("plugins/PNX-Terra/journal"));
        Files.writeString(root.resolve(".pnxterra-grouped-native-derived-fixture"),"pnxterra-grouped-native-derived-v1\n"+root.toRealPath()+"\n");
        Path ordinary=dir.resolve("ordinary.wal"),grouped=dir.resolve("grouped.wal");
        Set<ChunkPos> targets=new TreeSet<>();for(var r:records)targets.addAll(r.targetChunks());
        Map<ChunkPos,String> expected=new TreeMap<>();Map<String,String> rows;long ordinaryMillis,groupMillis;
        try(var journal=new PlacementJournal(ordinary)){
            journal.appendAnchorStarted(chosen.world,chosen.anchor);
            long start=System.nanoTime();for(var r:records)journal.appendPlacement(r);ordinaryMillis=(System.nanoTime()-start)/1_000_000;
            journal.appendAnchorCompleted(chosen.world,chosen.anchor);
            for(var t:targets)expected.put(t,journal.placementDigestFor(t));
            rows=GroupedNativeJournalWitness.rows(journal);
        }
        System.setProperty(GroupedNativeJournalWitness.PROPERTY,"true");int groups=0;
        try(var journal=new PlacementJournal(grouped)){
            journal.appendAnchorStarted(chosen.world,chosen.anchor);
            long start=System.nanoTime();
            for(int i=0;i<records.size();i+=32){
                var part=records.subList(i,Math.min(i+32,records.size()));
                require(journal.appendPlacementGroupForTest(part).size()==part.size(),"result");groups++;
            }
            groupMillis=(System.nanoTime()-start)/1_000_000;
            journal.appendAnchorCompleted(chosen.world,chosen.anchor);
            for(var entry:expected.entrySet())require(journal.placementDigestFor(entry.getKey()).equals(entry.getValue()),"live target");
            require(GroupedNativeJournalWitness.rows(journal).equals(rows),"live native keys/values");
        }
        require(Files.mismatch(ordinary,grouped)==-1,"authoritative WAL difference");
        try(var journal=new PlacementJournal(grouped)){
            require(journal.isAnchorCompleted(chosen.world,chosen.anchor),"cold completion");
            for(var entry:expected.entrySet())require(journal.placementDigestFor(entry.getKey()).equals(entry.getValue()),"cold target");
            require(GroupedNativeJournalWitness.rows(journal).equals(rows),"cold native keys/values");
        }
        require(hash(input).equals(expectedHash),"source WAL changed");
        System.out.printf("REAL_GROUPED_NATIVE_ANCHOR_PASS anchor=%s placements=%d groups=%d targets=%d exactRows=%d wal=%s ordinaryMillis=%d groupedMillis=%d%n",chosen.anchor,records.size(),groups,targets.size(),rows.size(),hash(grouped),ordinaryMillis,groupMillis);
    }
    static String hash(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)if(n>0)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());}
}
