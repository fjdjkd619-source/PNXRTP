package org.powernukkitx.terra.crosschunk.journal;

import org.cloudburstmc.nbt.*;
import org.iq80.leveldb.*;
import org.iq80.leveldb.impl.Iq80DBFactory;
import org.powernukkitx.block.property.CommonBlockProperties;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.registry.Registries;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** Independent native DB check for exact full Stormglass trial variant.
 * Operates only on a fresh stopped marked test copy; negative changes one
 * config value but retains the original durable actor hash. */
public final class VerifyTrialVaultNativeStorage {
    record Cell(int x,int y,int z,boolean trial,String facing){}
    static void must(boolean v,String m)throws IOException{if(!v)throw new IOException(m);}
    static List<Cell> expected(){return List.of(
        new Cell(16,88,16,true,""),new Cell(14,88,10,false,"west"),
        new Cell(48,88,48,true,""),new Cell(42,88,50,false,"south"),
        new Cell(112,88,48,true,""),new Cell(114,88,54,false,"east"),
        new Cell(144,88,16,true,""),new Cell(150,88,14,false,"north"));}
    public static void main(String[] args)throws Exception{
        must(args.length==3&&Set.of("verify","mutate").contains(args[0]),"verify|mutate STOPPED_DB FRESH_COPY");
        boolean mutate=args[0].equals("mutate");Path source=Path.of(args[1]).toRealPath(),out=Path.of(args[2]).toAbsolutePath().normalize();
        must(!out.startsWith(source)&&!Files.exists(out),"fresh copy only");
        Files.createDirectory(out);try(var stream=Files.list(source)){for(var p:stream.toList()){
            must(Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS),"unexpected path");Files.copy(p,out.resolve(p.getFileName()));
        }}
        Registries.BLOCK.init();int trials=0,vaults=0;boolean changed=false;
        try(DB db=new Iq80DBFactory().open(out.toFile(),new Options().createIfMissing(false).paranoidChecks(true).compressionType(CompressionType.ZLIB_RAW))){
            var read=new ReadOptions().verifyChecksums(true);
            for(var c:expected()){
                int cx=c.x()>>4,cz=c.z()>>4,sy=c.y()>>4;
                byte[] rawSection=db.get(LevelDBKeyUtil.CHUNK_SECTION_PREFIX.getKey(cx,cz,sy),read);must(rawSection!=null,"missing raw section "+c);
                var section=VerifySmokePersistence.decodePhysicalSection(rawSection,sy);
                var state=section.getBlockState(c.x()&15,c.y()&15,c.z()&15,0);
                must(state.getIdentifier().equals(c.trial()?"minecraft:trial_spawner":"minecraft:vault"),"raw holder block "+c);
                if(!c.trial())must(state.getPropertyValue(CommonBlockProperties.MINECRAFT_CARDINAL_DIRECTION).toString().equalsIgnoreCase(c.facing()),"raw vault facing "+c+" actual="+state.getPropertyValue(CommonBlockProperties.MINECRAFT_CARDINAL_DIRECTION));
                var key=LevelDBKeyUtil.BLOCK_ENTITIES.getKey(cx,cz);
                var maps=new ArrayList<>(VerifyBanditTileStorage.decode(db.get(key,read)));
                int index=-1;for(int i=0;i<maps.size();i++){var n=maps.get(i);if(n.getInt("x")==c.x()&&n.getInt("y")==c.y()&&n.getInt("z")==c.z()){must(index<0,"duplicate raw actor");index=i;}}
                must(index>=0,"missing raw actor "+c);var n=maps.get(index);
                must(n.getString("PNXTerraIntentHash").matches("[0-9a-f]{64}"),"missing durable intent hash "+c);
                if(c.trial()){
                    var config=n.getCompound("normal_config");
                    must(n.getString("id").equalsIgnoreCase("TrialSpawner")&&n.getCompound("spawn_data").getString("TypeId").equals("minecraft:breeze"),"raw trial family "+c);
                    must(n.getInt("required_player_range")==10&&config.getInt("spawn_range")==4&&config.getInt("ticks_between_spawn")==60
                        &&config.getFloat("total_mobs")==6f&&config.getFloat("simultaneous_mobs")==2f&&n.getInt("total_mobs_spawned")==0,"raw trial config "+c);
                    if(mutate&&!changed){
                        maps.set(index,n.toBuilder().putCompound("normal_config",config.toBuilder().putFloat("total_mobs",7f).build()).build());
                        db.put(key,VerifyBanditTileStorage.encode(maps),new WriteOptions().sync(true));changed=true;
                    }trials++;
                }else{
                    var config=n.getCompound("config");
                    must(n.getString("id").equalsIgnoreCase("Vault")&&config.getString("loot_table").equals("loot_tables/chests/trial_chambers/reward.json")
                        &&config.getFloat("activation_range")==4f&&config.getCompound("key_item").getString("Name").equals("minecraft:trial_key"),"raw vault config "+c);
                    must(n.getCompound("data").getList("rewarded_players",NbtType.LONG).isEmpty(),"unexpected reward");vaults++;
                }
            }
        }
        must(trials==4&&vaults==4&&(!mutate||changed),"incomplete raw actors");
        System.out.printf("NATIVE_TRIAL_VAULT_RAW_%s trials=%d vaults=%d all 4 vault facings exact%n",mutate?"MUTATED":"PASS",trials,vaults);
    }
}
