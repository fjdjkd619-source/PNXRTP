package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.block.BlockBed;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
/** Genuine compiled private structure+guard -> single canonical root WAL; recording geometry,
 * without normal terrain selection. Private WALs stay outside the source repository. */
public final class BanditBedCompiledWitness {
    public static final String WORLD="private-isolated-bed-holder-fixture", ID="fantasy_bandit_den";
    public static final int BX=15,BY=96,BZ=-16;
    static final String PACK="archive-sha256:13300b3109d1e15ed8ba33c117bce113d0034705284800c1048175303e24cb0b";
    static void check(boolean c,String m){if(!c)throw new AssertionError(m);}
    static void require(ExactGeometryProbe.Recorder rec,int x,int y,int z,String id){
        var b=rec.writes.get(new ExactGeometryProbe.Pos(x,y,z));check(b!=null && ((org.powernukkitx.block.BlockState)b.getHandle()).getIdentifier().equals(id),"missing authored "+id+" at "+x+","+y+","+z);
    }
    public static PlacementRecord capture(long seed,Rotation rotation)throws Exception{
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();check(packs.size()==1,"pack count");var p=packs.iterator().next();
        // Reflect: PACK_SOURCE in the class currently loaded on the runtime classpath must be verified, not javac-inlined.
        check(PACK.equals(OrigenBoundsCatalog.class.getField("PACK_SOURCE").get(null)) && platform.dependencyReach(p)==256 && p.getStages().size()==13,"catalog/pack pairing");
        var h=platform.getWorldHandle();var rec=new ExactGeometryProbe.Recorder(p,p.getGeneratorProvider().newInstance(p),h.air(),h.createBlockState("minecraft:stone"),seed);
        var turn=switch(rotation){case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case NONE->Bounds3i.QuarterTurn.NONE;};
        var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireProfile(ID),BX,BY,BZ,turn);
        var world=(WritableWorld)Proxy.newProxyInstance(BanditBedCompiledWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,args)->{
            if(!m.isDefault()&&(m.getName().equals("getBlockState")||m.getName().equals("setBlockState"))){
                var pos=rec.pos(args);
                if(m.getName().equals("getBlockState"))guard.beforeRead(pos.x(),pos.y(),pos.z(),true);
                else {if(args.length>4&&Boolean.TRUE.equals(args[4]))throw new AssertionError("unexpected physics");guard.beforeWrite(pos.x(),pos.y(),pos.z());guard.beforeImplicitWriteRead(pos.x(),pos.y(),pos.z(),true);}
            }
            return rec.invoke(o,m,args);
        });
        check(p.getRegistry(Structure.class).getByID(ID).orElseThrow().generate(Vector3Int.of(BX,BY,BZ),world,new Random(seed),rotation),"generate returned false");
        check(rec.failure.isEmpty()&&guard.failureReason()==null&&rec.attempts>0,"generation failure");guard.complete();
        var states=new ArrayList<BlockWrite>();var tiles=new ArrayList<BlockEntityIntent>();var unique=new HashMap<org.powernukkitx.block.BlockState,byte[]>();int heads=0,feet=0,crossed=0;
        var ordered=new ArrayList<>(rec.writes.entrySet());ordered.sort(Map.Entry.comparingByKey(Comparator.comparingInt(ExactGeometryProbe.Pos::x).thenComparingInt(ExactGeometryProbe.Pos::y).thenComparingInt(ExactGeometryProbe.Pos::z)));
        for(var entry:ordered){
            var pos=entry.getKey();var state=entry.getValue();var raw=(org.powernukkitx.block.BlockState)state.getHandle();var enc=unique.get(raw);
            if(enc==null){enc=PnxBlockStateCodec.encode(raw);unique.put(raw,enc);}states.add(new BlockWrite(pos.x(),pos.y(),pos.z(),0,enc));
            if(!(raw.toBlock() instanceof BlockBed bed))continue;
            check(!bed.isOccupied()&&state instanceof PNXBlockEntityState,"bed lacks authoritative NBT/occupied");var ind=(PNXBlockEntityState)state;
            var intent=PnxBlockEntityNbtCodec.toIntent(pos.x(),pos.y(),pos.z(),((BlockEntityHolder<?>)bed).getBlockEntityType(),SpongeSnbtParser.parseCompound(ind.snbt()));
            var tag=PnxBlockEntityNbtCodec.fromIntent(intent);check(intent.type().equals("Bed")&&tag.containsByte("color")&&tag.getByte("color")==14,"not a typed red bed");tiles.add(intent);
            require(rec,pos.x(),pos.y()-1,pos.z(),"minecraft:stone_bricks");require(rec,pos.x(),pos.y()+1,pos.z(),"minecraft:air");require(rec,pos.x(),pos.y()+2,pos.z(),"minecraft:air");
            if(bed.isHeadPiece()){heads++;continue;}feet++;var dir=bed.getBlockFace();int hx=pos.x()+dir.getXOffset(),hz=pos.z()+dir.getZOffset();
            var other=rec.writes.get(new ExactGeometryProbe.Pos(hx,pos.y(),hz));check(other!=null&&other.getHandle() instanceof org.powernukkitx.block.BlockState os&&os.toBlock() instanceof BlockBed hb&&hb.isHeadPiece()&&hb.getBlockFace()==dir,"unpaired facing");
            if((pos.x()>>4)!=(hx>>4)||(pos.z()>>4)!=(hz>>4))crossed++;
        }
        check(heads==10&&feet==10&&tiles.size()==20,"expected 10 complete beds");
        var anchor=ChunkPos.fromBlock(BX,BZ);var recd=new PlacementRecord(new PlacementKey(WORLD,seed,anchor,"bounded_fixture",ID,BX,BY,BZ,rotation.ordinal(),0),states,tiles,List.of());
        recd.verifyDependencyReach(256);System.out.println("COMPILED BED PAIRS seed="+seed+" rotation="+rotation+" reads="+guard.snapshot().reads()+" writes="+guard.snapshot().writes()+" cells="+states.size()+" chunks="+recd.targetChunks().size()+" redTiles="+tiles.size()+" feet="+feet+" heads="+heads+" pairsCrossingBoundary="+crossed);
        return recd;
    }
    public static void main(String[] a)throws Exception {
        if(a.length!=2||!(a[0].equals("write")||a[0].equals("verify")))throw new IllegalArgumentException("write|verify fixture-directory");
        Registries.BLOCK.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();var root=Path.of(a[1]);boolean write=a[0].equals("write");if(write)Files.createDirectory(root);
        for(long seed:new long[]{20261227,20261228})for(var rot:Rotation.values()){
            var r=capture(seed,rot);Path wal=root.resolve(seed+"-"+rot+".wal");if(write==Files.exists(wal))throw new AssertionError("fresh/source WAL precondition");
            try(var j=new PlacementJournal(wal)){
                if(write){j.appendAnchorStarted(WORLD,r.key().anchor());j.appendPlacement(r);j.appendAnchorCompleted(WORLD,r.key().anchor());}
                check(j.isAnchorCompleted(WORLD,r.key().anchor()),"incomplete root");int n=0;
                for(var t:r.targetChunks()){var rows=j.placementsFor(t);check(rows.equals(List.of(r)),"cold record differs");var entities=PlacementProjection.resolveBlockEntities(rows,t);n+=entities.size();
                    for(var w:entities.values())check(PnxBlockEntityNbtCodec.fromIntent(w.intent()).getByte("color")==14,"cold tile color");}check(n==20,"missing tile target");
            }
        }
        System.out.println("BANDIT BED "+a[0]+" PASS 8 records,8 full compiled guards,80 pairs,160 held tile payloads; actual LevelDB/restart evaluated only by separate native fixture");
    }
}
