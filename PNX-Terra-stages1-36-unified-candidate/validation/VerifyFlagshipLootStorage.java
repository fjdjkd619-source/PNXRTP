package org.powernukkitx.terra.crosschunk.journal;
import java.io.*;
import java.util.*;
import java.nio.*;
import java.nio.file.*;
import java.security.*;
import java.util.zip.CRC32C;
import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.BlockAir;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.level.format.ChunkSection;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;

/** Raw native LevelDB audit on exclusive copied stopped fixture only.
 * Does not synthesize missing actors. Negative control changes one stack count or enchantment level
 * without changing WAL or durable actor hash. */
public final class VerifyFlagshipLootStorage {
    record Cell(int x,int y,int z){}
    static void must(boolean good,String msg)throws IOException{if(!good)throw new IOException(msg);}
    public static void main(String[] args)throws Exception{
        if((args.length!=4&&args.length!=5&&args.length!=6)||!Set.of("verify","mutate","mutate-enchant","mutate-trial").contains(args[0]))throw new IllegalArgumentException("verify|mutate|mutate-enchant WAL stopped-db fresh-copy [exact-wal-sha256 [expected-spawners]]");
        String expectedWalHash=args.length>=5?args[4]:"36cd6affe58855f9e7f7ea4f5aec8c86e85ced9c84bc466c60a688dec6994248";
        must(expectedWalHash.matches("[0-9a-f]{64}"),"invalid exact fixture hash");
        int expectedSpawners=args.length==6?Integer.parseInt(args[5]):2;must(expectedSpawners==1||expectedSpawners==2||expectedSpawners==4,"explicit valid spawner count");
        boolean mutate=args[0].startsWith("mutate"),mutateEnchant=args[0].equals("mutate-enchant"),mutateTrial=args[0].equals("mutate-trial");Path source=Path.of(args[2]).toRealPath(),out=Path.of(args[3]).toAbsolutePath().normalize();
        must(!out.startsWith(source)&&!Files.exists(out),"require fresh stopped DB copy outside original");
        Files.createDirectory(out);try(var stream=Files.list(source)){for(var p:stream.toList()){
            must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected DB path");Files.copy(p,out.resolve(p.getFileName()));
        }}
        byte[] rawWal=Files.readAllBytes(Path.of(args[1]));
        must(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(rawWal)).equals(expectedWalHash),"exact actor test WAL");
        PlacementRecord record=null;
        try(var in=new DataInputStream(new ByteArrayInputStream(rawWal))){
            int seq=0;while(in.available()>0){must(in.readInt()==0x50584a31,"magic");int n=in.readInt();must(n>=11&&n<=in.available()-4,"size");var p=in.readNBytes(n);var crc=new CRC32C();crc.update(p);must((int)crc.getValue()==in.readInt()&&p[0]==4&&ByteBuffer.wrap(p,2,8).getLong()==++seq,"CRC/seq");
                var event=PlacementJournal.decode(p);if(event instanceof JournalEvent.PlacementCommitted c){must(record==null,"multiple placements");record=c.record();}
            }must(seq==3&&record!=null,"wrong source");
        }
        Map<Cell,BlockEntityIntent> expected=new HashMap<>();
        for(var i:record.blockEntities())must(expected.put(new Cell(i.x(),i.y(),i.z()),i)==null,"duplicate source");
        boolean boreal=expectedSpawners==1&&record.key().structureId().equals("fantasy_snow_labyrinth");
        boolean dragon=expectedSpawners==2&&record.key().structureId().equals("fantasy_dragon_roost");
        boolean hourglass=expectedSpawners==2&&record.key().structureId().equals("fantasy_glasshouse");
        boolean astral=expectedSpawners==2&&record.key().structureId().equals("fantasy_astral_gate")&&expected.size()==11;
        boolean hollow=expectedSpawners==2&&record.key().structureId().equals("fantasy_echo_labyrinth")&&expected.size()==11;
        boolean colossus=expectedSpawners==2&&record.key().structureId().equals("fantasy_prism_engine")&&expected.size()==11;
        boolean typedTrial=boreal||dragon||hourglass||astral||hollow||colossus;
        must((expectedSpawners!=1||boreal)&&(!mutateTrial||typedTrial)&&expected.size()==(boreal?9:dragon||hourglass||astral||hollow||colossus?11:6+expectedSpawners),"expected actor count");Registries.BLOCK.init();
        int cells=0,chests=0,stacks=0,spawners=0,named=0,enchanted=0,trials=0,vaults=0;boolean changed=false;
        try(DB db=new Iq80DBFactory().open(out.toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW))){
            var read=new ReadOptions().verifyChecksums(true);
            for(var chunk:record.targetChunks()){
                int cx=chunk.x(),cz=chunk.z();var sections=new HashMap<Integer,ChunkSection>();
                for(var w:PlacementProjection.resolve(List.of(record),chunk).values()){
                    var b=w.write();int y=b.y()>>4;
                    if(!sections.containsKey(y)){var data=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,y),read);sections.put(y,data==null?null:VerifySmokePersistence.decodePhysicalSection(data,y));}
                    var section=sections.get(y);var state=section==null?BlockAir.STATE:section.getBlockState(b.x()&15,b.y()&15,b.z()&15,b.layer());
                    must(Arrays.equals(PnxBlockStateCodec.encode(state),b.canonicalState()),"physical holder block mismatch");
                    cells++;
                }
                var key=LevelDBKeyUtil.BLOCK_ENTITIES.getKey(cx,cz);var maps=new ArrayList<>(VerifyBanditTileStorage.decode(db.get(key,read)));
                for(int idx=0;idx<maps.size();idx++){
                    var actual=maps.get(idx);var pos=new Cell(actual.getInt("x"),actual.getInt("y"),actual.getInt("z"));
                    var intent=expected.remove(pos);if(intent==null)continue;var tag=PnxBlockEntityNbtCodec.fromIntent(intent);
                    must(actual.getString("id").equalsIgnoreCase(intent.type()),"raw holder type");
                    must(actual.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG).equals(tag.getString(PnxBlockEntityNbtCodec.INTENT_HASH_TAG)),"raw intent hash");
                    if(intent.type().equals("Chest")){
                        must(actual.getString("CustomName").equals(tag.getString("CustomName")),"raw chest custom name mismatch");
                        var want=new TreeMap<Integer,String>();var expectedItemTags=new TreeMap<Integer,NbtMap>();
                        for(var item:tag.getList("Items",org.powernukkitx.nbt.tag.CompoundTag.class).getAll()){
                            int slot=item.getByte("Slot");want.put(slot,item.getString("Name")+":"+item.getByte("Count"));
                            expectedItemTags.put(slot,item.contains("tag")?item.getCompound("tag").toNetwork():NbtMap.builder().build());
                        }
                        var got=new TreeMap<Integer,String>();var rawItems=actual.getList("Items",NbtType.COMPOUND);
                        for(var item:rawItems){
                            int slot=item.getByte("Slot");must(got.put(slot,item.getString("Name")+":"+item.getByte("Count"))==null,"duplicate raw slot");
                            NbtMap expectTag=expectedItemTags.get(slot);must(expectTag!=null,"unexpected raw slot "+slot);
                            NbtMap actualTag=item.containsKey("tag")?item.getCompound("tag"):NbtMap.builder().build();
                            must(Objects.equals(expectTag.get("display"),actualTag.get("display")),"raw loot display differs "+pos+" slot="+slot);
                            must(Objects.equals(expectTag.get("ench"),actualTag.get("ench")),"raw loot enchantment differs "+pos+" slot="+slot);
                            if(expectTag.containsKey("display"))named++;
                            if(expectTag.containsKey("ench"))enchanted++;
                        }
                        must(got.equals(want),"raw loot stack differs "+pos+" "+got+" != "+want);
                        chests++;stacks+=got.size();
                        if(mutate&&!mutateTrial&&!changed){
                            var items=new ArrayList<NbtMap>(rawItems);
                            if(mutateEnchant){
                                for(int j=0;j<items.size();j++){
                                    var item=items.get(j);if(!item.containsKey("tag"))continue;
                                    var itemTag=item.getCompound("tag");if(!itemTag.containsKey("ench"))continue;
                                    var enchantments=new ArrayList<NbtMap>(itemTag.getList("ench",NbtType.COMPOUND));
                                    if(enchantments.isEmpty())continue;
                                    var first=enchantments.getFirst();enchantments.set(0,first.toBuilder().putShort("lvl",(short)(first.getShort("lvl")+1)).build());
                                    items.set(j,item.toBuilder().putCompound("tag",itemTag.toBuilder().putList("ench",NbtType.COMPOUND,enchantments).build()).build());
                                    changed=true;break;
                                }
                            }else{
                                var first=items.getFirst();items.set(0,first.toBuilder().putByte("Count",(byte)(first.getByte("Count")+1)).build());changed=true;
                            }
                            if(changed){
                                maps.set(idx,actual.toBuilder().putList("Items",NbtType.COMPOUND,items).build());
                                db.put(key,VerifyBanditTileStorage.encode(maps),new WriteOptions().sync(true));
                            }
                        }
                    }else if(typedTrial&&intent.type().equals("TrialSpawner")){
                        var cfg=actual.getCompound("normal_config");var expectedCfg=tag.getCompound("normal_config");
                        must(actual.getCompound("spawn_data").getString("TypeId").equals(tag.getCompound("spawn_data").getString("TypeId"))
                            &&actual.getInt("required_player_range")==tag.getInt("required_player_range")
                            &&cfg.getInt("spawn_range")==expectedCfg.getInt("spawn_range")
                            &&cfg.getInt("ticks_between_spawn")==expectedCfg.getInt("ticks_between_spawn")
                            &&cfg.getFloat("total_mobs")==expectedCfg.getFloat("total_mobs")
                            &&cfg.getFloat("simultaneous_mobs")==expectedCfg.getFloat("simultaneous_mobs")
                            &&actual.getInt("total_mobs_spawned")==0,"raw trial config mismatch "+pos);
                        if(mutateTrial&&!changed){
                            maps.set(idx,actual.toBuilder().putCompound("normal_config",cfg.toBuilder().putFloat("total_mobs",cfg.getFloat("total_mobs")+1).build()).build());
                            db.put(key,VerifyBanditTileStorage.encode(maps),new WriteOptions().sync(true));changed=true;
                        }
                        trials++;
                    }else if(typedTrial&&intent.type().equals("Vault")){
                        var cfg=actual.getCompound("config");var expectedCfg=tag.getCompound("config");
                        must(cfg.getString("loot_table").equals(expectedCfg.getString("loot_table"))
                            &&cfg.getCompound("key_item").getString("Name").equals(expectedCfg.getCompound("key_item").getString("Name"))
                            &&cfg.getFloat("activation_range")==expectedCfg.getFloat("activation_range")
                            &&actual.getCompound("data").getList("rewarded_players",NbtType.LONG).isEmpty(),"raw vault config mismatch "+pos);
                        vaults++;
                    }else{
                        must(actual.getString("EntityIdentifier").equals(tag.getString("EntityIdentifier"))
                                && actual.getShort("SpawnCount")==1&&actual.getShort("MinSpawnDelay")==300
                                && actual.getShort("MaxNearbyEntities")==3,"raw spawner settings");
                        spawners++;
                    }
                }
            }
        }
        must(cells==(boreal?9:dragon||hourglass||astral||hollow||colossus?11:6+expectedSpawners)&&chests==((dragon||hourglass||astral||hollow||colossus)?7:6)&&stacks==((dragon||hourglass||astral||hollow||colossus)?21:18)&&spawners==expectedSpawners&&trials==(typedTrial?1:0)&&vaults==(typedTrial?1:0)&&expected.isEmpty()&&(!mutate||changed),"incomplete raw cells / actors");
        System.out.printf("%s nativeBlocks=%d chests=%d lootStacks=%d spawners=%d namedRelics=%d enchantedRelics=%d trials=%d vaults=%d unchanged WAL%n",mutate?"FLAGSHIP_LOOT_MUTATED_COPY":"FLAGSHIP_LOOT_RAW_STORAGE_PASS",cells,chests,stacks,spawners,named,enchanted,trials,vaults);
    }
}
