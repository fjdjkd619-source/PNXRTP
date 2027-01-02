package org.powernukkitx.terra.probe;
import java.nio.file.*;
import java.lang.reflect.Modifier;
import org.powernukkitx.Server;
import org.powernukkitx.level.Level;
import org.powernukkitx.plugin.Plugin;
/** Existing POSTWORLD onEnable hook only. Never starts tasks or native work. */
public final class Stage780bPersistPrepareBridge {
 static final String FLAG="pnxterra.stage779.ownerPersistProfile";
 static final String GUARD="org.powernukkitx.terra.crosschunk.finalize.OwnerPersistenceGuard779b";
 static Path source(Class<?> c)throws Exception{return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toAbsolutePath().normalize();}
 static Class<?> exactGuard(Class<?> adapter,ClassLoader loader,Path path)throws Exception{
  if(!adapter.getName().equals("org.powernukkitx.terra.TerraPlugin")||adapter.getClassLoader()!=loader||!source(adapter).equals(path)||!path.equals(path.toRealPath()))return null;
  if(Class.forName(Level.class.getName(),false,loader)!=Level.class||Class.forName(Server.class.getName(),false,loader)!=Server.class)return null;
  Class<?> g=Class.forName(GUARD,false,loader);
  return g.getClassLoader()==loader&&source(g).equals(path)?g:null;
 }
 public static boolean prepare(Server s,Plugin metrics){
  if(!Boolean.getBoolean(FLAG))return false;
  try{
   if(s==null||metrics==null||metrics.getServer()!=s||!s.isPrimaryThread()||!metrics.isEnabled()||
      s.getPluginManager().getPlugin("R16NetworkReadinessProbe")!=metrics)return false;
   Plugin adapter=s.getPluginManager().getPlugin("PNX-Terra");
   if(adapter==null||!adapter.isEnabled()||adapter.getServer()!=s)return false;
   Path path=Path.of(".").toAbsolutePath().normalize().resolve("plugins/PNX-Terra-1.0.0.jar");
   Class<?> g=exactGuard(adapter.getClass(),adapter.getClass().getClassLoader(),path);
   if(g==null)return false;
   var m=g.getDeclaredMethod("prepare",Server.class,Plugin.class);
   if(!Modifier.isPublic(m.getModifiers())||!Modifier.isStatic(m.getModifiers())||m.getReturnType()!=boolean.class)return false;
   return Boolean.TRUE.equals(m.invoke(null,s,metrics));
  }catch(Exception|LinkageError failure){
   System.out.println("P121_STAGE780B_PREPARE_BRIDGE_REFUSE guard="+failure.getClass().getSimpleName());return false;
  }
 }
}
