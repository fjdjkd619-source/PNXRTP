import java.net.*;
import java.nio.file.*;
import java.util.*;
import java.lang.reflect.Modifier;
/** Link-only check of assembled classes without world/registry/class initialization. */
public final class LinkProbe {
 static void require(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 public static void main(String[] args)throws Exception{
    require(args.length>=2,"core adapter [addons...]");
    var urls=new URL[args.length];
    for(int i=0;i<args.length;i++)urls[i]=Path.of(args[i]).toRealPath().toUri().toURL();
    var core=Path.of(args[0]).toRealPath();var adapter=Path.of(args[1]).toRealPath();
    try(var loader=new URLClassLoader(urls,ClassLoader.getPlatformClassLoader())){
      var classes=new LinkedHashMap<String,Class<?>>();
      for(var group:Map.of(core,List.of("org.powernukkitx.Player","org.powernukkitx.level.PlayerChunkManager","org.powernukkitx.level.ActorViewCleanup","org.powernukkitx.NexuzActorLifecycleTrace"),adapter,List.of("org.powernukkitx.terra.TerraGenerator","org.powernukkitx.terra.RleDetachedCache","org.powernukkitx.terra.RleDetachedCache$Reader","org.powernukkitx.terra.RleDetachedCache$Snapshot","org.powernukkitx.terra.RleDetachedCache$Store","org.powernukkitx.terra.crosschunk.finalize.PnxDurableProjectionReadback","org.powernukkitx.terra.crosschunk.finalize.PnxDurableProjectionReadback$Proof","org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime")).entrySet()){
        for(String name:group.getValue()){
          Class<?> c=Class.forName(name,false,loader);
          require(Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(group.getKey()),"wrong code source "+name);
          classes.put(name,c);
        }
      }
      var manager=classes.get("org.powernukkitx.level.PlayerChunkManager");
      var player=classes.get("org.powernukkitx.Player");
      var cleanup=classes.get("org.powernukkitx.level.ActorViewCleanup");
      require(Modifier.isPrivate(manager.getDeclaredMethod("unloadChunkForPlayer",long.class).getModifiers()),"native manager ABI changed");
      require(Modifier.isStatic(cleanup.getDeclaredMethod("unload",manager,player,long.class).getModifiers()),"cleanup linkage absent");
      var rt=classes.get("org.powernukkitx.terra.crosschunk.runtime.PnxGenerationJournalRuntime");
      var pos=Class.forName("org.powernukkitx.terra.crosschunk.journal.ChunkPos",false,loader);
      var prep=Class.forName("org.powernukkitx.terra.crosschunk.finalize.ChunkFinalizationCoordinator$Prepared",false,loader);
      var flag=rt.getDeclaredField("CLOSE_SCHEDULED_696");
      require(flag.getType()==boolean.class && Modifier.isStatic(flag.getModifiers()) && Modifier.isFinal(flag.getModifiers()),"close owner flag ABI changed");
      require(rt.getDeclaredMethod("deferPreparedTargetDuringClose",pos,prep,String.class).getReturnType()==boolean.class,"close defer ABI");
      require(rt.getDeclaredMethod("scheduleTargetPersistence",pos).getReturnType()==boolean.class,"scheduled persistence ABI");
      require(rt.getDeclaredMethod("persistPreparedTargetDuringClose",pos,prep).getReturnType()==boolean.class,"close persist ABI");
      require(rt.getDeclaredMethod("close").getReturnType()==void.class,"close ABI");
      try{Class.forName("org.powernukkitx.network.process.auth.OfflineSelfSignedChain",false,loader);throw new IllegalStateException("fixture auth class in combined core");}
      catch(ClassNotFoundException expected){}
      System.out.println("P121_STAGE703_LINK classes="+classes.size()+" initialized=false fixtureAuthAbsent=true combinedRuntimeAcceptance=false");
    }
 }
}
