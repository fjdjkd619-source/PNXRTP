package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.migration.leveldb.LevelDBMigrationVersionStore;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Independent stopped raw PENDING proof on a NEW copy of the exact full-reach
 * actual Terra envelope. No live chunk, journal open, actor update, or release. */
public final class VerifyActualNativePendingStorage {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("stopped actual Terra db, new raw-copy path, independent PENDING TSV");
        var rows=Files.readAllLines(Path.of(args[2]));var receipt=InitialPhysicsNativeFrontierReceipt.decode(rows.getFirst());
        must(receipt.reach()==256,"real full loaded dependency reach required");
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var pending=GenerationEnvelopePhaseReceipt.pending(hold);
        var expected=new TreeMap<ChunkPos,String[]>();
        for(var row:rows.subList(1,rows.size())){var cols=row.split("\\t",-1);must(cols.length==11,"invalid independent PENDING row");var p=new ChunkPos(Integer.parseInt(cols[0]),Integer.parseInt(cols[1]));must(expected.put(p,cols)==null,"duplicate row");}
        var memberSet=new TreeSet<ChunkPos>();for(var p:hold.owners())memberSet.add(new ChunkPos(p.x(),p.z()));
        must(expected.keySet().equals(memberSet)&&memberSet.size()==12&&hold.effectOwners().size()==4,"wrong actual exact envelope members");
        var copy=Path.of(args[1]);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),copy);
        Registries.BLOCK.init();int checked=0,present=0,scheduled=0,random=0;
        try(DB db=new Iq80DBFactory().open(copy.toFile(),VerifyNativeEnvelopePhaseStorage.options());var snapshot=db.getSnapshot()){
            var opts=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var p:memberSet){int x=p.x(),z=p.z();var cols=expected.get(p);
                var meta=VerifyNativeEnvelopePhaseStorage.nbt(db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z),opts));
                must(LevelDBMigrationVersionStore.isRuntimeCurrent(org.powernukkitx.nbt.tag.CompoundTag.fromNetwork(meta))&&!meta.containsKey("pendingNormalTickBlocks")
                    &&meta.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())
                    &&meta.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())
                    &&meta.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(pending.encode()),"actual PENDING metadata mismatch "+p);
                var ver=db.get(LevelDBKeyUtil.VERSION.getKey(x,z),opts);var fin=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x,z),opts);
                var av=db.get(LevelDBKeyUtil.ACTOR_DIGEST_VERSION.getKey(x,z),opts);var actors=db.get(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()),opts);
                must(ver!=null&&ver.length==1&&(ver[0]&255)==IChunk.VERSION&&fin!=null&&fin.length==4&&ByteBuffer.wrap(fin).order(ByteOrder.LITTLE_ENDIAN).getInt()==2&&av!=null&&av.length==1&&av[0]==0&&actors!=null&&actors.length==0,"actual native chunk/actor version "+p);
                for(var unsupported:List.of(LevelDBKeyUtil.BLOCK_ENTITIES,LevelDBKeyUtil.ENTITIES,LevelDBKeyUtil.LEGACY_TERRAIN))must(db.get(unsupported.getKey(x,z),opts)==null,"unsupported native content "+p);
                scheduled+=VerifyNativeLiquidCaptureStorage.checkQueue(db.get(LevelDBKeyUtil.PENDING_TICKS.getKey(x,z),opts),"scheduled",cols,3,x,z).count();
                random+=VerifyNativeLiquidCaptureStorage.checkQueue(db.get(LevelDBKeyUtil.RANDOM_TICKS.getKey(x,z),opts),"random",cols,7,x,z).count();
                var keys=new ArrayList<byte[]>();for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
                for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var key:keys){checked++;if(db.get(key,opts)!=null)present++;}
            }
        }
        must(checked==588,"wrong complete known-key inventory");
        System.out.printf("ACTUAL_RAW_NATIVE_PENDING_PASS members=12 owners=4 boundary=8 reach=256 knownKeys=%d present=%d exactScheduled=%d exactRandom=%d identity=%s%n",checked,present,scheduled,random,receipt.identity());
    }
}
