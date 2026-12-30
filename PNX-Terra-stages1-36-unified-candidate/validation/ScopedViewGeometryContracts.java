import java.lang.reflect.*;
import org.powernukkitx.level.PlayerChunkManager;
public final class ScopedViewGeometryContracts {
 public static void main(String[] args)throws Exception{
  var role=PlayerChunkManager.class.getDeclaredMethod("scopedViewCeiling",int.class,int.class,int.class,int.class);role.setAccessible(true);
  var physical=PlayerChunkManager.class.getDeclaredMethod("isInServerViewRadius",int.class,int.class,int.class);physical.setAccessible(true);
  var visible=PlayerChunkManager.class.getDeclaredMethod("isInChunkViewRadius",int.class,int.class,int.class);visible.setAccessible(true);
  long n=0,neighbors=0,partial=0,full=0;
  for(int v=2;v<=20;v++)for(int t=1;t<=12;t++){
   int r=Math.max(v,Math.max(4,t))+6;
   for(int x=-r;x<=r;x++)for(int z=-r;z<=r;z++){
    if(!(Boolean)physical.invoke(null,x,z,r))continue;
    int a=(Integer)role.invoke(null,x,z,v,t);n++;
    boolean expected=(Math.abs(x)<=t&&Math.abs(z)<=t)||(Math.abs(x)<=v&&Math.abs(z)<=v&&(Boolean)visible.invoke(null,x,z,v));
    if((a==11)!=expected)throw new AssertionError("incorrect full role "+x+","+z+"/"+v+","+t);
    if(a==11){full++;for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
     if(!(Boolean)physical.invoke(null,x+dx,z+dz,r)||(Integer)role.invoke(null,x+dx,z+dz,v,t)<8)throw new AssertionError("missing lighting halo");neighbors++;
    }}else if(a==4||a==8)partial++;else throw new AssertionError("unexpected ceiling");
    if((Integer)role.invoke(null,-x,-z,v,t)!=a)throw new AssertionError("sign asymmetry");
   }
  }
  if((Integer)role.invoke(null,99,99,3,13)!=11)throw new AssertionError("unsafe nonstandard tick fallback");
  System.out.printf("SCOPED_VIEW_GEOMETRY_CONTRACT_PASS cells=%d full=%d partial=%d neighborChecks=%d signedSymmetry=true%n",n,full,partial,neighbors);
 }
}
