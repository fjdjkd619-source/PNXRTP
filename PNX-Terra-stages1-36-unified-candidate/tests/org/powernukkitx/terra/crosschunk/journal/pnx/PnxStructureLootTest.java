package org.powernukkitx.terra.crosschunk.journal.pnx;

import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.utils.ItemHelper;
import java.util.*;

public final class PnxStructureLootTest {
    private static int checks;
    static void yes(boolean value,String detail){checks++;if(!value)throw new AssertionError(detail);}
    static void refuses(Runnable action){try{action.run();throw new AssertionError("Expected malformed loot rejection");}catch(IllegalArgumentException expected){checks++;}}
    static PlacementKey key(int x,long ordinal){return new PlacementKey("world",123,ChunkPos.fromBlock(x,0),"fantasy_feature","fantasy_prism_engine",x,80,0,0,ordinal);}
    private static final String SNBT = """
        {CustomName:"Prism treasury",PNXTerraLoot:{Table:"prism:treasury:v1",Entries:[
        {Id:"rare_a",Slot:4,Chance:2000,Min:1,Max:1,Item:{Name:"minecraft:diamond_sword",Damage:0s,tag:{display:{Name:"Prism blade",Lore:["Forged in crystal"]},ench:[{id:9s,lvl:3s}]}}},
        {Id:"rare_b",Slot:12,Chance:2000,Min:1,Max:1,Item:{Name:"minecraft:iron_sword",Damage:0s,tag:{display:{Name:"Keeper blade"},ench:[{id:9s,lvl:2s}]}}},
        {Id:"bread",Slot:17,Chance:10000,Min:1,Max:6,Item:{Name:"minecraft:bread"}},
        {Id:"disabled",Slot:22,Chance:0,Min:1,Max:1,Item:{Name:"minecraft:emerald"}}
        ]}}
        """;
    public static void main(String[] args)throws Exception{
        Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();
        org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();
        CompoundTag source=SpongeSnbtParser.parseCompound(SNBT);
        byte[] sourceBytes=PnxBlockEntityNbtCodec.encode(source);
        var reordered=source.copy();
        var rows=reordered.getCompound(PnxStructureLoot.MARKER).getList("Entries",CompoundTag.class);
        var reversed=new ArrayList<>(rows.getAll());Collections.reverse(reversed);rows.setAll(reversed);
        int differentRole=0,differentChest=0;
        for(int p=0;p<100;p++){
            int x=p*16;
            var baseline=PnxStructureLoot.resolve(key(x,1),x+2,81,3,"Chest",source);
            var same=PnxStructureLoot.resolve(key(x,99),x+2,81,3,"Chest",reordered);
            if(!Arrays.equals(PnxBlockEntityNbtCodec.encode(baseline),PnxBlockEntityNbtCodec.encode(same)))throw new AssertionError("entry order changed native payload");
            var alt=source.copy();alt.getCompound(PnxStructureLoot.MARKER).putString("Table","prism:archive:v1");
            if(!baseline.getList("Items").equals(PnxStructureLoot.resolve(key(x,1),x+2,81,3,"Chest",alt).getList("Items")))differentRole++;
            if(!baseline.getList("Items").equals(PnxStructureLoot.resolve(key(x,1),x+3,81,3,"Chest",source).getList("Items")))differentChest++;
        }
        yes(differentRole>50&&differentChest>50,"different chest positions and table roles must decorrelate");

        int a=0,b=0,both=0,named=0;Set<String> variants=new HashSet<>();
        for(int i=0;i<1000;i++){
            int x=i*16-8000;
            var selected=PnxStructureLoot.resolve(key(x,1),x+2,81,3,"Chest",source);
            var replay=PnxStructureLoot.resolve(key(x,99),x+2,81,3,"Chest",source);
            var intent=PnxBlockEntityNbtCodec.toIntent(x+2,81,3,"Chest",selected);
            var duplicate=PnxBlockEntityNbtCodec.toIntent(x+2,81,3,"Chest",replay);
            if(!Arrays.equals(intent.payload(),duplicate.payload()))throw new AssertionError("volatile ordinal altered durable payload");
            var read=PnxBlockEntityNbtCodec.fromIntent(intent);
            if(read.contains(PnxStructureLoot.MARKER)||!read.getString("CustomName").equals("Prism treasury"))throw new AssertionError("marker leaked or name lost");
            boolean aa=false,bb=false;var slots=new ArrayList<String>();
            for(var stack:read.getList("Items",CompoundTag.class).getAll()){
                var item=ItemHelper.read(stack.copy());int slot=stack.getByte("Slot");
                if(slot==4||slot==12){
                    if(!item.hasCustomName()||item.getEnchantments().length!=1||item.getEnchantments()[0].getLevel()!=(slot==4?3:2)||item.getCount()!=1)throw new AssertionError("native charm/name/count lost");
                    if(slot==4&&!Arrays.equals(item.getLore(),new String[]{"Forged in crystal"}))throw new AssertionError("native lore lost");
                    named++;
                    if(slot==4)aa=true;else bb=true;
                }else if(slot!=17||item.getCount()<1||item.getCount()>6||!item.getId().equals("minecraft:bread"))throw new AssertionError("unexpected stack");
                slots.add(slot+":"+item.getCount());
            }
            if(aa)a++;if(bb)b++;if(aa&&bb)both++;
            variants.add(slots.toString());
        }
        yes(a>=160&&a<=240&&b>=160&&b<=240&&both>=20&&both<=60&&variants.size()>16,"native varied independent rolls");
        yes(Arrays.equals(sourceBytes,PnxBlockEntityNbtCodec.encode(source)),"authored NBT mutated");
        var legacy=SpongeSnbtParser.parseCompound("{Items:[{Name:\"minecraft:bread\",Count:1b,Slot:0b}]}");
        yes(PnxStructureLoot.resolve(null,0,0,0,"Chest",legacy)==legacy,"legacy behavior changed");
        refuses(()->PnxStructureLoot.resolve(null,0,0,0,"Chest",source));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Sign",source));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",source.copy().putList("Items",new org.powernukkitx.nbt.tag.ListTag<>())));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",SpongeSnbtParser.parseCompound(SNBT.replace("minecraft:emerald","minecraft:not_an_item"))));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",SpongeSnbtParser.parseCompound(SNBT.replace("Min:1,Max:1,Item:{Name:\"minecraft:diamond_sword\"","Min:1,Max:2,Item:{Name:\"minecraft:diamond_sword\""))));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",SpongeSnbtParser.parseCompound(SNBT.replace("Slot:12","Slot:4"))));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",SpongeSnbtParser.parseCompound(SNBT.replace("Chance:2000","Chance:2000.9d"))));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",SpongeSnbtParser.parseCompound(SNBT.replace("{id:9s,lvl:3s}","{id:19s,lvl:3s}"))));
        refuses(()->PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",SpongeSnbtParser.parseCompound(SNBT.replace("{id:9s,lvl:3s}","{id:9s,lvl:99s}"))));
        try{PnxBlockEntityNbtCodec.toIntent(0,0,0,"Chest",source);throw new AssertionError("marker accepted in WAL");}catch(java.io.IOException expected){checks++;}
        var empty=SpongeSnbtParser.parseCompound("{PNXTerraLoot:{Table:\"empty:v1\",Entries:[{Id:\"never\",Slot:0,Chance:0,Min:1,Max:1,Item:{Name:\"minecraft:bread\"}}]}}");
        var emptySelected=PnxStructureLoot.resolve(key(0,1),0,0,0,"Chest",empty);
        yes(PnxBlockEntityNbtCodec.fromIntent(PnxBlockEntityNbtCodec.toIntent(0,0,0,"Chest",emptySelected)).getList("Items").size()==0,"empty table roll must persist");
        System.out.printf("PNX_NATIVE_STRUCTURE_LOOT_PASS checks=%d origins=1000 swordA=%d swordB=%d both=%d variants=%d named=%d%n",checks,a,b,both,variants.size(),named);
    }
}
