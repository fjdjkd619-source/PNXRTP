#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD="${BUILD_DIR:-$ROOT/validation/delegate-contract-build}"
STUB="$BUILD/stubs"
rm -rf "$BUILD"
mkdir -p "$STUB/com/dfsek/seismic/type/vector" "$STUB/com/dfsek/terra/api/util/vector" "$STUB/com/dfsek/terra/api/block/entity" "$STUB/com/dfsek/terra/api/block/state/properties" "$STUB/com/dfsek/terra/api/block/state" "$STUB/com/dfsek/terra/api/block" "$STUB/com/dfsek/terra/api/world/chunk" "$STUB/com/dfsek/terra/api/world" "$STUB/org/powernukkitx/block/property/type" "$STUB/org/powernukkitx/block" "$STUB/org/powernukkitx/blockentity" "$STUB/org/powernukkitx/registry" "$STUB/org/powernukkitx/level/format" "$STUB/org/powernukkitx/terra/delegate" "$STUB/org/powernukkitx/terra" "$STUB/org/jetbrains/annotations"
cat > "$STUB/com/dfsek/seismic/type/vector/Vector3.java" <<'JAVA'
package com.dfsek.seismic.type.vector; public record Vector3(double x,double y,double z){public static Vector3 of(double x,double y,double z){return new Vector3(x,y,z);}}
JAVA
cat > "$STUB/com/dfsek/terra/api/util/vector/Vector3.java" <<'JAVA'
package com.dfsek.terra.api.util.vector; public record Vector3(double x,double y,double z){public static Vector3 of(double x,double y,double z){return new Vector3(x,y,z);}}
JAVA
cat > "$STUB/com/dfsek/terra/api/block/entity/BlockEntity.java" <<'JAVA'
package com.dfsek.terra.api.block.entity; import com.dfsek.terra.api.util.vector.Vector3; import com.dfsek.terra.api.block.state.BlockState; public interface BlockEntity{boolean update(boolean physics);default void applyState(String state){}Vector3 getPosition();int getX();int getY();int getZ();BlockState getBlockState();Object getHandle();}
JAVA
cat > "$STUB/com/dfsek/terra/api/block/BlockType.java" <<'JAVA'
package com.dfsek.terra.api.block; public interface BlockType {}
JAVA
cat > "$STUB/com/dfsek/terra/api/block/state/properties/Property.java" <<'JAVA'
package com.dfsek.terra.api.block.state.properties; import java.util.Collection; public interface Property<T>{String getID();Class<T> getType();Collection<T> values();}
JAVA
cat > "$STUB/com/dfsek/terra/api/block/state/BlockState.java" <<'JAVA'
package com.dfsek.terra.api.block.state; import com.dfsek.terra.api.block.BlockType; import com.dfsek.terra.api.block.state.properties.Property; public interface BlockState{boolean matches(BlockState s);<T extends Comparable<T>> boolean has(Property<T> p);<T extends Comparable<T>> T get(Property<T> p);<T extends Comparable<T>> BlockState set(Property<T> p,T v);BlockType getBlockType();String getAsString(boolean p);boolean isAir();Object getHandle();}
JAVA
cat > "$STUB/com/dfsek/terra/api/world/ServerWorld.java" <<'JAVA'
package com.dfsek.terra.api.world;
import com.dfsek.terra.api.block.state.BlockState;
public interface ServerWorld {
  default int getMinHeight(){return -64;} default int getMaxHeight(){return 319;}
  default void setBlockState(int x,int y,int z,BlockState state,boolean physics) { throw new UnsupportedOperationException(); }
  default BlockState getBlockState(int x,int y,int z) { throw new UnsupportedOperationException(); }
}
JAVA
cat > "$STUB/com/dfsek/terra/api/world/chunk/Chunk.java" <<'JAVA'
package com.dfsek.terra.api.world.chunk; import com.dfsek.terra.api.block.state.BlockState; import com.dfsek.terra.api.world.ServerWorld; public interface Chunk{void setBlock(int x,int y,int z,BlockState s,boolean p);void setBlock(int x,int y,int z,BlockState s);BlockState getBlock(int x,int y,int z);int getX();int getZ();ServerWorld getWorld();Object getHandle();}
JAVA
cat > "$STUB/org/jetbrains/annotations/NotNull.java" <<'JAVA'
package org.jetbrains.annotations; import java.lang.annotation.*; @Target({ElementType.METHOD,ElementType.PARAMETER,ElementType.TYPE_USE}) @Retention(RetentionPolicy.CLASS) public @interface NotNull{}
JAVA
cat > "$STUB/org/powernukkitx/block/property/type/BlockPropertyType.java" <<'JAVA'
package org.powernukkitx.block.property.type;
import java.util.List;
public interface BlockPropertyType<T>{
  String getName(); T getDefaultValue(); List<T> getValidValues(); Type getType();
  BlockPropertyValue<T,? extends BlockPropertyType<T>,?> tryCreateValue(Object value);
  enum Type { BOOLEAN, INT, ENUM }
  abstract class BlockPropertyValue<T,P extends BlockPropertyType<T>,S>{
    private final P propertyType; private final T value;
    protected BlockPropertyValue(P propertyType,T value){this.propertyType=propertyType;this.value=value;}
    public P getPropertyType(){return propertyType;} public T getValue(){return value;}
    public abstract S getSerializedValue();
  }
}
JAVA
cat > "$STUB/org/powernukkitx/block/BlockProperties.java" <<'JAVA'
package org.powernukkitx.block; import java.util.Set; import org.powernukkitx.block.property.type.BlockPropertyType; public class BlockProperties{private final Set<BlockPropertyType<?>> p;public BlockProperties(Set<BlockPropertyType<?>> p){this.p=p;}public Set<BlockPropertyType<?>> getPropertyTypeSet(){return p;}public BlockState getDefaultState(){return BlockAir.STATE;}}
JAVA
cat > "$STUB/org/powernukkitx/block/BlockState.java" <<'JAVA'
package org.powernukkitx.block;
import java.util.List;
import org.powernukkitx.block.property.type.BlockPropertyType;
public interface BlockState{
  String getIdentifier();
  List<? extends BlockPropertyType.BlockPropertyValue<?,?,?>> getBlockPropertyValues();
  <T> T getPropertyValue(BlockPropertyType<T> p);
  <T> BlockState setPropertyValue(BlockProperties b,BlockPropertyType<T> p,T v);
  BlockState setPropertyValue(BlockProperties b,BlockPropertyType.BlockPropertyValue<?,?,?> value);
  default Block toBlock(){return new Block(this);}
}
JAVA
cat > "$STUB/org/powernukkitx/block/BlockAir.java" <<'JAVA'
package org.powernukkitx.block; public final class BlockAir{public static BlockState STATE;}
JAVA
cat > "$STUB/org/powernukkitx/registry/Registries.java" <<'JAVA'
package org.powernukkitx.registry; import java.util.*; import org.powernukkitx.block.BlockProperties; public final class Registries{public static final Registry BLOCK=new Registry();public static final class Registry{private final Map<String,BlockProperties> map=new HashMap<>();public BlockProperties getBlockProperties(String id){return map.get(id);}public void register(String id,BlockProperties p){map.put(id,p);}}}
JAVA
cat > "$STUB/org/powernukkitx/level/format/IChunk.java" <<'JAVA'
package org.powernukkitx.level.format; import org.powernukkitx.block.BlockState; public interface IChunk{int getX();int getZ();void setBlockState(int x,int y,int z,BlockState s);BlockState getBlockState(int x,int y,int z);}
JAVA
cat > "$STUB/org/powernukkitx/level/Level.java" <<'JAVA'
package org.powernukkitx.level; public class Level{public int physicsUpdates;public void updateAround(int x,int y,int z){physicsUpdates++;}}
JAVA
cat > "$STUB/org/powernukkitx/block/Block.java" <<'JAVA'
package org.powernukkitx.block; public class Block{private final BlockState state;public Block(BlockState s){state=s;}public BlockState getBlockState(){return state;}public int getWaterloggingLevel(){return state.getIdentifier().equals("minecraft:oak_leaves")?1:0;}}
JAVA
cat > "$STUB/org/powernukkitx/blockentity/BlockEntity.java" <<'JAVA'
package org.powernukkitx.blockentity; import org.powernukkitx.block.Block; import org.powernukkitx.level.Level; public class BlockEntity{public boolean closed;public int x=4,y=70,z=9;public Level level=new Level();public Block block;public boolean valid=true;public boolean updateResult=true;public boolean isValid(){return valid;}public boolean onUpdate(){return updateResult;}public Level getLevel(){return level;}public double getX(){return x;}public double getY(){return y;}public double getZ(){return z;}public Block getBlock(){return block;}}
JAVA
cat > "$STUB/org/powernukkitx/terra/PNXAdapter.java" <<'JAVA'
package org.powernukkitx.terra; import org.powernukkitx.block.BlockState; import org.powernukkitx.terra.delegate.PNXBlockStateDelegate; public final class PNXAdapter{public static PNXBlockStateDelegate adapt(BlockState s){return new PNXBlockStateDelegate(s);}}
JAVA
cat > "$STUB/org/powernukkitx/terra/delegate/PNXBlockType.java" <<'JAVA'
package org.powernukkitx.terra.delegate; import com.dfsek.terra.api.block.BlockType; public final class PNXBlockType implements BlockType{public PNXBlockType(org.powernukkitx.block.BlockState s){}}
JAVA
cat > "$STUB/org/powernukkitx/terra/delegate/PNXDelegateContractTest.java" <<'JAVA'
package org.powernukkitx.terra.delegate;
import java.util.*;
import com.dfsek.terra.api.block.state.properties.Property;
import com.dfsek.terra.api.world.ServerWorld;
import org.powernukkitx.block.*;
import org.powernukkitx.block.property.type.BlockPropertyType;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.registry.Registries;
final class PNXDelegateContractTest {
  record AxisProperty() implements BlockPropertyType<String> {
    public String getName(){return "axis";} public String getDefaultValue(){return "y";}
    public List<String> getValidValues(){return List.of("x","y","z");}
    public Type getType(){return Type.ENUM;}
    public BlockPropertyValue<String,? extends BlockPropertyType<String>,?> tryCreateValue(Object value){return new AxisValue(this,(String)value);}
  }
  static final class AxisValue extends BlockPropertyType.BlockPropertyValue<String,BlockPropertyType<String>,String> {
    AxisValue(BlockPropertyType<String> property,String value){super(property,value);}
    public String getSerializedValue(){return getValue();}
  }
  static final class State implements org.powernukkitx.block.BlockState {
    final String identifier; final String axis; final AxisProperty property; final Map<String,Object> values;
    State(String axis,AxisProperty property){this("minecraft:oak_log",axis,property,Map.of());}
    State(String identifier,String axis,AxisProperty property){this(identifier,axis,property,Map.of());}
    State(String identifier,String axis,AxisProperty property,Map<String,Object> values){this.identifier=identifier;this.axis=axis;this.property=property;this.values=values;}
    public String getIdentifier(){return identifier;}
    @SuppressWarnings("unchecked") public <T>T getPropertyValue(BlockPropertyType<T> p){return (T)values.getOrDefault(p.getName(),axis);}
    public <T>org.powernukkitx.block.BlockState setPropertyValue(BlockProperties b,BlockPropertyType<T> p,T v){var next=new HashMap<>(values);if(p.getName().equals("axis"))return new State(identifier,(String)v,property,next);next.put(p.getName(),v);return new State(identifier,axis,property,next);}
    public org.powernukkitx.block.BlockState setPropertyValue(BlockProperties b,BlockPropertyType.BlockPropertyValue<?,?,?> v){var next=new HashMap<>(values);if(v.getPropertyType().getName().equals("axis"))return new State(identifier,String.valueOf(v.getValue()),property,next);next.put(v.getPropertyType().getName(),v.getValue());return new State(identifier,axis,property,next);}
    @SuppressWarnings("unchecked") public List<? extends BlockPropertyType.BlockPropertyValue<?,?,?>> getBlockPropertyValues(){var out=new ArrayList<BlockPropertyType.BlockPropertyValue<?,?,?>>();out.add(new AxisValue(property,axis));var schemaProperties=Registries.BLOCK.getBlockProperties(identifier);if(schemaProperties!=null)for(var e:values.entrySet()){var schema=(BlockPropertyType<String>)schemaProperties.getPropertyTypeSet().stream().filter(p->p.getName().equals(e.getKey())).findFirst().orElse(null);if(schema!=null)out.add(new AxisValue(schema,String.valueOf(e.getValue())));}return out;}
  }
  record TerraProperty(String getID,Class<String> getType,Collection<String> values) implements Property<String>{}
  record WaterProperty() implements Property<Boolean> {
    public String getID(){return "waterlogged";} public Class<Boolean> getType(){return Boolean.class;}
    public Collection<Boolean> values(){return List.of(false,true);}
  }
  record SchemaProperty(String getName, List<String> getValidValues) implements BlockPropertyType<String> {
    public String getDefaultValue(){return getValidValues.get(0);}
    public Type getType(){return Type.ENUM;}
    public BlockPropertyValue<String,? extends BlockPropertyType<String>,?> tryCreateValue(Object value){return new AxisValue(this,(String)value);}
  }
  static final class Chunk implements IChunk {
    int x=12,z=-4; org.powernukkitx.block.BlockState state;
    public int getX(){return x;} public int getZ(){return z;}
    public void setBlockState(int x,int y,int z,org.powernukkitx.block.BlockState s){state=s;}
    public org.powernukkitx.block.BlockState getBlockState(int x,int y,int z){return state;}
  }
  public static void main(String[] args){
    Registries.BLOCK.register("minecraft:oak_leaves",new BlockProperties(Set.of()));
    Registries.BLOCK.register("minecraft:water",new BlockProperties(Set.of()));
    Registries.BLOCK.register("minecraft:air",new BlockProperties(Set.of()));
    var bridge=org.powernukkitx.terra.crosschunk.state.BlockStatePropertyBridge.vanillaDefaults();
    if (!bridge.toPnxIdentifier("minecraft:spawner").equals("minecraft:mob_spawner")) throw new AssertionError("spawner identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:big_dripleaf_stem").equals("minecraft:big_dripleaf")) throw new AssertionError("big dripleaf stem identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:small_dripleaf").equals("minecraft:small_dripleaf_block")) throw new AssertionError("small dripleaf identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:flowering_azalea_leaves").equals("minecraft:azalea_leaves_flowered")) throw new AssertionError("flowering azalea identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:cobweb").equals("minecraft:web")) throw new AssertionError("cobweb identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:sugar_cane").equals("minecraft:reeds")) throw new AssertionError("sugar cane identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:magma_block").equals("minecraft:magma")) throw new AssertionError("magma block identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:tall_seagrass").equals("minecraft:seagrass")) throw new AssertionError("tall seagrass identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:kelp_plant").equals("minecraft:kelp")) throw new AssertionError("kelp plant identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:beetroots").equals("minecraft:beetroot")) throw new AssertionError("beetroots identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:melon").equals("minecraft:melon_block")) throw new AssertionError("melon identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:terracotta").equals("minecraft:hardened_clay")) throw new AssertionError("terracotta identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:rooted_dirt").equals("minecraft:dirt_with_roots")) throw new AssertionError("rooted dirt identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:dead_bush").equals("minecraft:deadbush")) throw new AssertionError("dead bush identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:lily_pad").equals("minecraft:waterlily")) throw new AssertionError("lily pad identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:cave_vines_plant").equals("minecraft:cave_vines")) throw new AssertionError("cave vines body identifier alias");
    if (!bridge.toPnxIdentifier("minecraft:oak_sign").equals("minecraft:standing_sign")) throw new AssertionError("standing sign identifier alias");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:flowering_azalea_leaves",new BlockProperties(Set.of(new SchemaProperty("persistent_bit",List.of("false","true")),new SchemaProperty("update_bit",List.of("false","true")))));
    var leaves=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:flowering_azalea_leaves[distance=7,persistent=false]"),Set.of("persistent_bit","update_bit"),Map.of("persistent_bit",Set.of("false","true"),"update_bit",Set.of("false","true")));
    if (!leaves.properties().equals(Map.of("persistent_bit","false"))) throw new AssertionError("leaf distance recomputation translation");
    var sculk=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:sculk_vein[down=true,up=false,north=true,east=false,south=false,west=false]"),Set.of("multi_face_direction_bits"),Map.of("multi_face_direction_bits",java.util.stream.IntStream.rangeClosed(0,63).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet())));
    if (!sculk.properties().equals(Map.of("multi_face_direction_bits","17"))) throw new AssertionError("sculk face bit translation");
    var lichen=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:glow_lichen[down=true,up=false,north=true,east=true,south=false,west=false]"),Set.of("multi_face_direction_bits"),Map.of("multi_face_direction_bits",java.util.stream.IntStream.rangeClosed(0,63).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet())));
    if (!lichen.properties().equals(Map.of("multi_face_direction_bits","49"))) throw new AssertionError("glow lichen face bit translation");
    try { bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:glow_lichen[up=sideways]"),Set.of("multi_face_direction_bits"),Map.of("multi_face_direction_bits",java.util.stream.IntStream.rangeClosed(0,63).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet()))); throw new AssertionError("invalid glow lichen face accepted"); }
    catch (IllegalArgumentException expected) { }
    var vine=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:vine[north=true,east=true,south=false,west=false]"),Set.of("vine_direction_bits"),Map.of("vine_direction_bits",java.util.stream.IntStream.rangeClosed(0,15).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet())));
    if (!vine.properties().equals(Map.of("vine_direction_bits","12"))) throw new AssertionError("vine face bit translation");
    var stairs=new BlockProperties(Set.of(new SchemaProperty("weirdo_direction",List.of("0","1","2","3")),new SchemaProperty("upside_down_bit",List.of("false","true")),new SchemaProperty("minecraft:corner",List.of("none","inner_left","inner_right","outer_left","outer_right"))));
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:sandstone_stairs",stairs);
    for (var entry:Map.of("east","0","west","1","south","2","north","3").entrySet()) {
      var mapped=bridge.toPnxProperty("minecraft:sandstone_stairs","facing",entry.getKey());
      if (!mapped.equals(Map.entry("weirdo_direction",entry.getValue()))) throw new AssertionError("stair facing: "+entry);
      if (!bridge.toTerraProperty("minecraft:sandstone_stairs",mapped.getKey(),mapped.getValue()).equals(Map.entry("facing",entry.getKey()))) throw new AssertionError("stair facing reverse: "+entry);
    }
    var amethystFaces = new BlockProperties(Set.of(new SchemaProperty("minecraft:block_face",List.of("down","up","north","south","west","east"))));
    for (var id:List.of("minecraft:amethyst_cluster","minecraft:small_amethyst_bud","minecraft:medium_amethyst_bud","minecraft:large_amethyst_bud")) {
      PNXBlockStateDelegate.registerSchemaAliases(id,amethystFaces);
      for (var face:List.of("down","up","north","south","west","east")) {
        var mapped=bridge.toPnxProperty(id,"facing",face);
        if (!mapped.equals(Map.entry("minecraft:block_face",face))) throw new AssertionError("amethyst face: "+id+" "+face);
        if (!bridge.toTerraProperty(id,mapped.getKey(),mapped.getValue()).equals(Map.entry("facing",face))) throw new AssertionError("amethyst face reverse: "+id+" "+face);
      }
    }
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:other_amethyst",new BlockProperties(Set.of(new SchemaProperty("minecraft:block_face",List.of("down","up")))));
    if (!bridge.toPnxProperty("minecraft:other_amethyst","facing","up").equals(Map.entry("facing","up"))) throw new AssertionError("incompatible amethyst schema accepted");
    if (!bridge.toPnxProperty("minecraft:sandstone_stairs","half","top").equals(Map.entry("upside_down_bit","true"))) throw new AssertionError("stair top");
    if (!bridge.toPnxProperty("minecraft:sandstone_stairs","half","bottom").equals(Map.entry("upside_down_bit","false"))) throw new AssertionError("stair bottom");
    for (var entry:Map.of("straight","none","inner_left","inner_left","inner_right","inner_right","outer_left","outer_left","outer_right","outer_right").entrySet()) {
      var mapped=bridge.toPnxProperty("minecraft:sandstone_stairs","shape",entry.getKey());
      if (!mapped.equals(Map.entry("minecraft:corner",entry.getValue()))) throw new AssertionError("stair shape: "+entry);
      if (!bridge.toTerraProperty("minecraft:sandstone_stairs",mapped.getKey(),mapped.getValue()).equals(Map.entry("shape",entry.getKey()))) throw new AssertionError("stair shape reverse: "+entry);
    }
    var converted=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:sandstone_stairs[facing=east,half=top,shape=outer_left]"),Set.of("weirdo_direction","upside_down_bit","minecraft:corner"),Map.of("weirdo_direction",Set.of("0","1","2","3"),"upside_down_bit",Set.of("false","true"),"minecraft:corner",Set.of("none","inner_left","inner_right","outer_left","outer_right")));
    if (!converted.properties().equals(Map.of("weirdo_direction","0","upside_down_bit","true","minecraft:corner","outer_left"))) throw new AssertionError("stair state translation");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:other_stairs",new BlockProperties(Set.of(new SchemaProperty("weirdo_direction",List.of("0","1")),new SchemaProperty("upside_down_bit",List.of("false","true")))));
    if (!bridge.toPnxProperty("minecraft:other_stairs","facing","east").equals(Map.entry("facing","east"))) throw new AssertionError("incompatible stair schema accepted");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:cobblestone_wall",new BlockProperties(Set.of(new SchemaProperty("wall_post_bit",List.of("false","true")),new SchemaProperty("wall_connection_type_east",List.of("none","short","tall")))));
    if (!bridge.toPnxProperty("minecraft:cobblestone_wall","east","low").equals(Map.entry("wall_connection_type_east","short"))) throw new AssertionError("wall low mapping");
    if (!bridge.toTerraProperty("minecraft:cobblestone_wall","wall_connection_type_east","short").equals(Map.entry("east","low"))) throw new AssertionError("wall reverse mapping");
    if (!bridge.toPnxProperty("minecraft:cobblestone_wall","up","true").equals(Map.entry("wall_post_bit","true"))) throw new AssertionError("wall post mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:iron_bars",new BlockProperties(Set.of(new SchemaProperty("minecraft:connection_east",List.of("false","true")))));
    if (!bridge.toPnxProperty("minecraft:iron_bars","east","true").equals(Map.entry("minecraft:connection_east","true"))) throw new AssertionError("bar connection mapping");
    if (!bridge.toTerraProperty("minecraft:iron_bars","minecraft:connection_east","false").equals(Map.entry("east","false"))) throw new AssertionError("bar connection reverse mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:cobblestone_slab",new BlockProperties(Set.of(new SchemaProperty("minecraft:vertical_half",List.of("bottom","top")))));
    if (!bridge.toPnxProperty("minecraft:cobblestone_slab","type","top").equals(Map.entry("minecraft:vertical_half","top"))) throw new AssertionError("slab top mapping");
    if (!bridge.toTerraProperty("minecraft:cobblestone_slab","minecraft:vertical_half","bottom").equals(Map.entry("type","bottom"))) throw new AssertionError("slab reverse mapping");
    if (!bridge.toPnxProperty("minecraft:cobblestone_slab","type","double").equals(Map.entry("type","double"))) throw new AssertionError("double slab was coerced");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:chest",new BlockProperties(Set.of(new SchemaProperty("minecraft:cardinal_direction",List.of("east","west","north","south")),new SchemaProperty("minecraft:chest_type",List.of("single","left","right")))));
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:big_dripleaf",new BlockProperties(Set.of(new SchemaProperty("minecraft:cardinal_direction",List.of("east","west","north","south")))));
    if (!bridge.toPnxProperty("minecraft:big_dripleaf","facing","west").equals(Map.entry("minecraft:cardinal_direction","west"))) throw new AssertionError("big dripleaf facing");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:bee_nest",new BlockProperties(Set.of(new SchemaProperty("direction",List.of("0","1","2","3")),new SchemaProperty("honey_level",List.of("0","1","2","3","4","5")))));
    for (var entry:Map.of("south","0","west","1","north","2","east","3").entrySet()) {
      var mapped=bridge.toPnxProperty("minecraft:bee_nest","facing",entry.getKey());
      if (!mapped.equals(Map.entry("direction",entry.getValue()))) throw new AssertionError("bee nest facing: "+entry);
      if (!bridge.toTerraProperty("minecraft:bee_nest",mapped.getKey(),mapped.getValue()).equals(Map.entry("facing",entry.getKey()))) throw new AssertionError("bee nest facing reverse: "+entry);
    }
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:cocoa",new BlockProperties(Set.of(new SchemaProperty("direction",List.of("0","1","2","3")),new SchemaProperty("age",List.of("0","1","2")))));
    for (var entry:Map.of("south","0","west","1","north","2","east","3").entrySet()) {
      var mapped=bridge.toPnxProperty("minecraft:cocoa","facing",entry.getKey());
      if (!mapped.equals(Map.entry("direction",entry.getValue()))) throw new AssertionError("cocoa facing: "+entry);
      if (!bridge.toTerraProperty("minecraft:cocoa",mapped.getKey(),mapped.getValue()).equals(Map.entry("facing",entry.getKey()))) throw new AssertionError("cocoa facing reverse: "+entry);
    }
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:pink_petals",new BlockProperties(Set.of(new SchemaProperty("minecraft:cardinal_direction",List.of("east","west","north","south")),new SchemaProperty("growth",List.of("0","1","2","3","4","5","6","7")))));
    if (!bridge.toPnxProperty("minecraft:pink_petals","flower_amount","4").equals(Map.entry("growth","3"))) throw new AssertionError("pink petals amount mapping");
    if (!bridge.toTerraProperty("minecraft:pink_petals","growth","0").equals(Map.entry("flower_amount","1"))) throw new AssertionError("pink petals amount reverse mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:wildflowers",new BlockProperties(Set.of(new SchemaProperty("minecraft:cardinal_direction",List.of("east","west","north","south")),new SchemaProperty("growth",List.of("0","1","2","3")))));
    if (!bridge.toPnxProperty("minecraft:wildflowers","flower_amount","4").equals(Map.entry("growth","3"))) throw new AssertionError("wildflowers amount mapping");
    if (!bridge.toTerraProperty("minecraft:wildflowers","growth","0").equals(Map.entry("flower_amount","1"))) throw new AssertionError("wildflowers amount reverse mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:leaf_litter",new BlockProperties(Set.of(new SchemaProperty("growth",List.of("0","1","2","3")))));
    for (int amount=1; amount<=4; amount++) {
      var mapped=bridge.toPnxProperty("minecraft:leaf_litter","segment_amount",Integer.toString(amount));
      if (!mapped.equals(Map.entry("growth",Integer.toString(amount-1)))) throw new AssertionError("leaf litter amount mapping: "+amount);
      if (!bridge.toTerraProperty("minecraft:leaf_litter","growth",Integer.toString(amount-1)).equals(Map.entry("segment_amount",Integer.toString(amount)))) throw new AssertionError("leaf litter amount reverse mapping: "+amount);
    }
    var dripleafSchema=new BlockProperties(Set.of(new SchemaProperty("minecraft:cardinal_direction",List.of("east","west","north","south")),new SchemaProperty("big_dripleaf_head",List.of("false","true")),new SchemaProperty("big_dripleaf_tilt",List.of("none","unstable","partial_tilt","full_tilt"))));
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:big_dripleaf",dripleafSchema);
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:big_dripleaf_stem",dripleafSchema);
    Registries.BLOCK.register("minecraft:big_dripleaf",dripleafSchema);
    var bigDripleafState=new State("minecraft:big_dripleaf","y",new AxisProperty(),Map.of("minecraft:cardinal_direction","west","big_dripleaf_head","true","big_dripleaf_tilt","partial_tilt"));
    var bigDripleafDelegate=new PNXBlockStateDelegate(bigDripleafState);
    if (!bigDripleafDelegate.getAsString(true).equals("minecraft:big_dripleaf[axis=y,tilt=partial,facing=west]")) throw new AssertionError("big dripleaf head readback: "+bigDripleafDelegate.getAsString(true));
    var stemState=new State("minecraft:big_dripleaf","y",new AxisProperty(),Map.of("minecraft:cardinal_direction","north","big_dripleaf_head","false"));
    if (!new PNXBlockStateDelegate(stemState).getAsString(true).equals("minecraft:big_dripleaf_stem[axis=y,facing=north]")) throw new AssertionError("big dripleaf stem readback: "+new PNXBlockStateDelegate(stemState).getAsString(true));
    var dripleafStem=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:big_dripleaf_stem[facing=north]"),Set.of("minecraft:cardinal_direction","big_dripleaf_head","big_dripleaf_tilt"),Map.of("minecraft:cardinal_direction",Set.of("east","west","north","south"),"big_dripleaf_head",Set.of("false","true"),"big_dripleaf_tilt",Set.of("none","unstable","partial_tilt","full_tilt")));
    if (!dripleafStem.properties().equals(Map.of("minecraft:cardinal_direction","north","big_dripleaf_head","false"))) throw new AssertionError("big dripleaf stem mapping");
    var dripleafHead=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:big_dripleaf[facing=west,tilt=partial]"),Set.of("minecraft:cardinal_direction","big_dripleaf_head","big_dripleaf_tilt"),Map.of("minecraft:cardinal_direction",Set.of("east","west","north","south"),"big_dripleaf_head",Set.of("false","true"),"big_dripleaf_tilt",Set.of("none","unstable","partial_tilt","full_tilt")));
    if (!dripleafHead.properties().equals(Map.of("minecraft:cardinal_direction","west","big_dripleaf_head","true","big_dripleaf_tilt","partial_tilt"))) throw new AssertionError("big dripleaf head mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:small_dripleaf",new BlockProperties(Set.of(new SchemaProperty("minecraft:cardinal_direction",List.of("east","west","north","south")),new SchemaProperty("upper_block_bit",List.of("false","true")))));
    var smallDripleaf=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:small_dripleaf[facing=east,half=upper]"),Set.of("minecraft:cardinal_direction","upper_block_bit"),Map.of("minecraft:cardinal_direction",Set.of("east","west","north","south"),"upper_block_bit",Set.of("false","true")));
    if (!smallDripleaf.identifier().equals("minecraft:small_dripleaf_block") || !smallDripleaf.properties().equals(Map.of("minecraft:cardinal_direction","east","upper_block_bit","true"))) throw new AssertionError("small dripleaf state mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:ladder",new BlockProperties(Set.of(new SchemaProperty("facing_direction",java.util.stream.IntStream.range(0,6).mapToObj(Integer::toString).toList()))));
    if (!bridge.toPnxProperty("minecraft:ladder","facing","north").equals(Map.entry("facing_direction","3"))) throw new AssertionError("ladder mounting direction mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:lilac",new BlockProperties(Set.of(new SchemaProperty("upper_block_bit",List.of("false","true")))));
    if (!bridge.toPnxProperty("minecraft:lilac","half","upper").equals(Map.entry("upper_block_bit","true"))) throw new AssertionError("double plant upper mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:bamboo",new BlockProperties(Set.of(new SchemaProperty("age_bit",List.of("false","true")),new SchemaProperty("bamboo_leaf_size",List.of("no_leaves","small_leaves","large_leaves")))));
    var bamboo=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:bamboo[age=1,leaves=large,stage=1]"),Set.of("age_bit","bamboo_leaf_size"),Map.of("age_bit",Set.of("false","true"),"bamboo_leaf_size",Set.of("no_leaves","small_leaves","large_leaves")));
    if (!bamboo.properties().equals(Map.of("age_bit","true","bamboo_leaf_size","large_leaves"))) throw new AssertionError("bamboo stage and leaves mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:potatoes",new BlockProperties(Set.of(new SchemaProperty("growth",List.of("0","1","2","3","4","5","6","7")))));
    if (!bridge.toPnxProperty("minecraft:potatoes","age","6").equals(Map.entry("growth","6"))) throw new AssertionError("crop growth mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:sugar_cane",new BlockProperties(Set.of(new SchemaProperty("age_16",java.util.stream.IntStream.range(0,16).mapToObj(Integer::toString).toList()))));
    if (!bridge.toPnxProperty("minecraft:sugar_cane","age","15").equals(Map.entry("age_16","15"))) throw new AssertionError("sugar cane age mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:kelp",new BlockProperties(Set.of(new SchemaProperty("kelp_age",java.util.stream.IntStream.range(0,26).mapToObj(Integer::toString).toList()))));
    if (!bridge.toPnxProperty("minecraft:kelp","age","25").equals(Map.entry("kelp_age","25"))) throw new AssertionError("kelp age mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:pointed_dripstone",new BlockProperties(Set.of(new SchemaProperty("hanging",List.of("false","true")),new SchemaProperty("dripstone_thickness",List.of("base","frustum","merge","middle","tip")))));
    if (!bridge.toPnxProperty("minecraft:pointed_dripstone","vertical_direction","down").equals(Map.entry("hanging","true"))) throw new AssertionError("dripstone direction mapping");
    if (!bridge.toPnxProperty("minecraft:pointed_dripstone","thickness","tip_merge").equals(Map.entry("dripstone_thickness","merge"))) throw new AssertionError("dripstone thickness mapping");
    for (String thickness:List.of("base","frustum","middle","tip")) if (!bridge.toPnxProperty("minecraft:pointed_dripstone","thickness",thickness).equals(Map.entry("dripstone_thickness",thickness))) throw new AssertionError("dripstone thickness mapping: "+thickness);
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:campfire",new BlockProperties(Set.of(new SchemaProperty("extinguished",List.of("false","true")))));
    if (!bridge.toPnxProperty("minecraft:campfire","lit","true").equals(Map.entry("extinguished","false"))) throw new AssertionError("campfire lit inversion");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:tall_seagrass",new BlockProperties(Set.of(new SchemaProperty("sea_grass_type",List.of("default","double_top","double_bot")))));
    if (!bridge.toPnxProperty("minecraft:tall_seagrass","half","upper").equals(Map.entry("sea_grass_type","double_top"))) throw new AssertionError("tall seagrass top mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:oak_sign",new BlockProperties(Set.of(new SchemaProperty("ground_sign_direction",java.util.stream.IntStream.range(0,16).mapToObj(Integer::toString).toList()))));
    if (!bridge.toPnxProperty("minecraft:oak_sign","rotation","15").equals(Map.entry("ground_sign_direction","15"))) throw new AssertionError("standing sign rotation mapping");
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:pale_moss_carpet",new BlockProperties(Set.of(new SchemaProperty("pale_moss_carpet_side_north",List.of("none","short","tall")),new SchemaProperty("upper_block_bit",List.of("false","true")))));
    if (!bridge.toPnxProperty("minecraft:pale_moss_carpet","north","low").equals(Map.entry("pale_moss_carpet_side_north","short"))) throw new AssertionError("pale moss side mapping");
    var caveVines=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:cave_vines_plant[berries=true]"),Set.of(),Map.of());
    if (!caveVines.identifier().equals("minecraft:cave_vines_body_with_berries")) throw new AssertionError("cave vines berry variant mapping");
    var campfire=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:campfire[lit=true,signal_fire=true]"),Set.of("extinguished"),Map.of("extinguished",Set.of("false","true")));
    if (!campfire.properties().equals(Map.of("extinguished","false"))) throw new AssertionError("campfire signal-fire fallback");
    if (!bridge.toPnxProperty("minecraft:chest","facing","north").equals(Map.entry("minecraft:cardinal_direction","north"))) throw new AssertionError("chest facing");
    var chest=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:chest[facing=east,type=single]"),Set.of("minecraft:cardinal_direction"),Map.of("minecraft:cardinal_direction",Set.of("east","west","north","south")));
    if (!chest.properties().equals(Map.of("minecraft:cardinal_direction","east"))) throw new AssertionError("single chest type omission");
    var mushroom=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:brown_mushroom_block[up=false,down=false,north=false,east=false,south=false,west=false]"),Set.of("huge_mushroom_bits"),Map.of("huge_mushroom_bits",java.util.stream.IntStream.rangeClosed(0,15).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet())));
    if (!mushroom.properties().isEmpty()) throw new AssertionError("default mushroom face flags omission");
    try { bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:brown_mushroom_block[down=true]"),Set.of("huge_mushroom_bits"),Map.of("huge_mushroom_bits",java.util.stream.IntStream.rangeClosed(0,15).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet()))); throw new AssertionError("non-default mushroom face must not be discarded"); }
    catch (IllegalArgumentException expected) { }
    var snowyGrass=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:grass_block[snowy=true]"),Set.of(),Map.of());
    if (!snowyGrass.properties().isEmpty()) throw new AssertionError("snowy grass marker translation");
    try { bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:chest[facing=east,type=left]"),Set.of("minecraft:cardinal_direction"),Map.of("minecraft:cardinal_direction",Set.of("east","west","north","south"))); throw new AssertionError("double chest type must not be discarded"); }
    catch (IllegalArgumentException expected) { }
    AxisProperty axis=new AxisProperty(); BlockProperties props=new BlockProperties(Set.of(axis));
    Registries.BLOCK.register("minecraft:oak_log",props);
    PNXBlockStateDelegate state=new PNXBlockStateDelegate(new State("y",axis));
    var wet=new PNXBlockStateDelegate.Waterlogged(state,true); var water=new WaterProperty();
    if(!wet.has(water)||!wet.get(water)||!wet.getAsString(true).equals("minecraft:oak_log[axis=y,waterlogged=true]"))throw new AssertionError("explicit water state was lost");
    var dry=(PNXBlockStateDelegate.Waterlogged)wet.set(water,false);
    if(dry.waterlogged()||dry.get(water)||wet.matches(dry))throw new AssertionError("explicit dry state was lost");
    TerraProperty terraAxis=new TerraProperty("axis",String.class,List.of("x","y","z"));
    if(!((PNXBlockStateDelegate.Waterlogged)wet.set(terraAxis,"x")).waterlogged())throw new AssertionError("water intent lost on property update");
    var layerReadWet=(PNXBlockStateDelegate.Waterlogged)PNXBlockStateDelegate.fromLayers(new State("minecraft:oak_leaves","y",axis),new State("minecraft:flowing_water","y",axis));
    if(!layerReadWet.waterlogged()||!layerReadWet.get(water)||!layerReadWet.waterState().getIdentifier().equals("minecraft:flowing_water"))throw new AssertionError("water layer readback lost wet state or exact fluid state");
    var layerReadDry=(PNXBlockStateDelegate.Waterlogged)PNXBlockStateDelegate.fromLayers(new State("minecraft:oak_leaves","y",axis),new State("minecraft:air","y",axis));
    if(layerReadDry.waterlogged()||layerReadDry.get(water))throw new AssertionError("water layer readback lost dry state");
    if(PNXBlockStateDelegate.fromLayers(new State("minecraft:oak_log","y",axis),new State("minecraft:water","y",axis)) instanceof PNXBlockStateDelegate.Waterlogged)throw new AssertionError("non-waterloggable block was wrapped");
    if(!state.has(terraAxis)||!"y".equals(state.get(terraAxis)))throw new AssertionError("exact property mapping failed");
    PNXBlockStateDelegate changed=(PNXBlockStateDelegate)state.set(terraAxis,"x");
    if(!"x".equals(changed.get(terraAxis)))throw new AssertionError("property set failed");
    if(!"minecraft:oak_log[axis=x]".equals(changed.getAsString(true)))throw new AssertionError("serialized property string failed: "+changed.getAsString(true));
    TerraProperty incompatible=new TerraProperty("axis",String.class,List.of("north","south"));
    if(changed.has(incompatible))throw new AssertionError("incompatible value schema was accepted");
    Chunk chunk=new Chunk(); chunk.state=new State("y",axis);
    final class RecordingWorld implements ServerWorld {
      int writes; int reads; boolean physics; int wx,wy,wz;
      com.dfsek.terra.api.block.state.BlockState written;
      com.dfsek.terra.api.block.state.BlockState read=new PNXBlockStateDelegate(chunk.state);
      public void setBlockState(int x,int y,int z,com.dfsek.terra.api.block.state.BlockState s,boolean p){writes++;written=s;physics=p;wx=x;wy=y;wz=z;}
      public com.dfsek.terra.api.block.state.BlockState getBlockState(int x,int y,int z){reads++;wx=x;wy=y;wz=z;return read;}
    }
    BlockAir.STATE=new State("minecraft:air","y",axis);
    RecordingWorld world=new RecordingWorld();
    PNXChunkDelegate delegate=new PNXChunkDelegate(world,chunk);
    if(delegate.getX()!=12||delegate.getZ()!=-4)throw new AssertionError("chunk coordinates are not delegated");
    delegate.setBlock(1,70,2,state,true);
    if(world.writes!=1||!world.physics||world.written!=state)throw new AssertionError("chunk write bypassed world transaction API");
    if(world.wx!=193||world.wy!=70||world.wz!=-62)throw new AssertionError("local-to-world lost: "+world.wx+","+world.wy+","+world.wz);
    delegate.setBlock(1,70,2,state);
    if(world.writes!=2||world.physics)throw new AssertionError("default chunk write physics flag was not preserved");
    if(delegate.getBlock(1,70,2)!=world.read||world.reads!=1)throw new AssertionError("chunk read bypassed staged world view");
    if(world.wx!=193||world.wy!=70||world.wz!=-62)throw new AssertionError("staged read not translated");
    delegate.setBlock(0,-64,15,state,true);
    if(world.wx!=192||world.wy!=-64||world.wz!=-49)throw new AssertionError("negative Y/lower corner");
    delegate.setBlock(15,319,0,state);
    if(world.wx!=207||world.wy!=319||world.wz!=-64)throw new AssertionError("physical top/upper corner");
    int nw=world.writes,nr=world.reads;
    for(int[] p:new int[][]{{-1,70,0},{16,70,0},{0,70,-1},{0,70,16},{0,-65,0},{0,320,0}}){
      delegate.setBlock(p[0],p[1],p[2],state,true);
      if(!delegate.getBlock(p[0],p[1],p[2]).isAir())throw new AssertionError("invalid chunk read is not air");
    }
    for(int cx:new int[]{Integer.MIN_VALUE,Integer.MAX_VALUE}){
      chunk.x=cx;delegate.setBlock(0,70,0,state);
      if(!delegate.getBlock(0,70,0).isAir())throw new AssertionError("overflowed world coordinates");
    }
    if(nw!=world.writes||nr!=world.reads)throw new AssertionError("invalid request reached the world");
    chunk.x=12;
    org.powernukkitx.blockentity.BlockEntity rawEntity=new org.powernukkitx.blockentity.BlockEntity(); rawEntity.block=new org.powernukkitx.block.Block(chunk.state);
    PNXBlockEntityDelegate be=new PNXBlockEntityDelegate(rawEntity);
    if(be.getX()!=4||be.getY()!=70||be.getZ()!=9||be.getBlockState()==null)throw new AssertionError("block entity read adapter failed");
    boolean updateRejected=false;try{be.update(true);}catch(UnsupportedOperationException expected){updateRejected=true;}
    if(!updateRejected)throw new AssertionError("un-journaled block entity update was allowed");
    boolean rejected=false;try{be.applyState("unknown=value");}catch(UnsupportedOperationException expected){rejected=true;}
    if(!rejected)throw new AssertionError("unknown NBT state was silently accepted");
    System.out.println("PNXDelegateContractTest: PASS");
  }
}
JAVA
# Compile the actual delegate sources against narrow API contracts and run behavior checks.
SOURCE_LIST="$(mktemp)"
trap 'rm -f "$SOURCE_LIST"' EXIT
find "$STUB" -name '*.java' > "$SOURCE_LIST"
mapfile -t SOURCES < "$SOURCE_LIST"
mkdir -p "$BUILD/classes"
javac --release 21 -Xlint:all -Werror -d "$BUILD/classes" "${SOURCES[@]}" \
  "$ROOT/source/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java" \
  "$ROOT/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java" \
  "$ROOT/source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java" \
  "$ROOT/source/org/powernukkitx/terra/delegate/PNXChunkDelegate.java" \
  "$ROOT/source/org/powernukkitx/terra/delegate/PNXBlockEntityDelegate.java"
java -cp "$BUILD/classes" org.powernukkitx.terra.delegate.PNXDelegateContractTest
echo "PNX block-state/chunk/block-entity read delegates Java 21 contract compile: PASS"
