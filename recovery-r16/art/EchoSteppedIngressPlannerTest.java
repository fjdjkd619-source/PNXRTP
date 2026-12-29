package org.powernukkitx.terra;
import static org.powernukkitx.terra.EchoSteppedIngressPlanner.*;
public final class EchoSteppedIngressPlannerTest {
    static void require(boolean good,String message){if(!good)throw new AssertionError(message);}
    public static void main(String[] args){
        // A genuine dry pocket lies below the entry; all other terrain is
        // solid and excavatable. The planner must find a supported descent.
        Terrain cave=p->p.z()<=-68&&p.z()>=-81&&Math.abs(p.x())<=6&&p.y()>=-3&&p.y()<=0
                ?Material.AIR:Material.SOLID_EXCAVATABLE;
        Plan dry=plan(cave).orElseThrow(()->new AssertionError("dry descending pocket rejected"));
        require(dry.naturalWalkable()>=32&&dry.route().getLast().y()==-3,"wrong cave endpoint");
        require(dry.excavation().stream().allMatch(p->cave.at(p)==Material.SOLID_EXCAVATABLE),"carved nonrock");
        require(dry.equals(plan(cave).orElseThrow()),"nondeterministic result");
        Terrain solid=p->Material.SOLID_EXCAVATABLE;
        require(plan(solid).isEmpty(),"infinite solid tunnel accepted");
        Terrain flooded=p->p.z()==-64?Material.FLUID:cave.at(p);
        require(plan(flooded).isEmpty(),"fluid boundary crossed");
        Terrain voidTerrain=p->Material.AIR;
        require(plan(voidTerrain).isEmpty(),"unsupported floating route accepted");
        Terrain foreign=p->p.z()==-64?Material.OTHER:cave.at(p);
        require(plan(foreign).isEmpty(),"unknown blocks crossed");
        System.out.printf("ECHO_STEPPED_INGRESS_PASS route=%d excavation=%d pocket=%d negative=4 deterministic=1%n",
                dry.route().size(),dry.excavation().size(),dry.naturalWalkable());
    }
}
