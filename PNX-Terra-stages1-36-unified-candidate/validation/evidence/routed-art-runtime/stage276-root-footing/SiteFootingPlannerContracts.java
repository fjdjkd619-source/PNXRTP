package org.powernukkitx.terra;
import java.util.*;import static org.powernukkitx.terra.SiteFootingPlanner.*;
public final class SiteFootingPlannerContracts {
 static void must(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args){var solid=Set.of("minecraft:stone","minecraft:mossy_cobblestone");var a=new Cell(-17,5,-33);var b=new Cell(-17,4,-33);var c=new Cell(16,6,0);var support=List.of(a,b,c,a);Read base=q->q.y()<=2?"minecraft:stone":"minecraft:air";
  var ok=plan(support,solid,base,6,32,-64);must(ok.accepted()&&ok.fill().size()==7);var rev=new ArrayList<>(support);Collections.reverse(rev);must(ok.equals(plan(rev,solid,base,6,32,-64)));must(plan(support,solid,base,6,6,-64).fill().isEmpty());must(!plan(support,solid,base,2,32,-64).accepted());must(!plan(support,solid,q->q.equals(b)?"minecraft:water":base.material(q),6,32,-64).accepted());must(!plan(support,solid,q->q.equals(b)?"minecraft:chest":base.material(q),6,32,-64).accepted());must(!plan(support,solid,base,6,32,4).accepted());must(plan(support,solid,q->"minecraft:stone",6,32,-64).fill().isEmpty());System.out.println("EXACT_FOOTING_PLAN_CONTRACT_PASS deterministic signed cells, no partial on fluid/foreign/budget/depth/height, overlap deduplicated");}
}
