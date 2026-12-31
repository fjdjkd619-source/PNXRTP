package org.powernukkitx.level.generator;
public class ExplicitViewContracts{
 static void must(boolean ok){if(!ok)throw new AssertionError("explicit demand contract");}
 public static void main(String[]args){
  must(!ScopedExplicitViewDemand.grantView(4,0));must(!ScopedExplicitViewDemand.grantView(4,2));must(!ScopedExplicitViewDemand.grantView(4,4));
  must(!ScopedExplicitViewDemand.grantView(8,0)&&!ScopedExplicitViewDemand.grantView(8,6)&&!ScopedExplicitViewDemand.grantView(8,8));
  must(ScopedExplicitViewDemand.playerCeiling(11,4,4,6,4)==11&&ScopedExplicitViewDemand.playerCeiling(11,5,0,6,4)==4&&ScopedExplicitViewDemand.playerCeiling(8,7,0,6,4)==8&&ScopedExplicitViewDemand.playerCeiling(11,9,0,20,4)==11);
  must(ScopedExplicitViewDemand.grantView(11,8)&&!ScopedExplicitViewDemand.grantView(-1,0));
  var b=new ScopedExplicitViewDemand.Book(2);must(b.reserve(Long.MIN_VALUE));must(!b.reserve(Long.MIN_VALUE));must(b.reserve(0));must(!b.reserve(1));b.release(Long.MIN_VALUE);must(b.reserve(1)&&b.size()==2);b.release(0);b.release(1);must(b.size()==0);
  System.out.println("P121_EXPLICIT_VIEW_CONTRACT_PASS anchor retention only, projection/full unchanged, signed cap/dedupe/release");
 }
}
