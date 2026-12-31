package org.powernukkitx.block;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import java.util.concurrent.atomic.AtomicLong;
/** Fixture candidate: defer only leaf update-bit writes into not-yet-published
 * durable targets; existing native scheduled source retry remains responsible
 * for eventual original leaf update, no write to the private target. */
final class LeafDecayBoundary {
 private static final AtomicLong DEFERRED=new AtomicLong(),APPLIED=new AtomicLong();
 private record Position(Level world,int x,int y,int z){}
 private record Pair(Position source,Position target){}
 private static final java.util.LinkedHashSet<Pair> pending=new java.util.LinkedHashSet<>();
 private static final int LIMIT=4096;
 private static Pair pair(Level l,int x,int y,int z,int tx,int ty,int tz){return new Pair(new Position(l,x,y,z),new Position(l,tx,ty,tz));}
 static void scheduled(Level l,int x,int y,int z){
  if(Boolean.getBoolean("pnxterra.fixture.leafBoundaryTrace"))System.out.printf("P121_LEAF_BOUNDARY_RETRY_QUEUED source=%d,%d,%d%n",x,y,z);
 }
 static void applied(Level l,int x,int y,int z,int tx,int ty,int tz,int type,BlockLeaves leaf){
  if(!Boolean.getBoolean("pnxterra.fixture.leafBoundaryTrace"))return;
  boolean seen;synchronized(pending){seen=pending.remove(pair(l,x,y,z,tx,ty,tz));}
  if(seen){
   long n=APPLIED.incrementAndGet();
   var actual=l.getBlock(tx,ty,tz,0,false);
   boolean set=actual instanceof BlockLeaves q&&q.isCheckDecay()&&q.isPersistent()==leaf.isPersistent();
   if(n<=128)System.out.printf("P121_LEAF_BOUNDARY_AFTER_PUBLIC n=%d source=%d,%d,%d target=%d,%d,%d type=%d exactUpdateBit=%s held=%s%n",n,x,y,z,tx,ty,tz,type,set,defer(l,tx,tz));
  }
 }
 static boolean blocked(boolean complete,boolean pending,boolean scoped){return !scoped&&(!complete||pending);}
 static boolean defer(Level l,int x,int z){
  var p=l.getPhysicalChunkIfLoaded(x>>4,z>>4);
  return p instanceof Chunk c && blocked(c.isGenerationComplete(),c.isGenerationPublicationPending(),l.isScopedColdGenerationOwner(c));
 }
 static void witness(Level l,int x,int y,int z,int tx,int ty,int tz,String id){
  if(Boolean.getBoolean("pnxterra.fixture.leafBoundaryTrace"))synchronized(pending){if(pending.size()>=LIMIT)pending.remove(pending.iterator().next());pending.add(pair(l,x,y,z,tx,ty,tz));}
  long n=DEFERRED.incrementAndGet();
  if(n<=32||(n&255)==0)System.out.printf("P121_LEAF_BOUNDARY_DEFER n=%d source=%d,%d,%d target=%d,%d,%d id=%s%n",n,x,y,z,tx,ty,tz,id);
 }
}
