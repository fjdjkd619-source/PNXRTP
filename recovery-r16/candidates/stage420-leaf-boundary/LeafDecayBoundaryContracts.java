package org.powernukkitx.block;
public final class LeafDecayBoundaryContracts {
 public static void main(String[] a){
  int n=0;
  for(boolean complete:new boolean[]{false,true})for(boolean pending:new boolean[]{false,true})for(boolean scoped:new boolean[]{false,true}){
   boolean expected=!scoped&&(!complete||pending);
   if(LeafDecayBoundary.blocked(complete,pending,scoped)!=expected)throw new AssertionError("fence");
   n++;
  }
  System.out.println("P121_LEAF_BOUNDARY_POLICY_PASS "+n);
 }
}
