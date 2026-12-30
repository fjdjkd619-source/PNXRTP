package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.CRC32C;

public final class SealedRegionalWalWitness {
    private static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @FunctionalInterface interface IO {void run()throws IOException;}
    private static void refused(IO f)throws IOException{try{f.run();throw new AssertionError("Expected refusal");}catch(IOException expected){System.out.println("REFUSED "+expected.getMessage());}}
    static byte[] anchor(long seq,String w,int x,int z)throws IOException{
        var buf=new ByteArrayOutputStream();try(var p=new DataOutputStream(buf)){
            p.writeByte(4);p.writeByte(2);p.writeLong(seq);
            byte[] name=w.getBytes(StandardCharsets.UTF_8);p.writeInt(name.length);p.write(name);p.writeInt(x);p.writeInt(z);
        }
        byte[] raw=buf.toByteArray();var crc=new CRC32C();crc.update(raw);
        return ByteBuffer.allocate(raw.length+12).putInt(0x50584A31).putInt(raw.length).put(raw).putInt((int)crc.getValue()).array();
    }
    static void synthetic(Path root)throws IOException{
        Files.createDirectory(root);String w="test|7|dimension=0";Path wal=root.resolve("source.wal");
        try(var out=Files.newOutputStream(wal,StandardOpenOption.CREATE_NEW)){
            for(int i=1;i<=10000;i++)out.write(anchor(i,w,(i-5000)*32,-1));
        }
        Path sealed=root.resolve("sealed");
        var rootId=SealedRegionalWal.copyStoppedWal(wal,sealed,w);
        var m=SealedRegionalWal.open(sealed,rootId);
        must(m.segments().size()==3,"expected three region-bound segments");
        must(rootId.frames()==10000&&rootId.sourceSha().equals(SealedRegionalWal.sha(wal)),"source");
        var interest=RegionalEventRouting.region(w,new ChunkPos(-4999*32,-1));long[] got={0};
        int loaded=SealedRegionalWal.scanRegion(sealed,m,interest,f->{must(f.seq()==1,"unexpected event");got[0]++;});
        must(loaded==1&&got[0]==1,"regional read must not scan unrelated segments");
        refused(()->SealedRegionalWal.scanRegion(sealed,m,new RegionalEventRouting.Region("other",0,0),f->{}));
        refused(()->SealedRegionalWal.open(sealed,new SealedRegionalWal.Root("0".repeat(64),rootId.sourceSha(),rootId.bytes(),rootId.frames())));
        Path absent=root.resolve("unpublished");Files.createDirectory(absent);
        refused(()->SealedRegionalWal.open(absent,rootId));
        Path broken=root.resolve("broken.wal");
        Files.write(broken,anchor(2,w,0,0),StandardOpenOption.CREATE_NEW);
        refused(()->SealedRegionalWal.copyStoppedWal(broken,root.resolve("bad-seq"),w));
        must(!Files.exists(root.resolve("bad-seq/manifest.bin")),"must not publish gap");
        byte[] torn=anchor(1,w,0,0);Files.write(root.resolve("torn.wal"),Arrays.copyOf(torn,torn.length-1),StandardOpenOption.CREATE_NEW);
        refused(()->SealedRegionalWal.copyStoppedWal(root.resolve("torn.wal"),root.resolve("bad-tail"),w));
        // Deliberately corrupt prototype output only; the original WAL remains untouched.
        Path first=SealedRegionalWal.segmentPath(sealed,0);
        try(var ch=FileChannel.open(first,StandardOpenOption.WRITE)){ch.write(ByteBuffer.wrap(new byte[]{0}),0);ch.force(true);}
        refused(()->SealedRegionalWal.scanRegion(sealed,m,interest,f->{}));
        try(var ch=FileChannel.open(first,StandardOpenOption.WRITE)){ch.truncate(0);}
        refused(()->SealedRegionalWal.open(sealed,rootId));
        must(SealedRegionalWal.sha(wal).equals(rootId.sourceSha()),"original WAL changed");
        System.out.println("SYNTHETIC_SEGMENT_PASS frames=10000 segments=3 selected=1 corrupted/torn/gap/unpublished negatives passed");
    }
    static void actual(Path wal,Path output,String w)throws IOException{
        String before=SealedRegionalWal.sha(wal);long t=System.nanoTime();
        var id=SealedRegionalWal.copyStoppedWal(wal,output,w);
        long writeMs=(System.nanoTime()-t)/1000000;
        must(before.equals(id.sourceSha())&&id.bytes()==Files.size(wal),"original exact SHA/bytes");
        t=System.nanoTime();var m=SealedRegionalWal.open(output,id);long openMs=(System.nanoTime()-t)/1000000;
        // Independent source walk, exact raw bytes and deterministic routing sequence fingerprints.
        var expected=new TreeMap<RegionalEventRouting.Region,Long>();long seq=0,placements=0,cross=0,actors=0;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
            for(SealedRegionalWal.Frame f;(f=SealedRegionalWal.next(in,seq+1,w))!=null;){
                seq++;if(f.raw()[9]==1){placements++;if(f.route().requiredRegions().size()>1)cross++;}
                actors+=f.route().globalActorOwners().size();
                for(var r:f.route().requiredRegions())expected.merge(r,1L,Long::sum);
            }
        }
        must(seq==id.frames()&&placements>0&&m.segments().size()>0,"actual nonempty placement history");
        var reconstructed=SealedRegionalWal.digest();long[] observed={0},bytes={0};
        for(int i=0;i<m.segments().size();i++)SealedRegionalWal.scanSegment(output,m,i,f->{
            reconstructed.update(f.raw());observed[0]++;bytes[0]+=f.raw().length;
            must(f.seq()==observed[0],"reconstruction sequence");
        });
        must(SealedRegionalWal.hex(reconstructed.digest()).equals(before)&&observed[0]==seq&&bytes[0]==id.bytes(),"byte-exact concatenation");
        int checked=0,opened=0;
        for(var e:expected.entrySet()){
            if(checked==8)break;long[] count={0};
            opened+=SealedRegionalWal.scanRegion(output,m,e.getKey(),f->count[0]++);
            must(count[0]==e.getValue(),"actual region route coverage "+e.getKey());checked++;
        }
        must(SealedRegionalWal.sha(wal).equals(before),"authority changed");
        System.out.printf(Locale.ROOT,"ACTUAL_SEGMENT_PASS frames=%d placements=%d crossRegionPlacements=%d actorUUIDRefs=%d bytes=%d regions=%d segments=%d checkedRegions=%d selectedSegmentOpens=%d copyMs=%d catalogOpenMs=%d originalSHA=%s manifestSHA=%s%n",
            seq,placements,cross,actors,id.bytes(),expected.size(),m.segments().size(),checked,opened,writeMs,openMs,before,id.manifestSha());
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=4)throw new IllegalArgumentException("synthetic-dir actual-stopped-wal segment-output exact-world-key");
        synthetic(Path.of(args[0]));actual(Path.of(args[1]),Path.of(args[2]),args[3]);
    }
}
