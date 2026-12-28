package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import java.security.*;
import java.util.zip.CRC32C;

/** Streaming authoritative primary audit; no PlacementJournal constructor or payload list. */
public final class PrimaryIdentityAudit {
    static long events,placements,links,started,completed,applied;
    static PrintWriter identities;
    static String canonicalHash(JournalEvent event)throws Exception{
        var hash=MessageDigest.getInstance("SHA-256");
        try(var output=new DataOutputStream(new DigestOutputStream(OutputStream.nullOutputStream(),hash))){
            JournalCheckpoint.writeEvent(output,event);
        }
        return java.util.HexFormat.of().formatHex(hash.digest());
    }
    static void inspect(JournalEvent event)throws IOException{
        events++;
        if(event instanceof JournalEvent.PlacementCommitted p){
            placements++;links+=p.record().targetChunks().size();
            try{identities.println(p.record().key().stableId()+"\t"+canonicalHash(event));}
            catch(Exception error){throw new IOException(error);}
        }else if(event instanceof JournalEvent.AnchorStarted)started++;
        else if(event instanceof JournalEvent.AnchorCompleted)completed++;
        else if(event instanceof JournalEvent.ChunkApplied)applied++;
    }
    public static void main(String[] args)throws Exception{
        Path wal=Path.of(args[0]),checkpoint=Path.of(args[0]+".checkpoint");
        identities=new PrintWriter(Files.newBufferedWriter(Path.of(args[1])));
        long watermark=Files.exists(checkpoint)?JournalCheckpoint.readEach(checkpoint,PrimaryIdentityAudit::inspect):0;
        long next=watermark+1,previous=0,frames=0,covered=0;
        try(var input=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
            long consumed=0,size=Files.size(wal);
            while(consumed<size){
                if(input.readInt()!=0x50584a31)throw new IOException("WAL magic");
                int length=input.readInt();
                if(length<10||length>64*1024*1024)throw new IOException("Frame length");
                byte[] payload=input.readNBytes(length);
                if(payload.length!=length)throw new EOFException("Payload");
                CRC32C crc=new CRC32C();crc.update(payload);
                if((int)crc.getValue()!=input.readInt())throw new IOException("CRC32C");
                long sequence=ByteBuffer.wrap(payload,2,8).getLong();
                if(sequence<=previous)throw new IOException("Unordered WAL");
                if(sequence>watermark){
                    if(sequence!=next++)throw new IOException("Noncontiguous sequence");
                    inspect(PlacementJournal.decode(payload));
                }else{
                    if(next!=watermark+1)throw new IOException("Covered frame after new data");
                    covered++;
                }
                previous=sequence;consumed+=length+12L;frames++;
            }
            if(consumed!=size)throw new IOException("Trailing bytes");
        }finally{identities.close();}
        if(identities.checkError())throw new IOException("Primary identity output failed");
        System.out.println("{\"primary_integrity_and_order_valid\":true,\"events\":"+events
            +",\"placement_events\":"+placements+",\"target_identity_links\":"+links
            +",\"started_events\":"+started+",\"completed_events\":"+completed
            +",\"applied_events\":"+applied+",\"checkpoint_watermark\":"+watermark
            +",\"wal_frames\":"+frames+",\"covered_wal_frames\":"+covered+"}");
    }
}
