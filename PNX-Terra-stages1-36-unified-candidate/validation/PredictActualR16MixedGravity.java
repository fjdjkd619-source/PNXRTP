package org.powernukkitx.terra.crosschunk.journal;

import org.powernukkitx.terra.crosschunk.physics.InitialPhysicsOwnerClosure;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockStateCodec;
import org.powernukkitx.block.*;
import org.powernukkitx.math.BlockFace;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.zip.CRC32C;

/** Independent restricted offline gravity-wave model. Predicts a final fixed
 * point from stopped raw baseline and WAL roots, never reads actual effects
 * until predictions are emitted. Does not emulate native actor tick timing;
 * reports scheduling multiset differences instead of granting seal authority. */
public final class PredictActualR16MixedGravity {
    record P(int x,int y,int z){P side(BlockFace f){return new P(x+f.getXOffset(),y+f.getYOffset(),z+f.getZOffset());}}
    static final Comparator<P> ORDER=Comparator.comparingInt(P::x).thenComparingInt(P::z).thenComparingInt(P::y);
    static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    static String hex(byte[] b){return HexFormat.of().formatHex(b);}
    static String encode(BlockState s)throws IOException{return hex(PnxBlockStateCodec.encode(s));}
    static boolean gravel(BlockState s){return s.getIdentifier().equals(BlockID.GRAVEL);}
    static boolean liquidAir(BlockState s){return s.getIdentifier().equals(BlockID.AIR)||s.toBlock() instanceof BlockFlowingWater;}
    static final class Raw{
        final DB db;final ReadOptions opt;final Set<ChunkPos> all,effect;final Map<String,ChunkSection> sections=new HashMap<>();
        final Map<P,BlockState> changed=new HashMap<>();
        Raw(DB db,ReadOptions opt,Set<ChunkPos> all,Set<ChunkPos> effect)throws IOException{
            this.db=db;this.opt=opt;this.all=all;this.effect=effect;
            for(var p:all)must(db.get(LevelDBKeyUtil.VERSION.getKey(p.x(),p.z()),opt)!=null&&db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(p.x(),p.z()),opt)!=null,"raw missing chunk "+p);
        }
        BlockState raw(P p,int layer)throws Exception{
            var chunk=ChunkPos.fromBlock(p.x,p.z);must(p.y>=-64&&p.y<=319&&all.contains(chunk),"raw read outside envelope "+p);
            int sy=p.y>>4;String k=chunk.x()+","+chunk.z()+","+sy;
            if(!sections.containsKey(k)){var bytes=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(chunk.x(),chunk.z(),sy),opt);sections.put(k,bytes==null?null:VerifySmokePersistence.decodePhysicalSection(bytes,sy));}
            var section=sections.get(k);return section==null?BlockAir.STATE:section.getBlockState(p.x&15,p.y&15,p.z&15,layer);
        }
        BlockState read(P p)throws Exception{
            must(effect.contains(ChunkPos.fromBlock(p.x,p.z)),"prediction escaped effect role "+p);
            return changed.containsKey(p)?changed.get(p):raw(p,0);
        }
        void write(P p,BlockState s)throws Exception{read(p);must(raw(p,1).equals(BlockAir.STATE),"secondary state in predicted effect "+p);changed.put(p,s);}
        BlockState live(P p,int layer)throws Exception{return layer==0&&changed.containsKey(p)?changed.get(p):raw(p,layer);}
        String digest(ChunkPos c)throws Exception{
            var h=MessageDigest.getInstance("SHA-256");h.update("pnxterra-group-native-terrain-v1\0".getBytes(StandardCharsets.US_ASCII));
            var memo=new IdentityHashMap<BlockState,byte[]>();var coords=ByteBuffer.allocate(20);
            for(int sy=-4;sy<=19;sy++)for(int ly=0;ly<16;ly++)for(int z=0;z<16;z++)for(int x=0;x<16;x++)for(int l=0;l<2;l++){
                int wx=c.x()*16+x,wz=c.z()*16+z,y=sy*16+ly;var state=live(new P(wx,y,wz),l);
                byte[] bytes=memo.get(state);if(bytes==null){bytes=PnxBlockStateCodec.encode(state);memo.put(state,bytes);}
                coords.clear();coords.putInt(wx).putInt(y).putInt(wz).putInt(l).putInt(bytes.length);h.update(coords.array());h.update(bytes);
            }
            return hex(h.digest());
        }
    }
    static void neighbors(ArrayDeque<P> queue,P p){
        for(var f:BlockFace.getValues()){var q=p.side(f);if(q.y>=-64&&q.y<=319)queue.add(q);}
    }
    static String schedule(P p,BlockState s,int delay)throws IOException{return "SCHEDULE\t"+p.x+"\t"+p.y+"\t"+p.z+"\t0\t"+s.getIdentifier()+"\t"+encode(s)+"\t"+delay+"\t0\ttrue";}
    static Map<String,Integer> multiset(List<String> rows){var out=new TreeMap<String,Integer>();for(var r:rows)out.merge(r,1,Integer::sum);return out;}
    static List<String> differences(Raw raw)throws Exception{
        var rows=new ArrayList<String>();var sorted=new TreeSet<P>(ORDER);sorted.addAll(raw.changed.keySet());for(var p:sorted){
            var before=raw.raw(p,0);var after=raw.read(p);
            if(!before.equals(after))rows.add("DIFF\t"+p.x+"\t"+p.y+"\t"+p.z+"\t0\t"+before.getIdentifier()+"\t"+encode(before)+"\t"+after.getIdentifier()+"\t"+encode(after));
        }return rows;
    }
    public static void main(String[] args)throws Exception{
        must(args.length==5,"stopped v4 WAL, copied stopped DB, pinned WAL SHA, actual capture TSV for comparison, fresh output dir");
        var wal=Path.of(args[0]);var hash=MessageDigest.getInstance("SHA-256");try(var in=Files.newInputStream(wal)){byte[] b=new byte[65536];for(int n;(n=in.read(b))!=-1;)hash.update(b,0,n);}must(hex(hash.digest()).equals(args[2]),"exact WAL SHA");
        var records=new TreeMap<ChunkPos,List<PlacementRecord>>();
        for(int x=-3;x<=3;x++)for(int z=-3;z<=3;z++)records.put(new ChunkPos(x,z),new ArrayList<>());
        var completed=new TreeSet<ChunkPos>();long seq=0,placements=0;var crc=new CRC32C();
        try(var in=new DataInputStream(new BufferedInputStream(Files.newInputStream(wal)))){
            for(int first;(first=in.read())!=-1;){
                must(first==0x50&&in.readUnsignedByte()==0x58&&in.readUnsignedShort()==0x4a31,"frame header");
                int n=in.readInt();must(n>=10&&n<=64*1024*1024,"length");var bytes=in.readNBytes(n);must(bytes.length==n,"length");crc.reset();crc.update(bytes);
                must((int)crc.getValue()==in.readInt()&&bytes[0]==4&&ByteBuffer.wrap(bytes,2,8).getLong()==++seq,"CRC sequence");
                switch(PlacementJournal.decode(bytes)){
                    case JournalEvent.PlacementCommitted c->{var r=c.record();must(r.key().worldKey().equals("world|20261228|dimension=0"),"world");placements++;for(var t:r.targetChunks())if(records.containsKey(t))records.get(t).add(r);}
                    case JournalEvent.AnchorCompleted c->{must(completed.add(c.anchor())&&c.worldKey().equals("world|20261228|dimension=0"),"anchor");}
                    case JournalEvent.AnchorStarted c->{must(c.worldKey().equals("world|20261228|dimension=0"),"start");}
                    case JournalEvent.ChunkApplied c->throw new IOException("unexpected ACK");
                }
            }
        }
        must(seq==352570&&placements==349690&&completed.size()==1440,"wrong source closure");
        var available=new TreeMap<ChunkPos,InitialPhysicsOwnerClosure.Projection>();
        for(var e:records.entrySet())if(completed.containsAll(CrossChunkDependencyScheduler.expectedAnchors(e.getKey(),256,256)))
            available.put(e.getKey(),new InitialPhysicsOwnerClosure.Projection(e.getKey(),PlacementDigest.compute(e.getValue(),e.getKey()),PlacementProjection.resolvePhysics(e.getValue(),e.getKey())));
        var closure=InitialPhysicsOwnerClosure.planWithInboundBoundary(List.of(new ChunkPos(0,0)),available);
        must(closure.complete()&&closure.direct().owners().size()==4&&closure.examinedBoundarySha256().size()==8&&closure.direct().activeRoots().size()==91,"actual complete closure");
        var effect=Set.copyOf(closure.direct().owners());var all=new TreeSet<>(effect);all.addAll(closure.examinedBoundarySha256().keySet());
        var out=Path.of(args[4]);Files.createDirectory(out);Registries.BLOCK.init();
        try(var db=new Iq80DBFactory().open(Path.of(args[1]).toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW));var snap=db.getSnapshot()){
            var raw=new Raw(db,new ReadOptions().verifyChecksums(true).snapshot(snap),all,effect);
            var queue=new ArrayDeque<P>();for(var r:closure.direct().activeRoots())neighbors(queue,new P(r.x(),r.y(),r.z()));
            must(queue.size()==546,"initial normal subjects");
            var falling=new ArrayList<Map.Entry<P,BlockState>>();var schedules=new ArrayList<String>();int calls=0,moves=0,waves=0;
            while(!queue.isEmpty()||!falling.isEmpty()){
                while(!queue.isEmpty()){
                    must(++calls<=20000,"normal model limit");var p=queue.removeFirst();var state=raw.read(p);must(raw.raw(p,1).equals(BlockAir.STATE),"unexpected secondary subject "+p);var block=state.toBlock();
                    if(gravel(state)){
                        if(p.y>-64&&liquidAir(raw.read(new P(p.x,p.y-1,p.z)))){
                            must(++moves<=1024,"gravity model limit");raw.write(p,BlockAir.STATE);falling.add(Map.entry(p,state));neighbors(queue,p);
                        }
                    }else if(block instanceof BlockFlowingWater)schedules.add(schedule(p,state,5));
                    else if(block instanceof BlockFlowingLava){
                        var down=raw.read(p.side(BlockFace.DOWN)).toBlock();
                        for(var f:BlockFace.getValues())if(f!=BlockFace.DOWN){
                            var q=p.side(f);var side=raw.read(q).toBlock();
                            must(!(side instanceof BlockFlowingWater)&&!(raw.raw(q,1).toBlock() instanceof BlockFlowingWater)&&!(down instanceof BlockSoulSoil&&side instanceof BlockBlueIce),"unmodeled lava mixing "+p);
                        }schedules.add(schedule(p,state,30));
                    }else if(block instanceof BlockMagma){
                        var up=raw.read(p.side(BlockFace.UP)).toBlock();must(!(up instanceof BlockFlowingWater water&&(water.getLiquidDepth()==0||water.getLiquidDepth()==8)),"unmodeled bubble effect "+p);
                    }else must(state.getIdentifier().equals(BlockID.AIR)||state.getIdentifier().equals(BlockID.STONE)||state.getIdentifier().equals(BlockID.GRANITE),"unmodeled callback "+p+" "+state.getIdentifier());
                }
                if(!falling.isEmpty()){
                    must(++waves<=128,"gravity waves limit");
                    // Independent lower-first column settlement, no emulation of wall-clock actor ticks.
                    falling.sort(Comparator.comparingInt((Map.Entry<P,BlockState> e)->e.getKey().y).thenComparing(e->e.getKey(),ORDER));
                    for(var actor:falling){
                        var p=actor.getKey();int y=p.y-1;
                        while(y>=-64&&liquidAir(raw.read(new P(p.x,y,p.z))))y--;
                        must(y>=-64,"no gravity support "+p);
                        var support=raw.read(new P(p.x,y,p.z));must(gravel(support)||support.getIdentifier().equals(BlockID.STONE)||support.getIdentifier().equals(BlockID.GRANITE),"unsupported gravity landing support "+p);
                        var at=new P(p.x,y+1,p.z);must(liquidAir(raw.read(at)),"landing not replaceable "+at);
                        raw.write(at,actor.getValue());neighbors(queue,at);
                    }falling.clear();
                }
            }
            var predicted=differences(raw);Files.write(out.resolve("predicted-diff.tsv"),predicted,StandardOpenOption.CREATE_NEW);
            Files.write(out.resolve("predicted-schedules.tsv"),schedules,StandardOpenOption.CREATE_NEW);
            var digests=new ArrayList<String>();for(var c:all)digests.add(c.x()+"\t"+c.z()+"\t"+raw.digest(c));Files.write(out.resolve("predicted-terrain.tsv"),digests,StandardOpenOption.CREATE_NEW);
            // Only here access actual callback observations, never to drive model.
            var actual=Files.readAllLines(Path.of(args[3]));var actualDiff=actual.stream().filter(s->s.startsWith("DIFF\t")).toList();var actualSchedules=actual.stream().filter(s->s.startsWith("SCHEDULE\t")).toList();
            var predictedSet=new HashSet<>(predicted);var actualSet=new HashSet<>(actualDiff);var left=new HashSet<>(predictedSet);left.removeAll(actualSet);var right=new HashSet<>(actualSet);right.removeAll(predictedSet);
            var pm=multiset(schedules);var am=multiset(actualSchedules);var keys=new TreeSet<>(pm.keySet());keys.addAll(am.keySet());int delta=0;var detail=new ArrayList<String>();for(var k:keys){int p=pm.getOrDefault(k,0),a=am.getOrDefault(k,0);if(p!=a){delta+=Math.abs(p-a);detail.add(k+"\t"+p+"\t"+a);}}
            Files.write(out.resolve("schedule-multiset-deltas.tsv"),detail,StandardOpenOption.CREATE_NEW);
            System.out.printf("INDEPENDENT_GRAVITY_MODEL moves=%d waves=%d normalCalls=%d predictedDiff=%d actualDiff=%d predictionOnly=%d actualOnly=%d predictedSchedules=%d actualSchedules=%d scheduleMultisetDelta=%d%n",moves,waves,calls,predicted.size(),actualDiff.size(),left.size(),right.size(),schedules.size(),actualSchedules.size(),delta);
            must(left.isEmpty()&&right.isEmpty(),"independent gravity final prediction mismatch, no settlement authority");
        }
    }
}
