package org.powernukkitx.terra;

import com.dfsek.terra.api.block.state.BlockState;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.bounds.OrigenBoundsCatalog;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Read-only feasibility of bounded foundations on the exact native detached terrain.
 * This is NOT a TerraScript execution, site reservation, world placement, or admission.
 * Reconstructs the exact geometry and existing clearance mask before probing
 * hypothetical repair cells not occupied by the authored geometry. No writes. */
public final class NativeAuthorFoundationFeasibility {
 record P(int x,int y,int z) implements Comparable<P>{
  public int compareTo(P p){int c=Integer.compare(x,p.x);if(c==0)c=Integer.compare(y,p.y);if(c==0)c=Integer.compare(z,p.z);return c;}
 }
 record XZ(int x,int z){}
 record Shape(Set<P> cells,SortedSet<P> bearing,SortedSet<P> points){}
 record Site(String root,String biome,long seed,int x,int y,int z){}
 static final Set<String> GEO=Set.of("stone","deepslate","dirt","coarse_dirt","grass_block","dirt_with_roots","moss_block","andesite","diorite","granite","tuff","calcite","clay","sandstone","red_sandstone","terracotta","mud","packed_mud","podzol","mycelium","cobblestone","blackstone","basalt","smooth_basalt","pale_moss_block","smooth_sandstone","white_terracotta","light_gray_terracotta","yellow_terracotta","orange_terracotta","red_terracotta","ice","packed_ice","blue_ice");
 static final Set<String> COVER=Set.of("sand","red_sand","gravel","snow","snow_block");
 static final int[][] N6={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
 static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
 static String material(BlockState b){
  String s=b.getAsString();int i=s.indexOf('[');if(i>=0)s=s.substring(0,i);
  must(s.startsWith("minecraft:"),"unknown Terra material "+s);return s.substring(10);
 }
 static boolean geo(BlockState b,String s){
  // Exact known PNX→Terra alias, not permission to accept other materials.
  return GEO.contains(s)||(s.equals("rooted_dirt")&&NativeTidalTerrain.id(b).equals("minecraft:dirt_with_roots"));
 }
 static boolean solid(BlockState b,String s){return geo(b,s)&&b.getBlockType().isSolid()&&!b.getBlockType().isWater();}
 static Shape shape(Path p)throws Exception{
  var map=new HashMap<P,String>();var feet=new HashMap<XZ,Integer>();var shell=new HashSet<P>();
  try(var r=new BufferedReader(new InputStreamReader(new GZIPInputStream(Files.newInputStream(p))))){
   for(String line;(line=r.readLine())!=null;){String[] a=line.split("\t",-1);must(a.length==4,"bad voxel row");P q=new P(Integer.parseInt(a[0]),Integer.parseInt(a[1]),Integer.parseInt(a[2]));String m=a[3];must(map.put(q,m)==null,"duplicate source voxel");if(!m.equals("minecraft:air")&&!m.equals("minecraft:water")&&q.y<=0)feet.merge(new XZ(q.x,q.z),q.y,Math::min);}
  }
  for(var e:map.entrySet())if(e.getValue().equals("minecraft:air"))for(int[] d:N6){P p2=new P(e.getKey().x+d[0],e.getKey().y+d[1],e.getKey().z+d[2]);if(!map.containsKey(p2))shell.add(p2);}
  var bearing=new TreeSet<P>();for(var e:feet.entrySet()){P p2=new P(e.getKey().x,e.getValue()-1,e.getKey().z);if(!map.containsKey(p2))bearing.add(p2);}
  var points=new TreeSet<>(map.keySet());points.addAll(shell);must(!bearing.isEmpty(),"no bearing");return new Shape(map.keySet(),bearing,points);
 }
 static BlockState base(NativeAuthorNaturalSitePanel.Terrain t,Site s,P p){return t.at(s.x+p.x,s.y+p.y,s.z+p.z);}
 public static void main(String[] args)throws Exception{
  must(args.length==5,"exact proof path, site TSV, expected catalog tree, depth1..12, fresh TSV");must(OrigenBoundsCatalog.PACK_SOURCE.equals("archive-sha256:"+args[2]),"catalog mismatch");
  int depth=Integer.parseInt(args[3]);must(depth>=1&&depth<=12,"depth");Map<String,List<Site>> sites=new TreeMap<>();
  var rows=Files.readAllLines(Path.of(args[1]));for(var row:rows.subList(1,rows.size())){var a=row.split("\t",-1);if(!a[7].equals("guard-refused-no-writes"))continue;sites.computeIfAbsent(a[0],x->new ArrayList<>()).add(new Site(a[0],a[1],Long.parseLong(a[2]),Integer.parseInt(a[3]),Integer.parseInt(a[4]),Integer.parseInt(a[5])));}
  Registries.BLOCK.init();Registries.BIOME.init();var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();must(packs.size()==1,"pack");var pack=packs.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);var provider=pack.getBiomeProvider();var air=platform.getWorldHandle().air();
  int accepted=0,probed=0;Set<String> viable=new TreeSet<>();
  try(var out=Files.newBufferedWriter(Path.of(args[4]),StandardOpenOption.CREATE_NEW)){
   out.write("root\tbiome\tseed\tx\ty\tz\tverdict\tbearingColumns\tadditionalCells\tmaxDepth\taliasReadCount\tfirstFailRaw\tfirstFailTerra\tfirstFailDX\tfirstFailDY\tfirstFailDZ\n");
   for(var e:sites.entrySet()){
    Shape sh=shape(Path.of(args[0]).resolve(e.getKey()+".tsv.gz"));
    NativeAuthorNaturalSitePanel.Terrain t=null;
    for(Site site:e.getValue()){
     probed++;if(t==null||t.seed!=site.seed)t=new NativeAuthorNaturalSitePanel.Terrain(site.seed,generator,provider,air);
     must(t.surface(site.x,site.z)==site.y&&provider.getBiome(site.x,site.y,site.z,site.seed).getID().equals(site.biome),"source site drift");
     String status="POTENTIAL_ONLY",raw="-",ter="-";P failed=new P(0,0,0);int extra=0,max=0,aliases=0;
     bearingLoop:for(P foot:sh.bearing){
      boolean grounded=false;int count=0;
      for(int d=0;d<=depth;d++){
       P p=new P(foot.x,foot.y-d,foot.z);
       if(site.y+p.y<NativeTidalTerrain.LOW||sh.cells.contains(p)||(d>0&&sh.points.contains(p))){status="FORBIDDEN_ENVELOPE";failed=p;break bearingLoop;}
       BlockState b=base(t,site,p);String m=material(b);
       if(solid(b,m)){if(m.equals("rooted_dirt"))aliases++;grounded=true;extra+=count;max=Math.max(max,count);break;}
       if(!(m.equals("air")||COVER.contains(m))||b.getBlockType().isWater()){status="UNSAFE_BEARING";failed=p;raw=NativeTidalTerrain.id(b);ter=m;break bearingLoop;}
       if(d==depth){status="DEPTH_EXHAUSTED";failed=p;raw=NativeTidalTerrain.id(b);ter=m;break bearingLoop;}
       count++;
      }
      must(grounded,"missing bounded bearing");
     }
     if(status.equals("POTENTIAL_ONLY"))for(P p:sh.points){
       BlockState b=base(t,site,p);String m=material(b);
       if(!(m.equals("air")||(p.y<5&&(geo(b,m)||COVER.contains(m))))){status="CLEARANCE_REFUSED";failed=p;raw=NativeTidalTerrain.id(b);ter=m;break;}
     }
     if(status.equals("POTENTIAL_ONLY")){accepted++;viable.add(site.root);}
     out.write(String.join("\t",site.root,site.biome,""+site.seed,""+site.x,""+site.y,""+site.z,status,""+sh.bearing.size(),""+extra,""+max,""+aliases,raw,ter,""+failed.x,""+failed.y,""+failed.z)+"\n");out.flush();
    }
   }
  }
  System.out.printf("FOUNDATION_FEASIBILITY_COMPLETE priorRefused=%d hypotheticalPass=%d distinctRoots=%d maxDepth=%d writes=0 no script/world/admission%n",probed,accepted,viable.size(),depth);
 }
}
