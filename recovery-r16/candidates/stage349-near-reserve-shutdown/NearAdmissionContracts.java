package org.powernukkitx.level.generator;
public final class NearAdmissionContracts {
 public static void main(String[]args){
  var b=new ScopedExplicitViewDemand.Book(16,5);
  for(int i=0;i<11;i++)if(!b.reserve(i,false))throw new AssertionError("far capacity");
  if(b.reserve(11,false))throw new AssertionError("far consumed near reserve");
  for(int i=11;i<16;i++)if(!b.reserve(i,true))throw new AssertionError("near capacity");
  if(b.reserve(16,true)||b.reserve(0,true))throw new AssertionError("duplicate/total cap");
  for(int i=0;i<7;i++)b.release(i);
  if(!b.reserve(17,false)||!b.reserve(18,false)||b.reserve(19,false))throw new AssertionError("far retry reserve");
  if(!ScopedExplicitViewDemand.isNear(Integer.MIN_VALUE,0,Integer.MIN_VALUE+2,0)||ScopedExplicitViewDemand.isNear(Integer.MIN_VALUE,0,Integer.MAX_VALUE,0))throw new AssertionError("signed geometry");
  System.out.println("P121_NEAR_ADMISSION_CONTRACT_PASS");
 }
}