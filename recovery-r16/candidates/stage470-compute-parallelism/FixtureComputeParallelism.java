package org.powernukkitx.level.generator;
/** Isolated diagnostic: change only the compute pool parallelism under fixed 3 CPU affinity. */
public final class FixtureComputeParallelism {
 private FixtureComputeParallelism(){}
 public static int choose(int original){
  String raw=System.getProperty("pnxterra.fixture.computeOverride");
  if(raw==null)return original;
  int n=Integer.parseInt(raw);
  if(Runtime.getRuntime().availableProcessors()!=3||original!=2||(n!=2&&n!=3))
    throw new IllegalStateException("unexpected diagnostic processor/compute count "+Runtime.getRuntime().availableProcessors()+"/"+original+"/"+n);
  System.out.printf("P121_COMPUTE_PARALLELISM original=%d actual=%d processors=3%n",original,n);
  return n;
 }
}
