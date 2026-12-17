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
    final String axis; final AxisProperty property;
    State(String axis,AxisProperty property){this.axis=axis;this.property=property;}
    public String getIdentifier(){return "minecraft:oak_log";}
    public List<AxisValue> getBlockPropertyValues(){return List.of(new AxisValue(property,axis));}
    @SuppressWarnings("unchecked") public <T>T getPropertyValue(BlockPropertyType<T> p){return (T)axis;}
    public <T>org.powernukkitx.block.BlockState setPropertyValue(BlockProperties b,BlockPropertyType<T> p,T v){return new State((String)v,property);}
    public org.powernukkitx.block.BlockState setPropertyValue(BlockProperties b,BlockPropertyType.BlockPropertyValue<?,?,?> v){return new State((String)v.getValue(),property);}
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
    var bridge=org.powernukkitx.terra.crosschunk.state.BlockStatePropertyBridge.vanillaDefaults();
    if (!bridge.toPnxIdentifier("minecraft:spawner").equals("minecraft:mob_spawner")) throw new AssertionError("spawner identifier alias");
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
    var vine=bridge.translate(org.powernukkitx.terra.crosschunk.state.CanonicalBlockState.parse("minecraft:vine[north=true,east=true,south=false,west=false]"),Set.of("vine_direction_bits"),Map.of("vine_direction_bits",java.util.stream.IntStream.rangeClosed(0,15).mapToObj(Integer::toString).collect(java.util.stream.Collectors.toSet())));
    if (!vine.properties().equals(Map.of("vine_direction_bits","12"))) throw new AssertionError("vine face bit translation");
    var stairs=new BlockProperties(Set.of(new SchemaProperty("weirdo_direction",List.of("0","1","2","3")),new SchemaProperty("upside_down_bit",List.of("false","true")),new SchemaProperty("minecraft:corner",List.of("none","inner_left","inner_right","outer_left","outer_right"))));
    PNXBlockStateDelegate.registerSchemaAliases("minecraft:sandstone_stairs",stairs);
    for (var entry:Map.of("east","0","west","1","south","2","north","3").entrySet()) {
      var mapped=bridge.toPnxProperty("minecraft:sandstone_stairs","facing",entry.getKey());
      if (!mapped.equals(Map.entry("weirdo_direction",entry.getValue()))) throw new AssertionError("stair facing: "+entry);
      if (!bridge.toTerraProperty("minecraft:sandstone_stairs",mapped.getKey(),mapped.getValue()).equals(Map.entry("facing",entry.getKey()))) throw new AssertionError("stair facing reverse: "+entry);
    }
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
    if(!state.has(terraAxis)||!"y".equals(state.get(terraAxis)))throw new AssertionError("exact property mapping failed");
    PNXBlockStateDelegate changed=(PNXBlockStateDelegate)state.set(terraAxis,"x");
    if(!"x".equals(changed.get(terraAxis)))throw new AssertionError("property set failed");
    if(!"minecraft:oak_log[axis=x]".equals(changed.getAsString(true)))throw new AssertionError("serialized property string failed");
    TerraProperty incompatible=new TerraProperty("axis",String.class,List.of("north","south"));
    if(changed.has(incompatible))throw new AssertionError("incompatible value schema was accepted");
    Chunk chunk=new Chunk(); chunk.state=new State("y",axis);
    final class RecordingWorld implements ServerWorld {
      int writes; int reads; boolean physics;
      com.dfsek.terra.api.block.state.BlockState written;
      com.dfsek.terra.api.block.state.BlockState read=new PNXBlockStateDelegate(chunk.state);
      public void setBlockState(int x,int y,int z,com.dfsek.terra.api.block.state.BlockState s,boolean p){writes++;written=s;physics=p;}
      public com.dfsek.terra.api.block.state.BlockState getBlockState(int x,int y,int z){reads++;return read;}
    }
    RecordingWorld world=new RecordingWorld();
    PNXChunkDelegate delegate=new PNXChunkDelegate(world,chunk);
    if(delegate.getX()!=12||delegate.getZ()!=-4)throw new AssertionError("chunk coordinates are not delegated");
    delegate.setBlock(1,70,2,state,true);
    if(world.writes!=1||!world.physics||world.written!=state)throw new AssertionError("chunk write bypassed world transaction API");
    delegate.setBlock(1,70,2,state);
    if(world.writes!=2||world.physics)throw new AssertionError("default chunk write physics flag was not preserved");
    if(delegate.getBlock(1,70,2)!=world.read||world.reads!=1)throw new AssertionError("chunk read bypassed staged world view");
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
