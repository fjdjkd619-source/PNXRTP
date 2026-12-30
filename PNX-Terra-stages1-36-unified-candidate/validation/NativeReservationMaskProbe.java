package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.object.structures.utils.*;
import org.powernukkitx.level.generator.populator.normal.*;
import java.util.*;
public final class NativeReservationMaskProbe extends PluginBase {
 record Typed(String type,BoundingBox bound){}
 static void must(boolean v,String m){if(!v)throw new IllegalStateException(m);}
 static void add(List<Typed> ref,String type,List<BoundingBox> bs){for(var b:bs)ref.add(new Typed(type,b));}
 static List<Typed> exact(Level l,int x,int z){var r=new ArrayList<Typed>();var g=l.getGenerator();add(r,"minecraft:trial_chambers",TrialChambersPopulator.protectedPieceBounds(l,g,x,z));add(r,"minecraft:ancient_city",AncientCityPopulator.protectedPieceBounds(l,g,x,z));add(r,"minecraft:mineshaft",MineshaftPopulator.protectedPieceBounds(l,g,x,z));add(r,"minecraft:stronghold",StrongholdPopulator.protectedPieceBounds(l,g,x,z));add(r,"minecraft:monument",OceanMonumentPopulator.protectedPieceBounds(l,g,x,z));return r;}
 static long probe(Level l,int cx,int cz,Set<String> types){var r=exact(l,cx,cz);var p=NativeStructureReservations.forChunk(l,l.getGenerator(),cx,cz);must(p.pieceCount()==r.size(),"native piece count mismatch");must(l.getChunkIfLoaded(cx,cz)==null,"detached native target loaded");long checked=0,hits=0;for(int x=cx*16-1;x<=cx*16+16;x++)for(int z=cz*16-1;z<=cz*16+16;z++)for(int y=-65;y<=320;y++){String expected=null;for(var t:r){var b=t.bound;if(x>=b.x0&&x<=b.x1&&y>=b.y0&&y<=b.y1&&z>=b.z0&&z<=b.z1){expected=t.type;break;}}String got=p.firstHit(x,y,z);must(Objects.equals(expected,got),"exact native mask mismatch at "+x+","+y+","+z);if(got!=null){types.add(got);hits++;}checked++;}must(l.getChunkIfLoaded(cx,cz)==null,"detached read loaded target");System.out.printf("NATIVE_MASK_TARGET %d,%d boxes=%d cells=%d hits=%d%n",cx,cz,r.size(),checked,hits);return checked;}
 @Override public void onEnable(){try{var l=getServer().getDefaultLevel();must(l.getSeed()==20261228,"seed");int[][] points={{-31,218},{-30,223},{-282,225},{-240,198},{-78,143},{-189,264},{-280,226},{-33,218},{-79,143},{-240,200},{-283,225},{-188,265},{-500,-500}};var types=new TreeSet<String>();long cells=0;for(int[] a:points)cells+=probe(l,a[0],a[1],types);must(types.size()==5,"must exercise all five native types "+types);System.out.println("NATIVE_ACTUAL_MASK_ALL_TYPES_PASS cells="+cells+" types="+types);}catch(Throwable e){e.printStackTrace();throw new IllegalStateException(e);}}
}
