import java.util.*;
import org.powernukkitx.terra.admin.SpawnWarmupPlan;
public final class SpawnWarmupPlanContracts {
 public static void main(String[] args){
  long total=0;
  for(int r=1;r<=6;r++)for(int x:new int[]{-300,0,234})for(int z:new int[]{-400,0,99}){
   var p=SpawnWarmupPlan.targets(x,z,r);if(p.size()!=(2*r+1)*(2*r+1)||new HashSet<>(p).size()!=p.size()||p.getFirst().x()!=x||p.getFirst().z()!=z)throw new AssertionError();
   long prior=-1;for(var q:p){long dx=(long)q.x()-x,dz=(long)q.z()-z,d=dx*dx+dz*dz;if(Math.abs(dx)>r||Math.abs(dz)>r||d<prior)throw new AssertionError();prior=d;total++;}
  }
  for(int r:new int[]{0,7,100})try{SpawnWarmupPlan.targets(0,0,r);throw new AssertionError();}catch(IllegalArgumentException expected){}
  try{SpawnWarmupPlan.targets(Integer.MAX_VALUE,0,1);throw new AssertionError();}catch(ArithmeticException expected){}
  System.out.println("SPAWN_WARMUP_PLAN_CONTRACT_PASS targets="+total+" radii1..6 signed origins, deterministic order, bounds and overflow");
 }
}
