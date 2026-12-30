package org.powernukkitx.terra;
import com.dfsek.terra.api.block.state.BlockState;
import com.dfsek.terra.api.world.chunk.generation.ProtoChunk;
import com.dfsek.terra.api.world.info.WorldProperties;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
/** Captures the real pinned NOISE_3D/carver output without forcing a biome. Before population;
 * no claim for native structures, physics, player view or on-host performance. */
public final class NativeTidalTerrain{
 static final int LOW=-64,MAX=319,SEA=62;
 record World(long seed) implements WorldProperties{public long getSeed(){return seed;}public int getMinHeight(){return LOW;}public int getMaxHeight(){return MAX;}public Object getHandle(){return null;}}
 static final class Capture implements ProtoChunk{
  final BlockState[] states=new BlockState[16*16*(MAX-LOW+1)];final BlockState air;
  Capture(BlockState air){this.air=air;}
  int slot(int x,int y,int z){if(x<0||x>=16||z<0||z>=16||y<LOW||y>MAX)throw new AssertionError("incorrect local address");return ((y-LOW)*16+z)*16+x;}
  public void setBlock(int x,int y,int z,BlockState s){states[slot(x,y,z)]=s;}
  public BlockState getBlock(int x,int y,int z){BlockState s=states[slot(x,y,z)];return s==null?air:s;}
  public int getMaxHeight(){return MAX;}public Object getHandle(){return null;}
 }
 static String id(BlockState s){var raw=(org.powernukkitx.block.BlockState)s.getHandle();return raw.getIdentifier();}
 static boolean water(String s){return s.equals("minecraft:water")||s.equals("minecraft:flowing_water");}
 public static void main(String[] args)throws Exception{
  if(args.length!=3||!Set.of("previous","design").contains(args[2]))throw new IllegalArgumentException("sites output previous|design");Path in=Path.of(args[0]),out=Path.of(args[1]);
  var lines=Files.readAllLines(in);if(lines.size()!=3||!lines.getFirst().equals("seed\tx\ty\tz"))throw new IllegalArgumentException("exactly two real final-provider witnesses");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("pack count");var pack=packs.iterator().next();
  var provider=pack.getBiomeProvider();var gen=pack.getGeneratorProvider().newInstance(pack);var air=platform.getWorldHandle().air();
  if(platform.dependencyReach(pack)!=256||pack.getStages().size()!=13)throw new AssertionError("not conservative pack");
  var names=new IdentityHashMap<BlockState,String>();Set<Long> seeds=new HashSet<>();
  try(var writer=Files.newBufferedWriter(out,StandardOpenOption.CREATE_NEW)){
   writer.write("seed\tx\tz\tsurfaceY\topenWater\tunderSurfaceAirCells30to90\ttopMaterial\tsurfaceBiome\n");
   for(String line:lines.subList(1,lines.size())){var s=line.split("\t");long seed=Long.parseLong(s[0]);int bx=Integer.parseInt(s[1]),by=Integer.parseInt(s[2]),bz=Integer.parseInt(s[3]);if(!seeds.add(seed))throw new AssertionError("duplicate seed");
    var actual=provider.getBiome(bx,by,bz,seed).getID();var expected=args[2].equals("previous")?"ROCKY_SEA_CAVES":"TIDAL_GROTTO_CLIFFS";if(!actual.equals(expected))throw new AssertionError("actual provider "+actual+" != "+expected);
    int[][] top=new int[80][80];int wet=0,above=0,min=Integer.MAX_VALUE,max=Integer.MIN_VALUE,declared=0;long sumCave=0;
    for(int dx=-2;dx<=2;dx++)for(int dz=-2;dz<=2;dz++){int cx=(bx>>4)+dx,cz=(bz>>4)+dz;var cap=new Capture(air);gen.generateChunkData(cap,new World(seed),provider,cx,cz);
     for(int x=0;x<16;x++)for(int z=0;z<16;z++){int y=MAX,shelf=0,pore=0;String name="";boolean open=false;
      for(;y>=LOW;y--){var st=cap.getBlock(x,y,z);name=names.computeIfAbsent(st,NativeTidalTerrain::id);if(water(name)){open=true;continue;}if(!st.isAir())break;}
      if(y<LOW)throw new AssertionError("empty terrain");shelf=y;top[(dx+2)*16+x][(dz+2)*16+z]=y;
      for(int h=30;h<Math.min(y,91);h++)if(cap.getBlock(x,h,z).isAir())pore++;
      String bm=provider.getBiome(cx*16+x,y,cz*16+z,seed).getID();if(bm.equals(expected))declared++;
      min=Math.min(min,y);max=Math.max(max,y);if(open)wet++;if(y>SEA)above++;sumCave+=pore;
      writer.write(seed+"\t"+(cx*16+x)+"\t"+(cz*16+z)+"\t"+shelf+"\t"+(open?1:0)+"\t"+pore+"\t"+name+"\t"+bm+"\n");
     }
    }
    int diff=0;for(int x=0;x<80;x++)for(int z=0;z<80;z++){if(x>0)diff=Math.max(diff,Math.abs(top[x][z]-top[x-1][z]));if(z>0)diff=Math.max(diff,Math.abs(top[x][z]-top[x][z-1]));}
    System.out.printf("NATIVE TIDAL BASE mode=%s seed=%d actualAtReference=%s chunks=25 columns=6400 min=%d max=%d relief=%d maxAdjacent=%d openWater=%d aboveSea=%d selectedAtSurface=%d underSurfaceAir30to90=%d%n",args[2],seed,actual,min,max,max-min,diff,wet,above,declared,sumCave);
   }
  }
 }
}
