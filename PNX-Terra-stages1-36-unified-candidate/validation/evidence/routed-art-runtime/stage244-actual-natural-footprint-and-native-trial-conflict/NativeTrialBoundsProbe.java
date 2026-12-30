package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.generator.populator.normal.TrialChambersPopulator;
import org.powernukkitx.level.generator.object.structures.utils.BoundingBox;
import org.powernukkitx.level.generator.object.structures.utils.StructureBoundsCache;
import org.powernukkitx.level.generator.object.structures.jigsaw.trialchambers.TrialChambersStructure;
import org.powernukkitx.level.Level;
import org.powernukkitx.utils.random.Xoroshiro128;
import java.util.*;
public final class NativeTrialBoundsProbe extends PluginBase {
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static boolean covers(BoundingBox b,int x,int y,int z){return b.x0<=x&&x<=b.x1&&b.y0<=y&&y<=b.y1&&b.z0<=z&&z<=b.z1;}
 static String signature(List<BoundingBox> bs){return bs.stream().map(b->b.x0+","+b.y0+","+b.z0+","+b.x1+","+b.y1+","+b.z1).sorted().toList().toString();}
 @Override public void onEnable(){
  try{
   var level=getServer().getDefaultLevel();must(level!=null&&level.getSeed()==20261228L,"exact test seed");
   int x=-472,y=-28,z=3571,cx=x>>4,cz=z>>4;
   must(level.getChunkIfLoaded(cx,cz)==null,"detached target must not be loaded");
   var a=TrialChambersPopulator.protectedPieceBounds(level,level.getGenerator(),cx,cz);
   must(a.stream().anyMatch(b->covers(b,x,y,z)),"actual conflict coordinate is in native trial piece");
   var ref=new ArrayList<BoundingBox>();
   var meth=TrialChambersPopulator.class.getDeclaredMethod("createPieceBounds",Level.class,int.class,int.class);meth.setAccessible(true);
   int origins=0;
   for(int ox=cx-8;ox<=cx+8;ox++)for(int oz=cz-8;oz<=cz+8;oz++){
    if(!TrialChambersPopulator.PLACEMENT.canGenerate(level.getSeed(),new Xoroshiro128(level.getSeed()),ox,oz,0))continue;
    origins++;@SuppressWarnings("unchecked") var nativePieces=(List<BoundingBox>)meth.invoke(null,level,ox,oz);
    for(var box:nativePieces)if(box.x0<=(cx<<4)+15&&box.x1>=(cx<<4)&&box.z0<=(cz<<4)+15&&box.z1>=(cz<<4))ref.add(box);
    System.out.println("NATIVE_TRIAL_ORIGIN "+ox+","+oz+" pieceCount="+nativePieces.size());
   }
   must(origins>0&&signature(a).equals(signature(ref)),"query must equal independent actual native piece planner");
   var negative=TrialChambersPopulator.protectedPieceBounds(level,level.getGenerator(),cx+1,cz+1);
   var again=TrialChambersPopulator.protectedPieceBounds(level,level.getGenerator(),cx,cz);
   must(signature(a).equals(signature(again))&&a.stream().noneMatch(b->covers(b,x,250,z)),"deterministic and height-negative");
   must(level.getChunkIfLoaded(cx,cz)==null,"read-only query force loaded target");
   System.out.println("NATIVE_TRIAL_PROTECTION_WITNESS_PASS seed="+level.getSeed()+" cell="+x+","+y+","+z+" nativePieces="+a.size()+" hit="+a.stream().filter(b->covers(b,x,y,z)).count()+" neighborPieces="+negative.size()+" identicalNativePlan=true detached=true");
  }catch(Throwable failure){failure.printStackTrace();throw new IllegalStateException("Native trial protection witness failed",failure);}
 }
}
