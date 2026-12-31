package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;import java.io.*;
final class AggregateAdmissionContracts{
 public static void main(String[] args)throws Exception{
  Random r=new Random(446);long checked=0;
  for(int trial=0;trial<10000;trial++){
   int n=1+r.nextInt(64);long sum=0,oldPeak=0;
   var plan=new JournalShardedIndex.AdmissionPeak(0,0);
   for(int i=0;i<n;i++){
    long old=r.nextInt(1<<24),next=r.nextInt(1<<24);
    sum+=Math.max(0,next-old);oldPeak=Math.max(oldPeak,sum+next);
    plan=plan.add(old,next);checked++;
   }
   if(plan.growth()!=sum||plan.peak()!=oldPeak||plan.growth()+plan.transientExtra()!=oldPeak||plan.transientExtra()<0)throw new AssertionError("aggregate peak differs");
  }
  try{new JournalShardedIndex.AdmissionPeak(Long.MAX_VALUE,Long.MAX_VALUE).add(0,1);throw new AssertionError("overflow admitted");}catch(IOException expected){}
  System.out.printf("P121_AGG_PREFLIGHT_CONTRACTS exact=%d sequences=10000 overflow=true%n",checked);
 }
}
