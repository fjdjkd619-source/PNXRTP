package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Read-only direct closure witness for the marked stopped seed20261228
 * full-reach diagnostic. A candidate projection is authoritative only when
 * every anchor in its exact dependency envelope completed. ACK digests, when
 * present, must equal independently regenerated projection digests.
 * This never treats closed projection as a native private retained chunk. */
public final class InspectInitialPhysicsOwnerClosure {
    private static final String WORLD="world|20261228|dimension=0";
    private static final List<ChunkPos> TARGETS=List.of(new ChunkPos(-1,0),new ChunkPos(0,-1),
            new ChunkPos(0,0),new ChunkPos(0,1),new ChunkPos(1,0));
    private static final ChunkPos DIAGONAL=new ChunkPos(1,1);
    static void must(boolean condition,String msg)throws IOException{if(!condition)throw new IOException(msg);}
    public static void main(String[] args)throws Exception{
        if(args.length!=2||!args[1].matches("[0-9a-f]{64}"))throw new IllegalArgumentException("stopped WAL exact SHA256");
        Path wal=Path.of(args[0]);var hash=MessageDigest.getInstance("SHA-256");
        try(var in=new BufferedInputStream(Files.newInputStream(wal))){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)hash.update(b,0,n);}
        must(HexFormat.of().formatHex(hash.digest()).equals(args[1]),"wrong exact source");
        Map<ChunkPos,List<PlacementRecord>> candidates=new TreeMap<>();
        for(ChunkPos target:TARGETS)candidates.put(target,new ArrayList<>());
        candidates.put(DIAGONAL,new ArrayList<>());
        Set<ChunkPos> starts=new HashSet<>(),completed=new HashSet<>();
        Map<ChunkPos,String> ack=new TreeMap<>();
        long seq=0,placements=0;CRC32C crc=new CRC32C();
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
            for(int first;(first=in.read())!=-1;){
                must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"frame magic");
                int len=in.readInt();must(len>=10&&len<=64*1024*1024,"frame length");
                byte[] payload=in.readNBytes(len);must(payload.length==len,"short payload");
                crc.reset();crc.update(payload);must((int)crc.getValue()==in.readInt(),"CRC");
                must(payload[0]==4&&ByteBuffer.wrap(payload,2,8).getLong()==++seq,"version/seq");
                var event=PlacementJournal.decode(payload);
                switch(event){
                    case JournalEvent.PlacementCommitted c -> {
                        placements++;var rec=c.record();must(rec.key().worldKey().equals(WORLD),"foreign placement");
                        for(var target:rec.targetChunks()){
                            var list=candidates.get(target);
                            if(list!=null){must(list.size()<100000,"bounded projected records");list.add(rec);}
                        }
                    }
                    case JournalEvent.AnchorStarted c -> {must(c.worldKey().equals(WORLD),"foreign start");must(starts.add(c.anchor()),"duplicate start");}
                    case JournalEvent.AnchorCompleted c -> {must(c.worldKey().equals(WORLD),"foreign completion");must(starts.contains(c.anchor())&&completed.add(c.anchor()),"invalid completion");}
                    case JournalEvent.ChunkApplied c -> {must(c.worldKey().equals(WORLD),"foreign ACK");must(ack.put(c.target(),c.digest())==null,"duplicate ACK");}
                }
            }
        }
        Map<ChunkPos,InitialPhysicsOwnerClosure.Projection> available=new TreeMap<>();
        for(var e:candidates.entrySet()){
            ChunkPos target=e.getKey();int closed=0;
            for(int x=-16;x<=16;x++)for(int z=-16;z<=16;z++)
                if(completed.contains(new ChunkPos(target.x()+x,target.z()+z)))closed++;
            if(closed<1089){
                must(!ack.containsKey(target),"ACK without exact closure");
                System.out.printf("PROJECTION_UNKNOWN target=%s anchors=%d/1089 ack=false%n",target,closed);continue;
            }
            String digest=PlacementDigest.compute(e.getValue(),target);
            if(ack.containsKey(target))must(ack.get(target).equals(digest),"actual ACK digest mismatch");
            var roots=PlacementProjection.resolvePhysics(e.getValue(),target);
            available.put(target,new InitialPhysicsOwnerClosure.Projection(target,digest,roots));
            System.out.printf("PROJECTION_CLOSED target=%s anchors=%d/1089 ack=%s records=%d activeRoots=%d digest=%s%n",
                    target,closed,ack.containsKey(target),e.getValue().size(),roots.stream().filter(PhysicsIntent::applyPhysics).count(),digest);
        }
        for(var requested:List.of(TARGETS,List.of(new ChunkPos(0,0)))){
            var plan=InitialPhysicsOwnerClosure.plan(requested,available);
            System.out.printf("DIRECT_OWNER_PLAN requested=%s status=%s owners=%s missing=%s roots=%d examined=%d%n",
                    requested,plan.status(),plan.owners(),plan.missing(),plan.activeRoots().size(),plan.examinedProjectionSha256().size());
        }
        System.out.printf("CLOSURE_WAL_SCOPE frames=%d placements=%d starts=%d completed=%d acks=%d; no native retention or effect settlement proof%n",
                seq,placements,starts.size(),completed.size(),ack.size());
    }
}
