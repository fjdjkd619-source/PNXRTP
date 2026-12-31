package org.powernukkitx;
final class SafeInitialCohortContracts{
 public static void main(String[] args){
  if(!SafeInitialCohort.fullFive(-8,17,(x,z)->true))throw new AssertionError("full");
  int n=0;
  for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++){
   int aa=a,bb=b;
   if(SafeInitialCohort.fullFive(-8,17,(x,z)->x!=-8+aa||z!=17+bb))throw new AssertionError("hole");
   n++;
  }
  if(SafeInitialCohort.fullFive(Integer.MAX_VALUE,0,(x,z)->true)||SafeInitialCohort.fullFive(0,Integer.MIN_VALUE,(x,z)->true))throw new AssertionError("overflow");
  System.out.printf("P121_SAFE_COHORT_CONTRACTS exact=%d geometry=true all_holes_rejected=true%n",n+3);
 }
}
