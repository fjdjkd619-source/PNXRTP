package org.powernukkitx.terra.validation;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.blockentity.BlockEntityInventoryHolder;
import org.powernukkitx.blockentity.BlockEntityMobSpawner;
import org.powernukkitx.blockentity.BlockEntityTrialSpawner;
import org.powernukkitx.blockentity.BlockEntityVault;
import org.powernukkitx.item.Item;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.ItemHelper;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Disposable flat-world actual native actor projector; verifies real loaded chest
 * inventory and spawner configuration on write and cold server restart.
 * Not natural structure scheduling or player-nearby mob spawning. */
public final class FlagshipNativeLootProbe extends PluginBase {
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    private static List<PlacementRecord> readActorFixture()throws Exception{
        var source=Path.of("fixture/actors.wal");byte[] bytes=Files.readAllBytes(source);
        require(bytes.length<1024*1024,"bounded actor fixture");
        String hash=HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(bytes));
        require(hash.equals(System.getProperty("rift.loot.wal.sha256")),"wrong exact fixture WAL");
        var decode=PlacementJournal.class.getDeclaredMethod("decode",byte[].class);decode.setAccessible(true);
        List<JournalEvent> frames=new ArrayList<>();
        try(var in=new java.io.DataInputStream(new java.io.ByteArrayInputStream(bytes))){
            while(in.available()>0){
                require(in.readInt()==0x50584A31,"WAL magic");int n=in.readInt();require(n>=11&&n<=in.available()-4,"WAL size");
                byte[] frame=in.readNBytes(n);var crc=new java.util.zip.CRC32C();crc.update(frame);
                require((int)crc.getValue()==in.readInt()&&frame[0]==4,"WAL CRC/version");
                require(java.nio.ByteBuffer.wrap(frame,2,8).getLong()==frames.size()+1,"WAL sequence");
                frames.add((JournalEvent)decode.invoke(null,(Object)frame));
            }
        }
        require(frames.size()==3&&frames.get(0) instanceof JournalEvent.AnchorStarted&&frames.get(1) instanceof JournalEvent.PlacementCommitted&&frames.get(2) instanceof JournalEvent.AnchorCompleted,"fixture anchor lifecycle");
        return List.of(((JournalEvent.PlacementCommitted)frames.get(1)).record());
    }
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try {
                boolean write=Boolean.getBoolean("rift.loot.write");
                var level=getServer().getDefaultLevel();require(level.getGenerator().getName().equals("flat"),"disposable flat level required");
                // The compiled actor-only WAL was already cold reopened in the
                // detached witness. Read its exact CRC-checked three frames here
                // without opening another journal under the running server's heap.
                List<PlacementRecord> records=readActorFixture();
                int expectedSpawners=Integer.getInteger("rift.loot.spawners",2);
                boolean boreal=Boolean.getBoolean("rift.loot.boreal");
                boolean dragon=Boolean.getBoolean("rift.loot.dragon");
                boolean hourglass=Boolean.getBoolean("rift.loot.hourglass");
                boolean astral=Boolean.getBoolean("rift.loot.astral");
                boolean hollow=Boolean.getBoolean("rift.loot.hollow");
                boolean colossus=Boolean.getBoolean("rift.loot.colossus");
                boolean typedTrial=boreal||dragon||hourglass||astral||hollow||colossus;
                require((boreal?1:0)+(dragon?1:0)+(hourglass?1:0)+(astral?1:0)+(hollow?1:0)+(colossus?1:0)<=1,"exclusive typed fixture");
                if(typedTrial)require(Files.readString(Path.of(".pnxterra-boreal-fixture")).equals("boreal-actor-fixture-v1\n"+Path.of("").toRealPath()+"\n")
                    &&getServer().getOnlinePlayers().isEmpty(),"marked actor-only private fixture");
                require(records.size()==1 && (boreal?expectedSpawners==1&&records.getFirst().blockEntities().size()==9
                    &&records.getFirst().key().structureId().equals("fantasy_snow_labyrinth"):dragon?expectedSpawners==2&&records.getFirst().blockEntities().size()==11&&records.getFirst().key().structureId().equals("fantasy_dragon_roost"):hourglass?expectedSpawners==2&&records.getFirst().blockEntities().size()==11&&records.getFirst().key().structureId().equals("fantasy_glasshouse"):astral?expectedSpawners==2&&records.getFirst().blockEntities().size()==11&&records.getFirst().key().structureId().equals("fantasy_astral_gate"):hollow?expectedSpawners==2&&records.getFirst().blockEntities().size()==11&&records.getFirst().key().structureId().equals("fantasy_echo_labyrinth"):colossus?expectedSpawners==2&&records.getFirst().blockEntities().size()==11&&records.getFirst().key().structureId().equals("fantasy_prism_engine"):(expectedSpawners==2||expectedSpawners==4)&&records.getFirst().blockEntities().size()==6+expectedSpawners),"wrong fixture data");
                var record=records.getFirst();
                Map<ChunkPos,CompletableFuture<IChunk>> pending=new TreeMap<>();
                for(var target:record.targetChunks()) pending.put(target,level.requestChunkGenerationToState(target.x(),target.z(),ChunkGenerationState.COMPLETE));
                CompletableFuture.allOf(pending.values().toArray(CompletableFuture[]::new)).whenComplete((none,failure)->{
                    if(failure!=null){getLogger().error("RIFT_LOOT_FAILURE",failure);return;}
                    getServer().getScheduler().scheduleTask(this,()->{
                        try{
                            int chests=0,stacks=0,spawners=0,named=0,enchanted=0,trials=0,vaults=0;
                            for(var entry:pending.entrySet()){
                                var target=entry.getKey();var chunk=entry.getValue().join();
                                require(chunk.isInitiated()&&chunk.isLoaded(),"native target not initiated");
                                var winners=PlacementProjection.resolveBlockEntities(records,target);
                                if(write){
                                    for(var b:record.writes())if(b.chunk().equals(target)){
                                        chunk.setBlockState(b.x()&15,b.y(),b.z()&15,PnxBlockStateCodec.decode(b.canonicalState()),b.layer());
                                    }
                                    PnxBlockEntityIntentApplier.apply(chunk,winners);
                                }
                                for(var win:winners.values()){
                                    var intent=win.intent();var tag=PnxBlockEntityNbtCodec.fromIntent(intent);
                                    var holder=chunk.getTile(intent.x()&15,intent.y(),intent.z()&15);
                                    require(holder!=null,"missing native actor "+intent.x()+","+intent.y()+","+intent.z());
                                    holder.saveNBT();
                                    if(typedTrial){
                                        var bw=record.writes().stream().filter(b->b.x()==intent.x()&&b.y()==intent.y()&&b.z()==intent.z()).findFirst().orElseThrow();
                                        require(chunk.getBlockState(intent.x()&15,intent.y(),intent.z()&15,bw.layer()).equals(PnxBlockStateCodec.decode(bw.canonicalState())),"native full block property mismatch");
                                    }
                                    require(holder.getNbt().getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(tag.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"durable actor hash");
                                    if(intent.type().equals("Chest")){
                                        require(holder instanceof BlockEntityInventoryHolder,"not real chest inventory");
                                        require(holder.getNbt().getString("CustomName").equals(tag.getString("CustomName")),"actual chest name mismatch");
                                        var inventory=((BlockEntityInventoryHolder)holder).getInventory();
                                        for(var expected:tag.getList("Items",CompoundTag.class).getAll()){
                                            var item=ItemHelper.read(expected);var actual=inventory.getItem(expected.getByte("Slot"));
                                            require(item.getId().equals(actual.getId())&&item.getCount()==actual.getCount(),"actual game inventory mismatch");
                                            require(item.getCustomName().equals(actual.getCustomName()),"actual game item name mismatch");
                                            require(Arrays.equals(item.getLore(),actual.getLore()),"actual game item lore mismatch");
                                            var expectedEnchants=new TreeMap<Integer,Integer>();
                                            var actualEnchants=new TreeMap<Integer,Integer>();
                                            for(var ench:item.getEnchantments())require(expectedEnchants.put(ench.getId(),ench.getLevel())==null,"duplicate expected enchantment");
                                            for(var ench:actual.getEnchantments())require(actualEnchants.put(ench.getId(),ench.getLevel())==null,"duplicate loaded enchantment");
                                            require(expectedEnchants.equals(actualEnchants),"actual game item enchantment mismatch");
                                            if(item.hasCustomName())named++;
                                            if(!expectedEnchants.isEmpty())enchanted++;
                                            stacks++;
                                        }
                                        chests++;
                                    }else if(typedTrial&&holder instanceof BlockEntityTrialSpawner trial){
                                        require(trial.getSpawnEntityType().equals((dragon||hourglass||astral||hollow||colossus)?"minecraft:breeze":"minecraft:stray")&&org.powernukkitx.registry.Registries.ENTITY.getEntityNetworkId(trial.getSpawnEntityType())>0,"Boreal native trial mob");
                                        var n=trial.getNbt();var cfg=n.getCompound("normal_config");
                                        require(n.getInt("required_player_range")==10&&cfg.getInt("spawn_range")==4&&cfg.getInt("ticks_between_spawn")==60
                                            &&cfg.getFloat("total_mobs")==6f&&cfg.getFloat("simultaneous_mobs")==2f&&n.getInt("total_mobs_spawned")==0,"Boreal trial native config");
                                        trials++;
                                    }else if(typedTrial&&holder instanceof BlockEntityVault vault){
                                        require(vault.getLootTable().equals("loot_tables/chests/trial_chambers/reward.json")
                                            &&vault.matchesKey(Item.get("minecraft:trial_key"),false)&&!vault.matchesKey(Item.get("minecraft:diamond"),false)
                                            &&vault.getRewardedPlayers().isEmpty(),"Boreal real vault key/loot config");
                                        vaults++;
                                    }else{
                                        require(holder instanceof BlockEntityMobSpawner,"not real spawner");
                                        require(org.powernukkitx.registry.Registries.ENTITY.getEntityNetworkId(tag.getString("EntityIdentifier"))>0,"spawner entity not registered in actual Server");
                                        require(holder.getNbt().getString("EntityIdentifier").equals(tag.getString("EntityIdentifier"))
                                                && holder.getNbt().getShort("SpawnCount")==1
                                                && holder.getNbt().getShort("MinSpawnDelay")==300
                                                && holder.getNbt().getShort("MaxNearbyEntities")==3,"actual spawner configuration mismatch");
                                        spawners++;
                                    }
                                }
                                if(write){if(typedTrial)((LevelDBProvider)level.getProvider()).getStorage().writeChunkDurable(chunk);else level.getProvider().saveChunk(target.x(),target.z(),chunk);}
                            }
                            require(chests==((dragon||hourglass||astral||hollow||colossus)?7:6)&&stacks==((dragon||hourglass||astral||hollow||colossus)?21:18)&&spawners==expectedSpawners&&trials==(typedTrial?1:0)&&vaults==(typedTrial?1:0),"actor totals");
                            getLogger().info("RIFT_NATIVE_LOOT_"+(write?"WRITE":"RESTART")+"_PASS chests="+chests+" stacks="+stacks+" spawners="+spawners+" namedRelics="+named+" enchantedRelics="+enchanted+" trials="+trials+" vaults="+vaults);
                        }catch(Throwable problem){getLogger().error("RIFT_LOOT_FAILURE",problem);}
                    });
                });
            }catch(Throwable problem){getLogger().error("RIFT_LOOT_FAILURE",problem);}
        },1);
    }
}
