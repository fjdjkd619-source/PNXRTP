package org.powernukkitx.level;
import org.powernukkitx.*;
import java.util.UUID;
import java.nio.file.*;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.lang.management.ManagementFactory;

/** Disposable cloud diagnostic. No production authorization, native work, retained chunk identity or asynchronous scope. */
public final class Stage777PublisherProbe {
 static final boolean ENABLED=Boolean.getBoolean("pnxterra.stage777.publisherBranches");
 static final String CORE="89883c31b95fc61b302645da2eeb3c78d424b4638ec075389eb85512ca335a02";
 static final String PCM="102ddd3668e3ddf69cd5bca333fd6399282a3a043784fc08de244da3a2b93872";
 static final String LEVEL="1a552e66df4e575de9afbd294399ea0e493179138ecf2295a830045e582d3e01";
 static final String ADAPTER="e8830d332ace1e1f4c72599a5416381b500771998bf8829423c4c47cb375e3bd";
 static final String METRICS="bff18d3d605c0e0b22ff05f64f5cb9cd1e2b258f09fa22b5411fd539074a8a04";
 static final String METRICS_CLASS="8802db3212329dee5fca8267a88f17536123e5ec1e50d454d85d212c4fc63191";
 static final String MOTION="ordinary native survival steps; no teleport\n";
 static final UUID A=UUID.fromString("88dea874-4338-360c-bfa1-74cc12ed8faa"),B=UUID.fromString("b4a128f2-f5cf-34d1-95d5-6620ac678ebf");
 static final class State {
   static boolean refused,armed,layoutChecked;
   static Path root; static String markerText; static java.lang.ref.WeakReference<Level> level;
   static final long[] last=new long[2];
   static final int[] count=new int[2];
   static final Row[] rows={new Row(),new Row()};
   static Row active;
 }
 static final class Row {
   int id,tick,levelTick,empty,cache,grant,grantSeen,dequeue,firstNull,firstValid,nullRequeue,outside,attempts,yes,no,same,notSame,changedRequeue,reenqueue,unused,release;
   long at,nano,cpu;
   void reset(int i,int t,int l,long now,long ns,long c){
    id=i;tick=t;levelTick=l;at=now;nano=ns;cpu=c;empty=cache=grant=unused=-1;
    grantSeen=dequeue=firstNull=firstValid=nullRequeue=outside=attempts=yes=no=same=notSame=changedRequeue=reenqueue=release=0;
   }
   boolean conserve(){
     if(empty==1)return cache==-1&&grantSeen==0&&dequeue==0&&release==0;
     if(cache==1)return empty==0&&grant==-1&&dequeue==0&&release==0;
     if(grant<=0)return empty==0&&cache==0&&grantSeen==1&&dequeue==0&&release==0;
     return empty==0&&cache==0&&grantSeen==1&&release==1&&dequeue==firstNull+firstValid&&firstValid==outside+attempts&&
       attempts==yes+no&&no==same+notSame&&reenqueue==outside+same&&nullRequeue<=firstNull&&changedRequeue<=notSame&&grant>=yes&&unused==grant-yes;
   }
 }
 static boolean regular(Path p){return !Files.isSymbolicLink(p)&&Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS);}
 static boolean marker(Path p,String s)throws Exception{return (!p.getFileName().toString().equals(".pnxterra-stage777-publisher")||flags())&&regular(p)&&Files.size(p)==s.getBytes(StandardCharsets.UTF_8).length&&Files.readString(p).equals(s);}
 static String digest(InputStream s)throws Exception{
    if(s==null)return "";var d=MessageDigest.getInstance("SHA-256");byte[] b=new byte[32768];for(int n;(n=s.read(b))!=-1;)d.update(b,0,n);return HexFormat.of().formatHex(d.digest());
 }
 static boolean hash(Path p,String expected)throws Exception{if(!regular(p))return false;try(var in=Files.newInputStream(p)){return expected.equals(digest(in));}}
 static boolean classHash(Class<?> c,String expected)throws Exception{try(var in=c.getResourceAsStream(c.getSimpleName()+".class")){return expected.equals(digest(in));}}
 static Path image(Class<?> c)throws Exception{return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();}
 static String expectedEngine(){return System.getProperty("pnxterra.stage777.engineSHA","");}
 static String expectedAdapter(){return System.getProperty("pnxterra.stage777.adapterSHA","");}
 static String canonicalEntries(Path p)throws Exception{
    if(!regular(p))return "";
    var rows=new java.util.TreeMap<String,String>();
    var entryDigest=MessageDigest.getInstance("SHA-256");byte[] buffer=new byte[32768];
    try(var z=new java.util.zip.ZipFile(p.toFile())){
      for(var e:java.util.Collections.list(z.entries())){
       String name=e.getName();if(name.indexOf('\t')>=0||name.indexOf('\n')>=0||rows.containsKey(name))return "";
       try(var in=z.getInputStream(e)){entryDigest.reset();for(int n;(n=in.read(buffer))!=-1;)entryDigest.update(buffer,0,n);rows.put(name,HexFormat.of().formatHex(entryDigest.digest()));}
      }
    }
    if(rows.size()!=6339)return "";
    var md=MessageDigest.getInstance("SHA-256");
    for(var r:rows.entrySet())md.update((r.getKey()+"\t"+r.getValue()+"\n").getBytes(StandardCharsets.UTF_8));
    return HexFormat.of().formatHex(md.digest());
 }
 static boolean classAt(String name,String sha,ClassLoader loader,Path path)throws Exception{
    var c=Class.forName(name,false,loader);
    return c.getClassLoader()==loader&&image(c).equals(path)&&classHash(c,sha);
 }
 static boolean flags(){return "true".equals(System.getProperty("pnxterra.stage771.prearmTrace"))&&
    "false".equals(System.getProperty("pnxterra.stage763.ownerPhaseProfile"))&&
    "true".equals(System.getProperty("pnxterra.stage712.verifyMirror"))&&
    "true".equals(System.getProperty("pnxterra.stage712.verifyTrace"));}
 static boolean token(String s){return s.matches("[0-9a-f]{64}");}
 static String stageMarker(Path root){return "PNXRTP-STAGE777B-PUBLISHER-v1\n"+root+"\n"+CORE+"\n"+PCM+"\n"+expectedEngine()+"\n"+expectedAdapter()+"\n"+ADAPTER+"\n"+METRICS+"\n";}
 static boolean validLayout(Path root,Path source)throws Exception{
    if(!root.isAbsolute()||!root.equals(root.toRealPath())||root.getParent()==null||!root.getParent().getFileName().toString().equals("build771")||
      !java.util.Set.of("paired-off","paired-on").contains(root.getFileName().toString()))return false;
    Path engine=root.resolve("engine"),frozen=root.resolve("powernukkitx.jar"),actual=engine.resolve("powernukkitx.jar"),plugins=root.resolve("plugins");
    if(Files.isSymbolicLink(engine)||Files.isSymbolicLink(plugins)||!Files.isDirectory(engine,LinkOption.NOFOLLOW_LINKS)||!Files.isDirectory(plugins,LinkOption.NOFOLLOW_LINKS)||
       !regular(frozen)||!regular(actual)||!source.equals(actual)||!actual.equals(actual.toRealPath())||Files.isSameFile(frozen,actual)||(!token(expectedEngine())||!token(expectedAdapter())))return false;
    String mark=stageMarker(root);
    return marker(root.resolve(".pnxterra-stage777-publisher"),mark)&&marker(root.resolve(".pnxterra-nexuz-bench"),"PNXRTP-NEXUZ-BENCH-v1\n")&&
       marker(root.resolve(".pnxterra-stage695-cloud-test"),"PNXRTP-STAGE695-CLOUD-TEST-v1\n"+root+"\n")&&
       marker(root.resolve(".pnxterra-stage771-prearm"),"PNXRTP-STAGE771-PREARM-v1\n"+root+"\n"+CORE+"\n")&&
       marker(root.resolve(".pnxterra-stage763-owner-phase"),"PNXRTP-STAGE763-OWNER-PHASE-v1\n"+root+"\n"+CORE+"\n")&&
       !Files.exists(root.resolve("start.sh"),LinkOption.NOFOLLOW_LINKS)&&!Files.exists(root.resolve("NEXUZ-root-start.sh"),LinkOption.NOFOLLOW_LINKS)&&
       hash(frozen,CORE)&&hash(actual,expectedEngine())&&hash(plugins.resolve("PNX-Terra-1.0.0.jar"),expectedAdapter())&&ADAPTER.equals(canonicalEntries(plugins.resolve("PNX-Terra-1.0.0.jar")))&&hash(plugins.resolve("NetworkReadinessProbe.jar"),METRICS);
 }
 static boolean eligible(Player p,UUID u){return p!=null&&u.equals(p.getUniqueId())&&p.isConnected()&&p.spawned&&p.isAlive()&&p.isSurvival()&&!p.getAdventureSettings().get(AdventureSettings.Type.FLYING);}
 static boolean owner(Server s,Level l){return s.isPrimaryThread()&&!s.isLevelThreadMode()&&!s.getSettings().levelSettings().levelThread()&&l!=null&&!l.isClosing()&&!l.isTickedByAnotherThread();}
 static long cpu(){var m=ManagementFactory.getThreadMXBean();return m.isCurrentThreadCpuTimeSupported()&&m.isThreadCpuTimeEnabled()?m.getCurrentThreadCpuTime():-1;}
 static void refuse(){State.refused=true;State.active=null;}
 /** Exact existing metrics POSTWORLD onEnable, after native typed loopback/compute guards and before original event/schedule calls. */
 public static boolean prepare(Server s,org.powernukkitx.plugin.Plugin plugin){
    if(!ENABLED||s==null||plugin==null)return false;
    try {
      if(State.refused||State.armed||!s.isPrimaryThread()||!flags())return false;
      if(!State.layoutChecked){
        Path root=Path.of(".").toAbsolutePath().normalize(),source=image(PlayerChunkManager.class);
        ClassLoader loader=PlayerChunkManager.class.getClassLoader();
        if(loader!=Stage777PublisherProbe.class.getClassLoader()||loader!=Level.class.getClassLoader()||loader!=Server.class.getClassLoader()||loader!=Player.class.getClassLoader()||
         !source.equals(image(Stage777PublisherProbe.class))||!source.equals(image(Level.class))||!source.equals(image(Server.class))||!source.equals(image(Player.class))||
         !validLayout(root,source)||!classHash(PlayerChunkManager.class,PCM)||!classHash(Level.class,LEVEL)||
         !classHash(Player.class,"3a008aee2a97e1d9bf4762e925fff0ff64a1e74cb2b880b432c395488451dadc")||
         !classHash(Server.class,"e75f7f2b60289ef28a2fbcbd5b3b013c1241aa2909f2f50a3a887c297a701518")||
         !classAt("org.powernukkitx.network.process.handler.LoginHandler","04d9c82899ae8f154f4d38490c0d08fe46bbf67463f9b299125dc11bb220bb57",loader,source)||
         !classAt("org.powernukkitx.network.process.handler.Stage771PrearmTrace","1b41d36c0c75032d2a363ce00d8d4998d4188ca511ac5231af4450db9924392f",loader,source)){refuse();return false;}
        var pc=plugin.getClass();var pluginLoader=pc.getClassLoader();
        if(plugin.getServer()!=s||!pc.getName().equals("org.powernukkitx.terra.probe.R16NetworkReadinessProbe")||
         Class.forName(pc.getName(),false,pluginLoader)!=pc||!image(pc).equals(root.resolve("plugins/NetworkReadinessProbe.jar"))||!classHash(pc,METRICS_CLASS)){refuse();return false;}
        State.root=root;State.markerText=stageMarker(root);State.layoutChecked=true;
        System.out.println("P121_STAGE777B_PREPARE_READY actualCore="+expectedEngine()+" actualAdapter="+expectedAdapter()+" metrics="+METRICS+" noNativeWork=true");
      }
      return State.layoutChecked;
    } catch(Exception|LinkageError failure){refuse();return false;}
 }
 static boolean begin(Player p){
    if(!ENABLED)return false;
    try {
      if(State.refused||!State.layoutChecked||State.active!=null||p==null)return false;
      Server s=p.getServer();if(!s.isPrimaryThread())return false;
      UUID u=p.getUniqueId();int i=A.equals(u)?0:B.equals(u)?1:-1;
      if(i<0||State.count[i]>=32)return false;
      long now=System.nanoTime();if(State.last[i]!=0&&now-State.last[i]<2_000_000_000L)return false;State.last[i]=now;
      if(!marker(State.root.resolve(".pnxterra-stage777-publisher"),State.markerText)){refuse();return false;}
      if(!marker(State.root.resolve(".begin-native-motion"),MOTION)){if(State.armed)refuse();return false;}
      var players=s.getOnlinePlayers();
      Player a=players.get(A),b=players.get(B);Level l=p.getLevel();
      if(players.size()!=2||!eligible(a,A)||!eligible(b,B)||a.getLevel()!=l||b.getLevel()!=l||p!=(i==0?a:b)||
         !owner(s,l)||!"world".equals(l.getName())||!l.getGenerator().getClass().getName().equals("org.powernukkitx.terra.TerraGenerator")||
         !image(l.getGenerator().getClass()).equals(State.root.resolve("plugins/PNX-Terra-1.0.0.jar"))){if(State.armed)refuse();return false;}
      if(State.armed&&(State.level==null||State.level.get()!=l)){refuse();return false;}
      if(!State.armed)State.level=new java.lang.ref.WeakReference<>(l);
      State.armed=true;State.count[i]++;Row r=State.rows[i];r.reset(i,s.getTick(),l.getTick(),System.currentTimeMillis(),System.nanoTime(),cpu());State.active=r;return true;
    } catch(Exception|LinkageError failure){refuse();return false;}
 }
 // Each hook receives the already consumed original result, or is reached only on an original branch.
 static void entryEmpty(boolean b){State.active.empty=b?1:0;}
 static void cacheBlocked(boolean b){State.active.cache=b?1:0;}
 static void grant(int v){State.active.grant=v;State.active.grantSeen++;}
 static void dequeued(){State.active.dequeue++;}
 static void first(Object o){if(o==null)State.active.firstNull++;else State.active.firstValid++;}
 static void nullRequeue(){State.active.nullRequeue++;}
 static void outsideDeferred(){State.active.outside++;}
 static void tryResult(boolean b){Row r=State.active;r.attempts++;if(b)r.yes++;else r.no++;}
 static void sameDeferred(){State.active.same++;}
 static void notSame(){State.active.notSame++;}
 static void changedRequeue(){State.active.changedRequeue++;}
 static void reenqueued(){State.active.reenqueue++;}
 static void unused(int v){State.active.unused=v;State.active.release++;}
 static void finish(boolean complete){
   Row r=State.active;State.active=null;if(r==null)return;
   try {
    long cpuEnd=cpu(),n=System.nanoTime();boolean valid=complete&&r.conserve();
    System.out.println("P121_STAGE777_PUBLISHER fixture="+(r.id==0?"R16FixtureA":"R16FixtureB")+" uuid="+(r.id==0?A:B)+" atMs="+r.at+" nano="+r.nano+" tick="+r.tick+" levelTick="+r.levelTick+" ownerThreadId="+Thread.currentThread().threadId()+" durationNs="+(n-r.nano)+" cpuNs="+(r.cpu<0||cpuEnd<r.cpu?-1:cpuEnd-r.cpu)+" complete="+complete+" conserved="+valid+" empty="+r.empty+" cache="+r.cache+" grant="+r.grant+" grantSeen="+r.grantSeen+" dequeue="+r.dequeue+" firstNull="+r.firstNull+" firstValid="+r.firstValid+" nullRequeue="+r.nullRequeue+" outside="+r.outside+" attempts="+r.attempts+" true="+r.yes+" false="+r.no+" same="+r.same+" notSame="+r.notSame+" changedRequeue="+r.changedRequeue+" reenqueue="+r.reenqueue+" unused="+r.unused+" release="+r.release);
    if(!valid)refuse();
   }catch(Exception|LinkageError failure){refuse();}
 }
}
