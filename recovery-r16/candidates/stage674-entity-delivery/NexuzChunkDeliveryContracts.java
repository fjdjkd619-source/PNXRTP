package org.powernukkitx;
public final class NexuzChunkDeliveryContracts {
 public static void main(String[] args){
  int n=0;
  for(boolean compatible:new boolean[]{false,true})for(boolean marked:new boolean[]{false,true})for(boolean requested:new boolean[]{false,true}){
    boolean want=compatible&&!(marked&&requested);
    if(NexuzChunkDeliveryPolicy.choose(compatible,marked,requested)!=want)throw new AssertionError("policy truth table");
    n++;
  }
  System.out.println("P121_STAGE674_POLICY_CONTRACT cases="+n+" unchangedOutsideMarkedFixture=true");
 }
}
