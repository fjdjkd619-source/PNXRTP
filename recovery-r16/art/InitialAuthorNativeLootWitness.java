package org.powernukkitx.terra;
import java.nio.file.*;
import java.util.*;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.item.ItemUnknown;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.terra.handles.PNXWorldHandle;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import org.powernukkitx.utils.ItemHelper;

/** Owner-private exact generated chest literals, native item/schema parsing
 * plus independent per-instance entropy oracle. No Level, placement or WAL
 * restart claim. Every authored alternative is validated before its roll. */
public final class InitialAuthorNativeLootWitness {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static String decode(String s){return new String(Base64.getDecoder().decode(s),java.nio.charset.StandardCharsets.UTF_8);}
    public static void main(String[] args)throws Exception{
        must(args.length==2||args.length==5,"input/output TSV [exact root/table/entry counts]");
        int expectedRoots=args.length==5?Integer.parseInt(args[2]):59,expectedTables=args.length==5?Integer.parseInt(args[3]):246,expectedEntries=args.length==5?Integer.parseInt(args[4]):746;
        Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();
        org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();
        var handle=new PNXWorldHandle();int tables=0,entries=0,rows=0,stacks=0,variableTables=0,rareSwords=0,rareSwordSelections=0;
        var roots=new HashSet<String>();
        try(var writer=Files.newBufferedWriter(Path.of(args[1]),StandardOpenOption.CREATE_NEW)){
            writer.write("root\ttable\tentries\tinstances\tuniqueInventories\tstacks\n");
            for(var line:Files.readAllLines(Path.of(args[0]))){
                var f=line.split("\t",-1);must(f.length==11,"input columns");
                var root=f[0];var feature=f[1];roots.add(root);
                int x=Integer.parseInt(f[2]),y=Integer.parseInt(f[3]),z=Integer.parseInt(f[4]);
                var expected=SpongeSnbtParser.parseCompound(decode(f[5]));
                var table=expected.getCompound(PnxStructureLoot.MARKER);
                var authored=table.getList("Entries",CompoundTag.class).getAll();entries+=authored.size();tables++;
                var rareSlots=new HashSet<Integer>();
                for(var entry:authored)if(entry.getInt("Chance")==2000&&entry.getCompound("Item").getString("Name").endsWith("_sword")){rareSlots.add(entry.getInt("Slot"));rareSwords++;}
                var actual=new ArrayList<CompoundTag>();
                for(int r=0;r<4;r++){
                    var state=handle.createBlockState(decode(f[6+r]));
                    must(state instanceof PNXBlockEntityState,"not parsed native chest "+root);
                    var entity=(PNXBlockEntityState)state;
                    var block=((org.powernukkitx.block.BlockState)state.getHandle()).toBlock();
                    must(block instanceof BlockEntityHolder<?> holder&&holder.getBlockEntityType().equals("Chest"),"not exact native Chest");
                    var nbt=SpongeSnbtParser.parseCompound(entity.snbt());
                    must(Arrays.equals(PnxBlockEntityNbtCodec.encode(nbt),PnxBlockEntityNbtCodec.encode(expected)),"actual script SNBT differs "+root+" turn="+r);
                    actual.add(nbt);
                }
                var expectRows=f[10].split(";",-1);must(expectRows.length==64,"64 entropy rows");
                var inventories=new HashSet<String>();int chestStacks=0;
                for(int i=0;i<64;i++){
                    int r=i%4,ox=1024+64*(i%8),oy=100,oz=-1024-64*(i/8);
                    int wx=ox+(r==0?x:r==1?-z:r==2?-x:z),wz=oz+(r==0?z:r==1?x:r==2?-z:-x),wy=oy+y;
                    var key=new PlacementKey("private-author-loot",i-32,ChunkPos.fromBlock(ox,oz),feature,root,ox,oy,oz,r,i);
                    var result=PnxStructureLoot.resolve(key,wx,wy,wz,"Chest",actual.get(r));
                    must(!result.contains(PnxStructureLoot.MARKER)&&result.getString("CustomName").equals(expected.getString("CustomName")),"marker/name");
                    var serialized=PnxBlockEntityNbtCodec.toIntent(wx,wy,wz,"Chest",result);
                    var persisted=PnxBlockEntityNbtCodec.fromIntent(serialized);
                    must(!persisted.contains(PnxStructureLoot.MARKER),"marker reached typed intent");
                    var again=PnxStructureLoot.resolve(key,wx,wy,wz,"Chest",actual.get(r));
                    must(Arrays.equals(PnxBlockEntityNbtCodec.encode(result),PnxBlockEntityNbtCodec.encode(again)),"same instance rerolled");
                    var slots=new TreeMap<Integer,Integer>();
                    for(var itemTag:persisted.getList("Items",CompoundTag.class).getAll()){
                        var item=ItemHelper.read(itemTag.copy());
                        int slot=itemTag.getByte("Slot")&255;
                        must(!item.isNull()&&!(item instanceof ItemUnknown)&&slots.put(slot,item.getCount())==null,"invalid/duplicate native stack");
                        var row=authored.stream().filter(e->e.getInt("Slot")==slot).findFirst().orElseThrow();
                        must(item.getId().equals(row.getCompound("Item").getString("Name"))&&item.getCount()>=row.getInt("Min")&&item.getCount()<=row.getInt("Max"),"native item/quantity mismatch");
                        if(rareSlots.contains(slot))rareSwordSelections++;
                        chestStacks++;
                    }
                    var selected=String.join(",",slots.entrySet().stream().map(e->e.getKey()+":"+e.getValue()).toList());
                    must(selected.equals(expectRows[i]),"independent selection mismatch "+root+" instance="+i);
                    inventories.add(selected);rows++;
                }
                if(inventories.size()>1)variableTables++;
                stacks+=chestStacks;
                writer.write(root+"\t"+table.getString("Table")+"\t"+authored.size()+"\t64\t"+inventories.size()+"\t"+chestStacks+"\n");
            }
        }
        must(roots.size()==expectedRoots&&tables==expectedTables&&entries==expectedEntries&&rows==expectedTables*64,"expected pinned full author registry");
        System.out.printf("INITIAL_AUTHOR_NATIVE_LOOT_PASS roots=%d tables=%d entries=%d instances=%d variableTables=%d stacks=%d exact20SwordEntries=%d exact20SwordSelections=%d%n",roots.size(),tables,entries,rows,variableTables,stacks,rareSwords,rareSwordSelections);
    }
}
