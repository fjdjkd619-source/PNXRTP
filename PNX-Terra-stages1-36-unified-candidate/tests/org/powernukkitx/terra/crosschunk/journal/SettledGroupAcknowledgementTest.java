package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;

public final class SettledGroupAcknowledgementTest {
    private static final String WORLD="settled-group";
    private static final ChunkPos A=new ChunkPos(-1,2),B=new ChunkPos(0,2),C=new ChunkPos(1,2),SOURCE=new ChunkPos(2,2);
    private static void yes(boolean v,String m){if(!v)throw new AssertionError(m);}
    interface Operation{void run()throws IOException;}
    private static void refuse(Operation op)throws IOException{
        try{op.run();throw new AssertionError("accepted invalid group");}catch(IOException|IllegalArgumentException expected){}
    }
    private static PlacementRecord record(ChunkPos anchor,ChunkPos target,int ordinal){
        var key=new PlacementKey(WORLD,7,anchor,"test","group",target.x()*16,70,target.z()*16,0,ordinal);
        return new PlacementRecord(key,List.of(new BlockWrite(target.x()*16,70,target.z()*16,0,new byte[]{(byte)ordinal})));
    }
    private static Map<ChunkPos,String> setup(PlacementJournal j,boolean completeSource)throws IOException{
        for(var p:List.of(A,B,C,SOURCE))j.appendAnchorStarted(WORLD,p);
        j.appendPlacement(record(A,A,1));j.appendPlacement(record(B,B,2));j.appendPlacement(record(SOURCE,C,3));
        for(var p:List.of(A,B,C))j.appendAnchorCompleted(WORLD,p);
        if(completeSource)j.appendAnchorCompleted(WORLD,SOURCE);
        return Map.of(A,j.placementDigestFor(A),B,j.placementDigestFor(B),C,j.placementDigestFor(C));
    }
    private static void zero(PlacementJournal j,Path p,long sequence,byte[] before)throws IOException{
        yes(j.lastSequence()==sequence&&j.stats().appliedChunkCount()==0&&Arrays.equals(before,Files.readAllBytes(p)),"invalid group changed WAL");
    }
    private static void envelopeBoundedAck(Path dir)throws Exception{
        var path=dir.resolve("envelope.wal");var targets=new TreeSet<ChunkPos>();
        for(int x=0;x<3;x++)for(int z=0;z<4;z++)targets.add(new ChunkPos(x,z));
        var absent=new ChunkPos(20,20);var sources=new TreeSet<>(targets);sources.add(absent);
        Map<ChunkPos,String> expected;Map<ChunkPos,Long> ack;byte[] initial,all;
        try(var j=new PlacementJournal(path)){
            for(var p:targets){j.appendAnchorStarted(WORLD,p);j.appendAnchorCompleted(WORLD,p);}
            var digests=new TreeMap<ChunkPos,String>();for(var p:targets)digests.put(p,j.placementDigestFor(p));expected=Map.copyOf(digests);
            long seq=j.lastSequence();byte[] before=Files.readAllBytes(path);
            refuse(()->j.appendSettledGroupApplied(WORLD,expected));zero(j,path,seq,before);
            refuse(()->j.appendSettledEnvelopeApplied(WORLD,expected,sources,seq));zero(j,path,seq,before);
            var missing=new TreeSet<>(sources);missing.remove(targets.getFirst());
            refuse(()->j.appendSettledEnvelopeApplied(WORLD,expected,missing,seq));zero(j,path,seq,before);
            j.appendAnchorStarted(WORLD,absent);j.appendAnchorCompleted(WORLD,absent);
            long goodSeq=j.lastSequence();initial=Files.readAllBytes(path);
            refuse(()->j.appendSettledEnvelopeApplied(WORLD,expected,sources,seq));zero(j,path,goodSeq,initial);
            var wrong=new TreeMap<>(expected);wrong.put(targets.getLast(),"0".repeat(64));
            refuse(()->j.appendSettledEnvelopeApplied(WORLD,wrong,sources,goodSeq));zero(j,path,goodSeq,initial);
            ack=j.appendSettledEnvelopeApplied(WORLD,expected,sources,goodSeq);
            yes(ack.size()==12&&j.stats().appliedChunkCount()==12,"exact envelope ACK12");
            for(var p:targets)yes(j.appliedDigestFor(WORLD,p).orElseThrow().equals(expected.get(p)),"exact applied identity");
            all=Files.readAllBytes(path);
            yes(j.appendSettledEnvelopeApplied(WORLD,expected,sources,j.lastSequence()).equals(ack)&&Arrays.equals(all,Files.readAllBytes(path)),"exact envelope retry");
        }
        int cut=initial.length;for(int n=0;n<5;n++)cut+=12+ByteBuffer.wrap(all,cut+4,4).getInt();
        var prefix=dir.resolve("envelope-prefix.wal");Files.write(prefix,Arrays.copyOf(all,cut+5));
        try(var j=new PlacementJournal(prefix)){
            yes(j.stats().appliedChunkCount()==5,"actual valid prefix five");
            yes(j.appendSettledEnvelopeApplied(WORLD,expected,sources,j.lastSequence()).equals(ack)&&Arrays.equals(all,Files.readAllBytes(prefix)),"exact repaired envelope prefix");
        }
        try(var j=new PlacementJournal(path)){
            var target=targets.getLast();j.appendPlacement(record(absent,target,19));
            var changed=new TreeMap<>(expected);changed.put(target,j.placementDigestFor(target));
            byte[] before=Files.readAllBytes(path);long seq=j.lastSequence();
            refuse(()->j.appendSettledEnvelopeApplied(WORLD,changed,sources,seq));
            yes(j.lastSequence()==seq&&j.stats().appliedChunkCount()==12&&Arrays.equals(before,Files.readAllBytes(path))
                &&j.appliedDigestFor(WORLD,target).orElseThrow().equals(expected.get(target)),"conflicting ACK must remain unchanged");
        }
    }
    public static void main(String[] args)throws Exception{
        Path dir=Files.createTempDirectory("settled-group-ack");
        Path good=dir.resolve("good.wal");
        byte[] all,initial;Map<ChunkPos,String> expected;Map<ChunkPos,Long> ack;
        try(var j=new PlacementJournal(good)){
            expected=setup(j,false);var old=Files.readAllBytes(good);long seq=j.lastSequence();
            refuse(()->j.appendSettledGroupApplied(WORLD,expected));zero(j,good,seq,old);
            j.appendAnchorCompleted(WORLD,SOURCE);
            initial=Files.readAllBytes(good);seq=j.lastSequence();
            var wrong=new TreeMap<>(expected);wrong.put(C,"0".repeat(64));
            refuse(()->j.appendSettledGroupApplied(WORLD,wrong));zero(j,good,seq,initial);
            refuse(()->j.appendSettledGroupApplied("foreign",expected));zero(j,good,seq,initial);
            refuse(()->j.appendSettledGroupApplied(WORLD,Map.of(A,expected.get(A))));zero(j,good,seq,initial);
            ack=j.appendSettledGroupApplied(WORLD,expected);
            yes(ack.equals(Map.of(A,seq+1,B,seq+2,C,seq+3))&&j.stats().appliedChunkCount()==3,"all group ACKs");
            all=Files.readAllBytes(good);yes(j.appendSettledGroupApplied(WORLD,expected).equals(ack)&&Arrays.equals(all,Files.readAllBytes(good)),"exact retry");
        }
        try(var j=new PlacementJournal(good)){
            yes(j.appendSettledGroupApplied(WORLD,expected).equals(ack)&&Arrays.equals(all,Files.readAllBytes(good)),"cold idem");
        }
        // Independently cut at one complete ACK frame plus a torn next header.
        int firstEnd=initial.length+12+ByteBuffer.wrap(all,initial.length+4,4).getInt();
        for(int extra:new int[]{0,5}){
            Path torn=dir.resolve("prefix-"+extra+".wal");Files.write(torn,Arrays.copyOf(all,firstEnd+extra));
            try(var j=new PlacementJournal(torn)){
                yes(j.stats().appliedChunkCount()==1,"valid prefix recovery");
                yes(j.appendSettledGroupApplied(WORLD,expected).equals(ack)&&Arrays.equals(all,Files.readAllBytes(torn)),"exact repaired prefix");
            }
        }
        // A stale previous ACK must not be silently superseded by this group API.
        Path stale=dir.resolve("stale.wal");
        try(var j=new PlacementJournal(stale)){
            var old=setup(j,true);j.appendChunkApplied(WORLD,C,old.get(C));
            j.appendPlacement(record(SOURCE,C,4));
            var now=new TreeMap<>(old);now.put(C,j.placementDigestFor(C));
            byte[] before=Files.readAllBytes(stale);long seq=j.lastSequence();
            refuse(()->j.appendSettledGroupApplied(WORLD,now));
            yes(j.lastSequence()==seq&&j.stats().appliedChunkCount()==1&&Arrays.equals(before,Files.readAllBytes(stale)),"conflict no partial ACK");
        }
        // Derived-index/spool failure after durable force: recovery must restore all ACK frames.
        Path fault=dir.resolve("fault.wal");
        try(var j=new PlacementJournal(fault)){
            var digests=setup(j,true);
            var h=PlacementJournal.class.getDeclaredField("history");h.setAccessible(true);
            var spool=(JournalEventSpool)h.get(j);
            var o=JournalEventSpool.class.getDeclaredField("output");o.setAccessible(true);
            var original=(DataOutputStream)o.get(spool);
            o.set(spool,new DataOutputStream(new FilterOutputStream(original){
                @Override public void write(int a)throws IOException{throw new IOException("post-force spool fault");}
                @Override public void write(byte[] a,int i,int n)throws IOException{throw new IOException("post-force spool fault");}
            }));
            refuse(()->j.appendSettledGroupApplied(WORLD,digests));
            try{j.lastSequence();throw new AssertionError("poison escaped");}catch(IllegalStateException expectedFailure){}
        }
        try(var j=new PlacementJournal(fault)){
            yes(j.stats().appliedChunkCount()==3,"post-force all ACKs recovered");
        }
        envelopeBoundedAck(dir);
        System.out.println("SETTLED_GROUP_ACK_PASS preflight4 exactRetry2 prefix2 stale1 postForce1; ENVELOPE_ACK_PASS exact12 sourceSet sequence stale tornPrefix5 legacyLimit");
    }
}
