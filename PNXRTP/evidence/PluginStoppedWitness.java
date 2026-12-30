package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.GenerationEnvelopePhaseReceipt;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.migration.leveldb.LevelDBMigrationVersionStore;
import org.powernukkitx.nbt.tag.CompoundTag;
public final class PluginStoppedWitness {
    static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
    static String sha(Path p)throws Exception{var md=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(p)){in.transferTo(new DigestOutputStream(OutputStream.nullOutputStream(),md));}return HexFormat.of().formatHex(md.digest());}
    public static void main(String[] args)throws Exception{
        Path wal=Path.of(args[0]),dbPath=Path.of(args[1]),copy=Path.of(args[2]);
        must(!Files.exists(copy),"copy destination exists");
        String before=sha(wal);
        var acks=new TreeMap<ChunkPos,String>();
        long seq=0,placements=0;var crc=new CRC32C();
        must(!Files.exists(Path.of(wal+".checkpoint")),"unexpected checkpoint (fixture scope)");
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
            for(int first;(first=in.read())!=-1;){
                must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"WAL magic");
                int n=in.readInt();must(n>=10&&n<=64*1024*1024,"bounded frame");
                byte[] b=new byte[n];in.readFully(b);crc.reset();crc.update(b);
                must((int)crc.getValue()==in.readInt()&&b[0]==4&&ByteBuffer.wrap(b,2,8).getLong()==++seq,"WAL CRC and sequence");
                if(b[1]==1)placements++;
                if(b[1]==4){var a=(JournalEvent.ChunkApplied)PlacementJournal.decode(b);acks.put(a.target(),a.digest());}
            }
        }
        must(acks.size()>=3,"expected at least three ACK targets across fresh and cold");
        Files.createDirectory(copy);
        try(var files=Files.list(dbPath)){
            for(var p:files.toList()){must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected path");Files.copy(p,copy.resolve(p.getFileName()));}
        }
        try(DB db=new Iq80DBFactory().open(copy.toFile(),new Options().createIfMissing(false).compressionType(CompressionType.ZLIB_RAW).paranoidChecks(true))){
            try(var snapshot=db.getSnapshot()){
                var rd=new ReadOptions().snapshot(snapshot).verifyChecksums(true).fillCache(false);
                for(var entry:acks.entrySet()){
                    var c=entry.getKey();
                    byte[] version=db.get(LevelDBKeyUtil.VERSION.getKey(c.x(),c.z()),rd);
                    byte[] state=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(c.x(),c.z()),rd);
                    byte[] raw=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(c.x(),c.z()),rd);
                    must(version!=null&&version.length==1&&version[0]==(byte)IChunk.VERSION
                        &&state!=null&&state.length==4&&ByteBuffer.wrap(state).order(ByteOrder.LITTLE_ENDIAN).getInt()==2&&raw!=null,"missing saved DONE "+c);
                    CompoundTag tag;
                    try(var reader=NbtUtils.createReader(new ByteArrayInputStream(raw))){tag=CompoundTag.fromNetwork((NbtMap)reader.readTag());}
                    must(!tag.contains(GenerationPublicationHold.EXTRA_DATA_KEY)&&LevelDBMigrationVersionStore.isRuntimeCurrent(tag),"publication hold or migration "+c);
                    if(tag.contains(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY))
                        must(GenerationEnvelopePhaseReceipt.decode(tag.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)).phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED,"unsettled receipt "+c);
                    System.out.println("ACK_DONE "+c+" "+entry.getValue());
                }
            }
        }
        must(sha(wal).equals(before),"authority changed");
        System.out.printf("PLUGIN_STOPPED_ACK_METADATA_PASS frames=%d placements=%d distinctAckTargets=%d WAL=%s%n",seq,placements,acks.size(),before);
    }
}
