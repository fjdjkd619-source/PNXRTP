package org.powernukkitx.terra.crosschunk.journal;
import java.util.*;
import static org.powernukkitx.terra.crosschunk.journal.DeterministicStructureLoot.*;
public final class DeterministicStructureLootTest {
    static int checks;
    static void yes(boolean v,String m){checks++;if(!v)throw new AssertionError(m);}
    static PlacementKey key(String world,long seed,int x,long ordinal){return new PlacementKey(world,seed,ChunkPos.fromBlock(x,0),"fantasy_feature","fantasy_prism_engine",x,80,0,0,ordinal);}
    public static void main(String[] args){
        var a=new Entry("rare_sword_a",4,2000,1,1);var b=new Entry("rare_sword_b",12,2000,1,1);var c=new Entry("bread",17,10000,1,6);var never=new Entry("disabled",22,0,1,1);
        var table=List.of(a,b,c,never);var p=key("world",123,0,1);var first=select(p,2,81,3,"prism:v1",table);
        yes(first.equals(select(key("different-world",123,0,99),2,81,3,"prism:v1",List.of(never,c,b,a))),"order, name and volatile ordinal independent");
        int ca=0,cb=0,both=0,neither=0;Set<List<Roll>> variants=new HashSet<>();
        for(int i=0;i<20000;i++){int x=i*16-160000;var rolls=select(key("world",123,x,1),x+2,81,3,"prism:v1",table);variants.add(rolls);boolean aa=rolls.stream().anyMatch(r->r.id().equals(a.id())),bb=rolls.stream().anyMatch(r->r.id().equals(b.id()));if(aa)ca++;if(bb)cb++;if(aa&&bb)both++;if(!aa&&!bb)neither++;if(rolls.stream().anyMatch(r->r.id().equals(never.id())))throw new AssertionError("zero chance rolled");var food=rolls.stream().filter(r->r.id().equals(c.id())).findFirst().orElseThrow();if(food.count()<1||food.count()>6)throw new AssertionError("count outside range");}
        yes(Math.abs(ca-4000)<200&&Math.abs(cb-4000)<200,"per-item ~20% chance");yes(Math.abs(both-800)<100&&Math.abs(neither-12800)<300,"independent rare entries");yes(variants.size()>16,"non-identical chest outcomes");
        try{select(p,2,81,3,"prism:v1",List.of(a,a));throw new AssertionError();}catch(IllegalArgumentException good){checks++;}
        System.out.printf("DETERMINISTIC_STRUCTURE_LOOT_PASS checks=%d sample=20000 swordA=%d swordB=%d both=%d neither=%d variants=%d%n",checks,ca,cb,both,neither,variants.size());
    }
}
