package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;
import org.powernukkitx.level.format.GenerationPublicationHold;

/** Offline WAL proof: no opening a journal, rebuilding the index or trusting
 * its live ACK count. Independently validate every CRC/source frame and each
 * exact target digest against the original immutable placement record set. */
public final class VerifyNativeEnvelopeWalAckStorage {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    private static List<JournalEvent> frames(byte[] bytes)throws IOException{
        var buf=ByteBuffer.wrap(bytes);var events=new ArrayList<JournalEvent>();
        long seq=0;
        while(buf.hasRemaining()){
            must(buf.remaining()>=12&&buf.getInt()==0x50584A31,"incomplete or wrong WAL header");
            int len=buf.getInt();must(len>0&&len<=16*1024*1024&&buf.remaining()>=len+4,"invalid WAL payload");
            byte[] p=new byte[len];buf.get(p);var crc=new CRC32C();crc.update(p,0,len);
            must((int)crc.getValue()==buf.getInt(),"WAL CRC32C differs");
            long observed=ByteBuffer.wrap(p,2,8).getLong();must(observed==++seq,"WAL sequence gap");
            events.add(PlacementJournal.decode(p));
        }
        return events;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=4||!Set.of("exact","no-ack-after-mutation").contains(args[0]))
            throw new IllegalArgumentException("exact|no-ack-after-mutation original WAL result WAL receipt TSV");
        byte[] source=Files.readAllBytes(Path.of(args[1])),result=Files.readAllBytes(Path.of(args[2]));
        must(result.length>=source.length&&Arrays.equals(source,Arrays.copyOf(result,source.length)),"original source WAL prefix changed");
        var original=frames(source);var actual=frames(result);
        var receipt=InitialPhysicsNativeFrontierReceipt.decode(Files.readAllLines(Path.of(args[3])).getFirst());
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var targets=new TreeSet<ChunkPos>();for(var p:hold.owners())targets.add(new ChunkPos(p.x(),p.z()));
        must(targets.size()==12,"wrong fixture targets");
        var completed=new TreeSet<ChunkPos>();var placements=new ArrayList<PlacementRecord>();String world=null;
        for(var event:original){
            if(event instanceof JournalEvent.AnchorCompleted e){if(world==null)world=e.worldKey();must(world.equals(e.worldKey())&&completed.add(e.anchor()),"original anchor identity");}
            else if(event instanceof JournalEvent.PlacementCommitted e)placements.add(e.record());
            else must(event instanceof JournalEvent.AnchorStarted,"original source contains ACK");
        }
        must(world!=null&&completed.containsAll(targets),"incomplete source targets");
        for(var record:placements)must(world.equals(record.key().worldKey())&&completed.contains(record.key().anchor()),"incomplete placement source");
        if(args[0].equals("no-ack-after-mutation")){
            must(actual.size()==original.size()+1&&actual.getLast() instanceof JournalEvent.PlacementCommitted,"wrong isolated WAL mutation");
            must(actual.stream().noneMatch(JournalEvent.ChunkApplied.class::isInstance),"unexpected ACK after rejected mutation");
            System.out.printf("RAW_NATIVE_ENVELOPE_WAL_NO_ACK sourceFrames=%d actualFrames=%d CRC=all%n",original.size(),actual.size());return;
        }
        must(actual.size()==original.size()+targets.size(),"wrong envelope ACK frame count");
        var order=new ArrayList<>(targets);
        for(int i=0;i<order.size();i++){
            var event=actual.get(original.size()+i);var p=order.get(i);
            must(event instanceof JournalEvent.ChunkApplied,"extra non-ACK event");
            var ack=(JournalEvent.ChunkApplied)event;
            var digest=PlacementDigest.compute(placements.stream().filter(r->r.targetChunks().contains(p)).toList(),p);
            must(ack.target().equals(p)&&ack.worldKey().equals(world)&&ack.digest().equals(digest),"wrong exact ACK "+p);
        }
        System.out.printf("RAW_NATIVE_ENVELOPE_WAL_ACK_PASS sourceFrames=%d ACK=12 fullFrames=%d CRC=all exactDigests=12 sha256=%s%n",
            original.size(),actual.size(),HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(result)));
    }
}
