package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;

/** Independent stopped DB proof of baseline+exact captured schedules.
 * Baseline is a checksummed raw native key snapshot exported in the same
 * held RUNNING scope before actual schedule mutation; no separate fresh world. */
public final class VerifyNativeLiquidSealedStorage {
    private static void must(boolean v,String s)throws IOException{if(!v)throw new IOException(s);}
    static Map<ChunkPos,String[]> rows(List<String> lines,int fields)throws IOException{
        var result=new TreeMap<ChunkPos,String[]>();for(var row:lines.subList(1,lines.size())){var cols=row.split("\\t");must(cols.length==fields&&result.put(new ChunkPos(Integer.parseInt(cols[0]),Integer.parseInt(cols[1])),cols)==null,"invalid queue proof row");}must(result.size()==12,"missing queue proof rows");return result;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=9&&(args.length!=10||!args[9].equals("--released")))throw new IllegalArgumentException("same-run RUNNING raw snapshot TSV, warm SETTLED DB, cold SETTLED DB, fresh copy directory, pending TSV, independently predicted sealed TSV, captured TSV, warm WAL, cold WAL [--released]");
        boolean released=args.length==10;
        var out=Path.of(args[3]);Files.createDirectory(out);var warmPath=out.resolve("warm");var coldPath=out.resolve("cold");
        VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[1]),warmPath);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[2]),coldPath);
        var pending=Files.readAllLines(Path.of(args[4]));var sealed=Files.readAllLines(Path.of(args[5]));var capture=Files.readAllLines(Path.of(args[6]));var before=rows(pending,11);var after=rows(sealed,10);
        var receipt=InitialPhysicsNativeFrontierReceipt.decode(pending.getFirst());var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var finalPhase=GenerationEnvelopePhaseReceipt.decode(sealed.getFirst());must(finalPhase.matches(hold)&&finalPhase.phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED,"wrong predicted liquid SETTLED identity");
        var additions=new TreeMap<ChunkPos,List<String>>();for(var line:capture){var f=line.split("\\t");must(f.length==8,"invalid independently matched capture row");int x=Integer.parseInt(f[0]),z=Integer.parseInt(f[2]);var p=new ChunkPos(x>>4,z>>4);must(receipt.owners().owners().contains(p)&&Set.of("0","1").contains(f[3])&&f[4].equals("5")&&f[5].equals("0")&&f[6].equals("true"),"unsupported captured queue row");
            additions.computeIfAbsent(p,q->new ArrayList<>()).add(f[0]+"|"+f[1]+"|"+f[2]+"|"+f[3]+"|"+f[5]+"|1|"+f[4]+"|"+f[7]+"\n");}
        must(capture.size()==8&&additions.size()==4,"unexpected capture multiplicity");Registries.BLOCK.init();
        var rawBefore=new HashMap<ChunkPos,Map<String,byte[]>>();
        for(var row:Files.readAllLines(Path.of(args[0]))){var f=row.split("\\t",-1);must(f.length==4&&f[2].matches("[0-9a-f]+"),"invalid raw baseline row");var p=new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1]));var values=rawBefore.computeIfAbsent(p,q->new HashMap<>());must(!values.containsKey(f[2]),"duplicate raw baseline key");values.put(f[2],f[3].equals("-")?null:Base64.getDecoder().decode(f[3]));}
        must(rawBefore.keySet().equals(before.keySet())&&rawBefore.values().stream().mapToInt(Map::size).sum()==600,"incomplete same-run raw baseline");
        int checked=0,present=0,changedScheduled=0,baselineCount=0,finalCount=0;
        try(DB w=new Iq80DBFactory().open(warmPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());DB c=new Iq80DBFactory().open(coldPath.toFile(),VerifyNativeEnvelopePhaseStorage.options());var ws=w.getSnapshot();var cs=c.getSnapshot()){
            var wr=new ReadOptions().verifyChecksums(true).snapshot(ws);var cr=new ReadOptions().verifyChecksums(true).snapshot(cs);
            for(var p:hold.owners()){
                int x=p.x(),z=p.z();var pos=new ChunkPos(x,z);var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);
                var raw=rawBefore.get(pos);var original=VerifyNativeEnvelopePhaseStorage.nbt(raw.get(HexFormat.of().formatHex(meta)));
                must(original.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())&&original.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())&&original.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(GenerationEnvelopePhaseReceipt.pending(hold).begin().encode()),"same-run raw RUNNING receipt differs "+p);
                var warm=VerifyNativeEnvelopePhaseStorage.nbt(w.get(meta,wr));var cold=VerifyNativeEnvelopePhaseStorage.nbt(c.get(meta,cr));
                var originalExtra=VerifyNativeEnvelopePhaseStorage.withoutPhase(original).toBuilder();if(released)originalExtra.remove(GenerationPublicationHold.EXTRA_DATA_KEY);
                must(originalExtra.build().equals(VerifyNativeEnvelopePhaseStorage.withoutPhase(warm))&&warm.equals(cold)
                    &&(released?!warm.containsKey(GenerationPublicationHold.EXTRA_DATA_KEY):warm.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode()))&&warm.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())&&warm.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(finalPhase.encode())&&!warm.containsKey("pendingNormalTickBlocks"),"wrong held liquid SETTLED metadata "+p);
                var sk=LevelDBKeyUtil.PENDING_TICKS.getKey(x,z);var rk=LevelDBKeyUtil.RANDOM_TICKS.getKey(x,z);var bRow=before.get(pos);var aRow=after.get(pos);
                var baseline=VerifyNativeLiquidCaptureStorage.checkQueue(raw.get(HexFormat.of().formatHex(sk)),"scheduled",bRow,3,x,z);var actual=VerifyNativeLiquidCaptureStorage.checkQueue(w.get(sk,wr),"scheduled",aRow,2,x,z);
                VerifyNativeLiquidCaptureStorage.checkQueue(raw.get(HexFormat.of().formatHex(rk)),"random",bRow,7,x,z);VerifyNativeLiquidCaptureStorage.checkQueue(w.get(rk,wr),"random",aRow,6,x,z);
                var expected=new ArrayList<>(baseline.relative());expected.addAll(additions.getOrDefault(pos,List.of()));Collections.sort(expected);var actualRelative=new ArrayList<>(actual.relative());Collections.sort(actualRelative);
                must(expected.equals(actualRelative),"baseline+captured relative multiset changed "+p);baselineCount+=baseline.count();finalCount+=actual.count();
                var keys=new ArrayList<byte[]>();for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.PNX_EXTRA_DATA&&type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
                for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var key:keys){var h=HexFormat.of().formatHex(key);must(raw.containsKey(h),"missing raw baseline key "+p);byte[] base=raw.get(h),live=w.get(key,wr),reopened=c.get(key,cr);must(Arrays.equals(live,reopened),"cold native key differed "+p);checked++;if(live!=null)present++;
                    if(Arrays.equals(key,sk)&&additions.containsKey(pos)){must(!Arrays.equals(base,live),"effect queue not persisted "+p);changedScheduled++;}else must(Arrays.equals(base,live),"unrelated native key changed against same-run raw baseline "+p+" "+HexFormat.of().formatHex(key));}
            }
        }
        must(checked==588&&changedScheduled==4&&finalCount==baselineCount+8,"unexpected final native queue key or count difference");
        String wal;String walLabel;
        if(released){byte[] a=Files.readAllBytes(Path.of(args[7])),b=Files.readAllBytes(Path.of(args[8]));must(Arrays.equals(a,b),"released WAL differs after restart");wal=HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(a));walLabel="releasedWALSame (ACK independently verified separately)";}
        else{wal=VerifyNativeLiquidCaptureStorage.verifySourceWal(Path.of(args[7]),Path.of(args[8]));walLabel="ACK=0 WAL28 CRC=all";}
        System.out.printf("RAW_NATIVE_LIQUID_%s_PASS baseline=%d added=8 final=%d ownerQueueKeys=%d/4 unchangedOtherKeys=%d coldKeys=%d present=%d exactRelativeMultisets noReplay %s WAL=%s effects=%s%n",released?"RELEASED":"SEALED",baselineCount,finalCount,changedScheduled,checked-changedScheduled,checked,present,walLabel,wal,finalPhase.effectsSha256());
    }
}
