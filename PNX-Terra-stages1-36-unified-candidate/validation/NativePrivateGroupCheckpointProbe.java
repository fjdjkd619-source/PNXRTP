package org.powernukkitx.terra.validation;

import org.cloudburstmc.nbt.NbtMap;
import org.cloudburstmc.nbt.NbtType;
import org.cloudburstmc.nbt.NbtUtils;
import org.iq80.leveldb.*;
import org.powernukkitx.block.*;
import org.powernukkitx.blockentity.BlockEntity;
import org.powernukkitx.blockentity.BlockEntityChest;
import org.powernukkitx.entity.Entity;
import org.powernukkitx.entity.item.EntityArmorStand;
import org.powernukkitx.item.Item;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.*;
import org.powernukkitx.level.format.leveldb.LevelDBActorStorage;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.math.Vector3;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.registry.Registries;
import io.netty.buffer.Unpooled;

import java.io.ByteArrayInputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/**
 * Test-only private six-chunk group. Real generated chunks are reentered into
 * the publication fence ONLY in a new marked headless fixture with no clients.
 * This is a storage primitive test, not a production scheduler/effect migration.
 */
public final class NativePrivateGroupCheckpointProbe extends PluginBase {
    public static final int[][] COORDS={{-1,0},{0,-1},{0,0},{0,1},{1,0},{1,1}};
    static final int Y=190;
    static final String KEY="pnxterra:private-group-probe-v1";
    static final BlockState STONE=BlockStone.PROPERTIES.getDefaultState(),GOLD=BlockGoldBlock.PROPERTIES.getDefaultState();
    private Level.ChunkPrewarmView retain;
    static void must(boolean condition,String reason){if(!condition)throw new AssertionError(reason);}
    @Override public void onDisable(){if(retain!=null)retain.close();}
    @Override public void onEnable(){
        getServer().getScheduler().scheduleDelayedTask(this,()->{
            try{
                must(Files.readString(Path.of(".pnxterra-private-group-fixture")).equals("private-group-fixture-v1\n"+Path.of("").toRealPath()+"\n"),"marked fresh copy only");
                Level level=getServer().getDefaultLevel();
                must(level.getName().equals("world")&&level.getSeed()==20261228&&level.getDimension()==0,"fixture world");
                must(getServer().getOnlinePlayers().isEmpty(),"no real players in private group diagnostic");
                List<CompletableFuture<IChunk>> futures=new ArrayList<>();
                for(int[] p:COORDS)futures.add(level.requestChunkGenerationToState(p[0],p[1],ChunkGenerationState.COMPLETE));
                CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)).whenComplete((nil,error)->getServer().getScheduler().scheduleTask(this,()->{
                    if(error!=null){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",error);return;}
                    try{runMode(level,futures.stream().map(CompletableFuture::join).toList());}
                    catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
                }));
            }catch(Throwable failure){getLogger().error("PRIVATE_GROUP_PROBE_FAILURE",failure);}
        },20);
    }

    private void privateGroup(Level level,List<IChunk> group)throws Exception{
        retain=level.beginChunkPrewarm();
        for(IChunk item:group){
            must(item instanceof Chunk,"concrete chunk");
            Chunk chunk=(Chunk)item;
            must(retain.retainLoadedChunk(chunk.getX(),chunk.getZ()),"retained exact participant");
            must(level.isChunkInUse(Level.chunkHash(chunk.getX(),chunk.getZ())),"owner reference");
            must(chunk.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION),"diagnostic private reentry");
            must(chunk.beginGenerationPublication()&&chunk.isGenerationPublicationPending()&&!chunk.isAvailable(),"private publication fence");
        }
    }

    private void runMode(Level level,List<IChunk> group)throws Exception{
        var storage=((LevelDBProvider)group.getFirst().getProvider()).getStorage();
        String mode=System.getProperty("pnxterra.privategroup.mode","");
        if(mode.equals("inspect-old")||mode.equals("inspect-new")){
            String phase=mode.equals("inspect-old")?"old":"new";
            verifyRaw(storage.getDb(),group.getFirst().getDimensionData(),phase);
            verifyLive(group,phase);
            getLogger().info("PRIVATE_GROUP_COLD_PASS phase="+phase);return;
        }

        if(mode.equals("seed")){
            privateGroup(level,group);
            for(IChunk c:group)seedChunk(c);
            storage.writePrivateGenerationGroupDurable(group);
            verifyRaw(storage.getDb(),group.getFirst().getDimensionData(),"old");
            getLogger().info("PRIVATE_GROUP_BASELINE_DURABLE six chunks six chests six actors");return;
        }

        verifyRaw(storage.getDb(),group.getFirst().getDimensionData(),"old");
        verifyLive(group,"old");
        privateGroup(level,group);
        for(IChunk c:group)mutateChunk(c);

        if(mode.equals("serializer-fault")){
            // Fail AFTER tile and first terrain key were staged. The real
            // Chunk.batchProcess historically catches the callback exception,
            // so a strict checkpoint can otherwise return with a partial batch.
            IChunk chosen=group.getFirst();
            byte[] finalization=LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(
                    chosen.getX(),chosen.getZ(),chosen.getDimensionData());
            RuntimeException injected=new IllegalStateException("INJECTED_TERRAIN_SERIALIZATION_FAULT");
            int[] staged={0},hits={0};
            boolean refused=false;
            try(var batch=new org.powernukkitx.level.format.leveldb.WriteBatchHelper(){
                @Override public WriteBatch put(byte[] key,byte[] value){
                    if(Arrays.equals(key,finalization)){hits[0]++;throw injected;}
                    staged[0]++;return super.put(key,value);
                }
            }){
                try{org.powernukkitx.level.format.leveldb.LevelDBChunkSerializer.INSTANCE.serializeGenerationCheckpoint(batch,chosen);}
                catch(RuntimeException actual){
                    must(actual==injected || actual.getCause()==injected,"wrong propagated error");
                    refused=true;
                }
            }
            must(hits[0]==1&&staged[0]>=2,"fault must occur inside actual terrain serialization");
            verifyRaw(storage.getDb(),chosen.getDimensionData(),"old");
            getLogger().info(refused?"PRIVATE_GROUP_STRICT_TERRAIN_REFUSED":"PRIVATE_GROUP_STRICT_TERRAIN_SWALLOWED");
            pauseForKill();return;
        }

        if(mode.equals("precommit")){
            // Deliberately exercise both ordinary save entry points while all
            // six chunks contain changed private blocks/chests/live actors.
            LevelDBProvider provider=(LevelDBProvider)group.getFirst().getProvider();
            provider.saveChunks(group);
            for(IChunk c:group)provider.saveChunk(c.getX(),c.getZ(),c);
            verifyRaw(storage.getDb(),group.getFirst().getDimensionData(),"old");
            getLogger().info("PRIVATE_GROUP_PRECOMMIT_OLD_RAW_FENCED");
            pauseForKill();return;
        }
        if(mode.equals("negative")){
            List<IChunk> duplicate=new ArrayList<>(group);duplicate.add(group.getFirst());
            refuse(()->storage.writePrivateGenerationGroupDurable(duplicate),"duplicate");
            // Refuse a non-private participant even though it is retained/COMPLETE.
            Chunk last=(Chunk)group.getLast();
            must(last.confirmGenerationPublication(),"negative public participant");
            refuse(()->storage.writePrivateGenerationGroupDurable(group),"public participant");
            must(last.compareAndSetGenerationState(ChunkGenerationState.COMPLETE,ChunkGenerationState.NEEDS_COMPLETION)&&last.beginGenerationPublication(),"restore private test fence");
            // Actual persisted actor ID: group cannot consume global, unbound deletions.
            Entity actor=ownedActor(group.getFirst());
            storage.queueActorDeletion(actor.uniqueIdLong());
            refuse(()->storage.writePrivateGenerationGroupDurable(group),"uncertified actor deletion");
            verifyRaw(storage.getDb(),group.getFirst().getDimensionData(),"old");
            getLogger().info("PRIVATE_GROUP_NEGATIVE_REFUSED_THREE_OLD_RAW");
            pauseForKill();return;
        }
        must(mode.equals("postcommit"),"unknown mode");
        storage.writePrivateGenerationGroupDurable(group);
        verifyRaw(storage.getDb(),group.getFirst().getDimensionData(),"new");
        verifyLive(group,"new");
        for(IChunk c:group)must(((Chunk)c).isGenerationPublicationPending()&&!((Chunk)c).isAvailable(),"storage checkpoint did not publish");
        getLogger().info("PRIVATE_GROUP_POSTCOMMIT_NEW_RAW_FENCED");
        pauseForKill();
    }

    @FunctionalInterface interface Action{void run()throws Exception;}
    void refuse(Action call,String label)throws Exception{
        try{call.run();throw new AssertionError("accepted invalid "+label);}
        catch(IllegalArgumentException|java.io.IOException expected){getLogger().info("PRIVATE_GROUP_REFUSED "+label);}
    }
    void pauseForKill()throws Exception{
        // Bounded isolated control only, no server/player world is in use.
        Thread.sleep(10000);throw new AssertionError("diagnostic SIGKILL did not arrive");
    }

    static String label(IChunk c,String phase){return "group-"+c.getX()+"-"+c.getZ()+"-"+phase;}
    static String label(int x,int z,String phase){return "group-"+x+"-"+z+"-"+phase;}
    static BlockEntityChest ownedChest(IChunk c){
        return c.getBlockEntities().values().stream().filter(e->e instanceof BlockEntityChest&&e.getFloorX()==c.getX()*16+6&&e.getFloorY()==Y&&e.getFloorZ()==c.getZ()*16+8)
                .map(e->(BlockEntityChest)e).findFirst().orElseThrow(()->new AssertionError("native chest absent"));
    }
    static Entity ownedActor(IChunk c){
        return c.getEntities().values().stream().filter(e->e instanceof EntityArmorStand&&e.getNameTag().startsWith("group-"+c.getX()+"-"+c.getZ()+"-"))
                .findFirst().orElseThrow(()->new AssertionError("native actor absent"));
    }

    void seedChunk(IChunk c){
        must(!c.getExtraData().contains(KEY),"not fresh probe world");
        for(int x=3;x<=10;x++)for(int z=6;z<=10;z++)c.setBlockState(x,Y-1,z,STONE,0);
        c.setBlockState(4,Y,8,STONE,0);c.setBlockState(6,Y,8,BlockChest.PROPERTIES.getDefaultState(),0);
        int x=c.getX()*16,z=c.getZ()*16;
        var nbt=new CompoundTag().putString("id",BlockEntity.CHEST).putInt("x",x+6).putInt("y",Y).putInt("z",z+8);
        var chest=(BlockEntityChest)BlockEntity.createBlockEntity(BlockEntity.CHEST,c,nbt);
        must(chest!=null,"native chest creation");chest.setName(label(c,"old"));chest.getInventory().setItem(4,Item.get("minecraft:emerald",0,1));
        var armor=Entity.createEntity(Entity.ARMOR_STAND,c,Entity.getDefaultNBT(new Vector3(x+8.5,Y,z+8.5)));
        must(armor instanceof EntityArmorStand&&armor.chunk==c,"native entity creation");armor.setNameTag(label(c,"old"));
        c.getExtraData().putString(KEY,label(c,"old"));c.setChanged();
    }
    void mutateChunk(IChunk c){
        c.setBlockState(4,Y,8,GOLD,0);
        var chest=ownedChest(c);
        var actor=ownedActor(c);
        if(c.getX()==0&&c.getZ()==0){
            // Exact red reproduction: legacy autosave captured old payloads.
            // A private durability checkpoint must serialize current NBT, not
            // consume these older snapshots.
            chest.saveNBT();chest.serializationSnapshot=chest.getNbt().copy();
            actor.saveNBT();actor.serializationSnapshot=actor.getNbt().copy();
            getLogger().info("PRIVATE_GROUP_STALE_AUTOSAVE_SNAPSHOTS_INJECTED_CENTER");
        }
        chest.setName(label(c,"new"));chest.getInventory().setItem(4,Item.get("minecraft:emerald",0,2));
        actor.setNameTag(label(c,"new"));
        c.getExtraData().putString(KEY,label(c,"new"));c.setChanged();
    }
    static void verifyLive(List<IChunk> group,String phase){
        int count=phase.equals("old")?1:2;
        String id=phase.equals("old")?"minecraft:stone":"minecraft:gold_block";
        for(var c:group){
            must(c.getBlockState(4,Y,8,0).getIdentifier().equals(id),"live solid");
            must(c.getExtraData().getString(KEY).equals(label(c,phase)),"live phase");
            var chest=ownedChest(c);must(chest.getName().equals(label(c,phase)),"live chest label");
            var item=chest.getInventory().getItem(4);must(item.getId().equals("minecraft:emerald")&&item.getCount()==count,"live inventory");
            must(ownedActor(c).getNameTag().equals(label(c,phase)),"live actor label");
        }
    }

    public static void verifyRaw(DB db,org.powernukkitx.level.DimensionData dim,String phase)throws Exception{
        var reads=new ReadOptions().verifyChecksums(true);
        int wantCount=phase.equals("old")?1:2;
        String wantBlock=phase.equals("old")?"minecraft:stone":"minecraft:gold_block";
        Set<Long> uniqueActors=new HashSet<>();
        for(int[] p:COORDS){
            int x=p[0],z=p[1];String name=label(x,z,phase);
            byte[] finalState=db.get(LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(x,z,dim),reads);
            must(finalState!=null&&finalState.length==4&&finalState[0]==2,"raw finalized state");
            byte[] rawExtra=db.get(LevelDBKeyUtil.PNX_EXTRA_DATA.getKey(x,z,dim),reads);
            try(var reader=NbtUtils.createReader(new ByteArrayInputStream(rawExtra))){
                must(reader.readTag() instanceof NbtMap n&&n.getString(KEY).equals(name),"raw group marker "+name);
            }
            byte[] data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(x,z,Y>>4,dim),reads);must(data!=null,"raw section");
            var buf=Unpooled.wrappedBuffer(data);
            try{
                int version=buf.readUnsignedByte(),layers=buf.readUnsignedByte(),sy=buf.readByte();
                must(version==9&&sy==Y>>4&&layers>=1&&layers<=2,"raw v9 section");
                var section=new ChunkSection((byte)sy);
                for(int l=0;l<layers;l++)section.blockLayer()[l].readFromStoragePersistent(buf,hash->{
                    BlockState state=Registries.BLOCKSTATE.get(hash);must(state!=null&&!state.getIdentifier().equals("minecraft:unknown"),"unknown native state");return state;
                });
                must(!buf.isReadable(),"raw section trailing bytes");
                must(section.getBlockState(4,Y&15,8,0).getIdentifier().equals(wantBlock),"raw group block "+name);
                must(section.getBlockState(6,Y&15,8,0).getIdentifier().equals("minecraft:chest"),"raw chest block");
            }finally{buf.release();}
            byte[] tags=db.get(LevelDBKeyUtil.BLOCK_ENTITIES.getKey(x,z,dim),reads);must(tags!=null,"raw block entity");
            boolean found=false;
            try(var input=new ByteArrayInputStream(tags);var reader=NbtUtils.createReaderLE(input)){
                while(input.available()>0){
                    Object value=reader.readTag();must(value instanceof NbtMap,"raw block entity map");
                    NbtMap n=(NbtMap)value;
                    if(n.getInt("x")==x*16+6&&n.getInt("y")==Y&&n.getInt("z")==z*16+8){
                        must(!found&&n.getString("id").equalsIgnoreCase("Chest")&&n.getString("CustomName").equals(name),"raw chest label expected="+name+" actual="+n.getString("CustomName"));
                        var items=n.getList("Items",NbtType.COMPOUND);must(items.size()==1,"raw chest items");
                        var item=items.getFirst();must(item.getByte("Slot")==4&&item.getString("Name").equals("minecraft:emerald")&&item.getByte("Count")==wantCount,"raw chest stack");found=true;
                    }
                }
            }
            must(found,"missing raw chest");
            var ids=LevelDBActorStorage.readDigest(db.get(LevelDBActorStorage.getDigestKey(x,z,dim),reads));
            boolean actorFound=false;for(long id:ids){
                byte[] tag=db.get(LevelDBActorStorage.getActorKey(id),reads);must(tag!=null,"raw actor digest dangling");
                try(var reader=NbtUtils.createReaderLE(new ByteArrayInputStream(tag))){
                    Object value=reader.readTag();must(value instanceof NbtMap,"raw actor map");
                    NbtMap n=(NbtMap)value;
                    if(n.getString("CustomName").equals(name)){
                        must(!actorFound&&uniqueActors.add(id),"duplicate group actor identity");actorFound=true;
                    }
                }
            }
            must(actorFound,"raw group entity missing "+name);
        }
        must(uniqueActors.size()==6,"six unique native actor identities");
    }
}
