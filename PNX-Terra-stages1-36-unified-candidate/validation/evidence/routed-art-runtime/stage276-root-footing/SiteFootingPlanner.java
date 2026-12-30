package org.powernukkitx.terra;
import java.util.*;
/** Detached deterministic planner, no world writes and no unsafe fill through fluid or foreign blocks. */
public final class SiteFootingPlanner {
 public record Cell(int x,int y,int z) implements Comparable<Cell>{public int compareTo(Cell o){int c=Integer.compare(x,o.x);if(c!=0)return c;c=Integer.compare(z,o.z);return c!=0?c:Integer.compare(y,o.y);}}
 public record Result(boolean accepted,List<Cell> fill,String reason){public Result {fill=List.copyOf(fill);if(!accepted&&!fill.isEmpty())throw new IllegalArgumentException("refusal has writes");}}
 @FunctionalInterface public interface Read {String material(Cell c);}
 public static Result plan(Collection<Cell> support,Set<String> natural,Read base,int maxDepth,int maxFilled,int low){
  if(maxDepth<1||maxDepth>8||maxFilled<1||maxFilled>32768||support.isEmpty()||natural.contains("minecraft:air")||natural.contains("minecraft:water"))throw new IllegalArgumentException("invalid footing envelope");
  var ordered=new TreeSet<>(support);var fills=new TreeSet<Cell>();for(Cell q:ordered){String m=base.material(q);if(natural.contains(m))continue;if(!"minecraft:air".equals(m))return new Result(false,List.of(),"non-natural bearing cell "+q+" "+m);
   var column=new ArrayList<Cell>();column.add(q);boolean caught=false;
   for(int d=1;d<=maxDepth;d++){int y=Math.subtractExact(q.y,d);if(y<low)break;var c=new Cell(q.x,y,q.z);m=base.material(c);if(natural.contains(m)){caught=true;break;}if(!"minecraft:air".equals(m))return new Result(false,List.of(),"non-air footing gap "+c+" "+m);column.add(c);}
   if(!caught)return new Result(false,List.of(),"no natural bearing within depth "+q);fills.addAll(column);if(fills.size()>maxFilled)return new Result(false,List.of(),"footing budget exceeded");
  }return new Result(true,List.copyOf(fills),"complete bounded natural footings");
 }
}
