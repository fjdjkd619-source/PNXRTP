package probe;
import org.powernukkitx.block.*;import org.powernukkitx.command.*;import org.powernukkitx.level.*;import org.powernukkitx.level.format.*;import org.powernukkitx.level.generator.*;
import org.powernukkitx.plugin.PluginBase;import org.powernukkitx.math.Vector3;import org.powernukkitx.registry.Registries;
import java.awt.image.BufferedImage;import java.io.File;import java.util.*;import java.util.concurrent.*;import java.util.concurrent.atomic.*;
public class Probe extends PluginBase {
  static final Set<String> SKIP=Set.of("minecraft:air");
  @Override public boolean onCommand(CommandSender s,Command c,String l,String[] a){
    try{switch(c.getName()){
      case "pmonitor"->monitor(a[0]);
      case "pjournal"->journalProof(level(a,1),a[0]);
      case "psnap"->snapshot(level(a,4),a[0],i(a,1),i(a,2),i(a,3));
      case "pstatus"->status(level(a,3),i(a,0),i(a,1),i(a,2));
      case "psave"->{var lv=level(a,0);log("save result="+lv.save(true));}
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
    var n=new AtomicInteger();var ok=new AtomicInteger();var fail=new AtomicInteger();int total=l.size();
    log("gen start total="+total);
    for(int[] p:l)lv.requestChunkGenerationToState(p[0],p[1],ChunkGenerationState.COMPLETE).whenComplete((ch,e)->{
      int k=n.incrementAndGet();
      if(e==null && ch!=null && ch.getGenerationState()==ChunkGenerationState.COMPLETE
          && ch.getFinalizationState()==ChunkFinalizationState.DONE)ok.incrementAndGet();else fail.incrementAndGet();
      if(e!=null)getLogger().error("PROBE chunk "+p[0]+","+p[1],e);
      if(k==1||k%Math.max(1,total/10)==0||k==total)log("gen terminal="+k+"/"+total+" success="+ok.get()+" failed="+fail.get()+" sec="+(System.nanoTime()-t0)/1000000000L);
      if(k==total && fail.get()==0)getServer().getScheduler().scheduleTask(this,()->{try{map(lv,cx,cz,r);}catch(Exception x){getLogger().error("PROBE map",x);}});
    });
  }
  int color(BlockState st,Level lv,int x,int y,int z){try{var c=Block.get(st,new org.powernukkitx.level.Position(x,y,z,lv)).getColor();return c.getRed()<<16|c.getGreen()<<8|c.getBlue();}catch(Throwable t){return 0xff00ff;}}
  final Map<BlockState,Integer> cc=new HashMap<>();
  void map(Level lv,int cx,int cz,int r)throws Exception{
    int n=(2*r+1)*16;var img=new BufferedImage(n,n,1);int[][] h=new int[n][n];Map<String,Integer> cnt=new TreeMap<>();int miss=0;
    for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++){
      IChunk ch=lv.getChunk(cx+x,cz+z,false);if(ch==null){miss++;continue;}
      for(int s=0;s<ch.getDimensionData().getChunkSectionCount();s++){var sec=ch.getSection(ch.getDimensionData().getMinSectionY()+s);if(sec==null||sec.isEmpty())continue;
        for(int k=0;k<4096;k++){var id=sec.getBlockState(k>>8&15,k&15,k>>4&15).getIdentifier();cnt.merge(id,1,Integer::sum);}}
      for(int bx=0;bx<16;bx++)for(int bz=0;bz<16;bz++){int px=(x+r)*16+bx,pz=(z+r)*16+bz;
        for(int y=lv.getMaxHeight();y>=lv.getMinHeight();y--){var st=ch.getBlockState(bx,y,bz);if(st.getIdentifier().equals("minecraft:air"))continue;
          int col=color(st,lv,(cx+x)*16+bx,y,(cz+z)*16+bz);if(col==0)continue;h[px][pz]=y;img.setRGB(px,pz,col);break;}}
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

  void status(Level lv,int cx,int cz,int r){
    for(int x=cx-r;x<=cx+r;x++)for(int z=cz-r;z<=cz+r;z++)
      log("diagnostic "+x+","+z+" "+lv.getChunkGenerationDiagnostic(x,z));
  }
  void snapshot(Level lv,String phase,int cx,int cz,int r)throws Exception{
    if(!phase.matches("[a-zA-Z0-9_-]+"))throw new IllegalArgumentException("Invalid phase");
    var dir=java.nio.file.Path.of("snapshots");java.nio.file.Files.createDirectories(dir);
    var rows=new ArrayList<String>();rows.add("x\tz\tstate\tfinalization\tnonAir\tblockStatesSHA256\tbiomesSHA256\tminSurface\tmaxSurface");
    int valid=0;
    Map<BlockState,byte[]> encoded=new HashMap<>();
    for(int x=cx-r;x<=cx+r;x++)for(int z=cz-r;z<=cz+r;z++){
      // false: read an existing stored/loaded chunk; never request generation.
      IChunk ch=lv.getChunk(x,z,false);
      if(ch==null){rows.add(x+"\t"+z+"\tMISSING");continue;}
      var blocks=java.security.MessageDigest.getInstance("SHA-256");
      var biomes=java.security.MessageDigest.getInstance("SHA-256");
      long[] nonAir={0};int[] surface={Integer.MAX_VALUE,Integer.MIN_VALUE};
      ch.readBlockStates(reader->{
        for(int bx=0;bx<16;bx++)for(int bz=0;bz<16;bz++){
          int top=Integer.MIN_VALUE;
          for(int y=lv.getMinHeight();y<=lv.getMaxHeight();y++){
            for(int layer=0;layer<2;layer++){
              BlockState st=reader.getBlockState(bx,y,bz,layer);
              byte[] bytes=encoded.computeIfAbsent(st,k->(k.getIdentifier()+" "+new java.util.TreeMap<>(k.getBlockStateTag().getCompound("states"))+"\n").getBytes(java.nio.charset.StandardCharsets.UTF_8));
              blocks.update(bytes);
              if(layer==0 && !st.getIdentifier().equals("minecraft:air")){nonAir[0]++;top=y;}
            }
            int biome=ch.getBiomeId(bx,y,bz);
            biomes.update((byte)(biome>>>24));biomes.update((byte)(biome>>>16));
            biomes.update((byte)(biome>>>8));biomes.update((byte)biome);
          }
          surface[0]=Math.min(surface[0],top);surface[1]=Math.max(surface[1],top);
        }
        return null;
      });
      // Runtime generation-tree state is transient across reload; finalization is durable.
      if(ch.getFinalizationState()==ChunkFinalizationState.DONE && nonAir[0]>0)valid++;
      rows.add(x+"\t"+z+"\t"+ch.getGenerationState()+"\t"+ch.getFinalizationState()+"\t"+nonAir[0]+"\t"+
        java.util.HexFormat.of().formatHex(blocks.digest())+"\t"+
        java.util.HexFormat.of().formatHex(biomes.digest())+"\t"+surface[0]+"\t"+surface[1]);
    }
    java.nio.file.Files.write(dir.resolve(phase+".tsv"),rows);
    log("snapshot "+phase+" valid="+valid+"/"+((2*r+1)*(2*r+1))+" file="+dir.resolve(phase+".tsv"));
  }

  Object field(Object obj,String name)throws Exception{
    var f=obj.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(obj);
  }
  java.io.PrintWriter telemetry;
  void event(String row){synchronized(this){telemetry.println(System.currentTimeMillis()+"\t"+row);telemetry.flush();}}
  void monitor(String phase)throws Exception{
    if(!phase.matches("[a-zA-Z0-9_-]+"))throw new IllegalArgumentException("phase");
    if(telemetry!=null)throw new IllegalStateException("already monitoring");
    telemetry=new java.io.PrintWriter("../bench152/history-v3/telemetry-"+phase+".tsv");
    event("HEADER\tevent\tdata");
    Object plugin=getServer().getPluginManager().getPlugin("PNXRTP");
    Object queue=field(plugin,"generationQueue");
    Set<Object> seen=java.util.Collections.newSetFromMap(new IdentityHashMap<>());
    final String[] last={""};final int[] ticks={0};
    getServer().getScheduler().scheduleRepeatingTask(this,()->{
      try{
        Map<?,?> pending=(Map<?,?>)field(queue,"pending");
        for(var e:pending.entrySet()){
          Object value=e.getValue();if(!seen.add(value))continue;
          long key=((Number)e.getKey()).longValue();int x=(int)(key>>32),z=(int)key;
          Object checkpoint=field(value,"checkpoint");
          event("submit\t"+x+"\t"+z+"\t"+checkpoint);
          var future=(java.util.concurrent.CompletableFuture<?>)field(value,"future");
          future.whenComplete((ch,err)->{
            String state=ch instanceof IChunk c?c.getGenerationState()+"/"+c.getFinalizationState():"null";
            event("complete\t"+x+"\t"+z+"\t"+state+"\t"+(err==null?"OK":err));
          });
        }
        String m="generating="+field(plugin,"generating")+" pending="+pending.size()
          +" attempts="+field(plugin,"requestAttempts")+" accepted="+field(plugin,"acceptedRequests")
          +" finished="+field(plugin,"finishedQueueEntries")+" rejected="+field(plugin,"rejectedRequests")
          +" ring="+field(plugin,"ring")+" side="+field(plugin,"side")+" offset="+field(plugin,"offset");
        if(!m.equals(last[0])||++ticks[0]%100==0){event("metrics\t"+m);last[0]=m;}
      }catch(Throwable e){log("monitor failure="+e);}
    },1);
    log("monitor started "+phase);
  }

  void journalProof(Level lv,String phase)throws Exception{
    if(!phase.matches("[a-zA-Z0-9_-]+"))throw new IllegalArgumentException("phase");
    Object runtime=field(lv.getGenerator(),"journalRuntime");
    if(runtime==null)throw new IllegalStateException("No existing journal runtime; diagnostic never opens it");
    Object journal=runtime.getClass().getMethod("journal").invoke(runtime);
    Class<?> jc=journal.getClass();ClassLoader cl=jc.getClassLoader();
    long sequence=((Number)jc.getMethod("lastSequence").invoke(journal)).longValue();
    var properties=new java.util.Properties();
    properties.setProperty("worldKey",(String)runtime.getClass().getMethod("worldKey").invoke(runtime));
    properties.setProperty("primaryPath",jc.getMethod("path").invoke(journal).toString());
    Object stats=jc.getMethod("stats").invoke(journal);
    for(var component:stats.getClass().getRecordComponents())
      properties.setProperty("stats."+component.getName(),String.valueOf(component.getAccessor().invoke(stats)));
    try{properties.setProperty("retainedTargetIndexEntries",String.valueOf(field(journal,"retainedTargetIndexEntries")));}
    catch(NoSuchFieldException missing){properties.setProperty("retainedTargetIndexEntries","not-exposed");}
    Class<?> cp=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",true,cl);
    Object firstTarget=null;
    for(int[] target:new int[][]{{0,0},{2,2},{-3,-3}}){
      Object position=cp.getConstructor(int.class,int.class).newInstance(target[0],target[1]);
      if(firstTarget==null)firstTarget=position;
      String digest=(String)jc.getMethod("placementDigestFor",cp).invoke(journal,position);
      boolean applied=(Boolean)jc.getMethod("isChunkApplied",String.class,cp,String.class)
        .invoke(journal,properties.getProperty("worldKey"),position,digest);
      properties.setProperty("digest."+target[0]+"."+target[1],digest);
      properties.setProperty("ack."+target[0]+"."+target[1],Boolean.toString(applied));
      if(!applied)throw new IllegalStateException("Current canonical digest has no durable ack at "+position);
    }
    // Only ONE target's records, never events() or the entire retained history.
    var known=(java.util.List<?>)jc.getMethod("placementsFor",cp).invoke(journal,firstTarget);
    if(known.isEmpty())throw new IllegalStateException("No known placement");
    Object record=known.get(0);
    Object key=record.getClass().getMethod("key").invoke(record);
    String id=(String)key.getClass().getMethod("stableId").invoke(key);
    var getSequence=jc.getDeclaredMethod("sequenceOfPlacement",String.class);getSequence.setAccessible(true);
    long recordSequence=((Number)getSequence.invoke(journal,id)).longValue();
    Class<?> rc=Class.forName("org.powernukkitx.terra.crosschunk.journal.PlacementRecord",true,cl);
    Class<?> ec=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalEvent$PlacementCommitted",true,cl);
    Object event=ec.getConstructor(long.class,rc).newInstance(recordSequence,record);
    Class<?> sc=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalCheckpoint$Snapshot",true,cl);
    Object snapshot=sc.getConstructor(long.class,java.util.List.class).newInstance(sequence,java.util.List.of(event));
    Class<?> checkpoint=Class.forName("org.powernukkitx.terra.crosschunk.journal.JournalCheckpoint",true,cl);
    var directory=java.nio.file.Path.of("../bench152/history-v3");
    checkpoint.getMethod("writeAtomically",java.nio.file.Path.class,sc)
      .invoke(null,directory.resolve("known-placement.checkpoint"),snapshot);
    properties.setProperty("knownPlacementId",id);
    properties.setProperty("knownPlacementSequence",Long.toString(recordSequence));
    if(((Number)jc.getMethod("lastSequence").invoke(journal)).longValue()!=sequence)
      throw new IllegalStateException("Journal changed during pre-stop proof");
    var destination=directory.resolve("journal-proof-"+phase+".properties");
    try(var output=java.nio.file.Files.newOutputStream(destination)){properties.store(output,"Existing runtime read-only proof; separate diagnostic checkpoint");}
    log("journal "+phase+" saved "+destination);
  }
}
