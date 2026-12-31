package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
public final class BatchDeltaContracts {
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 static byte[] loc(long seq,String semantic)throws Exception{return CompositeEpoch.encode(new CompositeEpoch.Locator(seq,0,22,"tail-"+"1".repeat(32)+".wal","2".repeat(64),semantic.repeat(64)));}
 public static void main(String[]a)throws Exception{
  var old=Map.of("same",loc(1,"3"));
  var next=new TreeMap<String,byte[]>();next.put("same",loc(10,"3"));next.put("new",loc(11,"4"));
  must(CompositeEpoch.reconcileRows(next,old)==1&&next.size()==1&&Arrays.equals(next.get("new"),loc(11,"4")),"earliest old duplicate retained, new locator exact");
  var conflict=new TreeMap<String,byte[]>();conflict.put("same",loc(12,"5"));
  try{CompositeEpoch.reconcileRows(conflict,old);throw new AssertionError("conflict accepted");}catch(java.io.IOException expected){}
  System.out.println("COMPOSITE_BATCH_DELTA_CONTRACT_PASS old duplicates earliest, mismatch rejected");
 }
}
