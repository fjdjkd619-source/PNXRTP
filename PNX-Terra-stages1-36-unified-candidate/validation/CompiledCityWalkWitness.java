package org.powernukkitx.terra;
import java.io.*;import java.nio.charset.StandardCharsets;import java.nio.file.*;import java.util.*;import java.util.zip.GZIPInputStream;import java.lang.reflect.Proxy;
import com.dfsek.terra.api.block.state.BlockState;import com.dfsek.terra.api.structure.Structure;import com.dfsek.terra.api.util.Rotation;import com.dfsek.terra.api.util.vector.Vector3Int;import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;import org.powernukkitx.terra.crosschunk.bounds.*;
/** Run the actual compiled city with an actual write guard and compare every previously recorded native state and every added authored cell. No assets embedded here. */
public final class CompiledCityWalkWitness {
    record Cell(int x,int y,int z){} record Plane(int x,int z){} record Expected(Cell cell,boolean source,String nativeState){}
    static Cell transform(Cell c,Rotation r){int x=c.x,z=c.z;return switch(r){case CW_90->new Cell(17+z,96+c.y,-33-x);case CW_180->new Cell(17-x,96+c.y,-33-z);case CCW_90->new Cell(17-z,96+c.y,-33+x);case NONE->new Cell(17+x,96+c.y,-33+z);};}
    static boolean clear(Map<Cell,BlockState> written,Plane p){
        var below=written.get(new Cell(p.x,96,p.z));if(below==null||below.isAir()||below.getAsString(true).startsWith("minecraft:water"))return false;
        for(int y=97;y<=98;y++){var v=written.get(new Cell(p.x,y,p.z));if(v==null||!v.isAir())return false;}return true;
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=3)throw new IllegalArgumentException("expected-cells.gz goals.tsv new-result.tsv");List<Expected> expected=new ArrayList<>();Set<Cell> unique=new HashSet<>();
        try(var in=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(Path.of(args[0]))),StandardCharsets.UTF_8))){
            if(!"x\tlocalY\tz\tprior\tnative_state".equals(in.readLine()))throw new IOException("expected input header");
            for(String l;(l=in.readLine())!=null;){String[] s=l.split("\t");if(s.length!=5)throw new IOException("expected state row");var c=new Cell(Integer.parseInt(s[0]),Integer.parseInt(s[1]),Integer.parseInt(s[2]));if(!unique.add(c))throw new IOException("duplicate expected cell");expected.add(new Expected(c,s[3].equals("1"),s[4]));}}
        if(expected.size()!=97401||expected.stream().filter(Expected::source).count()!=94917)throw new IOException("wrong reference corpus");
        var features=Files.readAllLines(Path.of(args[1]));if(features.size()!=16)throw new IOException("four gates + twelve interiors required");
        Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("pack count");var p=packs.iterator().next();if(p.getStages().size()!=13||platform.dependencyReach(p)!=256)throw new AssertionError("unapproved feature or write region");
        var st=p.getRegistry(Structure.class).getByID("fantasy_ancient_city").orElseThrow();var rock=platform.getWorldHandle().createBlockState("minecraft:stone");
        try(var out=Files.newBufferedWriter(Path.of(args[2]),StandardOpenOption.CREATE_NEW)){
            out.write("seed\trotation\tguard\treads\twrites\toldStatesMatched\tnewStatesMatched\texplicitComponent\tgateAndInteriorGoals\tactualBounds\n");
            for(long seed:new long[]{20261227,20261228})for(Rotation r:Rotation.values()){
                var turn=switch(r){case NONE->Bounds3i.QuarterTurn.NONE;case CW_90->Bounds3i.QuarterTurn.COUNTERCLOCKWISE_90;case CW_180->Bounds3i.QuarterTurn.HALF;case CCW_90->Bounds3i.QuarterTurn.CLOCKWISE_90;};
                var guard=new PlacementRuntimeGuard(OrigenBoundsCatalog.requireProfile("fantasy_ancient_city"),17,96,-33,turn);var cells=new HashMap<Cell,BlockState>();
                var world=(WritableWorld)Proxy.newProxyInstance(CompiledCityWalkWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},(o,m,a)->{
                    if(m.isDefault())return java.lang.reflect.InvocationHandler.invokeDefault(o,m,a);
                    return switch(m.getName()){
                        case "getSeed"->seed;case "getMinHeight"->-64;case "getMaxHeight"->320;case "getPack"->p;case "getBiomeProvider"->p.getBiomeProvider();
                        case "getBlockState"->{var c=new Cell((int)a[0],(int)a[1],(int)a[2]);guard.beforeRead(c.x,c.y,c.z,true);yield cells.getOrDefault(c,rock);}
                        case "setBlockState"->{var c=new Cell((int)a[0],(int)a[1],(int)a[2]);guard.beforeWrite(c.x,c.y,c.z);guard.beforeImplicitWriteRead(c.x,c.y,c.z,true);if(a.length>4&&Boolean.TRUE.equals(a[4]))throw new IllegalStateException("unexpected physics");cells.put(c,(BlockState)a[3]);yield null;}
                        default->throw new IllegalStateException("unexpected city call: "+m.getName());};});
                if(!st.generate(Vector3Int.of(17,96,-33),world,new Random(seed),r)||guard.failureReason()!=null)throw new AssertionError("actual compiled city failed "+guard.failureReason());guard.complete();var snap=guard.snapshot();if(cells.size()!=expected.size()||snap.state()!=PlacementRuntimeGuard.State.COMPLETED)throw new AssertionError("staged footprint "+cells.size()+" "+snap);
                int old=0,newCount=0;var names=new IdentityHashMap<BlockState,String>();for(var ref:expected){BlockState b=cells.get(transform(ref.cell,r));if(b==null||!names.computeIfAbsent(b,q->q.getAsString(true)).equals(ref.nativeState))throw new AssertionError("actual cell changed "+ref);if(ref.source)old++;else newCount++;}
                var goals=new ArrayList<Plane>();for(String row:features){var s=row.split("\t");var c=transform(new Cell(Integer.parseInt(s[0]),0,Integer.parseInt(s[1])),r);goals.add(new Plane(c.x,c.z));}
                var found=new HashSet<Plane>();var q=new ArrayDeque<Plane>();q.add(goals.get(0));while(!q.isEmpty()){var u=q.remove();if(!clear(cells,u)||!found.add(u))continue;q.add(new Plane(u.x+1,u.z));q.add(new Plane(u.x-1,u.z));q.add(new Plane(u.x,u.z+1));q.add(new Plane(u.x,u.z-1));}
                if(found.size()!=3536||!found.containsAll(goals))throw new AssertionError("actual hostile-filled foot/head/support route failed "+found.size());
                out.write(seed+"\t"+r+"\t"+snap.state()+"\t"+snap.reads()+"\t"+snap.writes()+"\t"+old+"\t"+newCount+"\t"+found.size()+"\t"+goals.size()+"\t"+snap.observedWrites()+"\n");out.flush();
            }
        }
        System.out.println("ACTUAL CITY WALK PASS 8/8 rotated and seeded guarded city placements on fully solid base: 94917/94917 original + 2484/2484 new cells; all four gates and 12 interiors connected");
    }
}
