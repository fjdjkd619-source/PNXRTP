package org.powernukkitx.terra.crosschunk.journal;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.level.DimensionEnum;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsNativeFrontierReceipt;
import org.powernukkitx.terra.crosschunk.physics.NativeEnvelopeDurableMemberProof;
import org.powernukkitx.terra.crosschunk.physics.NativeFrozenTickCheckpoint;
import org.powernukkitx.nbt.tag.CompoundTag;

/** Independent stopped native SETTLED proof for the actual mixed diagnostic.
 * Verify full raw terrain, raw queue multiplicities including stale checked
 * water entries, unchanged exterior/actor keys, and exact phase-only meta.
 * No journal mutation, recovery or publication authority. */
public final class VerifyActualMixedSettledStorage {
    record K(ChunkPos p,String key){}
    static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    static String sha(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
    static K key(ChunkPos p,byte[] k){return new K(p,hex(k));}
    static Map<String,Integer> multiset(List<String> rows){var out=new HashMap<String,Integer>();for(var r:rows)out.merge(r,1,Integer::sum);return out;}
    static Map<ChunkPos,String[]> readRows(Path p,int width)throws Exception{
        var rows=Files.readAllLines(p);var out=new TreeMap<ChunkPos,String[]>();
        for(var line:rows.subList(1,rows.size())){var f=line.split("\\t",-1);must(f.length==width&&out.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f)==null,"bad duplicate receipt row");}
        return out;
    }
    public static void main(String[] args)throws Exception{
        boolean durable=args.length==9&&args[8].equals("--durable-members");
        must(args.length==8||durable,"stopped SETTLED db, new raw-copy path, PENDING receipt.tsv, sealed queue.tsv, same-run RUNNING raw.tsv, independent terrain.tsv, predicted diff.tsv, expected ordered schedules.tsv [--durable-members]");
        var pending=Path.of(args[2]);var sealed=Path.of(args[3]);var receipt=InitialPhysicsNativeFrontierReceipt.decode(Files.readAllLines(pending).getFirst());
        var hold=GenerationPublicationHold.createEnvelope(receipt.identity(),receipt.owners().owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
        var phase=GenerationEnvelopePhaseReceipt.decode(Files.readAllLines(sealed).getFirst());var running=GenerationEnvelopePhaseReceipt.pending(hold).begin();
        must(phase.phase()==GenerationEnvelopePhaseReceipt.Phase.SETTLED&&phase.equals(running.settle(phase.effectsSha256()))&&hold.effectOwners().size()==4&&hold.owners().size()==12,"wrong actual held SETTLED");
        var baseline=readRows(pending,12);var queueProof=readRows(sealed,10);var effect=new TreeSet<ChunkPos>();var all=new TreeSet<ChunkPos>();
        for(var p:hold.effectOwners())effect.add(new ChunkPos(p.x(),p.z()));for(var p:hold.owners())all.add(new ChunkPos(p.x(),p.z()));
        must(baseline.keySet().equals(all)&&queueProof.keySet().equals(all),"wrong held proof members");
        var terrain=new TreeMap<ChunkPos,String>();
        for(var line:Files.readAllLines(Path.of(args[5]))){var f=line.split("\\t");must(f.length==3&&f[2].matches("[0-9a-f]{64}")&&terrain.put(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2])==null,"bad independent terrain row");}
        must(terrain.keySet().equals(all),"wrong independent terrain scope");
        var sectionKeys=new HashSet<K>();
        var protection=new TreeMap<ChunkPos,Set<Integer>>();
        for(var line:Files.readAllLines(Path.of(args[6]))){
            var f=line.split("\\t");must(f.length==9&&f[0].equals("DIFF")&&f[4].equals("0"),"bad predicted diff row");
            int x=Integer.parseInt(f[1]),y=Integer.parseInt(f[2]),z=Integer.parseInt(f[3]);var p=ChunkPos.fromBlock(x,z);must(effect.contains(p),"predicted diff outside effect role");
            sectionKeys.add(key(p,LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(p.x(),p.z(),y>>4)));protection.computeIfAbsent(p,k->new TreeSet<>()).add((z&15)*16+(x&15));
        }
        var expectedSchedules=new TreeMap<ChunkPos,List<String>>();var expectedSourceRows=Files.readAllLines(Path.of(args[7]));must(expectedSourceRows.size()==380,"exact observed schedule count");
        for(var line:expectedSourceRows){
            var f=line.split("\\t");must(f.length==10&&f[0].equals("SCHEDULE")&&f[4].equals("0")&&f[8].equals("0")&&f[9].equals("true"),"bad expected schedule row");
            int x=Integer.parseInt(f[1]),z=Integer.parseInt(f[3]);var p=ChunkPos.fromBlock(x,z);
            must(effect.contains(p)&&(f[5].equals("minecraft:water")&&f[7].equals("5")||f[5].equals("minecraft:lava")&&f[7].equals("30")),"unknown or out-of-scope actual liquid intent");
            expectedSchedules.computeIfAbsent(p,k->new ArrayList<>()).add(f[1]+"|"+f[2]+"|"+f[3]+"|0|0|1|"+f[7]+"|"+f[6]+"\n");
        }
        var old=new HashMap<K,byte[]>();
        for(var line:Files.readAllLines(Path.of(args[4]))){
            var f=line.split("\\t",-1);must(f.length==4,"bad RUNNING key snapshot");var k=new K(new ChunkPos(Integer.parseInt(f[0]),Integer.parseInt(f[1])),f[2]);
            must(all.contains(k.p)&&!old.containsKey(k),"duplicate or foreign pre-seal key");old.put(k,f[3].equals("-")?null:Base64.getDecoder().decode(f[3]));
        }
        must(old.size()==600,"wrong same-run pre-seal key inventory");
        var expectedChanged=new HashSet<K>(sectionKeys);for(var p:all)expectedChanged.add(key(p,LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z())));
        for(var p:expectedSchedules.keySet())expectedChanged.add(key(p,LevelDBKeyUtil.PENDING_TICKS.getKey(p.x(),p.z())));
        var copy=Path.of(args[1]);VerifyNativeEnvelopePhaseStorage.copy(Path.of(args[0]),copy);
        Registries.BLOCK.init();var changed=new HashSet<K>();int checked=0,stale=0,tiles=0,total=0,protectedColumns=0;
        var durableProofs=new TreeMap<ChunkPos,NativeEnvelopeDurableMemberProof>();
        try(DB db=new Iq80DBFactory().open(copy.toFile(),VerifyNativeEnvelopePhaseStorage.options());var s=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(s);var raw=new PredictActualR16MixedGravity.Raw(db,opt,all,effect);
            for(var p:all){
                int x=p.x(),z=p.z();var expected=queueProof.get(p);var initial=baseline.get(p);
                var meta=LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z);
                var a=VerifyNativeEnvelopePhaseStorage.nbt(old.get(key(p,meta)));var b=VerifyNativeEnvelopePhaseStorage.nbt(db.get(meta,opt));
                var expectedMeta=VerifyNativeEnvelopePhaseStorage.withoutPhase(a);
                var indices=protection.getOrDefault(p,Set.of());
                if(!indices.isEmpty()){
                    var rawSurface=a.getIntArray("terra:seasonal_surface_v1");must(rawSurface.length==256,"missing baseline seasonal surface");
                    var updated=rawSurface.clone();for(var index:indices){must(updated[index]==0,"unexpected baseline protection state");updated[index]=-1;protectedColumns++;}
                    expectedMeta=expectedMeta.toBuilder().putIntArray("terra:seasonal_surface_v1",updated).build();
                }
                var finalMeta=VerifyNativeEnvelopePhaseStorage.withoutPhase(b);
                if(durable){
                    String key=NativeEnvelopeDurableMemberProof.EXTRA_DATA_KEY;
                    must(!a.containsKey(key)&&b.containsKey(key),"unexpected durable native proof presence "+p);
                    var baseTag=CompoundTag.fromNetwork(a);
                    var initialTicks=new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(initial[3]),Long.parseLong(initial[4]),initial[5],initial[6]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(initial[7]),Long.parseLong(initial[8]),initial[9],initial[10]));
                    var finalTicks=new NativeFrozenTickCheckpoint.Proof(new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(expected[2]),Long.parseLong(expected[3]),expected[4],expected[5]),new NativeFrozenTickCheckpoint.QueueProof(Integer.parseInt(expected[6]),Long.parseLong(expected[7]),expected[8],expected[9]));
                    var initialProof=new NativeEnvelopeDurableMemberProof(receipt.identity(),p,new NativeEnvelopeDurableMemberProof.Snapshot(initial[2],initialTicks,initial[11].equals("-")?null:initial[11],NativeEnvelopeDurableMemberProof.metadataIdentity(baseTag)),null);
                    var predicted=initialProof.settlePredicted(terrain.get(p),finalTicks,baseTag,indices);
                    var actualProof=NativeEnvelopeDurableMemberProof.decode(b.getString(key));
                    must(actualProof.equals(predicted)&&actualProof.settled().metadata().equals(NativeEnvelopeDurableMemberProof.metadataIdentity(CompoundTag.fromNetwork(b))),"independent final durable member proof differs "+p);
                    must(durableProofs.put(p,predicted)==null,"duplicate durable member proof");
                    var builder=finalMeta.toBuilder();builder.remove(key);finalMeta=builder.build();
                }
                must(a.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(running.encode())&&b.getString(GenerationEnvelopePhaseReceipt.EXTRA_DATA_KEY).equals(phase.encode())&&b.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())&&b.getString(InitialPhysicsNativeFrontierReceipt.EXTRA_DATA_KEY).equals(receipt.encode())&&expectedMeta.equals(finalMeta),"independently predicted phase/seasonal metadata mismatch "+p);
                must(raw.digest(p).equals(terrain.get(p)),"full independent settled raw terrain differs "+p);
                must(Integer.parseInt(initial[3])==0&&Integer.parseInt(initial[7])==0,"unexpected baseline queues");
                var ticks=VerifyNativeLiquidCaptureStorage.checkQueue(db.get(LevelDBKeyUtil.PENDING_TICKS.getKey(x,z),opt),"scheduled",expected,2,x,z);
                var random=VerifyNativeLiquidCaptureStorage.checkQueue(db.get(LevelDBKeyUtil.RANDOM_TICKS.getKey(x,z),opt),"random",expected,6,x,z);
                must(random.count()==0&&multiset(ticks.relative()).equals(multiset(expectedSchedules.getOrDefault(p,List.of()))),"actual raw relative scheduled multiset differs "+p);
                total+=ticks.count();
                var tileBytes=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x,z),opt);
                if(initial[11].equals("-"))must(tileBytes==null,"unexpected actual native tile "+p);
                else{must(!effect.contains(p)&&tileBytes!=null&&sha(tileBytes).equals(initial[11]),"frozen exterior actor changed "+p);tiles++;}
                var keys=new ArrayList<byte[]>();
                for(var type:LevelDBKeyUtil.values())if(type!=LevelDBKeyUtil.CHUNK_SECTION_PREFIX)keys.add(type.getKey(x,z));
                for(int sy=-4;sy<=19;sy++)keys.add(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,sy));
                keys.add(LevelDBActorStorage.getDigestKey(x,z,DimensionEnum.OVERWORLD.getDimensionData()));
                for(var k:keys){var identity=key(p,k);must(old.containsKey(identity),"missing known pre-seal key");checked++;if(!Arrays.equals(old.get(identity),db.get(k,opt)))changed.add(identity);}
            }
            for(var row:expectedSourceRows){var f=row.split("\\t");var state=raw.raw(new PredictActualR16MixedGravity.P(Integer.parseInt(f[1]),Integer.parseInt(f[2]),Integer.parseInt(f[3])),0);
                if(!state.getIdentifier().equals(f[5])){must(f[5].equals("minecraft:water")&&state.getIdentifier().equals("minecraft:gravel"),"unexpected stale native schedule");stale++;}
            }
        }
        must(checked==600&&total==380&&tiles==1&&stale==126&&protectedColumns==17&&changed.equals(expectedChanged),"native raw SETTLED key shape/count differs changed="+changed+" expected="+expectedChanged);
        if(durable){
            must(durableProofs.size()==12&&phase.effectsSha256().equals(NativeEnvelopeDurableMemberProof.settlementIdentity(receipt,durableProofs)),"durable native member manifest differs from phase");
            System.out.printf("ACTUAL_RAW_DURABLE_MEMBER_SETTLEMENT_PASS members=%d identity=%s%n",durableProofs.size(),phase.effectsSha256());
        }
        System.out.printf("ACTUAL_MIXED_RAW_SETTLED_PASS members=12 fullTerrain=12 schedules=%d checkedStale=%d rawKeys=%d changedKeys=%d sections=%d queues=%d metadata=12 protectedColumns=%d frozenExteriorTiles=%d identity=%s%n",total,stale,checked,changed.size(),sectionKeys.size(),expectedSchedules.size(),protectedColumns,tiles,receipt.identity());
    }
}
