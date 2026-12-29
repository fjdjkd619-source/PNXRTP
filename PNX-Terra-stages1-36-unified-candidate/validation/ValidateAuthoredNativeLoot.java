import java.nio.file.*;
import java.util.*;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.utils.ItemHelper;

/** Independent native item witness for exact companion rows; all entries are
 * forced on only in a diagnostic copy to verify even rare/disabled payloads.
 * Real probabilities are unchanged in authored data. Not pack acceptance. */
public final class ValidateAuthoredNativeLoot {
 public static void main(String[] args)throws Exception{
  if(args.length!=1)throw new IllegalArgumentException("exported companion TSV");
  Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();
  org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();
  int count=0,stacks=0,enchanted=0,named=0,failures=0;
  for(var line:Files.readAllLines(Path.of(args[0]))){
   var f=line.split("\t");if(f.length!=6)throw new IllegalArgumentException("invalid diagnostic row");
   try{
    int x=Integer.parseInt(f[2]),y=Integer.parseInt(f[3]),z=Integer.parseInt(f[4]);var key=new PlacementKey("private-author-witness",123,ChunkPos.fromBlock(0,0),"fixture",f[1],0,0,0,0,0);
    var source=SpongeSnbtParser.parseCompound(new String(Base64.getDecoder().decode(f[5]),java.nio.charset.StandardCharsets.UTF_8));
    var all=source.copy();
    var entries=all.getCompound(PnxStructureLoot.MARKER).getList("Entries",CompoundTag.class).getAll();
    for(var e:entries)e.putInt("Chance",10000);
    var result=PnxStructureLoot.resolve(key,x,y,z,"Chest",all);
    var intent=PnxBlockEntityNbtCodec.toIntent(x,y,z,"Chest",result);
    var decoded=PnxBlockEntityNbtCodec.fromIntent(intent);
    var items=decoded.getList("Items",CompoundTag.class).getAll();
    if(items.size()!=entries.size())throw new AssertionError("not all diagnostic entries resolved");
    Map<Integer,CompoundTag> slots=new HashMap<>();
    for(var i:items)if(slots.put((int)i.getByte("Slot"),i)!=null)throw new AssertionError("duplicate resolved slot");
    for(var e:entries){
     var raw=e.getCompound("Item");var i=slots.get(e.getInt("Slot"));var item=ItemHelper.read(i.copy());
     if(!item.getId().equals(raw.getString("Name"))||item.getCount()<e.getInt("Min")||item.getCount()>e.getInt("Max")||item.getCount()>item.getMaxStackSize())throw new AssertionError("native item mismatch "+e.getString("Id"));
     if(raw.containsCompound("tag")){
      var tag=raw.getCompound("tag");
      if(tag.containsCompound("display")){
       var want=tag.getCompound("display");
       if(want.containsString("Name")&&!item.getCustomName().equals(want.getString("Name")))throw new AssertionError("display name mismatch "+e.getString("Id"));
       if(want.containsString("Name"))named++;
      }
      if(tag.containsList("ench")){
       var wanted=new TreeMap<Integer,Integer>();for(var en:tag.getList("ench",CompoundTag.class).getAll())wanted.put((int)en.getShort("id"),(int)en.getShort("lvl"));
       var got=new TreeMap<Integer,Integer>();for(var en:item.getEnchantments()){if(!en.canEnchant(item)||en.getLevel()<en.getMinLevel()||en.getLevel()>en.getMaxLevel())throw new AssertionError("inapplicable native enchant "+e.getString("Id")+" id="+en.getId()+" item="+item.getId());got.put(en.getId(),en.getLevel());}
       if(!wanted.equals(got))throw new AssertionError("native enchant mismatch "+e.getString("Id")+" expected="+wanted+" actual="+got);
       enchanted++;
      }
     }
     stacks++;
    }
    count++;
   }catch(Throwable bad){failures++;System.out.printf("AUTHOR_NATIVE_FAIL %s:%s,%s,%s %s%n",f[0],f[2],f[3],f[4],bad);}
  }
  System.out.printf("AUTHOR_NATIVE_RESULT tables=%d stacks=%d named=%d enchanted=%d failures=%d%n",count,stacks,named,enchanted,failures);
  if(failures!=0)throw new AssertionError("native companion failures");
 }
}
