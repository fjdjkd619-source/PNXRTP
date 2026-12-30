package org.powernukkitx.terra.crosschunk.finalize;
public final class ProductionProjectionGateContracts {
 public static void main(String[] args) {
  int n=0;
  for(boolean bound:new boolean[]{false,true})for(boolean diagnostic:new boolean[]{false,true})for(boolean isolated:new boolean[]{false,true}) {
   try {
    boolean v=PnxChunkHandle.requiresDurableProjectionReadback(bound,diagnostic,isolated);
    if(diagnostic&&!isolated||v!=(bound||diagnostic))throw new AssertionError("incorrect gate");
   } catch(IllegalStateException refused) {if(!diagnostic||isolated)throw refused;}
   n++;
  }
  System.out.println("PRODUCTION_DURABLE_PROJECTION_GATE_PASS cases="+n+" no diagnostic flag required on exact bound immutable; legacy unchanged; diagnostic isolation mandatory");
 }
}
