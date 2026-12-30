package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;

/** Fixed, bounded local native search around previous observations. Does not
 * force a biome, alter climate/distribution, or infer absence from a miss. */
public final class CurrentBiomeNearbySearch {
 record Point(int x,int y,int z){}
 public static void main(String[] args)throws Exception{
  if(args.length!=2)throw new IllegalArgumentException("60 named location TSV, new output TSV");
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.size()!=61||!lines.getFirst().equals("biome\tcategory\tseed\tx\ty\tz"))throw new IllegalArgumentException("wrong witness input");
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();if(packs.size()!=1)throw new AssertionError("not unique pack");
  var pack=packs.iterator().next();if(pack.getStages().size()!=13||platform.dependencyReach(pack)!=256)throw new AssertionError("incorrect pack");
  var provider=pack.getBiomeProvider();Set<String> names=new HashSet<>();int missed=0,found=0;
  try(var out=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
   out.write("biome\tcategory\tseed\tx\ty\tz\tqueries\tobserved\n");
   for(var line:lines.subList(1,lines.size())){
    String[] s=line.split("\t");if(s.length!=6||!names.add(s[0]))throw new IllegalArgumentException("wrong target row");
    long seed=Long.parseLong(s[2]);int x=Integer.parseInt(s[3]),y=Integer.parseInt(s[4]),z=Integer.parseInt(s[5]);
    if(provider.getBiome(x,y,z,seed).getID().equals(s[0]))continue;
    missed++;Set<Point> seen=new HashSet<>();int queries=0;Point hit=null;
    int[][] directions={{0,1},{1,0},{0,-1},{-1,0},{1,1},{1,-1},{-1,1},{-1,-1},{2,1},{2,-1},{-2,1},{-2,-1},{1,2},{1,-2},{-1,2},{-1,-2}};
    outer: for(int d:new int[]{0,12,32,64,100,150,240,350,500,750,1024,1600})
     for(int[] dir:directions)for(int py:new int[]{y,Math.max(-64,y-16),Math.min(319,y+16),96}){
      Point p=new Point(x+d*dir[0],py,z+d*dir[1]);if(!seen.add(p))continue;queries++;
      if(provider.getBiome(p.x,p.y,p.z,seed).getID().equals(s[0])){hit=p;break outer;}
     }
    if(hit!=null){found++;out.write(String.join("\t",s[0],s[1],s[2],""+hit.x,""+hit.y,""+hit.z,""+queries,"true")+"\n");}
    else out.write(String.join("\t",s[0],s[1],s[2],s[3],s[4],s[5],""+queries,"false")+"\n");
    out.flush();
   }
  }
  System.out.println("CURRENT_NATIVE_NEARBY movedOldWitnesses="+missed+" recovered="+found+"; finite local scan, no absence proof");
 }
}
