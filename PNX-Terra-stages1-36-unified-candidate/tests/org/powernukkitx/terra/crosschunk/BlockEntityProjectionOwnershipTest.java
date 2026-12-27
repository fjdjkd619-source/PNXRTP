package org.powernukkitx.terra.crosschunk;

import java.util.*;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.PlacementKey;
import org.powernukkitx.terra.crosschunk.journal.ChunkPos;

/** A tile written with a losing base block may not be attached to another root's winning block.
 * Independent aux-only records remain valid for a compatible preexisting holder. */
public final class BlockEntityProjectionOwnershipTest {
    private static final ChunkPos TARGET=new ChunkPos(-1,0);
    private static final PlacementProjection.Position CELL=new PlacementProjection.Position(-1,80,4,0);
    private static final BlockEntityIntent TILE=new BlockEntityIntent(-1,80,4,"Bed",new byte[]{14});
    private static BlockWrite write(int layer,int state){
        return new BlockWrite(-1,80,4,layer,new byte[]{(byte)state});
    }
    private static PlacementRecord record(PlacementKey k,List<BlockWrite> writes,boolean tile){
        return new PlacementRecord(k,writes,tile?List.of(TILE):List.of(),List.of());
    }
    private static void check(boolean value,String what){if(!value)throw new AssertionError(what);}
    private static PlacementKey key(String feature){
        return new PlacementKey("world",41L,TARGET,feature,"fixture",-1,80,4,0,0);
    }
    public static void main(String[] args){
        var a=key("A");var b=key("B");if(a.stableId().compareTo(b.stableId())>0){var c=a;a=b;b=c;}
        var stone=record(a,List.of(write(0,1)),false);var bed=record(b,List.of(write(0,2)),true);
        for(var records:List.of(List.of(stone,bed),List.of(bed,stone))){
            check(PlacementProjection.resolve(records,TARGET).get(CELL).placementId().equals(a.stableId()),"stone must win layer 0");
            check(PlacementProjection.resolveBlockEntities(records,TARGET).isEmpty(),"losing coupled bed payload leaked through winning inert block");
        }
        var owningBed=record(a,List.of(write(0,2)),true);var losingStone=record(b,List.of(write(0,1)),false);
        check(PlacementProjection.resolveBlockEntities(List.of(owningBed,losingStone),TARGET).get(CELL).placementId().equals(a.stableId()),"winning bed lost payload");
        var water=record(a,List.of(write(1,3)),false);
        check(PlacementProjection.resolveBlockEntities(List.of(water,bed),TARGET).get(CELL).placementId().equals(b.stableId()),"layer one must not steal layer zero");
        var standalone=record(b,List.of(),true);
        check(PlacementProjection.resolveBlockEntities(List.of(standalone),TARGET).get(CELL).intent().equals(TILE),"auxiliary-only record must survive");
        var adjacent=record(a,List.of(new BlockWrite(-2,80,4,0,new byte[]{1})),false);
        check(PlacementProjection.resolveBlockEntities(List.of(adjacent,bed),TARGET).size()==1,"adjacent cell interfered");
        check(PlacementProjection.resolveBlockEntities(List.of(bed),new ChunkPos(0,0)).isEmpty(),"cross-target leak");
        System.out.println("BlockEntityProjectionOwnershipTest: PASS");
    }
}
