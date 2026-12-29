package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import org.cloudburstmc.nbt.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.utils.ItemHelper;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Offline copy-only native capture proof; no WAL open/recovery or live state. */
public final class VerifyNativeLiquidCaptureStorage {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    private static String digest(String domain,long clock,List<String> rows)throws Exception{
        var hash=MessageDigest.getInstance("SHA-256");hash.update((domain+"\0"+clock+"\0"+rows.size()+"\0").getBytes(StandardCharsets.US_ASCII));
        rows.stream().sorted().forEach(r->hash.update(r.getBytes(StandardCharsets.US_ASCII)));return HexFormat.of().formatHex(hash.digest());
    }
    record RawQueueProof(int count,long clock,List<String> relative){RawQueueProof{relative=List.copyOf(relative);}}
    static RawQueueProof checkQueue(byte[] bytes,String kind,String[] expected,int off,int cx,int cz)throws Exception{
        int count=Integer.parseInt(expected[off]);long clock=Long.parseLong(expected[off+1]);var exact=new ArrayList<String>();var relative=new ArrayList<String>();
        if(bytes!=null){
            must(bytes.length<=8*1024*1024,"raw queue byte budget");NbtMap n;
            try(var in=new ByteArrayInputStream(bytes);var reader=NbtUtils.createReaderLE(in)){var value=reader.readTag();must(value instanceof NbtMap&&in.available()==0,"invalid raw queue");n=(NbtMap)value;}
            must(n.getInt("pnxTickFormat")==1&&n.getLong("pnxCurrentTick64")==clock&&n.getInt("currentTick")==((int)clock),"baseline queue clock or format differs");
            var rows=n.getList("tickList",NbtType.COMPOUND);must(rows.size()==count&&count>0&&count<=8192,"baseline queue count differs");
            for(var row:rows){
                int x=row.getInt("x"),y=row.getInt("y"),z=row.getInt("z"),layer=row.getInt("pnxLayer"),order=row.getInt("pnxOrder");long time=row.getLong("time");boolean check=row.getBoolean("pnxCheck");
                must((x>>4)==cx&&(z>>4)==cz&&y>=-64&&y<=319&&layer>=0&&layer<=1&&time>=0&&row.keySet().containsAll(Set.of("x","y","z","pnxLayer","pnxOrder","pnxCheck","time","blockState")),"invalid raw scheduled row");
                var nativeState=row.getCompound("blockState");var state=ItemHelper.getBlockStateHelper(nativeState);must(state!=null&&state.getBlockStateTag().equals(nativeState),"noncanonical native scheduled state");
                String prefix=x+"|"+y+"|"+z+"|"+layer+"|"+order+"|"+(check?1:0)+"|",suffix="|"+HexFormat.of().formatHex(PnxBlockStateCodec.encode(state))+"\n";
                exact.add(prefix+time+suffix);relative.add(prefix+Math.max(1L,Math.subtractExact(time,clock))+suffix);
            }
        }else must(count==0&&clock==0,"missing baseline raw queue");
        must(digest("pnxterra-frozen-"+kind+"-native-v1",clock,exact).equals(expected[off+2])
                &&digest("pnxterra-frozen-"+kind+"-delay-v1",0,relative).equals(expected[off+3]),"raw baseline queue fingerprint differs");
        return new RawQueueProof(count,clock,relative);
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=6)throw new IllegalArgumentException("stopped RUNNING db, cold RUNNING db, new copy directory, receipt TSV, warm WAL, cold WAL");
        var out=Path.of(args[2]);Files.createDirectory(out);var aPath=out.resolve("warm");var bPath=out.resolve("cold");
        VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),aPath);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[1]),bPath);
        var receiptRows=Files.readAllLines(Path.of(args[3]));var receipt=InitialPhysicsNativeFrontierReceipt.decode(receiptRows.getFirst());
        var baseline=new HashMap<ChunkPos,String[]>();for(var row:receiptRows.subList(1,receiptRows.size())){var cols=row.split("\\t");must(cols.length==11&&baseline.put(new ChunkPos(Integer.parseInt(cols[0]),Integer.parseInt(cols[1])),cols)==null,"invalid baseline receipt row");}
        must(baseline.size()==12,"missing baseline receipt rows");Registries.BLOCK.init();
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var running=GenerationEnvelopePhaseReceipt.pending(hold).begin();
        must(hold.owners().size()==12&&hold.effectOwners().size()==4,"wrong capture envelope");
        int checked=0,present=0,scheduled=0,random=0;
        try(DB a=new Iq80DBFactory().open(aPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());DB b=new Iq80DBFactory().open(bPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());var as=a.getSnapshot();var bs=b.getSnapshot()){
            var ar=new ReadOptions().verifyChecksums(true).snapshot(as);var br=new ReadOptions().verifyChecksums(true).snapshot(bs);
            for(var p:hold.owners()){
                int x=p.x(),z=p.z();var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);
                var old=VerifyNativeEnvelopePhaseStorage.nbt(a.get(meta,ar));var now=VerifyNativeEnvelopePhaseStorage.nbt(b.get(meta,br));
                must(old.equals(now)&&old.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
                    &&old.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&old.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(running.encode())&&!old.containsKey("pendingNormalTickBlocks"),"raw RUNNING metadata or queue differs "+p);
                var row=baseline.get(new ChunkPos(x,z));must(row!=null,"missing expected queue owner");
                scheduled+=checkQueue(a.get(LevelDBKeyUtil.PENDING_TICKS.getKey(x,z),ar),"scheduled",row,3,x,z).count();
                random+=checkQueue(a.get(LevelDBKeyUtil.RANDOM_TICKS.getKey(x,z),ar),"random",row,7,x,z).count();
                var keys=new ArrayList<byte[]>();
                for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
                for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));
                keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var key:keys){byte[] before=a.get(key,ar),after=b.get(key,br);must(Arrays.equals(before,after),"nonmetadata raw key changed "+p);checked++;if(before!=null)present++;}
            }
        }
        must(checked==588,"wrong raw physical key count");
        String sourceHash=verifySourceWal(Path.of(args[4]),Path.of(args[5]));
        System.out.printf("RAW_NATIVE_LIQUID_CAPTURE_PASS running12 held12 keys=%d present=%d baselineScheduled=%d baselineRandom=%d noNewRawTicks metadataIdentical WALframes=%d CRC=all ACK=0 SHA=%s%n",checked,present,scheduled,random,28,sourceHash);
    }    static String verifySourceWal(Path sourcePath,Path coldPath)throws Exception{
        byte[] source=Files.readAllBytes(sourcePath),cold=Files.readAllBytes(coldPath);must(Arrays.equals(source,cold),"capture WAL changed after restart");
        var buf=ByteBuffer.wrap(source);int frames=0,placements=0;var started=new TreeSet<ChunkPos>();var completed=new TreeSet<ChunkPos>();
        while(buf.hasRemaining()){
            must(buf.remaining()>=12&&buf.getInt()==0x50584A31,"wrong WAL header");int len=buf.getInt();must(len>0&&len<=16*1024*1024&&buf.remaining()>=len+4,"invalid payload size");byte[] p=new byte[len];buf.get(p);var crc=new CRC32C();crc.update(p,0,len);must((int)crc.getValue()==buf.getInt(),"WAL CRC differs");must(ByteBuffer.wrap(p,2,8).getLong()==++frames,"WAL sequence differs");
            switch(PlacementJournal.decode(p)){
                case JournalEvent.AnchorStarted e -> must(started.add(e.anchor()),"duplicate source anchor");
                case JournalEvent.AnchorCompleted e -> must(completed.add(e.anchor()),"duplicate completed anchor");
                case JournalEvent.PlacementCommitted e -> placements++;
                default -> throw new IOException("unexpected ACK/event in capture WAL");
            }
        }
        must(frames==28&&placements==4&&started.equals(completed)&&started.size()==12,"capture WAL source closure differs");
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(source));
    }

}
