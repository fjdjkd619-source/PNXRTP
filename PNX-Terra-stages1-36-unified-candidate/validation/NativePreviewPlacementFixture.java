package org.powernukkitx.terra.validation;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.ChunkGenerationState;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.level.structure.StructureAPI;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.blockentity.BlockEntityInventoryHolder;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.ItemHelper;
import java.nio.file.*;
import java.util.*;

/** Test-only actual PNX /structure load on a separate newly created flat
 * world, then reopen. Does not exercise ordinary Terra generation or client. */
public final class NativePreviewPlacementFixture extends PluginBase {
    record Site(String root,int x,int y,int z,int cells,int actors){}
    static final List<Site> SITES=List.of(new Site("fantasy_r16_author_midsummer_carousel",128,100,128,20632,4),new Site("fantasy_r16_author_petalmoon_tea_pavilion",400,100,128,24847,3));
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,this::start,6);}
    void start(){try{
        var root=Path.of(".").toRealPath();must(Files.readString(root.resolve(".r16-preview-placement-fixture")).equals("r16-preview-placement-fixture-v1\n"+root+"\n"),"not an isolated fixture");
        var level=getServer().getDefaultLevel();must(getServer().getIp().equals("127.0.0.1")&&getServer().hasWhitelist()&&getServer().getOnlinePlayers().isEmpty()&&level.getSeed()==20261228L&&level.getGenerator().getName().equals("flat"),"non-fixture server/world");
        boolean write=switch(Files.readString(root.resolve(".r16-preview-phase")).trim()){case "write"->true;case "verify"->false;default->throw new AssertionError("phase");};
        if(!write){getServer().getScheduler().scheduleDelayedTask(this,()->{try{verify(level,false);}catch(Throwable e){getLogger().error("NATIVE_PREVIEW_PLACEMENT_FAIL",e);}},20);return;}
        var retained=new HashSet<Long>();var requests=new ArrayList<CompletableFuture<?>>();
        for(var site:SITES){var s=StructureAPI.load("r16_preview:"+site.root());must(s!=null,"template absent");for(int cx=site.x()>>4;cx<=(site.x()+s.getSizeX()-1)>>4;cx++)for(int cz=site.z()>>4;cz<=(site.z()+s.getSizeZ()-1)>>4;cz++){
            long h=Level.chunkHash(cx,cz);if(retained.add(h)){level.retainGenerationTask(h);requests.add(level.requestChunkGenerationToState(cx,cz,ChunkGenerationState.COMPLETE));}
        }}
        CompletableFuture.allOf(requests.toArray(CompletableFuture<?>[]::new)).whenComplete((ok,error)->getServer().getScheduler().scheduleTask(this,()->{
            try{if(error!=null)throw new IllegalStateException("test flat generation failed",error);for(var site:SITES){String cmd="structure load r16_preview:"+site.root()+" "+site.x()+" "+site.y()+" "+site.z();must(getServer().executeCommand(getServer().getConsoleSender(),cmd)>0,"dispatch refused "+site.root());}
                getServer().getScheduler().scheduleDelayedTask(this,()->{try{verify(level,true);}catch(Throwable e){getLogger().error("NATIVE_PREVIEW_PLACEMENT_FAIL",e);}finally{retained.forEach(level::releaseGenerationTask);}},20);
            }catch(Throwable e){retained.forEach(level::releaseGenerationTask);getLogger().error("NATIVE_PREVIEW_PLACEMENT_FAIL",e);}
        }));
    }catch(Throwable e){getLogger().error("NATIVE_PREVIEW_PLACEMENT_FAIL",e);}}
    void verify(Level level,boolean write){
        int checked=0,exact=0,actors=0,chestStacks=0,changed=0,unmaterializedAir=0;
        for(var site:SITES){var s=StructureAPI.load("r16_preview:"+site.root());must(s!=null,"native template absent");
            // Only explicit authored cells, not void-only bounding-box corners.
            // Demand existing stored chunks without generating missing terrain.
            Map<Long,org.powernukkitx.level.format.IChunk> chunks=new HashMap<>();
            int siteChecked=0,siteExact=0,siteChanged=0,siteUnmaterializedAir=0;
            for(int x=0;x<s.getSizeX();x++)for(int y=0;y<s.getSizeY();y++)for(int z=0;z<s.getSizeZ();z++){
                var expected=s.getBlockStates()[0][x][y][z];if(expected.getIdentifier().equals("minecraft:structure_void"))continue;siteChecked++;int bx=site.x()+x,by=site.y()+y,bz=site.z()+z,cx=bx>>4,cz=bz>>4;long k=((long)cx<<32)^(cz&0xffffffffL);if(!chunks.containsKey(k))chunks.put(k,level.getChunk(cx,cz,false));var chunk=chunks.get(k);
                if(chunk==null){must(expected.getIdentifier().equals("minecraft:air"),"missing nonair stored chunk "+cx+","+cz);siteUnmaterializedAir++;continue;}
                var actual=chunk.getBlockState(bx&15,by,bz&15,0);
                if(expected.equals(actual))siteExact++;else {siteChanged++;if(siteChanged<=8)getLogger().warning("NATIVE_PREVIEW_STATE_CHANGED "+site.root()+" "+x+","+y+","+z+" expected="+expected+" actual="+actual);}
            }
            must(siteChecked==site.cells(),site.root()+" template count");checked+=siteChecked;exact+=siteExact;changed+=siteChanged;unmaterializedAir+=siteUnmaterializedAir;
            int a=0;
            for(var entry:s.getBlockEntities().entrySet()){
                var pos=entry.getKey();var want=entry.getValue().getCompound("block_entity_data");var actor=level.getBlockEntity(new Vector3(site.x()+pos.getFloorX(),site.y()+pos.getFloorY(),site.z()+pos.getFloorZ()));must(actor!=null&&actor.getSaveId().equals(want.getString("id")),site.root()+" actor lost "+pos);actor.saveNBT();must(actor.getNbt().getString("CustomName").equals(want.getString("CustomName")),site.root()+" actor name mismatch");a++;
                if(actor instanceof BlockEntityInventoryHolder holder){var inv=holder.getInventory();var expected=new HashMap<Integer,CompoundTag>();if(want.containsList("Items"))for(var i:want.getList("Items",CompoundTag.class).getAll())must(expected.put((int)i.getByte("Slot"),i)==null,"duplicate slot");for(int slot=0;slot<inv.getSize();slot++){
                    var item=inv.getItem(slot);var tag=expected.get(slot);if(tag==null){must(item.isNull(),"unexpected preview item");continue;}var w=ItemHelper.read(tag.copy());must(w.getId().equals(item.getId())&&w.getCount()==item.getCount()&&w.getCustomName().equals(item.getCustomName()),"preview item mismatch");chestStacks++;
                }}
            }
            must(a==site.actors(),site.root()+" actor count");actors+=a;getLogger().info("NATIVE_PREVIEW_PLACEMENT_WITNESS root="+site.root()+" phase="+(write?"write":"verify")+" checked="+siteChecked+" exact="+siteExact+" changed="+siteChanged+" unmaterializedAir="+siteUnmaterializedAir+" actors="+a);
        }
        must(changed==0,"native preview state mismatch "+changed);getLogger().info("NATIVE_PREVIEW_PLACEMENT_PASS phase="+(write?"write":"verify")+" checked="+checked+" exact="+exact+" unmaterializedAir="+unmaterializedAir+" actors="+actors+" chestStacks="+chestStacks);
    }
}
