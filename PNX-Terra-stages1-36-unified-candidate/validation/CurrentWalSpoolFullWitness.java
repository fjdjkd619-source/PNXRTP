package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Byte equality on the complete, independently produced interrupted Study07 WAL.
 * Measures only the two scratch history writers, never generation or Nexuz TPS. */
public final class CurrentWalSpoolFullWitness {
    private static final String SHA="52e85c4cd2a712e3c3bb14e2b602b82c649acdee0c30e9827bd9f63984dfe4a8";
    public static void main(String[] args)throws Exception {
        if(args.length!=2)throw new IllegalArgumentException("source WAL and new output dir");
        Path input=Path.of(args[0]),dir=Path.of(args[1]);
        require(Files.isRegularFile(input)&&!Files.isSymbolicLink(input),"ordinary source");
        require(hash(input).equals(SHA),"exact pinned WAL");Files.createDirectory(dir);
        Path old=dir.resolve("ordinary.spool"),next=dir.resolve("direct.spool");
        long count=0,placements=0,starts=0,completes=0,acks=0,consumed=0,oldNanos=0,newNanos=0,encodeNanos=0;
        try(var stream=new DataInputStream(new BufferedInputStream(Files.newInputStream(input)));
            var ordinary=new JournalEventSpool(old);var direct=new JournalEventSpool(next)){
            long length=Files.size(input);
            while(consumed<length){
                require(stream.readInt()==0x50584A31,"WAL magic");
                int n=stream.readInt();require(n>=11&&n<=64*1024*1024&&n<=length-consumed-12,"complete frame");
                byte[] raw=stream.readNBytes(n);require(raw.length==n,"frame payload");
                var crc=new CRC32C();crc.update(raw);require((int)crc.getValue()==stream.readInt(),"CRC");
                consumed+=12L+n;
                JournalEvent event=PlacementJournal.decode(raw);
                count++;
                if(event instanceof JournalEvent.PlacementCommitted)placements++;
                else if(event instanceof JournalEvent.AnchorStarted)starts++;
                else if(event instanceof JournalEvent.AnchorCompleted)completes++;
                else if(event instanceof JournalEvent.ChunkApplied)acks++;
                else throw new AssertionError("event");
                // Encode the decoded immutable event with the current production codec.
                long begin=System.nanoTime();byte[] rebuilt=PlacementJournal.encodeCurrentEvent(event);encodeNanos+=System.nanoTime()-begin;
                require(Arrays.equals(raw,rebuilt),"current writer changed frame "+count);
                if((count&1)==0){
                    begin=System.nanoTime();ordinary.append(event);oldNanos+=System.nanoTime()-begin;
                    begin=System.nanoTime();direct.appendEncodedCurrentV4(rebuilt);newNanos+=System.nanoTime()-begin;
                }else{
                    begin=System.nanoTime();direct.appendEncodedCurrentV4(rebuilt);newNanos+=System.nanoTime()-begin;
                    begin=System.nanoTime();ordinary.append(event);oldNanos+=System.nanoTime()-begin;
                }
                if(count%25000==0)System.out.printf("CURRENT_CODEC_PROGRESS events=%d oldMs=%d directMs=%d%n",count,oldNanos/1_000_000,newNanos/1_000_000);
            }
            require(stream.read()==-1&&consumed==length,"tail");
            require(count==174877&&placements==173201&&starts==839&&completes==837&&acks==0,"expected real event counts");
            require(ordinary.eventCount()==count&&direct.eventCount()==count&&ordinary.bytesWritten()==direct.bytesWritten(),"spool counters");
            require(Files.mismatch(old,next)==-1,"spool bytes differ");
            String spool=hash(old);require(hash(next).equals(spool),"spool SHA");
            System.out.printf("CURRENT_CODEC_FULL_PASS events=%d placements=%d starts=%d completes=%d acks=%d spoolBytes=%d spoolSha=%s encoderMs=%d ordinaryAppendMs=%d directAppendMs=%d%n",
                    count,placements,starts,completes,acks,ordinary.bytesWritten(),spool,encodeNanos/1_000_000,oldNanos/1_000_000,newNanos/1_000_000);
        }
        require(hash(input).equals(SHA),"source changed");
    }
    private static String hash(Path p)throws Exception{
        var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){byte[] b=new byte[65536];for(int n;(n=in.read(b))>=0;)if(n>0)md.update(b,0,n);}return HexFormat.of().formatHex(md.digest());
    }
    private static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
}
