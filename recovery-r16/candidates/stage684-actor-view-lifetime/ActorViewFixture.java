package org.powernukkitx.terra.probe;
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.Method;
import org.powernukkitx.Player;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.*;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.math.Vector3;
/** Disposable loopback fixture ONLY. Does not ship in production overlay. */
public final class ActorViewFixture extends PluginBase {
 private Player p;private Entity actor;private Level level;private long a,b;private Chunk ca,cb;
 private long started;private boolean finished;
 private static void require(boolean good,String why){if(!good)throw new IllegalStateException(why);}
 private static boolean ready(Chunk c){return c!=null&&c.isGenerationComplete()&&c.isLightingReady()&&c.isAvailable()&&!c.isGenerationPublicationPending();}
 @Override public void onEnable(){
  try{
   Path root=Path.of(".").toRealPath(),mark=root.resolve(".pnxterra-local-protocol-fixture");
   require(Files.readString(mark).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n"),"not exact local fixture");
   require(Files.readString(root.resolve("pnx.yml")).contains("ip: 127.0.0.1"),"not loopback");
  }catch(Exception e){throw new IllegalStateException(e);}
  getServer().getScheduler().scheduleRepeatingTask(this,this::tick,2);
 }
 private Chunk get(long h){var c=level.getChunkIfLoaded(Level.getHashX(h),Level.getHashZ(h));return c instanceof Chunk q?q:null;}
 private boolean select(PlayerChunkManager m){
  int cx=p.getChunkX(),cz=p.getChunkZ();long center=Level.chunkHash(cx,cz);
  for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
   if(Math.abs(dx)+Math.abs(dz)!=1)continue;
   long candidate=Level.chunkHash(cx+dx,cz+dz);
   var one=get(candidate);var two=get(center);
   if(!ready(one)||!ready(two)||!m.isSentChunk(candidate)||!m.isSentChunk(center)||!m.isInServerViewChunk(candidate)||!m.isInRadiusChunk(candidate))continue;
   ChunkLoader[] loaders=level.getChunkLoaders(cx+dx,cz+dz);
   if(loaders.length!=1||loaders[0]!=p)continue;
   a=candidate;b=center;ca=one;cb=two;return true;
  }
  return false;
 }
 private void tick(){
  if(finished)return;
  try{
   if(actor==null){
    for(Player q:getServer().getOnlinePlayers().values())if(q.getName().equals("R16FixtureA")&&q.spawned&&q.locallyInitialized&&q.isAlive()){p=q;break;}
    if(p==null)return;
    level=p.getLevel();var m=p.getPlayerChunkManager();
    synchronized(m){
     if(!select(m))return;
     int x=(Level.getHashX(a)<<4)+8,z=(Level.getHashZ(a)<<4)+8;
     double y=Math.min(Math.max(ca.getHeightMap(8,8),cb.getHeightMap(8,8))+3,level.getDimensionData().getMaxHeight()-3);
     actor=Entity.createEntity("minecraft:cow",new Position(x,y,z,level));require(actor!=null&&actor.chunk==ca,"failed create actual actor");
     actor.setImmobile(true);actor.spawnTo(p);
     require(actor.getViewers().containsKey(p.getLoaderId()),"native add viewer missing");
     started=System.nanoTime();System.out.println("P121_STAGE684_FIXTURE_CREATED runtime="+actor.runtimeId()+" unique="+actor.uniqueIdLong()+" ax="+x+" az="+z+" bx="+((Level.getHashX(b)<<4)+8)+" bz="+((Level.getHashZ(b)<<4)+8));
    }
    return;
   }
   if(System.nanoTime()-started<2_000_000_000L)return;
   var just=Entity.class.getDeclaredField("justCreated");just.setAccessible(true);
   if(just.getBoolean(actor))return;
   var m=p.getPlayerChunkManager();
   synchronized(m){
    require(p.isConnected()&&p.isAlive()&&m.isSentChunk(a)&&m.isSentChunk(b)&&m.isInServerViewChunk(a),"fixture antecedent changed");
    require(actor.chunk==ca&&get(a)==ca&&get(b)==cb&&ready(ca)&&ready(cb),"fixture physical owner changed");
    require(level.getChunkLoaders(Level.getHashX(a),Level.getHashZ(a)).length==1&&level.getChunkLoaders(Level.getHashX(a),Level.getHashZ(a))[0]==p,"not sole native loader");
    double ax=(Level.getHashX(a)<<4)+8,az=(Level.getHashZ(a)<<4)+8,bx=(Level.getHashX(b)<<4)+8,bz=(Level.getHashZ(b)<<4)+8,y=actor.getY();
    require(actor.getViewers().containsKey(p.getLoaderId()),"native viewer lost before test");
    move(ax+.125,y,az,ca);
    System.out.println("P121_STAGE684_FIXTURE_PHASE phase=before viewer="+actor.getViewers().containsKey(p.getLoaderId()));
    // Model only the already-computed client-radius exclusion; invoke the exact native private
    // removeOutOfRadiusChunks, which does both unregister and sent-set removal under this monitor.
    require(m.getInRadiusChunks().remove(a),"radius exclusion did not remove actual target");
    try{
     Method remove=PlayerChunkManager.class.getDeclaredMethod("removeOutOfRadiusChunks");remove.setAccessible(true);remove.invoke(m);
     boolean retained=m.isInServerViewChunk(a)&&level.isChunkInUse(a)&&get(a)==ca;
     boolean noLoader=Arrays.stream(level.getChunkLoaders(Level.getHashX(a),Level.getHashZ(a))).noneMatch(l->l==p);
     require(!m.isSentChunk(a)&&m.isSentChunk(b)&&retained&&noLoader,"native detach antecedents absent");
     require(level.getEntity(actor.runtimeId())==actor&&actor.isAlive(),"actor simulation removed");
     System.out.println("P121_STAGE684_FIXTURE_PHASE phase=removed sentA=false sentB=true retained=true noLoader=true alive=true viewer="+actor.getViewers().containsKey(p.getLoaderId()));
     move(ax+.375,y,az,ca);
     System.out.println("P121_STAGE684_FIXTURE_PHASE phase=withinLost viewer="+actor.getViewers().containsKey(p.getLoaderId()));
     move(bx+.5,y,bz,cb);
     require(actor.getViewers().containsKey(p.getLoaderId()),"native viewer not restored in sent neighbor");
     System.out.println("P121_STAGE684_FIXTURE_PHASE phase=enterSent viewer=true");
     move(ax+.625,y,az,ca);
     require(!actor.getViewers().containsKey(p.getLoaderId()),"native checkChunks failed to drop viewer on unsent crossover");
     require(actor.isAlive()&&level.getEntity(actor.runtimeId())==actor,"actor removal was not client-only");
     System.out.println("P121_STAGE684_FIXTURE_PHASE phase=enterUnsent viewer=false alive=true");
    }finally{
     // Reconstitute only fixture-manipulated radius; no fake used state. Native queue requests resend.
     m.getInRadiusChunks().add(a);m.addSendChunk(Level.getHashX(a),Level.getHashZ(a));
    }
   }
   finished=true;
   Files.writeString(Path.of(".stage684-fixture-done"),"native actor view scenario complete\n");
   System.out.println("P121_STAGE684_FIXTURE_DONE");
  }catch(Exception e){
   finished=true;System.out.println("P121_STAGE684_FIXTURE_FAILURE "+e.getClass().getName()+": "+e.getMessage());e.printStackTrace();
  }
 }
 private void move(double x,double y,double z,Chunk expected){
  require(actor.setPosition(new Vector3(x,y,z))&&actor.chunk==expected,"native move owner failed");
  // Exercise native actual movement broadcast with a known destination, no direct packet spoof.
  level.addEntityMovement(actor,x,y,z,actor.getYaw(),actor.getPitch(),actor.getYaw());
 }
}
