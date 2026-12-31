package org.powernukkitx.level.generator;
import java.util.*;
public final class VisibleForwardContracts {
 static long key(int x,int z){return ((long)x<<32)|(z&0xffffffffL);}
 static void must(boolean b,String m){if(!b)throw new AssertionError(m);}
 public static void main(String[]args){
  var m=new ScopedExplicitViewDemand.Motion(0,0,1,1,1,0);
  var old=ScopedExplicitViewDemand.forwardKeys(0,0,m,k->true);
  var newer=ScopedExplicitViewDemand.forwardKeys(0,0,m,6,k->ScopedExplicitViewDemand.withinVisible(0,0,k,6));
  must(old.size()==9&&newer.size()==15&&newer.containsAll(old),"bounded extension and old shape preserved");
  var shortView=ScopedExplicitViewDemand.forwardKeys(0,0,m,6,k->ScopedExplicitViewDemand.withinVisible(0,0,k,4));
  must(shortView.equals(old),"does not generate outside visible view distance");
  must(!ScopedExplicitViewDemand.withinVisible(0,0,key(7,0),6),"outside actual bounded view");
  must(ScopedExplicitViewDemand.forwardKeys(Integer.MAX_VALUE-1,0,m,6,k->true).isEmpty(),"signed overflow rejected");
  var diagonal=new ScopedExplicitViewDemand.Motion(0,0,1,1,1,1);
  var clipped=ScopedExplicitViewDemand.forwardKeys(0,0,diagonal,6,k->ScopedExplicitViewDemand.withinVisible(0,0,k,6));
  for(long k:clipped)must(ScopedExplicitViewDemand.withinVisible(0,0,k,6),"diagonal visible bound");
  must(ScopedExplicitViewDemand.forwardKeys(0,0,new ScopedExplicitViewDemand.Motion(0,0,1,1,0,0),6,k->true).isEmpty(),"no synthetic heading");
  System.out.println("P121_VISIBLE_FORWARD_CONTRACT_PASS old=9 extended=15 signed=true visibility=true");
 }
}
