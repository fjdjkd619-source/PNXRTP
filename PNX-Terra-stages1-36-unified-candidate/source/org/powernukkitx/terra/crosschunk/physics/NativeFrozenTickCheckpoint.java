package org.powernukkitx.terra.crosschunk.physics;

import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.GenerationPublicationHold;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.scheduler.ScheduledBlockUpdateVisitor;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.utils.ItemHelper;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;

/** Independent bounded proof of the native v1 scheduled/random tick checkpoint.
 * Does not initialize chunks, reserve owners, run ticks, permit physics, or
 * authorize publication. A receipt must be captured before the native write,
 * not manufactured from untrusted cold data after a crash. */
public final class NativeFrozenTickCheckpoint {
    private static final int MAX_TICKS=8192,MAX_BYTES=8*1024*1024;
    private static final int MAX_OWNERS=8;
    private NativeFrozenTickCheckpoint(){}
    public record QueueProof(int count,long clock,String nativeIdentity,String delayIdentity){
        public QueueProof{
            if(count<0||count>MAX_TICKS||clock<0||(count==0&&clock!=0)||!hexHash(nativeIdentity)||!hexHash(delayIdentity))
                throw new IllegalArgumentException("Invalid bounded tick queue proof");
        }
    }
    public record Proof(QueueProof scheduled,QueueProof random){
        public Proof{Objects.requireNonNull(scheduled);Objects.requireNonNull(random);}
    }
    record Row(int x,int y,int z,int layer,int order,boolean check,long time,String state){
        Row{
            if(layer<0||layer>1||time<0||state.isEmpty())throw new IllegalArgumentException("invalid native tick row");
        }
        String encode(long tick){return x+"|"+y+"|"+z+"|"+layer+"|"+order+"|"+(check?1:0)+"|"+tick+"|"+state+"\n";}
    }
    /** An independently expected native NORMAL-to-scheduled intent. Delay is
     * relative to the seal tick, because held native queues cannot advance.
     * This is a proof input, never a permission to execute or enqueue ticks. */
    record ScheduledIntent(int x,int y,int z,int layer,int order,boolean check,int delay,String state){
        ScheduledIntent{
            if(layer<0||layer>1||delay<1||delay>1200||state==null||state.isEmpty()||state.length()>4096
                    ||(state.length()&1)!=0||!state.chars().allMatch(c->c>='0'&&c<='9'||c>='a'&&c<='f'))throw new IllegalArgumentException("invalid bounded scheduled intent");
        }
        Row at(long sealClock){return new Row(x,y,z,layer,order,check,Math.addExact(sealClock,delay),state);}
    }
    record ScheduledSeal(QueueProof baseline,QueueProof sealed,List<Row> exactRows){
        ScheduledSeal{Objects.requireNonNull(baseline);Objects.requireNonNull(sealed);exactRows=List.copyOf(exactRows);}
    }
    /** Independent final queue witness. Preserve baseline multiplicities and
     * remaining delay, including an already-due row, then add exactly the
     * independently expected callback intents. No elapsed time while held.
     * One seal clock for the whole queue, no sorting/deduplication of rows. */
    static ScheduledSeal predictScheduledSeal(ChunkPos owner,int minY,int maxY,long baselineClock,List<Row> baseline,
            long sealClock,List<ScheduledIntent> intents){
        Objects.requireNonNull(owner);baseline=List.copyOf(baseline);intents=List.copyOf(intents);
        must(minY<=maxY&&baselineClock>=0&&sealClock>=baselineClock&&baseline.size()<=MAX_TICKS
                &&intents.size()<=MAX_TICKS-baseline.size(),"scheduled seal clock or budget");
        List<Row> next=new ArrayList<>(baseline.size()+intents.size());
        for(Row r:baseline){
            must((r.x>>4)==owner.x()&&(r.z>>4)==owner.z()&&r.y>=minY&&r.y<=maxY,"foreign baseline scheduled row");
            long delay=Math.max(1L,Math.subtractExact(r.time,baselineClock));
            next.add(new Row(r.x,r.y,r.z,r.layer,r.order,r.check,Math.addExact(sealClock,delay),r.state));
        }
        for(ScheduledIntent i:intents){
            must((i.x>>4)==owner.x()&&(i.z>>4)==owner.z()&&i.y>=minY&&i.y<=maxY,"foreign scheduled intent");
            next.add(i.at(sealClock));
        }
        return new ScheduledSeal(certificate("scheduled",baselineClock,baseline),certificate("scheduled",sealClock,next),next);
    }
    private static boolean hexHash(String s){return s!=null&&s.matches("[0-9a-f]{64}");}
    private static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
    private static MessageDigest sha(){try{return MessageDigest.getInstance("SHA-256");}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
    private static String digest(String domain,long clock,List<String> rows){
        var hash=sha();hash.update((domain+"\0"+clock+"\0"+rows.size()+"\0").getBytes(StandardCharsets.US_ASCII));
        rows.stream().sorted().forEach(r->hash.update(r.getBytes(StandardCharsets.US_ASCII)));
        return HexFormat.of().formatHex(hash.digest());
    }
    private static QueueProof certificate(String kind,long clock,List<Row> rows){
        must(clock>=0&&rows.size()<=MAX_TICKS,"native tick clock/budget");
        List<String> exact=new ArrayList<>(rows.size()),delay=new ArrayList<>(rows.size());
        for(Row r:rows){
            exact.add(r.encode(r.time));
            // Matches the native loader's treatment of already due work. It
            // does not excuse a changed absolute raw clock or native row.
            delay.add(r.encode(Math.max(1L,Math.subtractExact(r.time,clock))));
        }
        return new QueueProof(rows.size(),rows.isEmpty()?0:clock,digest("pnxterra-frozen-"+kind+"-native-v1",rows.isEmpty()?0:clock,exact),
                digest("pnxterra-frozen-"+kind+"-delay-v1",0,delay));
    }
    private static Row row(Chunk owner,int x,int y,int z,BlockState s,long t,int layer,int order,boolean check){
        must((x>>4)==owner.getX()&&(z>>4)==owner.getZ()&&y>=owner.getDimensionData().getMinHeight()
                &&y<=owner.getDimensionData().getMaxHeight(),"foreign or out-of-height native tick");
        must(s!=null,"missing native tick state");
        try{return new Row(x,y,z,layer,order,check,t,HexFormat.of().formatHex(PnxBlockStateCodec.encode(s)));}catch(IOException ex){throw new IllegalStateException("Cannot canonicalize native tick",ex);}
    }
    interface Visit{int accept(ScheduledBlockUpdateVisitor.Detailed visitor);}
    private static QueueProof liveQueue(Chunk c,String kind,long clock,Visit v){
        List<Row> rows=new ArrayList<>();
        int count=v.accept((x,y,z,state,t,layer,order,check)->{
            must(rows.size()<MAX_TICKS,"native live tick budget exceeded");
            rows.add(row(c,x,y,z,state,t,layer,order,check));
        });
        must(count==rows.size(),"incomplete live traversal");
        return certificate(kind,clock,rows);
    }
    private static Proof live(Chunk c){
        var s=c.getBlockUpdateScheduler();var r=c.getRandomBlockUpdateScheduler();
        long sv=s.getStorageChangeVersion(),rv=r.getStorageChangeVersion(),sc=s.getLastTick(),rc=r.getLastTick();
        Proof result=new Proof(liveQueue(c,"scheduled",sc,s::forEachPendingDetailed),liveQueue(c,"random",rc,r::forEachPendingDetailed));
        must(sv==s.getStorageChangeVersion()&&rv==r.getStorageChangeVersion()&&sc==s.getLastTick()&&rc==r.getLastTick(),
                "live native tick queue changed while fingerprinting");
        return result;
    }
    private static void primary(Level level){
        must(level.getServer().isPrimaryThread()&&!level.getServer().isLevelThreadMode(),"exclusive primary-thread proof only");
    }
    private static void held(Level level,Chunk c,boolean warm){
        must(c.getLevel()==level&&level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c
                &&c.isStorageResolved()&&c.isGenerationComplete()&&c.hasPersistentGenerationPublicationHold()
                &&!c.isAvailable()&&!c.isDiscarded()&&c.isInitiated()==warm,"not exact privately held "+(warm?"warm":"cold")+" owner");
    }
    /** Capture the exact warm transient fence before arming the durable hold.
     * The caller must bind the entire group and revalidate before writing. */
    public static Proof captureBeforeHold(Level level,Chunk c){
        primary(level);
        must(c.getLevel()==level&&level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c
                &&c.isStorageResolved()&&c.isGenerationComplete()&&c.isGenerationPublicationPending()
                &&!c.hasPersistentGenerationPublicationHold()&&!c.isAvailable()&&!c.isDiscarded()&&c.isInitiated(),
                "not exact warm transient generation owner");
        return live(c);
    }
    public static Proof captureWarm(Level level,Chunk c){
        primary(level);held(level,c,true);return live(c);
    }
    /** Observational proof after genuine ordinary simulation in marked test. */
    public static Proof capturePublicLiquidFlowFixture(Level level,Chunk c){
        primary(level);must(Boolean.getBoolean("pnxterra.privategroup.nativeEnvelopeLiquidFlowTest")
                &&c.getLevel()==level&&level.getPhysicalChunkIfLoaded(c.getX(),c.getZ())==c&&c.isInitiated()&&c.isAvailable()
                &&!c.isGenerationPublicationPending()&&!c.hasGenerationCheckpointPin()&&!c.hasPersistentGenerationPublicationHold(),"exact publicly released liquid flow fixture required");
        return live(c);
    }
    /** Canonical complete owner-set identity, including both queue multiplicities,
     * absolute native clocks/rows and the cold normalized delays. */
    public static String groupIdentity(Map<ChunkPos,Proof> proofs){
        var ordered=new TreeMap<>(Map.copyOf(proofs));
        must(ordered.size()>=2&&ordered.size()<=MAX_OWNERS,"native tick group owner count");
        var hash=sha();hash.update("pnxterra-native-group-frozen-ticks-v1\0".getBytes(StandardCharsets.US_ASCII));
        for(var e:ordered.entrySet()){
            var p=e.getKey();var v=e.getValue();
            String row=p.x()+"|"+p.z()+"|"+queueIdentity(v.scheduled)+"|"+queueIdentity(v.random)+"\n";
            hash.update(row.getBytes(StandardCharsets.US_ASCII));
        }
        return HexFormat.of().formatHex(hash.digest());
    }
    /** Exact per-member identity for the larger read-only frontier envelope;
     * independent of the legacy eight-effect-owner group size limit. */
    public static String memberIdentity(Proof proof){
        var hash=sha();hash.update("pnxterra-native-frontier-frozen-member-v1\0".getBytes(StandardCharsets.US_ASCII));
        hash.update((queueIdentity(proof.scheduled)+"|"+queueIdentity(proof.random)).getBytes(StandardCharsets.US_ASCII));
        return HexFormat.of().formatHex(hash.digest());
    }
    private static String queueIdentity(QueueProof q){return q.count+"|"+q.clock+"|"+q.nativeIdentity+"|"+q.delayIdentity;}
    public static InitialPhysicsGroupReceipt bind(InitialPhysicsGroupReceipt pending,Map<ChunkPos,Proof> proofs){
        proofs=Map.copyOf(proofs);
        must(Set.copyOf(pending.owners()).equals(proofs.keySet()),"tick receipt group owner mismatch");
        return pending.bindFrozenTicks(groupIdentity(proofs));
    }
    public static GenerationPublicationHold requireBoundHold(InitialPhysicsGroupReceipt pending,Map<ChunkPos,Proof> proofs){
        proofs=Map.copyOf(proofs);
        must(pending.phase()==InitialPhysicsGroupReceipt.Phase.PENDING&&pending.hasFrozenTicks()
                &&Set.copyOf(pending.owners()).equals(proofs.keySet())&&pending.frozenTicksSha256().equals(groupIdentity(proofs)),
                "independent frozen ticks not bound to exact PENDING receipt");
        return GenerationPublicationHold.create(HexFormat.of().formatHex(sha().digest(pending.encode().getBytes(StandardCharsets.UTF_8))),
                pending.owners().stream().map(p->new GenerationPublicationHold.Owner(p.x(),p.z())).toList());
    }
    private static QueueProof raw(Chunk owner,String kind,byte[] bytes)throws IOException{
        if(bytes==null)return certificate(kind,0,List.of());
        must(bytes.length<=MAX_BYTES,"native tick NBT byte budget");
        NbtMap n;
        var input=new ByteArrayInputStream(bytes);
        try(var reader=NbtUtils.createReaderLE(input)){
            Object o=reader.readTag();must(o instanceof NbtMap&&input.available()==0,"native tick NBT root/trailing bytes");n=(NbtMap)o;
        }
        must(n.getInt("pnxTickFormat")==1&&n.containsKey("pnxCurrentTick64")&&n.containsKey("currentTick")
                &&n.containsKey("tickList"),"unsupported legacy/native tick encoding");
        long clock=n.getLong("pnxCurrentTick64");
        must(n.getInt("currentTick")==((int)clock),"native compatibility clock differs");
        var list=n.getList("tickList",NbtType.COMPOUND);
        must(!list.isEmpty()&&list.size()<=MAX_TICKS,"empty/oversized raw native queue");
        List<Row> rows=new ArrayList<>(list.size());
        for(NbtMap tag:list){
            must(tag.keySet().containsAll(Set.of("x","y","z","time","blockState","pnxLayer","pnxOrder","pnxCheck")),"incomplete native tick NBT");
            var nativeState=tag.getCompound("blockState");var state=ItemHelper.getBlockStateHelper(nativeState);
            must(state!=null&&state.getBlockStateTag().equals(nativeState),"noncanonical/unknown stored block state");
            rows.add(row(owner,tag.getInt("x"),tag.getInt("y"),tag.getInt("z"),state,tag.getLong("time"),
                    tag.getInt("pnxLayer"),tag.getInt("pnxOrder"),tag.getBoolean("pnxCheck")));
        }
        return certificate(kind,clock,rows);
    }
    record ScheduledBaseline(long clock,List<Row> rows,QueueProof proof){
        ScheduledBaseline{rows=List.copyOf(rows);}
    }
    static ScheduledBaseline captureScheduledBaseline(Level level,Chunk c){
        primary(level);held(level,c,true);var scheduler=c.getBlockUpdateScheduler();long clock=scheduler.getLastTick(),version=scheduler.getStorageChangeVersion();
        var rows=new ArrayList<Row>();int count=scheduler.forEachPendingDetailed((x,y,z,state,t,layer,order,check)->{
            must(rows.size()<MAX_TICKS,"scheduled baseline budget");rows.add(row(c,x,y,z,state,t,layer,order,check));
        });
        must(count==rows.size()&&version==scheduler.getStorageChangeVersion()&&clock==scheduler.getLastTick(),"scheduled seal baseline changed");
        return new ScheduledBaseline(clock,rows,certificate("scheduled",clock,rows));
    }
    /** Raw-only verification between live seal and the atomic durable write. */
    static Proof verifyRawOnly(Chunk c,org.iq80.leveldb.DB db,ReadOptions opt,Proof exp)throws IOException{
        var p=new ChunkPos(c.getX(),c.getZ());
        var raw=new Proof(raw(c,"scheduled",db.get(LevelDBKeyUtil.PENDING_TICKS.getKey(p.x(),p.z(),c.getDimensionData()),opt)),
                raw(c,"random",db.get(LevelDBKeyUtil.RANDOM_TICKS.getKey(p.x(),p.z(),c.getDimensionData()),opt)));
        must(raw.equals(exp),"independent raw native tick checkpoint differs "+p);return raw;
    }
    /** Caller owns a checked exact native DB snapshot and separately
     * validates the owner/receipt/hold/actor lifecycle. */
    static Proof verifyRawAndLive(Chunk c,org.iq80.leveldb.DB db,ReadOptions opt,Proof exp)throws IOException{
        var p=new ChunkPos(c.getX(),c.getZ());
        var raw=verifyRawOnly(c,db,opt,exp);
        var live=live(c);
        must(live.scheduled.count==raw.scheduled.count&&live.scheduled.delayIdentity.equals(raw.scheduled.delayIdentity)
                &&live.random.count==raw.random.count&&live.random.clock==raw.random.clock
                &&live.random.delayIdentity.equals(raw.random.delayIdentity),"cold live native tick checkpoint differs "+p);
        return raw;
    }

    /** Verify all exact held owners from one checked native DB snapshot.
     * Scheduled live identity is relative to the single cold load clock;
     * raw native identity and random live absolute clock remain exact. */
    public static Map<ChunkPos,Proof> verifyCold(Level level,Map<ChunkPos,Chunk> physical,Map<ChunkPos,Proof> independentlyExpected)throws IOException{
        return verifyCold(level,physical,independentlyExpected,null);
    }
    /** Receipt, durable hold and native raw ticks must agree within one snapshot.
     * This is still observational; does not open a native mutation lease. */
    public static Map<ChunkPos,Proof> verifyColdBound(Level level,Map<ChunkPos,Chunk> physical,
            InitialPhysicsGroupReceipt pending,Map<ChunkPos,Proof> independentlyExpected)throws IOException{
        Objects.requireNonNull(pending);return verifyCold(level,physical,independentlyExpected,pending);
    }
    private static Map<ChunkPos,Proof> verifyCold(Level level,Map<ChunkPos,Chunk> physical,
            Map<ChunkPos,Proof> independentlyExpected,InitialPhysicsGroupReceipt pending)throws IOException{
        primary(level);physical=Map.copyOf(physical);var expected=Map.copyOf(independentlyExpected);
        var hold=pending==null?null:requireBoundHold(pending,expected);
        if(pending!=null){
            String world=level.getName()+"|"+level.getSeed()+"|dimension="+level.getDimension();
            must(pending.worldSha256().equals(HexFormat.of().formatHex(sha().digest(world.getBytes(StandardCharsets.UTF_8)))),"frozen group world mismatch");
        }
        must(!physical.isEmpty()&&physical.size()<=MAX_OWNERS&&physical.keySet().equals(expected.keySet()),"incomplete exact tick owner set");
        var provider=(LevelDBProvider)level.getProvider();var db=provider.getStorage().getDb();
        var result=new TreeMap<ChunkPos,Proof>();
        try(var snapshot=db.getSnapshot()){
            var opt=new ReadOptions().verifyChecksums(true).snapshot(snapshot);
            for(var e:new TreeMap<>(physical).entrySet()){
                var p=e.getKey();var c=e.getValue();held(level,c,false);
                must(c.getX()==p.x()&&c.getZ()==p.z(),"tick owner coordinate mismatch");
                if(hold!=null){
                    must(c.requireGenerationPublicationHold().equals(hold)&&c.getExtraData().getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY).equals(pending.encode()),"live receipt/hold mismatch "+p);
                    byte[] extra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(p.x(),p.z()),opt);
                    must(extra!=null&&extra.length<=1024*1024,"raw receipt metadata missing/oversized");
                    var input=new ByteArrayInputStream(extra);
                    try(var reader=NbtUtils.createReader(input)){
                        Object tag=reader.readTag();must(tag instanceof NbtMap&&input.available()==0,"raw receipt metadata malformed");
                        var n=(NbtMap)tag;
                        must(n.getString(GenerationPublicationHold.EXTRA_DATA_KEY).equals(hold.encode())&&n.getString(InitialPhysicsGroupReceipt.EXTRA_DATA_KEY).equals(pending.encode()),"raw receipt/hold mismatch "+p);
                    }
                }
                var raw=verifyRawAndLive(c,db,opt,expected.get(p));
                result.put(p,raw);
            }
        }
        for(var e:physical.entrySet())held(level,e.getValue(),false);
        return Map.copyOf(result);
    }
}
