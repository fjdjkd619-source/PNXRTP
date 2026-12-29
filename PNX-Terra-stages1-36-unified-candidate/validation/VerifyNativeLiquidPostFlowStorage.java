package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Copy-only independent ordinary-flow native raw proof. Initial physical
 * changes are expected after public simulation. No initial generation replay. */
public final class VerifyNativeLiquidPostFlowStorage {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    private static BlockState state(ChunkSection s,int x,int y,int z,int layer){return s==null?BlockAir.STATE:s.getBlockState(x,y,z,layer);}
    private static boolean water(BlockState s){return s.getIdentifier().equals("minecraft:water")||s.getIdentifier().equals("minecraft:flowing_water");}
    public static void main(String[] args)throws Exception{
        if(args.length!=7)throw new IllegalArgumentException("same-run RUNNING raw TSV, stopped ordinary flow db, cold db, fresh copy directory, pending receipt TSV, postflow queues TSV, postflow roots TSV");
        var out=Path.of(args[3]);Files.createDirectory(out);var warmPath=out.resolve("warm");var coldPath=out.resolve("cold");VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[1]),warmPath);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[2]),coldPath);
        var receipt=InitialPhysicsNativeFrontierReceipt.decode(Files.readAllLines(Path.of(args[4])).getFirst());var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var rawBefore=new HashMap<ChunkPos,Map<String,byte[]>>();for(var row:Files.readAllLines(Path.of(args[0]))){var f=row.split("\\t",-1);must(f.length==4,"invalid same-run raw row");var pos=new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1]));var m=rawBefore.computeIfAbsent(pos,p->new HashMap<>());must(!m.containsKey(f[2]),"duplicate prior raw key");m.put(f[2],f[3].equals("-")?null:Base64.getDecoder().decode(f[3]));}
        var queues=new TreeMap<ChunkPos,String[]>();for(var row:Files.readAllLines(Path.of(args[5]))){var f=row.split("\\t");must(f.length==10&&queues.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f)==null,"invalid postflow queue row");}
        var roots=new HashMap<String,String>();for(var row:Files.readAllLines(Path.of(args[6]))){var f=row.split("\\t");must(f.length==4&&roots.put(f[0]+","+f[1]+","+f[2],f[3])==null,"invalid postflow root row");}
        must(rawBefore.keySet().equals(queues.keySet())&&rawBefore.size()==12&&roots.size()==4,"incomplete ordinary flow proof");Registries.BLOCK.init();
        int checked=0,present=0,changedCells=0,waterTo=0,other=0,rootCount=0,changedSections=0,finalScheduled=0;
        var transitions=new TreeMap<String,Integer>();
        try(DB w=new Iq80DBFactory().open(warmPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());DB c=new Iq80DBFactory().open(coldPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());var ws=w.getSnapshot();var cs=c.getSnapshot()){
            var wr=new ReadOptions().verifyChecksums(true).snapshot(ws);var cr=new ReadOptions().verifyChecksums(true).snapshot(cs);
            for(var p:hold.owners()){
                int cx=p.x(),cz=p.z();var pos=new ChunkPos(cx,cz);var before=rawBefore.get(pos);var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(cx,cz);
                var warm=VerifyNativeEnvelopePhaseStorage.nbt(w.get(meta,wr));var cold=VerifyNativeEnvelopePhaseStorage.nbt(c.get(meta,cr));
                must(warm.equals(cold)&&!warm.containsKey(GenerationPublicationHold.EXTRA_DATA_KEY)&&warm.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())&&GenerationEnvelopePhaseReceipt.decode(warm.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY)).phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED,"postflow release metadata changed "+p);
                var row=queues.get(pos);finalScheduled+=VerifyNativeLiquidCaptureStorage.checkQueue(w.get(LevelDBKeyUtil.PENDING_TICKS.getKey(cx,cz),wr),"scheduled",row,2,cx,cz).count();
                VerifyNativeLiquidCaptureStorage.checkQueue(w.get(LevelDBKeyUtil.RANDOM_TICKS.getKey(cx,cz),wr),"random",row,6,cx,cz);
                var keys=new ArrayList<byte[]>();for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(cx,cz));
                for(int sy=-4;sy<=19;sy++){
                    var key=LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy);keys.add(key);byte[] old=before.get(HexFormat.of().formatHex(key)),raw=w.get(key,wr);
                    var a=old==null?null:VerifySmokePersistence.decodePhysicalSection(old,sy);var b=raw==null?null:VerifySmokePersistence.decodePhysicalSection(raw,sy);int delta=0;
                    for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int layer=0;layer<=1;layer++){
                        var initial=state(a,x,ly,z,layer);var actual=state(b,x,ly,z,layer);
                        if(!initial.equals(actual)){delta++;changedCells++;if(water(actual))waterTo++;else other++;transitions.merge(initial.getIdentifier()+" -> "+actual.getIdentifier(),1,Integer::sum);}
                        if(layer==0){var root=roots.get((cx*16+x)+","+(sy*16+ly)+","+(cz*16+z));if(root!=null){must(initial.equals(BlockAir.STATE)&&water(actual)&&HexFormat.of().formatHex(PnxBlockStateCodec.encode(actual)).equals(root),"independent raw flow root differs");rootCount++;}}
                    }
                    if(delta>0)changedSections++;
                }
                keys.add(LevelDBActorStorage.getDigestKey(cx,cz,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var key:keys){byte[] a=w.get(key,wr),b=c.get(key,cr);must(Arrays.equals(a,b),"postflow cold native key changed "+p+" "+HexFormat.of().formatHex(key));checked++;if(a!=null)present++;}
            }
        }
        must(rootCount==4&&changedCells>=4&&checked==588,"incomplete postflow delta proof");
        transitions.forEach((transition,count)->System.out.printf("NATIVE_POSTFLOW_DELTA %s count=%d%n",transition,count));
        System.out.printf("RAW_NATIVE_LIQUID_POSTFLOW_PASS roots=%d/4 changedCells=%d waterDestination=%d other=%d sections=%d scheduled=%d coldKeys=%d present=%d noReauthor%n",rootCount,changedCells,waterTo,other,changedSections,finalScheduled,checked,present);
    }
}
