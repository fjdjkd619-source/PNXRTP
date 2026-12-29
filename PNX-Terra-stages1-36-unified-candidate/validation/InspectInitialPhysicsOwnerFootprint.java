package org.powernukkitx.terra.crosschunk.journal;

import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.util.LevelDBKeyUtil;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Scope audit for the exact stopped Stage70 five-target test. Does not
 * mutate original DB or generate any chunks. Direct normal-update subjects
 * are only the minimum owner set: cascades may need additional ownership. */
public final class InspectInitialPhysicsOwnerFootprint {
    private static final String WORLD="world|20261228|dimension=0";
    private static final String EXPECTED="ead12c3f3a5bf4df756ce71327e59f1e9bc9d13bf779492a0515370b7ab40db3";
    record Position(int x,int y,int z){}
    private static final List<ChunkPos> TARGETS=List.of(new ChunkPos(-1,0),new ChunkPos(0,-1),new ChunkPos(0,0),new ChunkPos(0,1),new ChunkPos(1,0));
    private static final int[][] SIDES={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
    static void must(boolean condition,String msg)throws IOException{if(!condition)throw new IOException(msg);}
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new IllegalArgumentException("exact Stage70 recovered WAL, stopped raw DB");
        Path wal=Path.of(args[0]),db=Path.of(args[1]).toRealPath();
        try(var in=new BufferedInputStream(Files.newInputStream(wal))){
            var hash=MessageDigest.getInstance("SHA-256");byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)hash.update(b,0,n);
            must(HexFormat.of().formatHex(hash.digest()).equals(EXPECTED),"exact source identity");
        }
        Map<ChunkPos,Set<Position>> roots=new TreeMap<>();for(var p:TARGETS)roots.put(p,new HashSet<>());
        Set<ChunkPos> acknowledged=new TreeSet<>();Set<ChunkPos> completed=new HashSet<>();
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
                        for(var intent:rec.physics()){
                            var set=roots.get(intent.chunk());
                            if(set!=null&&intent.applyPhysics()){
                                must(intent.y()>=-64&&intent.y()<=319,"out of range");
                                set.add(new Position(intent.x(),intent.y(),intent.z()));
                            }
                        }
                    }
                    case JournalEvent.AnchorStarted c -> must(c.worldKey().equals(WORLD),"foreign start");
                    case JournalEvent.AnchorCompleted c -> {must(c.worldKey().equals(WORLD),"foreign completion");must(completed.add(c.anchor()),"duplicate complete");}
                    case JournalEvent.ChunkApplied c -> {must(c.worldKey().equals(WORLD),"foreign ACK");must(acknowledged.add(c.target()),"duplicate ACK");}
                }
            }
        }
        must(seq==328145&&placements==325410&&completed.size()==1365&&acknowledged.equals(Set.copyOf(TARGETS)),"unexpected full test identity");
        Path temp=Files.createTempDirectory("pnx-physics-owner-inspect-");
        try{
            try(var fs=Files.list(db)){for(Path p:fs.toList()){must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected path");Files.copy(p,temp.resolve(p.getFileName()));}}
            try(DB copy=new Iq80DBFactory().open(temp.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
                var reads=new ReadOptions().verifyChecksums(true);
                Set<ChunkPos> union=new TreeSet<>();
                for(var entry:roots.entrySet()){
                    var target=entry.getKey();var direct=new TreeSet<ChunkPos>();direct.add(target);int subjects=0,cross=0;
                    for(var root:entry.getValue())for(var side:SIDES){
                        int y=root.y()+side[1];if(y < -64||y>319)continue;
                        var pos=ChunkPos.fromBlock(root.x()+side[0],root.z()+side[2]);
                        direct.add(pos);subjects++;if(!pos.equals(target))cross++;
                    }
                    union.addAll(direct);System.out.printf("TARGET %s physicsRoots=%d layer0Direct=%d crossing=%d ownedChunks=%s%n",target,entry.getValue().size(),subjects,cross,direct);
                }
                int absent=0,notAck=0;
                for(var pos:union){
                    byte[] state=copy.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(pos.x(),pos.z()),reads);
                    String value=state==null?"ABSENT":state.length==4?Integer.toString(ByteBuffer.wrap(state).order(ByteOrder.LITTLE_ENDIAN).getInt()):"INVALID";
                    must(!value.equals("INVALID"),"bad state size");
                    if(state==null)absent++;if(!acknowledged.contains(pos))notAck++;
                    System.out.printf("OWNER %s rawFinalization=%s WAL_ACK=%s%n",pos,value,acknowledged.contains(pos));
                }
                System.out.printf("MINIMUM_OWNER_SCOPE targets=%d allDistinct=%d missingACK=%d missingRawFinalization=%d%n",roots.size(),union.size(),notAck,absent);
            }
        }finally{try(var files=Files.walk(temp)){for(Path p:files.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
    }
}
