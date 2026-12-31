package org.powernukkitx.terra.crosschunk.bounds;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import java.lang.ref.WeakReference;
import java.util.*;
/** A single bounded thread-local read cache, owner identity and full seed and signed chunk coordinates.
 * Entries are immutable native proof sets. No alternate proof, generation, or mutation. */
final class SparseTargetMemo {
 static final int CAP=32;
 private WeakReference<Object> owner=new WeakReference<>(null);
 private final long[] seeds=new long[CAP];
 private final int[] xs=new int[CAP],zs=new int[CAP];
 @SuppressWarnings("unchecked") private final Set<ChunkPos>[] values=(Set<ChunkPos>[])new Set<?>[CAP];
 long hits,shadowMatches;
 void owner(Object next){if(owner.get()!=next){Arrays.fill(values,null);owner=new WeakReference<>(next);hits=shadowMatches=0;}}
 static int index(long seed,int x,int z){
  long v=seed^((long)x*0x9e3779b97f4a7c15L)^((long)z*0xbf58476d1ce4e5b9L);v=(v^(v>>>30))*0xbf58476d1ce4e5b9L;v=(v^(v>>>27))*0x94d049bb133111ebL;return (int)(v^(v>>>31))&(CAP-1);
 }
 Set<ChunkPos> get(long seed,int x,int z){int i=index(seed,x,z);return values[i]!=null&&seeds[i]==seed&&xs[i]==x&&zs[i]==z?values[i]:null;}
 void put(long seed,int x,int z,Set<ChunkPos> value){int i=index(seed,x,z);seeds[i]=seed;xs[i]=x;zs[i]=z;values[i]=Objects.requireNonNull(value);}
 static boolean sameOrdered(Set<ChunkPos> a,Set<ChunkPos> b){if(a.size()!=b.size())return false;var x=a.iterator();var y=b.iterator();while(x.hasNext())if(!x.next().equals(y.next()))return false;return true;}
}
