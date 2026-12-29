package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Independent bounded streaming WAL verification for the actual 147MB+
 * durable group. Avoid retaining every event twice in memory. All source
 * frames CRC and sequence, exact immutable prefix, no extra mutations,
 * complete anchors and exact per-target ACK digest. */
public final class VerifyActualDurableWalAckStreaming {
    private static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    private static JournalEvent frame(DataInputStream in,long seq)throws IOException{
        must(in.readInt()==0x50584A31,"wrong WAL magic");
        int len=in.readInt();must(len>0&&len<=16*1024*1024,"wrong WAL frame length");
        byte[] p=in.readNBytes(len);must(p.length==len,"short payload");
        var crc=new CRC32C();crc.update(p,0,len);must(in.readInt()==(int)crc.getValue(),"WAL frame CRC differs");
        must(ByteBuffer.wrap(p,2,8).getLong()==seq,"WAL sequence gap");
        return PlacementJournal.decode(p);
    }
    public static void main(String[] args)throws Exception{
        must(args.length==3,"source WAL, ACKed copied WAL, original exact PENDING receipt table");
        var source=Path.of(args[0]);var actual=Path.of(args[1]);long bytes=Files.size(source);
        must(Files.size(actual)>bytes&&Files.mismatch(source,actual)==bytes,"source WAL prefix differs");
        var receipt=InitialPhysicsNativeFrontierReceipt.decode(Files.readAllLines(Path.of(args[2])).getFirst());
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var byTarget=new TreeMap<ChunkPos,List<PlacementRecord>>();
        for(var p:hold.owners())byTarget.put(new ChunkPos(p.x(),p.z()),new ArrayList<>());
        must(byTarget.size()==12,"unexpected actual envelope size");
        var started=new TreeSet<ChunkPos>();var completed=new TreeSet<ChunkPos>();var placementSources=new TreeSet<ChunkPos>();
        long seq=0,placements=0,relevant=0;String world=null;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(source),1024*1024))){
            while(in.available()>0){
                var ev=frame(in,++seq);
                if(ev instanceof JournalEvent.AnchorStarted e){
                    if(world==null)world=e.worldKey();must(world.equals(e.worldKey())&&started.add(e.anchor()),"source start identity");
                }else if(ev instanceof JournalEvent.AnchorCompleted e){
                    must(world!=null&&world.equals(e.worldKey())&&started.contains(e.anchor())&&completed.add(e.anchor()),"source completion identity");
                }else if(ev instanceof JournalEvent.PlacementCommitted e){
                    var rec=e.record();placements++;must(world!=null&&world.equals(rec.key().worldKey())&&started.contains(rec.key().anchor())&&!completed.contains(rec.key().anchor()),"placement without active source");
                    placementSources.add(rec.key().anchor());
                    for(var target:rec.targetChunks()){
                        var rows=byTarget.get(target);
                        if(rows!=null){must(++relevant<=1000000,"bounded target placement evidence exceeded");rows.add(rec);}
                    }
                }else throw new IOException("unexpected source ACK or event");
            }
        }
        must(world!=null&&started.equals(completed)&&completed.containsAll(byTarget.keySet())&&completed.containsAll(placementSources)&&completed.size()==1440,"incomplete actual source history");
        long sourceFrames=seq;
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(actual),1024*1024))){
            in.skipNBytes(bytes);
            for(var e:byTarget.entrySet()){
                var ev=frame(in,++seq);must(ev instanceof JournalEvent.ChunkApplied,"extra non-ACK event");
                var ack=(JournalEvent.ChunkApplied)ev;
                must(ack.target().equals(e.getKey())&&ack.worldKey().equals(world)&&ack.digest().equals(PlacementDigest.compute(e.getValue(),e.getKey())),"actual ACK exact target digest differs "+e.getKey());
            }
            must(in.read()==-1,"extra frames after exact native envelope ACK");
        }
        String digest;try(var in=Files.newInputStream(actual)){var h=MessageDigest.getInstance("SHA-256");byte[] b=new byte[1024*1024];for(int n;(n=in.read(b))>=0;)h.update(b,0,n);digest=HexFormat.of().formatHex(h.digest());}
        System.out.printf("ACTUAL_DURABLE_STREAM_WAL_ACK_PASS sourceFrames=%d placements=%d sources=%d relevant=%d ACK=12 fullFrames=%d exactImmutablePrefix=true exactDigests=12 sha256=%s%n",sourceFrames,placements,completed.size(),relevant,seq,digest);
    }
}
