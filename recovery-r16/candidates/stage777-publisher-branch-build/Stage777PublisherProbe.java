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
 static final String ADAPTER="6d4fd312a0982e4abeb0408814c5301f65b3c7fcaac2d81ac182582d60abcce0";
 static final String METRICS="d3f1652ae33afd14b91f96b93480fdfe3c07552186480684e4b6fe4729424521";
 static final String METRICS_CLASS="761289d76898985128b2c4caf19d1de3a0d1747f05f6b751098bcc0129c33b21";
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
 static boolean marker(Path p,String s)throws Exception{return regular(p)&&Files.size(p)==s.getBytes(StandardCharsets.UTF_8).length&&Files.readString(p).equals(s);}
 static String digest(InputStream s)throws Exception{
    if(s==null)return "";var d=MessageDigest.getInstance("SHA-256");byte[] b=new byte[32768];for(int n;(n=s.read(b))!=-1;)d.update(b,0,n);return HexFormat.of().formatHex(d.digest());
 }
 static boolean hash(Path p,String expected)throws Exception{if(!regular(p))return false;try(var in=Files.newInputStream(p)){return expected.equals(digest(in));}}
 static boolean classHash(Class<?> c,String expected)throws Exception{try(var in=c.getResourceAsStream(c.getSimpleName()+".class")){return expected.equals(digest(in));}}
 static Path image(Class<?> c)throws Exception{return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();}
 static String expectedEngine(){return System.getProperty("pnxterra.stage777.engineSHA","");}
 static boolean token(String s){return s.matches("[0-9a-f]{64}");}
 static String stageMarker(Path root){return "PNXRTP-STAGE777-PUBLISHER-v1\n"+root+"\n"+CORE+"\n"+PCM+"\n"+expectedEngine()+"\n"+ADAPTER+"\n"+METRICS+"\n";}
 static boolean validLayout(Path root,Path source)throws Exception{
    if(!root.isAbsolute()||!root.equals(root.toRealPath())||root.getParent()==null||!root.getParent().getFileName().toString().equals("build777")||
      !java.util.Set.of("paired-off","paired-on").contains(root.getFileName().toString()))return false;
    Path engine=root.resolve("engine"),frozen=root.resolve("powernukkitx.jar"),actual=engine.resolve("powernukkitx.jar"),plugins=root.resolve("plugins");
    if(Files.isSymbolicLink(engine)||Files.isSymbolicLink(plugins)||!Files.isDirectory(engine,LinkOption.NOFOLLOW_LINKS)||!Files.isDirectory(plugins,LinkOption.NOFOLLOW_LINKS)||
       !regular(frozen)||!regular(actual)||!source.equals(actual)||!actual.equals(actual.toRealPath())||Files.isSameFile(frozen,actual)||!token(expectedEngine()))return false;
    String mark=stageMarker(root);
    return marker(root.resolve(".pnxterra-stage777-publisher"),mark)&&marker(root.resolve(".pnxterra-nexuz-bench"),"PNXRTP-NEXUZ-BENCH-v1\n")&&
       marker(root.resolve(".pnxterra-stage695-cloud-test"),"PNXRTP-STAGE695-CLOUD-TEST-v1\n"+root+"\n")&&
       !Files.exists(root.resolve("start.sh"),LinkOption.NOFOLLOW_LINKS)&&!Files.exists(root.resolve("NEXUZ-root-start.sh"),LinkOption.NOFOLLOW_LINKS)&&
       hash(frozen,CORE)&&hash(actual,expectedEngine())&&hash(plugins.resolve("PNX-Terra-1.0.0.jar"),ADAPTER)&&hash(plugins.resolve("NetworkReadinessProbe.jar"),METRICS);
 }
 static boolean eligible(Player p,UUID u){return p!=null&&u.equals(p.getUniqueId())&&p.isConnected()&&p.spawned&&p.isAlive()&&p.isSurvival()&&!p.getAdventureSettings().get(AdventureSettings.Type.FLYING);}
 static boolean owner(Server s,Level l){return s.isPrimaryThread()&&!s.isLevelThreadMode()&&!s.getSettings().levelSettings().levelThread()&&l!=null&&!l.isClosing()&&!l.isTickedByAnotherThread();}
 static long cpu(){var m=ManagementFactory.getThreadMXBean();return m.isCurrentThreadCpuTimeSupported()&&m.isThreadCpuTimeEnabled()?m.getCurrentThreadCpuTime():-1;}
 static void refuse(){State.refused=true;State.active=null;}
 /** Called only by a separately proven existing POSTWORLD metrics setup before motion.
  * The build-only candidate does not wire this callback and intentionally cannot arm itself. */
 public static boolean prepare(Server s){
    if(!ENABLED||s==null)return false;
    try {
      if(State.refused||State.armed||!s.isPrimaryThread())return false;
      if(!State.layoutChecked){
        Path root=Path.of(".").toAbsolutePath().normalize(),source=image(PlayerChunkManager.class);
        ClassLoader loader=PlayerChunkManager.class.getClassLoader();
        if(loader!=Stage777PublisherProbe.class.getClassLoader()||loader!=Level.class.getClassLoader()||loader!=Server.class.getClassLoader()||
         !source.equals(image(Stage777PublisherProbe.class))||!source.equals(image(Level.class))||!source.equals(image(Server.class))||
         !validLayout(root,source)||!classHash(PlayerChunkManager.class,PCM)||!classHash(Level.class,LEVEL)){refuse();return false;}
        var plugin=s.getPluginManager().getPlugin("R16NetworkReadinessProbe");
        if(plugin==null||!plugin.getClass().getName().equals("org.powernukkitx.terra.probe.R16NetworkReadinessProbe")||
         !image(plugin.getClass()).equals(root.resolve("plugins/NetworkReadinessProbe.jar"))||!classHash(plugin.getClass(),METRICS_CLASS)){refuse();return false;}
        State.root=root;State.markerText=stageMarker(root);State.layoutChecked=true;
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
