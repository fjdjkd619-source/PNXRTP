import java.nio.file.*;
import java.net.*;
import java.lang.reflect.*;
public final class GuardSplit780bContract {
 static void req(boolean b,String m){if(!b)throw new AssertionError(m);}
 static Object call(Class<?> c,String n,Class<?>[] sig,Object... args)throws Exception{
  Method m=c.getDeclaredMethod(n,sig);req(m.trySetAccessible(),"access "+n);return m.invoke(null,args);
 }
 static boolean layout(Class<?> g,Path p,Class<?> probe)throws Exception{return Boolean.TRUE.equals(call(g,"exactLayout",new Class<?>[]{Path.class,Class.class},p,probe));}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]).toRealPath(),ap=root.resolve("plugins/PNX-Terra-1.0.0.jar"),mp=root.resolve("plugins/NetworkReadinessProbe.jar");
  ClassLoader core=GuardSplit780bContract.class.getClassLoader();
  String G="org.powernukkitx.terra.crosschunk.finalize.OwnerPersistenceGuard779b",P="org.powernukkitx.terra.probe.R16NetworkReadinessProbe",H="org.powernukkitx.terra.probe.Stage763OwnerPhaseProbe",B="org.powernukkitx.terra.probe.Stage780bPersistPrepareBridge";
  try(URLClassLoader ad=new URLClassLoader(new URL[]{ap.toUri().toURL()},core);URLClassLoader met=new URLClassLoader(new URL[]{mp.toUri().toURL()},core);URLClassLoader other=new URLClassLoader(new URL[]{mp.toUri().toURL()},core)){
   Class<?> guard=Class.forName(G,false,ad),probe=Class.forName(P,false,met),bridge=Class.forName(B,false,met),terra=Class.forName("org.powernukkitx.terra.TerraPlugin",false,ad);
   req(guard.getClassLoader()==ad&&probe.getClassLoader()==met&&bridge.getClassLoader()==met&&ad!=met,"actual split loader");
   if(args.length==2&&args[1].equals("off")){
    Class<?> server=Class.forName("org.powernukkitx.Server",false,core),plugin=Class.forName("org.powernukkitx.plugin.Plugin",false,core);
    req(Boolean.FALSE.equals(call(bridge,"prepare",new Class<?>[]{server,plugin},null,null)),"default OFF bridge");
    System.out.println("P121_STAGE780B_BRIDGE_OFF zero selected setup");return;
   }
   req(call(bridge,"exactGuard",new Class<?>[]{Class.class,ClassLoader.class,Path.class},terra,ad,ap)==guard,"bridge exact actual adapter loader");
   req(call(bridge,"exactGuard",new Class<?>[]{Class.class,ClassLoader.class,Path.class},terra,met,ap)==null,"bridge wrong loader refusal");
   Path marker=root.resolve(".pnxterra-stage779-owner-persist");String good=(String)call(guard,"markerText",new Class<?>[]{Path.class},root);
   req(layout(guard,root,probe),"positive exact loaded metrics and adapter split loader");
   Files.writeString(marker,"bad\n");req(!layout(guard,root,probe),"bad marker");
   Files.delete(marker);req(!layout(guard,root,probe),"absent marker");
   Path donor=root.resolve(".stage780b-contract-marker");Files.writeString(donor,good);Files.createSymbolicLink(marker,donor);
   req(!layout(guard,root,probe),"symlink marker");
   Files.delete(marker);Files.delete(donor);Files.writeString(marker,good);
   String old=System.getProperty("pnxterra.stage780b.adapterSHA");System.setProperty("pnxterra.stage780b.adapterSHA","0".repeat(64));
   Files.writeString(marker,(String)call(guard,"markerText",new Class<?>[]{Path.class},root));
   req(!layout(guard,root,probe),"wrong adapter whole image even with matching marker");
   System.setProperty("pnxterra.stage780b.adapterSHA",old);Files.writeString(marker,good);
   try(URLClassLoader wrongProbeLoader=new URLClassLoader(new URL[]{mp.toUri().toURL()},core){
    @Override protected Class<?> loadClass(String n,boolean resolve)throws ClassNotFoundException{
     if(n.equals(H))return other.loadClass(n);return super.loadClass(n,resolve);
    }
   }){
    Class<?> bad=Class.forName(P,false,wrongProbeLoader);req(!layout(guard,root,bad),"metrics helper split loader refusal");
   }
   req(layout(guard,root,probe),"restored exact layout");
   Class<?> server=Class.forName("org.powernukkitx.Server",false,core),plugin=Class.forName("org.powernukkitx.plugin.Plugin",false,core),level=Class.forName("org.powernukkitx.level.Level",false,core);
   req(Boolean.FALSE.equals(call(guard,"prepare",new Class<?>[]{server,plugin},null,null)),"no server actual setup refusal");
   req(Boolean.FALSE.equals(call(guard,"permit",new Class<?>[]{level},new Object[]{null})),"no native arm");
   System.out.println("P121_STAGE780B_SPLIT_CONTRACT positiveLayout=2 bridgeExact=true negative=8 noServerOrLevelStarted=true");
  }
 }
}
