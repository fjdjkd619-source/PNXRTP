package org.powernukkitx.terra;

import com.dfsek.terra.api.structure.Structure;
import com.dfsek.terra.api.util.Rotation;
import com.dfsek.terra.api.util.vector.Vector3Int;
import com.dfsek.terra.api.world.WritableWorld;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.block.BlockEntityHolder;
import org.powernukkitx.nbt.tag.CompoundTag;
import org.powernukkitx.utils.ItemHelper;
import org.powernukkitx.terra.delegate.PNXBlockEntityState;
import org.powernukkitx.terra.crosschunk.journal.*;
import org.powernukkitx.terra.crosschunk.journal.pnx.*;
import org.powernukkitx.terra.crosschunk.state.SpongeSnbtParser;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/** Compile and evaluate actual flagship TESF with typed native inline chest/spawner
 * states, actual ItemHelper decoding and bounded WAL projection/reopen of actors.
 * Recorder only; this deliberately does not claim chest/spawner runtime behavior. */
public final class FlagshipRiftLootWitness {
    record Actor(String type,String name,Map<Integer,String> items){}
    record Relic(String name,String lore,Map<Integer,Integer> enchantments){}
    static void require(boolean good,String reason){if(!good)throw new AssertionError(reason);}
    // Native material properties of the actual recorded blocks, conservative
    // authored light reachability (not full native lighting or spawning).
    static boolean darkMaterialEnvelope(Map<ExactGeometryProbe.Pos,com.dfsek.terra.api.block.state.BlockState> cells,
            ExactGeometryProbe.Pos start,com.dfsek.terra.api.block.state.BlockState air){
        record Node(ExactGeometryProbe.Pos p,int distance){}
        java.util.function.ToIntFunction<ExactGeometryProbe.Pos> packed=p->org.powernukkitx.block.BlockLightProperties.packed(
                (org.powernukkitx.block.BlockState)cells.getOrDefault(p,air).getHandle());
        var pending=new ArrayDeque<Node>();var seen=new HashSet<ExactGeometryProbe.Pos>();pending.add(new Node(start,0));seen.add(start);
        int[][] delta={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
        while(!pending.isEmpty()){
            var n=pending.remove();var p=n.p;int light=packed.applyAsInt(p);
            if(org.powernukkitx.block.BlockLightProperties.lightLevel(light)-n.distance>7)return false;
            boolean sky=true;
            for(int y=p.y()+1;y<=319;y++)if(!org.powernukkitx.block.BlockLightProperties.isTransparent(packed.applyAsInt(new ExactGeometryProbe.Pos(p.x(),y,p.z())))){sky=false;break;}
            if(sky)return false;
            if(n.distance==7)continue;
            for(var d:delta){var q=new ExactGeometryProbe.Pos(p.x()+d[0],p.y()+d[1],p.z()+d[2]);int prop=packed.applyAsInt(q);
                if((org.powernukkitx.block.BlockLightProperties.isTransparent(prop)||org.powernukkitx.block.BlockLightProperties.lightLevel(prop)>0)&&seen.add(q))pending.add(new Node(q,n.distance+1));}
        }
        return true;
    }
    public static void main(String[] args)throws Exception{
        var proof=Path.of(args[0]);var out=Path.of(args[1]);
        String root=args.length>=3?args[2]:"fantasy_astral_gate";
        int expectedActors=args.length==4?Integer.parseInt(args[3]):8;
        boolean boreal=root.equals("fantasy_snow_labyrinth")&&expectedActors==9;
        boolean dragon=root.equals("fantasy_dragon_roost")&&expectedActors==11;
        boolean hourglass=root.equals("fantasy_glasshouse")&&expectedActors==11;
        boolean astral=root.equals("fantasy_astral_gate")&&expectedActors==11;
        boolean hollow=root.equals("fantasy_echo_labyrinth")&&expectedActors==11;
        boolean colossus=root.equals("fantasy_prism_engine")&&expectedActors==11;
        boolean typedTrial=boreal||dragon||hourglass||astral||hollow||colossus;
        require((args.length>=2&&args.length<=4)&&(expectedActors==8||expectedActors==10||typedTrial),"explicit scoped actor count");
        require(root.matches("fantasy_[a-z0-9_]+"),"invalid draft root");
        var expected=new HashMap<ExactGeometryProbe.Pos,Actor>();
        for(String l:Files.readAllLines(proof.resolve("actors.tsv"))){
            var t=l.split("\t");var items=new TreeMap<Integer,String>();
            if(t[3].equals("Chest"))for(String item:t[5].split(",")){
                var bits=item.split(":");items.put(Integer.parseInt(bits[0]),bits[1]+":"+bits[2]+":"+bits[3]);
            }
            expected.put(new ExactGeometryProbe.Pos(Integer.parseInt(t[0]),Integer.parseInt(t[1]),Integer.parseInt(t[2])),new Actor(t[3],t[4],items));
        }
        require(expected.size()==expectedActors,"actor manifest cardinality");
        var relics=new HashMap<String,Relic>();
        if(Files.exists(proof.resolve("relics.tsv")))for(String line:Files.readAllLines(proof.resolve("relics.tsv"))){
            var t=line.split("\t");require(t.length==5,"bad relic metadata");
            var ench=new TreeMap<Integer,Integer>();if(!t[4].equals("-"))for(String e:t[4].split(",")){
                var bits=e.split(":");require(ench.put(Integer.parseInt(bits[0]),Integer.parseInt(bits[1]))==null,"duplicate enchantment");
            }
            require(relics.put(t[0]+":"+t[1],new Relic(t[2],t[3],ench))==null,"duplicate relic");
        }
        Registries.EFFECT.init();Registries.POTION.init();Registries.BLOCK.init();Registries.ITEM.init();org.powernukkitx.item.enchantment.Enchantment.init();Registries.BLOCKENTITY.init();Registries.BIOME.init();
        var platform=PNXPlatform.getInstance();var packs=platform.getConfigRegistry().entries();require(packs.size()==1,"pack");
        var pack=packs.iterator().next();var generator=pack.getGeneratorProvider().newInstance(pack);
        var structure=pack.getRegistry(Structure.class).getByID(root).orElseThrow();
        var h=platform.getWorldHandle();
        Files.createDirectory(out);
        int trials=0,stacks=0,actors=0;
        for(long seed:new long[]{20261227,20261228})for(Rotation rotation:Rotation.values()){
            var rec=new ExactGeometryProbe.Recorder(pack,generator,h.air(),h.createBlockState("minecraft:stone"),seed);
            var world=(WritableWorld)Proxy.newProxyInstance(FlagshipRiftLootWitness.class.getClassLoader(),new Class<?>[]{WritableWorld.class},rec);
            require(structure.generate(Vector3Int.of(0,96,0),world,new Random(seed),rotation),"compiled generate");
            require(rec.failure.isEmpty(),"recorder failed");
            var expectedRot=new HashMap<ExactGeometryProbe.Pos,Actor>();
            var remainingRelics=new HashMap<>(relics);
            for(var e:expected.entrySet()){
                var p=e.getKey();int[] q=ArtGeometryWitness.rotate(p.x(),p.z(),rotation);
                expectedRot.put(new ExactGeometryProbe.Pos(q[0],p.y()+96,q[1]),e.getValue());
            }
            var intents=new ArrayList<BlockEntityIntent>();var writes=new ArrayList<BlockWrite>();
            for(var e:rec.writes.entrySet()){
                if(!(e.getValue() instanceof PNXBlockEntityState state))continue;
                var p=e.getKey();var definition=expectedRot.remove(p);require(definition!=null,"unexpected actor at "+p);
                var raw=(org.powernukkitx.block.BlockState)state.getHandle();
                require(raw.toBlock() instanceof BlockEntityHolder<?>,"not real typed holder");
                var block=(BlockEntityHolder<?>)raw.toBlock();
                // Native holder types differ in case across API versions, never accept a wrong actor family.
                require(block.getBlockEntityType().equalsIgnoreCase(definition.type), "holder type "+block.getBlockEntityType()+" expected "+definition.type);
                if(typedTrial&&(definition.type.equals("Chest")||definition.type.equals("Vault"))){
                    String face=switch(rotation){case NONE->"north";case CW_90->"west";case CW_180->"south";case CCW_90->"east";};
                    require(face.equalsIgnoreCase(raw.getPropertyValue(org.powernukkitx.block.property.CommonBlockProperties.MINECRAFT_CARDINAL_DIRECTION).toString()),"Flagship rotated front");
                }
                var tag=SpongeSnbtParser.parseCompound(state.snbt());
                var intent=PnxBlockEntityNbtCodec.toIntent(p.x(),p.y(),p.z(),block.getBlockEntityType(),tag);
                var checked=PnxBlockEntityNbtCodec.fromIntent(intent);
                if(definition.type.equals("Chest")){
                    require(checked.getString("CustomName").equals(definition.name),"custom name");
                    var actual=new TreeMap<Integer,String>();
                    for(var itemTag:checked.getList("Items",CompoundTag.class).getAll()){
                        var item=ItemHelper.read(itemTag);require(item!=null&&!item.isNull(),"invalid native loot "+itemTag);
                        int slot=itemTag.getByte("Slot");
                        require(actual.put(slot,item.getId()+":"+item.getCount())==null,"duplicate loot slot");
                        Relic relic=remainingRelics.remove(definition.name+":"+slot);
                        if(relic!=null){
                            require(item.getCustomName().equals(relic.name),"relic display name");
                            require(Arrays.equals(item.getLore(),new String[]{relic.lore}),"relic lore");
                            var ench=new TreeMap<Integer,Integer>();
                            for(var enchantment:item.getEnchantments())require(ench.put(enchantment.getId(),enchantment.getLevel())==null,"duplicate native enchantment");
                            require(ench.equals(relic.enchantments),"native relic enchantment mismatch "+ench);
                        }
                    }
                    require(actual.equals(definition.items),"native loot mismatch "+actual+" vs "+definition.items);stacks+=actual.size();
                }else if(typedTrial&&definition.type.equals("TrialSpawner")){
                    require(checked.getCompound("spawn_data").getString("TypeId").equals(definition.name)
                        &&checked.getInt("required_player_range")==10
                        &&checked.getCompound("normal_config").getInt("spawn_range")==4
                        &&checked.getCompound("normal_config").getFloat("total_mobs")==6f
                        &&checked.getCompound("normal_config").getFloat("simultaneous_mobs")==2f,"Flagship trial payload");
                }else if(typedTrial&&definition.type.equals("Vault")){
                    var cfg=checked.getCompound("config");
                    require(cfg.getString("loot_table").equals("loot_tables/chests/trial_chambers/reward.json")
                        &&cfg.getCompound("key_item").getString("Name").equals(definition.name)
                        &&cfg.getFloat("activation_range")==4f,"Flagship vault payload");
                }else {
                    require(checked.getString("EntityIdentifier").equals(definition.name)&&checked.getShort("SpawnCount")==1
                            && checked.getShort("MinSpawnDelay")==300&&checked.getShort("MaxNearbyEntities")==3,"spawner payload");
                    if(typedTrial || expectedActors==10 || root.equals("fantasy_canopy_walk") || root.equals("fantasy_ashen_sky_observatory")){
                        require(darkMaterialEnvelope(rec.writes,p,h.air()),"native light material obstruction failed "+p);
                        var neighbor=new ExactGeometryProbe.Pos(p.x()+1,p.y(),p.z());var negative=new AbstractMap<ExactGeometryProbe.Pos,com.dfsek.terra.api.block.state.BlockState>(){
                            @Override public Set<Entry<ExactGeometryProbe.Pos,com.dfsek.terra.api.block.state.BlockState>> entrySet(){throw new UnsupportedOperationException();}
                            @Override public com.dfsek.terra.api.block.state.BlockState getOrDefault(Object key,com.dfsek.terra.api.block.state.BlockState fallback){return neighbor.equals(key)?h.createBlockState("minecraft:sea_lantern"):rec.writes.getOrDefault(key,fallback);}
                        };
                        require(!darkMaterialEnvelope(negative,p,h.air()),"emissive negative control not detected");
                        System.out.printf("FANTASY_GUARDIAN_NATIVE_LIGHT_MATERIAL_PASS %s %s %s %s%n",seed,rotation,definition.name,p);
                    }
                }
                intents.add(intent);writes.add(new BlockWrite(p.x(),p.y(),p.z(),0,PnxBlockStateCodec.encode(raw)));actors++;
            }
            require(intents.size()==expectedActors&&expectedRot.isEmpty(),"missing actual actor");
            require(remainingRelics.isEmpty(),"missing relic metadata: "+remainingRelics.keySet());
            // Only the eight actors are written to this isolated WAL; release
            // the 214k-cell diagnostic recorder before cold recovery admission.
            rec.writes.clear();
            var key=new PlacementKey("rift-loot-fixture",seed,new ChunkPos(0,0),"flagship_draft",root,0,96,0,rotation.ordinal(),0);
            var record=new PlacementRecord(key,writes,intents,List.of());record.verifyDependencyReach(256);
            Path wal=out.resolve(seed+"-"+rotation+".wal");
            try(var journal=new PlacementJournal(wal)){
                journal.appendAnchorStarted(key.worldKey(),key.anchor());journal.appendPlacement(record);journal.appendAnchorCompleted(key.worldKey(),key.anchor());
            }
            try(var journal=new PlacementJournal(wal)){
                int recovered=0;
                for(var t:record.targetChunks()){
                    require(journal.placementsFor(t).equals(List.of(record)),"cold record mismatch");
                    recovered+=PlacementProjection.resolveBlockEntities(journal.placementsFor(t),t).size();
                }
                require(recovered==expectedActors&&journal.isAnchorCompleted(key.worldKey(),key.anchor()),"cold actor projection");
            }
            trials++;
        }
        System.out.printf("FLAGSHIP_ACTOR_LOOT_PASS nativeTrials=%d actors=%d chestStacks=%d relicMetadata=%d; compiled NBT and actor-only journal projection; not live chest or spawner behavior%n",trials,actors,stacks,trials*relics.size());
    }
}
