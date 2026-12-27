import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.handles.PNXItemHandle;
import org.powernukkitx.terra.handles.PNXWorldHandle;
import org.powernukkitx.terra.PNXAdapter;
import com.dfsek.terra.api.inventory.item.Damageable;
/** Invoke packaged adapter against registered PNX materials/items, no mock schemas. */
public final class ShippedRegistryDelegateProbe {
    static int errors,success;
    static void test(String id,Runnable r){try{r.run();success++;}catch(Throwable e){errors++;System.err.println(id+": "+e);}}
    static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
    static void denied(Runnable c){try{c.run();}catch(IllegalArgumentException ex){return;}throw new AssertionError("silently accepted");}
    public static void main(String[] args) {
        Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();org.powernukkitx.item.enchantment.Enchantment.init();
        var i=new PNXItemHandle();var w=new PNXWorldHandle();
        test("unknownItem",()->denied(()->i.createItem("minecraft:no_such_terrific_item")));
        test("knownAir",()->yes(((org.powernukkitx.item.Item)i.createItem(" AIR ").getHandle()).getId().equals("minecraft:air"),"explicit AIR"));
        test("positiveBiomeDomain",()->{denied(()->PNXAdapter.adapt(-1));yes(PNXAdapter.adapt(1).getHandle()==1,"biome delegate");});
        test("water",()->{yes(w.createBlockState("minecraft:water").getBlockType().isWater(),"still");yes(w.createBlockState("minecraft:flowing_water").getBlockType().isWater(),"flowing");yes(!w.createBlockState("minecraft:stone").getBlockType().isWater(),"stone");});
        test("negativeCount",()->{var stone=i.createItem("stone");denied(()->stone.newItemStack(-1));denied(()->stone.newItemStack(1).setAmount(-1));});
        test("damageMeta",()->{var sword=i.createItem("diamond_sword").newItemStack(1);
            var old=sword.getItemMeta();yes(old instanceof Damageable,"damageable metadata not stack");
            denied(()->((Damageable)old).setDamage(-1));
            // PNX intentionally ignores tool wear when no Server/plugin manager exists.
            // Positive damage application belongs to the actual live-server probe.
            if(org.powernukkitx.Server.getInstance()!=null){
                ((Damageable)old).setDamage(7);yes(((Damageable)sword.getItemMeta()).getDamage()==0,"detached old metadata");
                sword.setItemMeta(old);yes(((Damageable)sword.getItemMeta()).getDamage()==7,"real-server damage exactly applied");
            }
            var stone=i.createItem("stone").newItemStack(2);yes(!(stone.getItemMeta() instanceof Damageable),"stone damageability");denied(()->stone.setItemMeta(old));});
        test("registeredEnchant",()->{var book=i.createItem("book").newItemStack(1);var meta=book.getItemMeta();var sharp=i.getEnchantment("minecraft:sharpness");
            denied(()->meta.addEnchantment(sharp,0));meta.addEnchantment(sharp,2);book.setItemMeta(meta);
            yes(sharp.getID().equals("minecraft:sharpness")&&Integer.valueOf(2).equals(book.getItemMeta().getEnchantments().get(i.getEnchantment("sharpness"))),"registered named level surviving clone and book roundtrip");denied(()->i.getEnchantment("minecraft:unknown_pnx_test"));});
        test("foreignWorldRejected",()->{
            var foreign=(com.dfsek.terra.api.world.ServerWorld)java.lang.reflect.Proxy.newProxyInstance(ShippedRegistryDelegateProbe.class.getClassLoader(),new Class<?>[]{com.dfsek.terra.api.world.ServerWorld.class},(p,m,a)->{throw new AssertionError(m);});
            var proto=new org.powernukkitx.terra.delegate.PNXProtoWorld(foreign,0,0);
            yes(!proto.beginPlacement("f","s",com.dfsek.terra.api.util.vector.Vector3Int.of(0,0,0),com.dfsek.terra.api.util.Rotation.NONE).accepted()&&!proto.beginNestedPlacement("s").accepted(),"foreign world must not open transactions");});
        if(errors!=0)throw new AssertionError("failed "+errors+" real registry contracts");
        System.out.println("PASS "+success+" shipped registry contracts; positive tool wear tested with live server="+(org.powernukkitx.Server.getInstance()!=null));
    }
}
