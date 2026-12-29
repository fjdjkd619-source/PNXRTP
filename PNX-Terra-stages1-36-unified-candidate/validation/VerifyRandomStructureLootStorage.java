package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.util.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.zip.CRC32C;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;

/** Independent raw WAL and LevelDB readback; exclusively copies stopped private fixture. */
public final class VerifyRandomStructureLootStorage {
    record Cell(int x,int y,int z){}
    static void must(boolean good,String msg)throws IOException{if(!good)throw new IOException(msg);}
    static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}
    static Map<Integer,NbtMap> stacks(List<NbtMap> list)throws IOException{
        var out=new TreeMap<Integer,NbtMap>();
        for(var item:list)must(out.put((int)item.getByte("Slot"),item)==null,"duplicate stored slot");
        return out;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=5||!Set.of("verify","mutate-count").contains(args[0]))throw new IllegalArgumentException("verify|mutate-count WAL stopped-db fresh-copy exact-wal-sha");
        boolean mutate=args[0].equals("mutate-count");
        Path source=Path.of(args[2]).toRealPath(),out=Path.of(args[3]).toAbsolutePath().normalize();
        must(source.getParent().getParent().getParent().resolve(".r16-private-loot-fixture").toFile().isFile(),"private fixture marker");
        must(!out.startsWith(source)&&!Files.exists(out),"require fresh stopped DB copy outside original");
        Files.createDirectory(out);try(var stream=Files.list(source)){for(var p:stream.toList()){must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected DB path");Files.copy(p,out.resolve(p.getFileName()));}}
        byte[] raw=Files.readAllBytes(Path.of(args[1]));must(sha(raw).equals(args[4]),"exact WAL hash");
        var records=new ArrayList<PlacementRecord>();var anchors=new HashSet<ChunkPos>();var acks=new HashSet<ChunkPos>();
        try(var in=new DataInputStream(new ByteArrayInputStream(raw))){
            int seq=0;while(in.available()>0){must(in.readInt()==0x50584a31,"magic");int n=in.readInt();must(n>=11&&n<=in.available()-4,"size");var p=in.readNBytes(n);var crc=new CRC32C();crc.update(p);must((int)crc.getValue()==in.readInt()&&p[0]==4&&ByteBuffer.wrap(p,2,8).getLong()==++seq,"CRC/seq");
                var event=PlacementJournal.decode(p);if(event instanceof JournalEvent.PlacementCommitted c)records.add(c.record());
                if(event instanceof JournalEvent.AnchorCompleted a)must(anchors.add(a.anchor()),"duplicate complete");
                if(event instanceof JournalEvent.ChunkApplied a)must(acks.add(a.target()),"duplicate ACK");
            }
        }
        must(records.size()==64&&anchors.size()==4&&anchors.equals(acks),"wrong journal scope");
        Map<Cell,BlockEntityIntent> expected=new HashMap<>();
        for(var r:records){must(r.blockEntities().size()==1,"root actor");for(var i:r.blockEntities())must(expected.put(new Cell(i.x(),i.y(),i.z()),i)==null,"duplicate root actor");}
        Registries.BLOCK.init();
        int cells=0,chests=0,stacks=0;boolean changed=false;
        try(DB db=new Iq80DBFactory().open(out.toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW))){
            var read=new ReadOptions().verifyChecksums(true);
            for(var chunk:new TreeSet<>(acks)){
                int cx=chunk.x(),cz=chunk.z();var sections=new HashMap<Integer,ChunkSection>();
                for(var w:PlacementProjection.resolve(records,chunk).values()){
                    var b=w.write();int y=b.y()>>4;
                    if(!sections.containsKey(y)){var data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,y),read);sections.put(y,data==null?null:VerifySmokePersistence.decodePhysicalSection(data,y));}
                    var section=sections.get(y);var state=section==null?BlockAir.STATE:section.getBlockState(b.x()&15,b.y()&15,b.z()&15,b.layer());
                    must(Arrays.equals(PnxBlockStateCodec.encode(state),b.canonicalState()),"physical holder block mismatch");
                    cells++;
                }
                var key=LevelDBKeyUtil.BLOCK_ENTITIES.getKey(cx,cz);var maps=new ArrayList<>(VerifyBanditTileStorage.decode(db.get(key,read)));
                for(int idx=0;idx<maps.size();idx++){
                    var actual=maps.get(idx);var pos=new Cell(actual.getInt("x"),actual.getInt("y"),actual.getInt("z"));var i=expected.remove(pos);if(i==null)continue;
                    var tag=PnxBlockEntityNbtCodec.fromIntent(i).toNetwork();
                    must("Chest".equals(actual.getString("id"))&&!actual.containsKey(PnxStructureLoot.MARKER)&&actual.getString("CustomName").equals(tag.getString("CustomName"))&&actual.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(tag.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"raw chest identity");
                    var want=stacks(tag.getList("Items",NbtType.COMPOUND));var got=stacks(actual.getList("Items",NbtType.COMPOUND));
                    must(want.keySet().equals(got.keySet()),"raw slot set differs "+pos);
                    for(var slot:want.keySet()){
                        var a=got.get(slot);var e=want.get(slot);
                        must(a.getString("Name").equals(e.getString("Name"))&&a.getByte("Count")==e.getByte("Count")&&a.getShort("Damage")==e.getShort("Damage"),"raw stack differs "+pos+" "+slot);
                        must(Objects.equals(a.get("tag"),e.get("tag")),"raw item metadata differs "+pos+" "+slot);
                    }
                    chests++;stacks+=got.size();
                    if(mutate&&!changed){
                        var items=new ArrayList<NbtMap>(actual.getList("Items",NbtType.COMPOUND));var bread=items.stream().filter(b->b.getByte("Slot")==17).findFirst().orElseThrow();
                        items.set(items.indexOf(bread),bread.toBuilder().putByte("Count",(byte)(bread.getByte("Count")+1)).build());maps.set(idx,actual.toBuilder().putList("Items",NbtType.COMPOUND,items).build());
                        db.put(key,VerifyBanditTileStorage.encode(maps),new WriteOptions().sync(true));changed=true;
                    }
                }
            }
        }
        must(chests==64&&cells>=64&&expected.isEmpty()&&(!mutate||changed),"incomplete raw cells/actors");
        System.out.printf("%s rawBlocks=%d chests=%d lootStacks=%d ACK=4 unchanged WAL%n",mutate?"RANDOM_LOOT_MUTATED_COPY":"RANDOM_LOOT_RAW_STORAGE_PASS",cells,chests,stacks);
    }
}
