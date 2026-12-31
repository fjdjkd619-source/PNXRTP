package org.powernukkitx.terra.crosschunk.bounds;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
import java.util.*;
public final class SparseTargetMemoContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[]a){
  var m=new SparseTargetMemo();var owner=new Object();var other=new Object();m.owner(owner);
  var first=Collections.unmodifiableSet(new LinkedHashSet<>(List.of(new ChunkPos(-1,3),new ChunkPos(4,-9))));
  var second=Collections.unmodifiableSet(new LinkedHashSet<>(List.of(new ChunkPos(4,-9),new ChunkPos(-1,3))));
  must(!SparseTargetMemo.sameOrdered(first,second),"order mismatch detected");
  m.put(Long.MIN_VALUE,Integer.MIN_VALUE,Integer.MAX_VALUE,first);
  must(m.get(Long.MIN_VALUE,Integer.MIN_VALUE,Integer.MAX_VALUE)==first,"full signed key");
  must(m.get(Long.MAX_VALUE,Integer.MIN_VALUE,Integer.MAX_VALUE)==null&&m.get(Long.MIN_VALUE,Integer.MAX_VALUE,Integer.MIN_VALUE)==null,"seed and signed coords exact");
  long seed=9;int slot=SparseTargetMemo.index(seed,0,0),x=1;while(SparseTargetMemo.index(seed,x,0)!=slot)x++;
  m.put(seed,0,0,first);m.put(seed,x,0,second);
  must(m.get(seed,0,0)==null&&m.get(seed,x,0)==second,"collision never reused");
  m.owner(other);must(m.get(seed,x,0)==null,"owner switch");
  m.owner(owner);must(m.get(Long.MIN_VALUE,Integer.MIN_VALUE,Integer.MAX_VALUE)==null,"no prior owner reuse");
  System.out.println("P121_SPARSE_TARGET_MEMO_CONTRACT_PASS seed signed collision order owner bounded");
 }
}
