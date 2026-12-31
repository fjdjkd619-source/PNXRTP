package org.powernukkitx.level;
import java.nio.file.*;
import java.util.HexFormat;
import java.security.MessageDigest;
import java.util.zip.ZipFile;
import org.powernukkitx.level.generator.Generator;
import org.powernukkitx.level.generator.PopulatedGenerator;

final class DimensionHoist {
 private static final boolean ENABLED=Boolean.getBoolean("pnxterra.fixture.dimensionHoist");
 private static final String TERRA="org.powernukkitx.terra.TerraGenerator";
 private static final String ENTRY=TERRA.replace('.','/')+".class";
 private static final Object LOCK=new Object();
 private static volatile boolean shadowComplete, hotWitness;
 private static int shadows;
 static boolean exactData(DimensionData data){return data!=null&&data.getClass()==DimensionData.class;}
 static boolean exactTarget(Class<?> type){
  return type.getName().equals(TERRA)&&type.getSuperclass()==PopulatedGenerator.class;
 }
 private static boolean verifiedClass(Class<?> type){
  if(!exactTarget(type))return false;
  try{
   if(type.getMethod("getDimensionData").getDeclaringClass()!=type)return false;
   var source=type.getProtectionDomain().getCodeSource();
   if(source==null||!source.getLocation().getProtocol().equals("file"))return false;
   Path jar=Path.of(source.getLocation().toURI());
   if(!Files.isRegularFile(jar))return false;
   try(var zip=new ZipFile(jar.toFile())){
    var entry=zip.getEntry(ENTRY);if(entry==null)return false;
    try(var input=zip.getInputStream(entry)){
     return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(input.readAllBytes())).equals(DimensionHoistPin.SHA);
    }
   }
  }catch(Exception e){return false;}
 }
 static DimensionData admit(Generator generator){
  // Do not call overridable methods at initialization for custom generators or off arm.
  if(!ENABLED||generator==null||!verifiedClass(generator.getClass()))return null;
  DimensionData candidate=generator.getDimensionData();
  if(!exactData(candidate))return null;
  if(generator.getDimensionData()!=candidate)throw new IllegalStateException("Pinned getter identity changed at admission");
  System.out.println("P121_DIMENSION_HOIST_ADMIT id="+candidate.getDimensionId()+" min="+candidate.getMinHeight()+" max="+candidate.getMaxHeight());
  return candidate;
 }
 static DimensionData checked(DimensionData cached,Generator generator){
  // Both gates become permanently false after bounded actual witnesses per process.
  if(!shadowComplete){
   synchronized(LOCK){if(!shadowComplete){
    if(generator.getDimensionData()!=cached)throw new IllegalStateException("P121_DIMENSION_HOIST_IDENTITY_MISMATCH");
    int n=++shadows;
    if(n==1||n==128)System.out.println("P121_DIMENSION_HOIST_SHADOW n="+n+" id="+cached.getDimensionId()+" thread="+Thread.currentThread().getName());
    if(n==128)shadowComplete=true;
   }}
  }
  if(!hotWitness&&Thread.currentThread().getName().startsWith("ComputeThreadPool-thread-")){
   synchronized(LOCK){if(!hotWitness){
    if(generator.getDimensionData()!=cached)throw new IllegalStateException("P121_DIMENSION_HOIST_IDENTITY_MISMATCH");
    System.out.println("P121_DIMENSION_HOIST_HOT id="+cached.getDimensionId()+" thread="+Thread.currentThread().getName());hotWitness=true;
   }}
  }
  return cached;
 }
}
