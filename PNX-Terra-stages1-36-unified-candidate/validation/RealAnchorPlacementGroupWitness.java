package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Select one completed anchor from a genuine stopped WAL, replay its exact immutable
 * placements through sequential vs bounded same-anchor grouped journal APIs. */
public final class RealAnchorPlacementGroupWitness {
    private static final String SHA="52e85c4cd2a712e3c3bb14e2b602b82c649acdee0c30e9827bd9f63984dfe4a8";
    private record Identity(String world,ChunkPos anchor){}
    public static void main(String[] args)throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("source WAL and new fixture directory");
        Path input=Path.of(args[0]),dir=Path.of(args[1]);require(hash(input).equals(SHA),"exact stopped WAL");
        Files.createDirectory(dir);
        Identity chosen=null;
        List<PlacementRecord> records=new ArrayList<>();
        boolean complete=false;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(input)))){
            long consumed=0,length=Files.size(input);
            while(consumed<length&&!complete){
                require(in.readInt()==0x50584A31,"magic");int n=in.readInt();require(n>=11&&n<=64*1024*1024&&n<=length-consumed-12,"frame");
                byte[] data=in.readNBytes(n);var crc=new CRC32C();crc.update(data);require(data.length==n&&(int)crc.getValue()==in.readInt(),"CRC");consumed+=12L+n;
                JournalEvent event=PlacementJournal.decode(data);
                if(chosen==null&&event instanceof JournalEvent.AnchorStarted a)chosen=new Identity(a.worldKey(),a.anchor());
                if(event instanceof JournalEvent.PlacementCommitted c&&chosen!=null
                        &&c.record().key().worldKey().equals(chosen.world)&&c.record().key().anchor().equals(chosen.anchor)){
                    records.add(c.record());require(records.size()<=5000,"bounded single anchor witness");
                }
                if(event instanceof JournalEvent.AnchorCompleted a&&chosen!=null&&chosen.equals(new Identity(a.worldKey(),a.anchor())))complete=true;
            }
        }
        require(complete&&chosen!=null&&records.size()>32,"genuine complete anchor required");
        Set<ChunkPos> targets=new TreeSet<>();for(var r:records)targets.addAll(r.targetChunks());
        Path ordinary=dir.resolve("ordinary.wal"),grouped=dir.resolve("grouped.wal");
        Map<ChunkPos,String> expected=new TreeMap<>();List<JournalEvent> events;long seqNanos;
        try(PlacementJournal reference=new PlacementJournal(ordinary)){
            reference.appendAnchorStarted(chosen.world,chosen.anchor);
            long start=System.nanoTime();for(var r:records)reference.appendPlacement(r);seqNanos=System.nanoTime()-start;
            reference.appendAnchorCompleted(chosen.world,chosen.anchor);
            for(var t:targets)expected.put(t,reference.placementDigestFor(t));
            events=reference.events();
        }
        int groups=0;long groupNanos;
        try(PlacementJournal candidate=new PlacementJournal(grouped)){
            candidate.appendAnchorStarted(chosen.world,chosen.anchor);
            long start=System.nanoTime();
            for(int i=0;i<records.size();i+=32){
                var part=records.subList(i,Math.min(i+32,records.size()));
                List<Long> sequences=candidate.appendPlacementGroupForTest(part);
                require(sequences.size()==part.size(),"result size");
                groups++;
            }
            groupNanos=System.nanoTime()-start;
            candidate.appendAnchorCompleted(chosen.world,chosen.anchor);
            require(candidate.events().equals(events),"live event sequence");
            for(var t:targets)require(candidate.placementDigestFor(t).equals(expected.get(t)),"live target projection");
        }
        require(Files.mismatch(ordinary,grouped)==-1,"authoritative WAL bytes");
        int exactShards=compareTrees(ordinary.resolveSibling("ordinary.wal.indexes"),grouped.resolveSibling("grouped.wal.indexes"));
        try(PlacementJournal candidate=new PlacementJournal(grouped)){
            require(candidate.events().equals(events),"recovery history");
            for(var t:targets)require(candidate.placementDigestFor(t).equals(expected.get(t)),"recovered target projection");
        }
        require(hash(input).equals(SHA),"source changed");
        System.out.printf("REAL_ANCHOR_GROUP_PASS anchor=%s placements=%d groups=%d targets=%d exactShards=%d wal=%s sequentialMillis=%d groupedMillis=%d%n",
                chosen.anchor,records.size(),groups,targets.size(),exactShards,hash(grouped),seqNanos/1_000_000,groupNanos/1_000_000);
    }
    private static int compareTrees(Path a,Path b)throws Exception{
        List<String> left,right;
        try(var s=Files.walk(a)){left=s.filter(Files::isRegularFile).map(p->a.relativize(p).toString()).sorted().toList();}
        try(var s=Files.walk(b)){right=s.filter(Files::isRegularFile).map(p->b.relativize(p).toString()).sorted().toList();}
        require(left.equals(right),"different derived shard names");
        for(String p:left)require(Files.mismatch(a.resolve(p),b.resolve(p))==-1,"derived shard differs "+p);
        return left.size();
    }
    private static String hash(Path p)throws Exception{
        var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))>=0;)if(n>0)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());
    }
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
