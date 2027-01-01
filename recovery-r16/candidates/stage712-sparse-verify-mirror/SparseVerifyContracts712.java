package org.powernukkitx.terra.crosschunk.bounds;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;
public final class SparseVerifyContracts712 {
 static void require(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var m=new SparseVerifyMirror712();var other=new SparseVerifyMirror712();
  var a=Collections.unmodifiableSet(new TreeSet<>(List.of(new ChunkPos(-3,4),new ChunkPos(5,6))));
  var b=Collections.unmodifiableSet(new TreeSet<>(List.of(new ChunkPos(8,-9))));
  int checks=0;
  for(long seed:new long[]{Long.MIN_VALUE,-1,0,999,20261228,Long.MAX_VALUE})
   for(int x:new int[]{Integer.MIN_VALUE,-4096,-1,0,1,4096,Integer.MAX_VALUE})
    for(int z:new int[]{Integer.MIN_VALUE,-1,0,1,Integer.MAX_VALUE}){
      SparseVerifyMirror712.publish(a,m,seed,x,z);require(m.find(seed,x,z)==a);require(other.find(seed,x,z)==null);require(m.find(seed^1,x,z)==null);require(m.find(seed,x^1,z)==null);require(m.find(seed,x,z^1)==null);
      SparseVerifyMirror712.invalidate(m,seed,x,z);require(m.find(seed,x,z)==null);SparseVerifyMirror712.publish(b,m,seed,x,z);require(m.find(seed,x,z)==b);SparseVerifyMirror712.invalidate(m,seed,x,z);checks++;
    }
  int x=0,z=1;while(SparseVerifyMirror712.slot(999,x,z)!=SparseVerifyMirror712.slot(999,0,0))z++;
  SparseVerifyMirror712.publish(a,m,999,0,0);SparseVerifyMirror712.publish(b,m,999,x,z);require(m.find(999,0,0)==null&&m.find(999,x,z)==b);
  SparseVerifyMirror712.invalidate(m,999,0,0);require(m.find(999,x,z)==b);
  // Only writer simulates native monitor; concurrent reader sees absent or exact immutable value.
  try(var exec=Executors.newVirtualThreadPerTaskExecutor()){
   var r=exec.submit(()->{for(int i=0;i<100000;i++){var v=m.find(999,0,0);require(v==null||v==a);}return true;});
   for(int i=0;i<100000;i++){SparseVerifyMirror712.publish(a,m,999,0,0);SparseVerifyMirror712.invalidate(m,999,0,0);}
   require(r.get());
  }
  require(m.find(999,0,0)==null);
  SparseVerifyMirror712.publish(a,null,999,0,0);SparseVerifyMirror712.invalidate(null,999,0,0);
  require((SparseVerifyMirror712.create()!=null)==Boolean.getBoolean("pnxterra.stage712.verifyMirror"));
  System.out.println("P121_STAGE712_CONTRACTS_PASS cases="+checks+" collision=true concurrency=true exactInvalidation=true");
 }
}
