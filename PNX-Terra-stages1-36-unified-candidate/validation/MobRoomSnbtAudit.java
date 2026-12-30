import net.querz.nbt.io.NBTDeserializer;import net.querz.nbt.io.SNBTUtil;
import net.querz.nbt.tag.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import java.io.*;import java.util.zip.*;
public class MobRoomSnbtAudit {
 public static void main(String[] a)throws Exception {
  int count=0;
  for(String f:a){
   CompoundTag root=(CompoundTag)new NBTDeserializer(false).fromStream(new GZIPInputStream(new FileInputStream(f))).getTag();
   ListTag<?> list=root.getListTag("BlockEntities"); if(list==null)throw new AssertionError("missing BlockEntities: "+f);
   for(Tag<?> value:list){
    CompoundTag e=(CompoundTag)value; String id=e.getString("Id"); int[] p=e.getIntArray("Pos");
    CompoundTag n=e.getCompoundTag("Data"); if(n==null){n=e.clone();n.remove("Id");n.remove("Pos");}
    n=n.clone(); n.putString("id",id); n.putInt("x",p[0]); n.putInt("y",p[1]); n.putInt("z",p[2]);
    var parsed=SpongeSnbtParser.parseCompound(SNBTUtil.toSNBT(n));
    if(!id.equals(parsed.getString("id"))||parsed.getInt("x")!=p[0]||parsed.getInt("y")!=p[1]||parsed.getInt("z")!=p[2])throw new AssertionError("identity/position drift: "+f);
    count++;
   }
  }
  if(count!=12)throw new AssertionError("expected 12 Mob Room BEs, got "+count);
  System.out.println("MobRoomSnbtAudit: PASS (4 schematics, 12 payloads)");
 }
}
