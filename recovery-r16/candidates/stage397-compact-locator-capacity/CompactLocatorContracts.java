package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;import java.io.*;import java.nio.*;
public final class CompactLocatorContracts {
 static void check(boolean b){if(!b)throw new AssertionError();}
 interface Checked{void run()throws Exception;}
 static void reject(Checked c)throws Exception{try{c.run();}catch(IOException good){return;}throw new AssertionError("invalid accepted");}
 public static void main(String[] a)throws Exception{
  var rand=new SplittableRandom(999);int old=0,small=0;
  for(int i=0;i<10000;i++){
   byte[] x=new byte[32],y=new byte[32];rand.nextBytes(x);rand.nextBytes(y);
   var l=new CompositeEpoch.Locator(i+1,rand.nextLong(1L<<40),22+rand.nextInt(300000), "tail-"+new UUID(rand.nextLong(),rand.nextLong()).toString().replace("-","")+".wal",HexFormat.of().formatHex(x), HexFormat.of().formatHex(y));
   byte[] v1=CompositeEpoch.encodeV1(l),v2=CompositeEpoch.encodeV2(l);old+=v1.length;small+=v2.length;
   check(CompositeEpoch.decode(v1).equals(l));var d=CompositeEpoch.decode(v2);
   check(d.file()==null&&d.sequence()==l.sequence()&&d.offset()==l.offset()&&d.bytes()==l.bytes()&&d.segmentSha().equals(l.segmentSha())&&d.semanticSha().equals(l.semanticSha()));
   check(Arrays.equals(CompositeEpoch.encodeV2(d),v2));reject(()->CompositeEpoch.decode(Arrays.copyOf(v2,91)));reject(()->CompositeEpoch.decode(Arrays.copyOf(v2,93)));
  }
  long cap=320L*1024*1024;CompositeEpoch.requireMountable(cap-1,1);reject(()->CompositeEpoch.requireMountable(cap,1));reject(()->CompositeEpoch.requireMountable(Long.MAX_VALUE,1));reject(()->CompositeEpoch.requireMountable(-1,0));
  check(small==920000&&small<old);System.out.printf("COMPACT_LOCATOR_CONTRACT_PASS exact=10000 original=%d compact=%d negativeCases=20003%n",old,small);
 }
}
