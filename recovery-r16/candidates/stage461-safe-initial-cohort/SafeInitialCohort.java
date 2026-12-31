package org.powernukkitx;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.nio.file.*;
import java.util.function.BiPredicate;
/** Alternative only for the disposable local native protocol fixture: prove
 * a contiguous 5x5 cohort of accepted full-chunk packets whose native chunks
 * are still COMPLETE, lighting ready, available and not pending publication.
 * Keep original configured sent-count path unchanged. No generation, lighting,
 * ACK, resource-pack handshake or safe spawn bypass. */
public final class SafeInitialCohort {
 private static final boolean ENABLED=enabled();
 private static boolean enabled(){
  if(!Boolean.getBoolean("pnx.fixture.safeInitialCohort"))return false;
  try{Path root=Path.of(".").toRealPath(),m=root.resolve(".pnxterra-local-protocol-fixture");
   return Files.isRegularFile(m,LinkOption.NOFOLLOW_LINKS)&&Files.size(m)<4096&&Files.readString(m).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n");
  }catch(Exception denied){return false;}
 }
 static boolean fullFive(int cx,int cz,BiPredicate<Integer,Integer> ready){
  if(cx<Integer.MIN_VALUE+2||cx>Integer.MAX_VALUE-2||cz<Integer.MIN_VALUE+2||cz>Integer.MAX_VALUE-2)return false;
  for(int dx=-2;dx<=2;dx++)for(int dz=-2;dz<=2;dz++)if(!ready.test(cx+dx,cz+dz))return false;
  return true;
 }
 public static boolean ready(Player p){
  if(!ENABLED||!p.loggedIn||p.spawned||!p.initialRespawnReady||p.chunkLoadCount<25||p.spawnThreshold<=25||p.initialRespawnPosition==null)return false;
  Level level=p.getLevel();if(level==null||level.isClosing()||p.initialRespawnPosition.getLevel()!=level||!p.isInitialRespawnAreaReady())return false;
  int x=p.getChunkX(),z=p.getChunkZ();
  if(x!=p.initialRespawnPosition.getChunkX()||z!=p.initialRespawnPosition.getChunkZ())return false;
  // Only full LevelChunk mode in this fixture; do not change subchunk request
  // clients' normal handshake before independent client/device verification.
  if(p.getClientChainData()!=null&&p.getClientChainData().isCompatibleWithClientSideChunkGen())return false;
  var manager=p.getPlayerChunkManager();
  synchronized(manager){if(!fullFive(x,z,(a,b)->manager.isSentChunk(Level.chunkHash(a,b))))return false;}
  if(!fullFive(x,z,(a,b)->{
   var c=level.getChunkIfLoaded(a,b);
   return c instanceof Chunk concrete&&!concrete.isDiscarded()&&concrete.isAvailable()&&concrete.isGenerationComplete()&&concrete.isLightingReady()&&!concrete.isGenerationPublicationPending();
  }))return false;
  // Recheck center identity before allowing the native initial spawn sequence.
  if(p.getLevel()!=level||p.getChunkX()!=x||p.getChunkZ()!=z||p.spawned)return false;
  System.out.printf("P121_SAFE_COHORT_READY center=%d,%d accepted=%d originalThreshold=%d%n",x,z,p.chunkLoadCount,p.spawnThreshold);
  return true;
 }
}
