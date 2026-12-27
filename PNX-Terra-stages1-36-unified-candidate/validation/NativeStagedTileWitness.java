package org.powernukkitx.terra.delegate;
import java.util.*;
import org.powernukkitx.block.BlockBed;
import org.powernukkitx.block.BlockStone;
import org.powernukkitx.level.generator.object.BlockManager;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.BlockEntityIntent;
import org.powernukkitx.terra.crosschunk.journal.pnx.PnxBlockEntityNbtCodec;
public final class NativeStagedTileWitness {
    static BlockEntityIntent tile(int x,String type,int color)throws Exception{return PnxBlockEntityNbtCodec.toIntent(x,90,-17,type,new CompoundTag().putByte("color",(byte)color));}
    static void check(boolean value,String what){if(!value)throw new AssertionError(what);}
    public static void main(String[] args)throws Exception{
        Registries.BLOCK.init();Registries.BLOCKENTITY.init();
        var red=tile(-17,"Bed",14);var blue=tile(-17,"Bed",11);var standalone=tile(-15,"Bed",14);
        var parent=new BlockManager(null);parent.setBlockStateAt(-17,90,-17,0,BlockBed.PROPERTIES.getDefaultState());
        var child=new BlockManager(null);child.setBlockStateAt(-17,90,-17,0,BlockStone.PROPERTIES.getDefaultState());
        var before=new ArrayList<>(List.of(red,standalone));PNXServerWorld.reconcileTileIntents(before,parent.getBlocks());
        check(before.equals(List.of(red,standalone)),"discarded/unmerged child changed parent or aux payload");
        parent.merge(child);var after=new ArrayList<>(before);PNXServerWorld.reconcileTileIntents(after,parent.getBlocks());
        check(after.equals(List.of(standalone)),"merged child replaced base but still attached old tile");
        child=new BlockManager(null);child.setBlockStateAt(-17,90,-17,0,BlockBed.PROPERTIES.getDefaultState());
        parent.merge(child);parent.setBlockStateAt(-17,90,-17,1,BlockStone.PROPERTIES.getDefaultState());
        var changed=new ArrayList<>(List.of(blue,standalone));PNXServerWorld.reconcileTileIntents(changed,parent.getBlocks());
        check(changed.equals(List.of(blue,standalone))&&PnxBlockEntityNbtCodec.fromIntent(changed.getFirst()).getByte("color")==11,"nested restored bed did not preserve new color");
        check(parent.getBlocks().size()==2,"true native merged layers");PNXServerWorld.deferJournaledBeds(parent,parent.getBlocks());
        check(parent.getBlocks().size()==1&&parent.getBlocks().getFirst().layer==1,"anchor early-apply must defer only bed base");
        var bad=new ArrayList<>(List.of(tile(-17,"NotRegistered",14)));try{PNXServerWorld.reconcileTileIntents(bad,child.getBlocks());throw new AssertionError("unknown tile silently removed");}catch(IllegalStateException expected){check(expected.getMessage().contains("Unknown"),"wrong refusal");}
        var corrupt=new ArrayList<>(List.of(new BlockEntityIntent(-17,90,-17,"Bed",new byte[]{0})));try{PNXServerWorld.reconcileTileIntents(corrupt,child.getBlocks());throw new AssertionError("invalid tile silently removed");}catch(IllegalStateException expected){check(expected.getMessage().contains("Invalid"),"wrong payload refusal");}
        System.out.println("NATIVE STAGED TILES PASS: retained/aborted and merged child, stale removal, standalone preservation, recolored final bed, independent layer, anchor deferral and fail-closed malformed input");
    }
}
