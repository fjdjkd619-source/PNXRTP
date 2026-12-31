package org.powernukkitx.level.format;
import org.powernukkitx.block.BlockState;
import java.util.*;
/** Explicit local fixture observation only: track bounded already-installed
 * winning projection cells and log unexpected native writes until durable save.
 * Never changes a block, stage, queue, or acknowledgement. */
public final class ProjectionMutationProbe {
 public static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.projectionMutationTrace");
 private static final int MAX=65536,PER=8192;
 private static final IdentityHashMap<Chunk,Tracked> tracked=new IdentityHashMap<>();
 private static final ArrayDeque<Chunk> order=new ArrayDeque<>();
 private static int total;private static final java.util.concurrent.atomic.AtomicLong writes=new java.util.concurrent.atomic.AtomicLong();
 private record Tracked(Map<Integer,BlockState> cells,int low,int high){}
 private ProjectionMutationProbe(){}
 private static final java.util.concurrent.atomic.AtomicLong MERGES=new java.util.concurrent.atomic.AtomicLong();
 public static void traceMerge(org.powernukkitx.level.generator.object.BlockManager manager){
  if(!ENABLED||manager==null||MERGES.get()>=64)return;
  int[] count={0};
  manager.forEachBlock(b->{if(b.getChunkX()==17&&b.getChunkZ()==4&&b.getBlockState().getIdentifier().equals("minecraft:netherrack"))count[0]++;});
  if(count[0]==0||MERGES.incrementAndGet()>64)return;
  String caller=StackWalker.getInstance().walk(s->s.filter(f->!f.getClassName().equals(ProjectionMutationProbe.class.getName())).limit(14).map(f->f.getClassName()+"."+f.getMethodName()+":"+f.getLineNumber()).collect(java.util.stream.Collectors.joining(" <- ")));
  System.out.printf("P121_TARGET_NATIVE_MERGE chunk=17,4 netherrack=%d stack=%s%n",count[0],caller);
 }
 public static int key(int low,int x,int y,int z,int layer){return (((y-low)*256+(x&15)*16+(z&15))*2)+layer;}
 private static void drop(Chunk c){var old=tracked.remove(c);if(old!=null)total-=old.cells().size();order.removeIf(x->x==c);}
 public static void register(IChunk candidate,Map<Integer,BlockState> cells){
  if(!ENABLED||!(candidate instanceof Chunk c)||c.getX()!=17||c.getZ()!=4||cells.isEmpty()||cells.size()>PER)return;
  synchronized(tracked){drop(c);while(!order.isEmpty()&&(total+cells.size()>MAX||order.size()>=64))drop(order.getFirst());
   System.out.printf("P121_TARGET_MUTATION_TRACK chunk=17,4 count=%d%n",cells.size());tracked.put(c,new Tracked(Map.copyOf(cells),c.getDimensionData().getMinHeight(),c.getDimensionData().getMaxHeight()));order.addLast(c);total+=cells.size();}
 }
 public static void release(IChunk candidate){if(ENABLED&&candidate instanceof Chunk c)synchronized(tracked){drop(c);}}
 public static void write(Chunk c,int x,int y,int z,BlockState state,int layer){
  if(!ENABLED||c.getX()!=17||c.getZ()!=4||state==null||layer<0||layer>1||x<0||x>15||z<0||z>15)return;
  BlockState expected;synchronized(tracked){var t=tracked.get(c);if(t==null||y<t.low()||y>t.high())return;expected=t.cells().get(key(t.low(),x,y,z,layer));}
  if(expected==null||expected==state||expected.equals(state))return;
  long n=writes.incrementAndGet();if(n>128)return;
  String stack=StackWalker.getInstance().walk(s->s.filter(f->!f.getClassName().equals(ProjectionMutationProbe.class.getName())).limit(10).map(f->f.getClassName()+"."+f.getMethodName()+":"+f.getLineNumber()).collect(java.util.stream.Collectors.joining(" <- ")));
  System.out.printf("P121_PROJECTION_MUTATION n=%d chunk=%d,%d local=%d,%d,%d layer=%d expected=%s new=%s generation=%s pending=%s thread=%s stack=%s%n",n,c.getX(),c.getZ(),x,y,z,layer,expected.getIdentifier(),state.getIdentifier(),c.getGenerationState(),c.isGenerationPublicationPending(),Thread.currentThread().getName(),stack);
 }
}
