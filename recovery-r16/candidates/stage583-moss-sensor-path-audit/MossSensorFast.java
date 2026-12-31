package org.powernukkitx.entity.ai.sensor;
import org.powernukkitx.block.*;
import org.powernukkitx.entity.EntityIntelligent;
import org.powernukkitx.level.Level;
import org.powernukkitx.registry.*;
import me.sunlan.fastreflection.FastConstructor;
import java.lang.invoke.*;
import java.lang.reflect.Constructor;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
/** Native block sensor: only exact default vanilla moss whose constructor's
 * complete body is proven pure and whose live constructor identity is exact
 * can skip construction for a nonmatching class. Every other state still
 * constructs and evaluates the original block in the exact offset order. */
final class MossSensorFast {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.mossSensorPrefilter");
 private static final Map<Class<?>,String> PINS=Map.ofEntries(
  Map.entry(BlockMossBlock.class,"aa0ae7b4027e1e0096801a8f2dfcbe439a2d09798d3c272080d7f9bc64141be7"),
  Map.entry(BlockSolid.class,"9502c6f06d2da1cc839cd78b41a8d92bcd4be4a1433dfd736d105cf27fa71c90"),
  Map.entry(Block.class,"d194d17feef4808366ef709034c7f0a62121bd86191b3f0c4a6e25c7dd5fedd6"),
  Map.entry(BlockProperties.class,"24504be29fdbf8b132bc03a9c8cb24e8cf94682b5d34ac60a6d8bf57d16f61d0"),
  Map.entry(org.powernukkitx.level.Position.class,"997e53ed3ae3c2e8950836e53b4319bdcc80e6fa1e67ffa089434a5aaf90fad5"),
  Map.entry(org.powernukkitx.math.Vector3.class,"9833dfa574d91ef7a9a6add1d5405032e4d347d604ea786c9b0ecd4d5b99206a"),
  Map.entry(org.powernukkitx.network.positiontracking.NamedPosition.class,MossSensorPins.NAMED),
  Map.entry(BlockRegistry.class,"78ba89cabbf825662b079e6ea71c1b4da58f817674c1099696f97555a2f8db7f"),
  Map.entry(FastConstructor.class,"42427510c30ec22fa9734b5879fa074ce6f531e83279001f6d6ff7d3bcbe8c4c"),
  Map.entry(Level.class,"42647ecdd19e882520c619e3a428f1c35561fde37b74c296d271ec777a5e295d"));
 private record Access(MethodHandle select,VarHandle reflected,Constructor<?> moss){}
 private static final Access ACCESS=access();
 private static final AtomicLong SKIPS=new AtomicLong(),SHADOWS=new AtomicLong(),CALLS=new AtomicLong(),MOSS_STATE=new AtomicLong(),MOSS_ID=new AtomicLong();
 private static Access access(){
  if(!ENABLED)return null;
  try{
   for(var p:PINS.entrySet()){
    var c=p.getKey();
    try(var in=c.getResourceAsStream(c.getSimpleName()+".class")){
     if(in==null||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(in.readAllBytes())).equals(p.getValue())){System.out.println("P121_MOSS_SENSOR_PATH pinRefused="+c.getName());return null;}
    }
   }
   var reg=MethodHandles.privateLookupIn(BlockRegistry.class,MethodHandles.lookup());
   var fast=MethodHandles.privateLookupIn(FastConstructor.class,MethodHandles.lookup());
   System.out.println("P121_MOSS_SENSOR_PATH exactPinsReady=true");
   return new Access(reg.findStatic(BlockRegistry.class,"constructorFor",MethodType.methodType(FastConstructor.class,BlockState.class)),
      fast.findVarHandle(FastConstructor.class,"constructor",Constructor.class),BlockMossBlock.class.getConstructor(BlockState.class));
  }catch(ReflectiveOperationException|java.io.IOException|java.security.NoSuchAlgorithmException|RuntimeException unavailable){System.out.println("P121_MOSS_SENSOR_PATH accessRefused="+unavailable.getClass().getName());return null;}
 }
 private static boolean nativeMoss(BlockState state,Class<? extends Block> wanted){
  if(state!=BlockMossBlock.PROPERTIES.getDefaultState()||wanted.isAssignableFrom(BlockMossBlock.class))return false;
  try{
   FastConstructor<?> f=(FastConstructor<?>)ACCESS.select.invokeExact(state);
   if(f==null)return false;
   Constructor<?> c=(Constructor<?>)ACCESS.reflected.get(f);
   return c!=null&&c.equals(ACCESS.moss);
  }catch(RuntimeException unavailable){return false;}
  catch(Error e){throw e;}
  catch(Throwable unavailable){return false;}
 }
 static boolean trySense(BlockSensor sensor,EntityIntelligent entity,int[] searchOffsets){
  if(ACCESS==null)return false;
  Level level=entity.getLevel();if(level==null||level.getClass()!=Level.class)return false;
  long calls=CALLS.incrementAndGet();if(calls<=8||(calls&4095)==0)System.out.println("P121_MOSS_SENSOR_PATH calls="+calls);
  Block block=null;
  int baseX=entity.getFloorX(),baseY=entity.getFloorY(),baseZ=entity.getFloorZ();
  for(int offset:searchOffsets){
   int x=baseX+(offset>>>20)-512,y=baseY+((offset>>>10)&1023)-512,z=baseZ+(offset&1023)-512;
   BlockState state=level.getBlockState(x,y,z,0,true);
   if(state!=null&&"minecraft:moss_block".equals(state.getIdentifier())){long n=MOSS_ID.incrementAndGet();if(n<=8||(n&65535)==0)System.out.println("P121_MOSS_SENSOR_PATH mossIdentifier="+n);}
   if(state==BlockMossBlock.PROPERTIES.getDefaultState()){long n=MOSS_STATE.incrementAndGet();if(n<=8||(n&65535)==0)System.out.println("P121_MOSS_SENSOR_PATH mossCanonical="+n+" matchWanted="+sensor.blockClass.isAssignableFrom(BlockMossBlock.class));}
   if(nativeMoss(state,sensor.blockClass)){
    long n=SKIPS.incrementAndGet();
    if(SHADOWS.get()<128||(n&65535L)==0){
     Block exact=Registries.BLOCK.get(state,x,y,z,0,level);
     if(exact==null||exact.getClass()!=BlockMossBlock.class||sensor.blockClass.isAssignableFrom(exact.getClass()))
         throw new AssertionError("exact moss sensor prefilter contradiction");
     long sh=SHADOWS.incrementAndGet();if(sh<=8||sh==128||(sh&127L)==0)System.out.println("P121_MOSS_SENSOR_SHADOW n="+sh);
    }
    if(n<=8||(n&65535L)==0)System.out.println("P121_MOSS_SENSOR_SKIP n="+n);
    continue;
   }
   Block look=Registries.BLOCK.get(state,x,y,z,0,level);
   if(sensor.blockClass.isAssignableFrom(look.getClass())&&sensor.condition.evaluate(look)){block=look;break;}
  }
  if(block==null){
   if(entity.getMemoryStorage().notEmpty(sensor.memory)&&(sensor.blockClass.isAssignableFrom(entity.getMemoryStorage().get(sensor.memory).getClass())||entity.getMemoryStorage().get(sensor.memory).isAir()))entity.getMemoryStorage().clear(sensor.memory);
  }else entity.getMemoryStorage().put(sensor.memory,block);
  return true;
 }
}
