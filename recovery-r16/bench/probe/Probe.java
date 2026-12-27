package probe;
import org.powernukkitx.block.*;import org.powernukkitx.command.*;import org.powernukkitx.level.*;import org.powernukkitx.level.format.*;import org.powernukkitx.level.generator.*;
import org.powernukkitx.plugin.PluginBase;import org.powernukkitx.math.Vector3;import org.powernukkitx.registry.Registries;
import java.awt.image.BufferedImage;import java.io.File;import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
public class Probe extends PluginBase {
  static final Set<String> SKIP=Set.of("minecraft:air");
  @Override public boolean onCommand(CommandSender s,Command c,String l,String[] a){
    try{switch(c.getName()){
      case "pgen"->gen(level(a,3),i(a,0),i(a,1),i(a,2));
      case "pmap"->map(level(a,3),i(a,0),i(a,1),i(a,2));
      case "pbiomes"->biomes(level(a,2),i(a,0),i(a,1));
      case "pslice"->slice(level(a,3),i(a,0),i(a,1),i(a,2));
    }}catch(Throwable t){getLogger().error("PROBE failed",t);}return true;}
  int i(String[] a,int k){return Integer.parseInt(a[k]);}
  Level level(String[] a,int k){return a.length>k?getServer().getLevelByName(a[k]):getServer().getDefaultLevel();}
  void log(String m){getLogger().info("PROBE "+m);}
  void gen(Level lv,int cx,int cz,int r){
    long t0=System.nanoTime();List<int[]> l=new ArrayList<>();
    for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++)l.add(new int[]{cx+x,cz+z});
    l.sort(Comparator.comparingInt(p->(p[0]-cx)*(p[0]-cx)+(p[1]-cz)*(p[1]-cz)));
    var n=new AtomicInteger();int total=l.size();
    log("gen start total="+total);
    for(int[] p:l)lv.requestChunkGenerationToState(p[0],p[1],ChunkGenerationState.COMPLETE).whenComplete((ch,e)->{
      int k=n.incrementAndGet();if(e!=null)getLogger().error("PROBE chunk "+p[0]+","+p[1],e);
      if(k==1||k%Math.max(1,total/10)==0||k==total)log("gen done="+k+"/"+total+" sec="+(System.nanoTime()-t0)/1000000000L);
      if(k==total)getServer().getScheduler().scheduleTask(this,()->{try{map(lv,cx,cz,r);}catch(Exception x){getLogger().error("PROBE map",x);}});
    });
  }
  int color(BlockState st){try{var c=Block.get(st).getColor();return c.getRed()<<16|c.getGreen()<<8|c.getBlue();}catch(Throwable t){return 0xff00ff;}}
  final Map<BlockState,Integer> cc=new HashMap<>();
  void map(Level lv,int cx,int cz,int r)throws Exception{
    int n=(2*r+1)*16;var img=new BufferedImage(n,n,1);int[][] h=new int[n][n];Map<String,Integer> cnt=new TreeMap<>();int miss=0;
    for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++){
      IChunk ch=lv.getChunk(cx+x,cz+z,false);if(ch==null){miss++;continue;}
      for(int s=0;s<ch.getDimensionData().getChunkSectionCount();s++){var sec=ch.getSection(ch.getDimensionData().getMinSectionY()+s);if(sec==null||sec.isEmpty())continue;
        for(int k=0;k<4096;k++){var id=sec.getBlockState(k>>8&15,k&15,k>>4&15).getIdentifier();cnt.merge(id,1,Integer::sum);}}
      for(int bx=0;bx<16;bx++)for(int bz=0;bz<16;bz++){int px=(x+r)*16+bx,pz=(z+r)*16+bz;
        for(int y=lv.getMaxHeight()-1;y>=lv.getMinHeight();y--){var st=ch.getBlockState(bx,y,bz);if(st==BlockAir.STATE)continue;
          int col=cc.computeIfAbsent(st,this::color);if(col==0)continue;h[px][pz]=y;img.setRGB(px,pz,col);break;}}
    }
    for(int x=n-1;x>0;x--)for(int z=n-1;z>0;z--){int d=h[x][z]-(h[x-1][z]+h[x][z-1])/2.0>0?1:h[x][z]*2<h[x-1][z]+h[x][z-1]?-1:0;double f=1+d*.18;int c=img.getRGB(x,z);
      img.setRGB(x,z,Math.min(255,(int)((c>>16&255)*f))<<16|Math.min(255,(int)((c>>8&255)*f))<<8|Math.min(255,(int)((c&255)*f)));}
    var f=new File("map_"+lv.getName()+"_"+cx+"_"+cz+"_"+r+".png");javax.imageio.ImageIO.write(img,"png",f);
    var sb=new StringBuilder();cnt.entrySet().stream().sorted((p,q)->q.getValue()-p.getValue()).limit(400).forEach(e->sb.append(e.getKey().replace("minecraft:","")).append('=').append(e.getValue()).append(' '));
    log("map "+f+" missing="+miss+" kinds="+cnt.size()+" "+sb);
  }
  void slice(Level lv,int x,int z,int r){}
  void biomes(Level lv,int r,int step)throws Exception{
    var g=lv.getGenerator();var fd=g.getClass().getDeclaredField("biomeProvider");fd.setAccessible(true);Object bp=fd.get(g);
    var m=Class.forName("com.dfsek.terra.api.world.biome.generation.BiomeProvider",true,g.getClass().getClassLoader()).getMethod("getBiome",int.class,int.class,int.class,long.class);
    int n=2*r+1;var img=new BufferedImage(n,n,1);Map<String,int[]> cnt=new TreeMap<>();java.lang.reflect.Method id=null,co=null;
    for(int a=0;a<n;a++)for(int b=0;b<n;b++){int X=(a-r)*step,Z=(b-r)*step;Object o=m.invoke(bp,X,64,Z,lv.getSeed());
      if(id==null){Class<?> B=Class.forName("com.dfsek.terra.api.world.biome.Biome",true,g.getClass().getClassLoader());id=B.getMethod("getID");co=B.getMethod("getColor");}
      String nme=(String)id.invoke(o);int c=(Integer)co.invoke(o);img.setRGB(a,b,c&0xffffff);
      int[] v=cnt.computeIfAbsent(nme,k->new int[]{0,X,Z});v[0]++;if((long)X*X+(long)Z*Z<(long)v[1]*v[1]+(long)v[2]*v[2]){v[1]=X;v[2]=Z;}}
    javax.imageio.ImageIO.write(img,"png",new File("biomes_"+lv.getName()+".png"));
    try(var w=new java.io.PrintWriter("biomes_"+lv.getName()+".txt")){cnt.forEach((k,v)->w.println(v[0]+" "+k+" "+v[1]+" "+v[2]));}
    log("biomes kinds="+cnt.size());
  }
}
