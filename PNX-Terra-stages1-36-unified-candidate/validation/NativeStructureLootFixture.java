package org.powernukkitx.terra.validation;

import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.terra.*;
import org.powernukkitx.terra.delegate.PNXServerWorld;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.finalize.*;
import org.powernukkitx.terra.crosschunk.scheduler.CrossChunkDependencyScheduler;
import org.powernukkitx.blockentity.BlockEntityInventoryHolder;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.ItemHelper;

/** Marked disposable native fixture: real PNXServerWorld root staging, real WAL,
 * actor projection and raw DB save/reopen. No natural placement or player proof. */
public final class NativeStructureLootFixture extends PluginBase {
    static final String WORLD="bounded-native-loot-fixture", ROOT="fantasy_bandit_den";
    static final int Y=96;
    static final List<ChunkPos> TARGETS=List.of(new ChunkPos(0,0),new ChunkPos(1,0),new ChunkPos(0,1),new ChunkPos(1,1));
    static final String TABLE="""
        minecraft:chest{CustomName:"Prism treasury",PNXTerraLoot:{Table:"prism:treasury:v1",Entries:[
        {Id:"rare_a",Slot:4,Chance:2000,Min:1,Max:1,Item:{Name:"minecraft:diamond_sword",Damage:0s,tag:{display:{Name:"Prism blade",Lore:["Forged in crystal"]},ench:[{id:9s,lvl:3s}]}}},
        {Id:"rare_b",Slot:12,Chance:2000,Min:1,Max:1,Item:{Name:"minecraft:iron_sword",Damage:0s,tag:{display:{Name:"Keeper blade"},ench:[{id:9s,lvl:2s}]}}},
        {Id:"bread",Slot:17,Chance:10000,Min:1,Max:6,Item:{Name:"minecraft:bread"}}]}}
        """.replace("\n","");
    static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
    static IChunk loaded(Level l,ChunkPos p){IChunk c=l.getChunkIfLoaded(p.x(),p.z());check(c!=null&&c.isLoaded()&&c.isInitiated()&&c.getGenerationState()==ChunkGenerationState.COMPLETE,"not fully loaded "+p);return c;}
    @Override public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,this::start,6);}
    void start(){
        try{
            var dir=Path.of(".").toRealPath();
            check(Files.readString(dir.resolve(".r16-private-loot-fixture")).equals(dir+"\n"),"marker");
            check(getServer().getIp().equals("127.0.0.1")&&getServer().hasWhitelist()&&getServer().getOnlinePlayers().isEmpty(),"not loopback-only");
            boolean write=switch(Files.readString(dir.resolve(".r16-private-loot-phase")).trim()){case "write"->true;case "verify"->false;default->throw new AssertionError("phase");};
            var level=getServer().getDefaultLevel();
            check(level.getSeed()==20261227&&level.getGenerator().getName().equals("flat"),"non-fixture world");
            var futures=TARGETS.stream().map(p->level.requestChunkGenerationToState(p.x(),p.z(),ChunkGenerationState.COMPLETE)).toList();
            CompletableFuture.allOf(futures.toArray(CompletableFuture<?>[]::new)).whenComplete((ok,err)->getServer().getScheduler().scheduleTask(this,()->{
                try{if(err!=null)throw new AssertionError(err);check(getServer().isPrimaryThread()&&getServer().getOnlinePlayers().isEmpty(),"owner");run(level,dir,write);}
                catch(Throwable t){getLogger().error("NATIVE_LOOT_FIXTURE_FAIL",t);}
            }));
        }catch(Throwable t){getLogger().error("NATIVE_LOOT_FIXTURE_FAIL",t);}
    }
    void run(Level level,Path dir,boolean write)throws Exception{
        var store=dir.resolve("isolated-loot");if(write)Files.createDirectory(store);
        var wal=store.resolve("loot.wal");check(Files.exists(wal)!=write,"WAL mode");
        var gen=new TerraGenerator(level.getDimensionData(),Map.of("pack","overworld"));gen.setLevel(level);
        check(gen.dependencyReach()==256&&gen.getConfigPack().getStages().size()==13,"catalog not constrained");
        var h=PNXPlatform.getInstance().getWorldHandle();
        try(var j=new PlacementJournal(wal)){
            if(write)try(var sched=new CrossChunkDependencyScheduler(WORLD,j)){
                for(var anchor:TARGETS)try(var session=sched.openAnchor(anchor)){
                    var v=new PNXServerWorld(gen,level,session,WORLD);
                    for(int dx=2;dx<16;dx+=4)for(int dz=2;dz<16;dz+=4){
                        int x=anchor.x()*16+dx,z=anchor.z()*16+dz;
                        try(var root=v.beginPlacement("fixture",ROOT,Vector3Int.of(x,Y,z),Rotation.NONE)){
                            check(root.accepted(),"root guard");
                            v.setBlockState(x,Y,z,h.createBlockState(TABLE),false);
                            // A nested replacement is rolled back; the parent selected intent is retained.
                            if(dx==2&&dz==2)try(var child=v.beginNestedPlacement(ROOT)){
                                check(child.accepted(),"nested guard");
                                v.setBlockState(x,Y,z,h.createBlockState(TABLE.replace("prism:treasury:v1","prism:alternate:v1")),false);
                                child.abort();
                            }
                            check(root.commit(),"root commit");
                        }
                    }
                    v.apply(loaded(level,anchor));session.finishPopulation();
                }
                var coordinator=new ChunkFinalizationCoordinator<PnxChunkHandle>(WORLD,j,Runnable::run);
                for(var target:TARGETS){
                    var digest=coordinator.projectForLighting(target,()->new PnxChunkHandle(loaded(level,target)));
                    var handle=new PnxChunkHandle(loaded(level,target));
                    var prepared=coordinator.prepareProjected(target,()->handle,digest).join();
                    check(!prepared.alreadyApplied(),"not fresh");coordinator.persist(prepared,()->handle);
                }
            }
            int chests=0,a=0,b=0,both=0,stacks=0;Set<String> variants=new HashSet<>();
            for(var chunk:TARGETS){
                check(j.isAnchorCompleted(WORLD,chunk)&&j.isChunkApplied(WORLD,chunk,j.placementDigestFor(chunk)),"missing durable ACK");
                var rows=j.placementsFor(chunk);check(rows.size()==16,"unexpected roots "+rows.size());
                for(var row:rows){
                    check(row.blockEntities().size()==1,"unexpected actor count");
                    var i=row.blockEntities().getFirst();var expected=PnxBlockEntityNbtCodec.fromIntent(i);
                    check(!expected.contains(PnxStructureLoot.MARKER),"authored marker persisted");
                    var selected=PnxStructureLoot.resolve(row.key(),i.x(),i.y(),i.z(),"Chest",org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser.parseCompound(TABLE.substring(TABLE.indexOf('{'))));
                    check(Arrays.equals(i.payload(),PnxBlockEntityNbtCodec.toIntent(i.x(),i.y(),i.z(),"Chest",selected).payload()),"nested replacement altered selected root");
                    var c=loaded(level,chunk);var actor=c.getTile(i.x()&15,i.y(),i.z()&15);
                    check(actor instanceof BlockEntityInventoryHolder,"not real native chest");
                    var inventory=((BlockEntityInventoryHolder)actor).getInventory();
                    actor.saveNBT();
                    check(actor.getNbt().getString("CustomName").equals("Prism treasury")&&actor.getNbt().getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(expected.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"actor name/identity");
                    Map<Integer,CompoundTag> slots=new TreeMap<>();
                    for(var item:expected.getList("Items",CompoundTag.class).getAll())check(slots.put((int)item.getByte("Slot"),item)==null,"duplicate slot");
                    for(int slot=0;slot<27;slot++){
                        var actual=inventory.getItem(slot);var item=slots.get(slot);
                        if(item==null){check(actual.isNull(),"unexpected native item");continue;}
                        var want=ItemHelper.read(item.copy());
                        check(want.getId().equals(actual.getId())&&want.getCount()==actual.getCount()&&want.getCustomName().equals(actual.getCustomName())&&Arrays.equals(want.getLore(),actual.getLore()),"native stack mismatch");
                        check(Arrays.equals(Arrays.stream(want.getEnchantments()).mapToInt(e->e.getId()*100+e.getLevel()).sorted().toArray(),Arrays.stream(actual.getEnchantments()).mapToInt(e->e.getId()*100+e.getLevel()).sorted().toArray()),"native enchant mismatch");
                    }
                    chests++;stacks+=slots.size();if(slots.containsKey(4))a++;if(slots.containsKey(12))b++;if(slots.containsKey(4)&&slots.containsKey(12))both++;
                    variants.add(slots.keySet()+":"+slots.get(17).getByte("Count"));
                }
            }
            check(chests==64&&a>0&&b>0&&variants.size()>8&&stacks==64+a+b,"no actual variety");
            getLogger().info("NATIVE_LOOT_FIXTURE_PASS phase="+(write?"write":"verify")+" chests="+chests+" stacks="+stacks+" swordA="+a+" swordB="+b+" both="+both+" variants="+variants.size()+" ACK=4 liveClients=0");
        }
    }
}
