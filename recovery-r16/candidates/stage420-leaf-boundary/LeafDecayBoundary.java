package org.powernukkitx.block;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.util.concurrent.atomic.AtomicLong;
/** Fixture candidate: defer only leaf update-bit writes into not-yet-published
 * durable targets; existing native scheduled source retry remains responsible
 * for eventual original leaf update, no write to the private target. */
final class LeafDecayBoundary {
 private static final AtomicLong DEFERRED=new AtomicLong();
 static boolean blocked(boolean complete,boolean pending,boolean scoped){return !scoped&&(!complete||pending);}
 static boolean defer(Level l,int x,int z){
  var p=l.getPhysicalChunkIfLoaded(x>>4,z>>4);
  return p instanceof Chunk c && blocked(c.isGenerationComplete(),c.isGenerationPublicationPending(),l.isScopedColdGenerationOwner(c));
 }
 static void witness(int x,int y,int z,int tx,int ty,int tz,String id){
  long n=DEFERRED.incrementAndGet();
  if(n<=32||(n&255)==0)System.out.printf("P121_LEAF_BOUNDARY_DEFER n=%d source=%d,%d,%d target=%d,%d,%d id=%s%n",n,x,y,z,tx,ty,tz,id);
 }
}
