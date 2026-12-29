package org.powernukkitx.terra;
import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.blockentity.*;
import org.powernukkitx.item.Item;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Test-only native trial actor fixture: actual compiled TerraScript inline
 * metadata -> typed projection -> native LevelDB -> cold actor state.
 * No players, no natural placement, no simulated encounter victory. */
public final class NativeTrialVaultFixture extends PluginBase {
    static void must(boolean v,String m){if(!v)throw new AssertionError(m);}
    static final String ROOT="pnxterra_stormglass_trial_fixture";
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-trial-fixture")).equals("trial-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked private fixture only");
                must(getServer().getOnlinePlayers().isEmpty(),"no actual players");
                var level=getServer().getDefaultLevel();must(level.getGenerator().getName().equals("flat"),"private flat world");
                var platform=PNXPlatform.getInstance();var loaded=platform.getConfigRegistry().entries();must(loaded.size()==1,"pack");
                var pack=loaded.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);
                boolean full=Boolean.getBoolean("pnxterra.trial.full");
                String root=full?"fantasy_ashen_sky_observatory":ROOT;
                var script=pack.getRegistry(Structure.class).getByID(root).orElseThrow();
                var handle=platform.getWorldHandle();
                List<PlacementRecord> records=new ArrayList<>();
                for(var rotation:Rotation.values()){
                    int x=rotation.ordinal()*32+32,z=32;
                    var rec=new ExactGeometryProbe.Recorder(pack,generator,handle.air(),handle.createBlockState("minecraft:stone"),20261228L);
                    var world=(WritableWorld)Proxy.newProxyInstance(getClass().getClassLoader(),new Class<?>[]{WritableWorld.class},rec);
                    must(script.generate(Vector3Int.of(x,96,z),world,new Random(20261228),rotation),"native trial script failed");
                    must(rec.writes.size()==(full?248830:2)&&rec.failure.isEmpty(),"exact compiled fixture geometry");
                    List<BlockWrite> writes=new ArrayList<>();List<BlockEntityIntent> intents=new ArrayList<>();
                    for(var e:rec.writes.entrySet()){
                        var p=e.getKey();if(full&&!(e.getValue() instanceof PNXBlockEntityState))continue;
                        must(e.getValue() instanceof PNXBlockEntityState,"not inline NBT state");
                        var s=(PNXBlockEntityState)e.getValue();var raw=(org.powernukkitx.block.BlockState)s.getHandle();
                        must(raw.toBlock() instanceof BlockEntityHolder<?>,"not real typed holder");
                        var holder=(BlockEntityHolder<?>)raw.toBlock();
                        if(full&&(raw.toBlock() instanceof org.powernukkitx.block.BlockChest||raw.toBlock() instanceof org.powernukkitx.block.BlockVault)){
                            String expected=switch(rotation){case NONE->"north";case CW_90->"west";case CW_180->"south";case CCW_90->"east";};
                            var actual=raw.getPropertyValue(org.powernukkitx.block.property.CommonBlockProperties.MINECRAFT_CARDINAL_DIRECTION);
                            must(expected.equalsIgnoreCase(actual.toString()),"actual compiled rotated front "+raw.getIdentifier()+" "+rotation+" "+actual);
                        }
                        if(full&&!(raw.toBlock() instanceof org.powernukkitx.block.BlockTrialSpawner)&&!(raw.toBlock() instanceof org.powernukkitx.block.BlockVault))continue;
                        var tag=SpongeSnbtParser.parseCompound(s.snbt());
                        intents.add(PnxBlockEntityNbtCodec.toIntent(p.x(),p.y(),p.z(),holder.getBlockEntityType(),tag));
                        writes.add(new BlockWrite(p.x(),p.y(),p.z(),0,PnxBlockStateCodec.encode(raw)));
                    }
                    must(writes.size()==2&&intents.size()==2,"actual 2 trial/vault actors");
                    var key=new PlacementKey("stormglass-trial-private",20261228,new ChunkPos(x>>4,z>>4),"trial_fixture",root,x,96,z,rotation.ordinal(),0);
                    var record=new PlacementRecord(key,writes,intents,List.of());record.verifyDependencyReach(256);records.add(record);
                }
                Map<ChunkPos,CompletableFuture<IChunk>> pending=new TreeMap<>();
                for(var record:records)for(var target:record.targetChunks())pending.computeIfAbsent(target,t->level.requestChunkGenerationToState(t.x(),t.z(),ChunkGenerationState.COMPLETE));
                boolean write=Boolean.getBoolean("pnxterra.trial.write");
                CompletableFuture.allOf(pending.values().toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                    try{
                        if(error!=null)throw new IllegalStateException("normal chunk generation",error);
                        int trials=0,vaults=0;
                        for(var entry:pending.entrySet()){
                            var target=entry.getKey();var chunk=entry.getValue().join();
                            var winners=PlacementProjection.resolveBlockEntities(records,target);
                            if(write){
                                for(var record:records)for(var b:record.writes())if(b.chunk().equals(target))chunk.setBlockState(b.x()&15,b.y(),b.z()&15,PnxBlockStateCodec.decode(b.canonicalState()),b.layer());
                                PnxBlockEntityIntentApplier.apply(chunk,winners);
                            }
                            for(var win:winners.values()){
                                var intent=win.intent();var tag=PnxBlockEntityNbtCodec.fromIntent(intent);
                                var actor=chunk.getTile(intent.x()&15,intent.y(),intent.z()&15);must(actor!=null,"missing actor");
                                actor.saveNBT();var n=actor.getNbt();must(n.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(tag.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"actor receipt lost");
                                if(actor instanceof BlockEntityTrialSpawner trial){
                                    must(trial.getSpawnEntityType().equals("minecraft:breeze"),"wrong native trial mob");
                                    must(org.powernukkitx.registry.Registries.ENTITY.getEntityNetworkId(trial.getSpawnEntityType())>0,"mob unregistered");
                                    must(n.getInt("required_player_range")==10&&n.getCompound("normal_config").getInt("spawn_range")==4
                                        &&n.getCompound("normal_config").getInt("ticks_between_spawn")==60&&n.getCompound("normal_config").getFloat("total_mobs")==6f
                                        &&n.getCompound("normal_config").getFloat("simultaneous_mobs")==2f,"native trial config lost");
                                    must(n.getInt("total_mobs_spawned")==0,"unexpected encounter without players");trials++;
                                }else if(actor instanceof BlockEntityVault vault){
                                    must(vault.getLootTable().equals("loot_tables/chests/trial_chambers/reward.json")
                                        &&vault.getKeyItem().getId().equals("minecraft:trial_key")&&vault.getActivationRange()==4f,"native vault config lost");
                                    must(vault.matchesKey(Item.get("minecraft:trial_key"),false)&&!vault.matchesKey(Item.get("minecraft:diamond"),false),"native key refusal");
                                    must(vault.getRewardedPlayers().isEmpty(),"unexpected reward without players");
                                    if(Boolean.getBoolean("pnxterra.trial.roll")){
                                        must(vault.getItemsToEject().isEmpty(),"private diagnostic expected no pending rewards");
                                        var rng=org.powernukkitx.utils.random.RandomSourceProvider.create(20261228L+intent.x()*31L+intent.z());
                                        must(vault.populateItemsToEject(rng,false),"native vault loot draw failed");
                                        var items=vault.getItemsToEject();must(!items.isEmpty()&&items.size()==vault.getTotalEjectionsNeeded()&&items.stream().noneMatch(Item::isNull),"invalid actual native vault loot");
                                        must(!vault.populateItemsToEject(rng,false),"duplicated pending vault reward");
                                        getLogger().info("NATIVE_TRIAL_VAULT_LOOT_DRAW "+intent.x()+","+intent.z()+" "+items.stream().map(i->i.getId()+":"+i.getCount()).toList());
                                        vault.clearPendingRewards();must(vault.getItemsToEject().isEmpty()&&vault.getRewardedPlayers().isEmpty(),"private roll cleanup");
                                    }
                                    vaults++;
                                }else throw new AssertionError("incorrect actor "+actor.getClass());
                            }
                            if(write)((LevelDBProvider)level.getProvider()).getStorage().writeChunkDurable(chunk);
                        }
                        must(trials==4&&vaults==4,"typed actor totals");
                        getLogger().info("NATIVE_TRIAL_VAULT_"+(write?"WRITE":"RESTART")+"_PASS four Breeze trial spawners, four vaults, four native key checks; no player encounter");
                    }catch(Throwable failure){getLogger().error("TRIAL_VAULT_FIXTURE_FAILURE",failure);}
                }));
            }catch(Throwable failure){getLogger().error("TRIAL_VAULT_FIXTURE_FAILURE",failure);}
        },20);
    }
}
