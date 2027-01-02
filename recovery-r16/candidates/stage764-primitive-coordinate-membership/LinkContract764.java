import java.lang.reflect.*;
import java.net.*;
import java.nio.file.*;
/** Actual native PluginClassLoader; isolated build test class is separately loaded,
 * never added to an adapter or executable artifact. */
public final class LinkContract764 {
 static void req(boolean x,String m){if(!x)throw new AssertionError(m);}
 static Class<?> load(ClassLoader cl,String n)throws Exception{Class<?> c=Class.forName(n,false,cl);c.getDeclaredMethods();c.getDeclaredFields();c.getDeclaredConstructors();return c;}
 static void marker(Path root,String name,String text)throws Exception{Files.writeString(root.resolve(name),text+"\n"+root.toRealPath()+"\n");}
 static Path exec(Method m,Path r,boolean on)throws Exception{return (Path)m.invoke(null,r.toRealPath(),on);}
 static void guard(Class<?> permit)throws Exception{
    Method method=permit.getDeclaredMethod("executable",Path.class,boolean.class);method.setAccessible(true);
    Path tmp=Files.createTempDirectory("stage764-guard-");
    try{
       Path build=Files.createDirectories(tmp.resolve("build764/paired-on/plugins")).getParent();
       Files.writeString(build.resolve("powernukkitx.jar"),"test core");Files.writeString(build.resolve("plugins/PNX-Terra-1.0.0.jar"),"test adapter");
       req(exec(method,build,true)==null,"no build marker");
       marker(build,".pnxterra-stage764-build-link","PNXRTP-STAGE764-BUILD-LINK-v1");
       req(exec(method,build,false)==null&&exec(method,build,true).equals(build.toRealPath().resolve("powernukkitx.jar")),"build marker and flag");
       Files.writeString(build.resolve("start.sh"),"not a launch script");req(exec(method,build,true)==null,"launcher refused");Files.delete(build.resolve("start.sh"));
       Path bm=build.resolve(".pnxterra-stage764-build-link"),backup=build.resolve("other-marker");Files.move(bm,backup);Files.createSymbolicLink(bm,backup.getFileName());
       req(exec(method,build,true)==null,"marker symlink");Files.delete(bm);Files.move(backup,bm);
       Path nativeRoot=Files.createDirectories(tmp.resolve("cloud-stage765/paired-on/plugins")).getParent();
       Files.writeString(nativeRoot.resolve("powernukkitx.jar"),"test frozen core");Files.writeString(nativeRoot.resolve("plugins/PNX-Terra-1.0.0.jar"),"test adapter");
       marker(nativeRoot,".pnxterra-stage764-native","PNXRTP-STAGE764-NATIVE-v1");
       Path engine=Files.createDirectories(nativeRoot.resolve("engine")),executable=engine.resolve("powernukkitx.jar");
       Files.writeString(executable,"test overlay core");
       req(exec(method,nativeRoot,true)==null,"independent driver marker absent");
       marker(nativeRoot,".stage765-cloud-only","stage765-cloud-terrain-v1");
       req(exec(method,nativeRoot,true).equals(executable.toRealPath()),"exact native driver marker guard");
       Files.delete(executable);Files.createLink(executable,nativeRoot.resolve("powernukkitx.jar"));
       req(exec(method,nativeRoot,true)==null,"native hardlink original/executable");
       Files.delete(executable);Files.createSymbolicLink(executable,Path.of("../powernukkitx.jar"));
       req(exec(method,nativeRoot,true)==null,"native symlink executable");
       Files.delete(executable);Files.writeString(executable,"test overlay core");marker(nativeRoot,".pnxterra-stage764-build-link","PNXRTP-STAGE764-BUILD-LINK-v1");
       req(exec(method,nativeRoot,true)==null,"mixed native/build markers");Files.delete(nativeRoot.resolve(".pnxterra-stage764-build-link"));
       Path driver=nativeRoot.resolve(".stage765-cloud-only");Files.writeString(driver,"wrong\n");
       req(exec(method,nativeRoot,true)==null,"wrong driver marker");
       System.out.println("P121_STAGE764_GUARD_CONTRACT_PASS");
    }finally{try(var files=Files.walk(tmp)){for(Path p:files.sorted(java.util.Comparator.reverseOrder()).toList())Files.deleteIfExists(p);}}
 }
 public static void main(String[] args)throws Exception{
    req(args.length==3,"adapter.jar testclasses expectedEnabled");
    boolean expected=Boolean.parseBoolean(args[2]);
    ClassLoader parent=LinkContract764.class.getClassLoader();
    Class<?> server=load(parent,"org.powernukkitx.Server"),jpl=load(parent,"org.powernukkitx.plugin.JavaPluginLoader"),pcl=load(parent,"org.powernukkitx.plugin.PluginClassLoader");
    req(pcl.getSuperclass()==URLClassLoader.class,"actual native plugin loader");
    Object javaLoader=jpl.getConstructor(server).newInstance(new Object[]{null});
    Constructor<?> ctor=pcl.getDeclaredConstructor(jpl,ClassLoader.class,java.io.File.class);ctor.setAccessible(true);
    try(URLClassLoader plugin=(URLClassLoader)ctor.newInstance(javaLoader,parent,Path.of(args[0]).toFile());
        URLClassLoader tests=new URLClassLoader(new URL[]{Path.of(args[1]).toRealPath().toUri().toURL()},plugin)){
       Class<?> nativeWorld=load(plugin,"org.powernukkitx.terra.delegate.PNXServerWorld"),nativePermit=load(plugin,"org.powernukkitx.terra.delegate.Stage764CoordinatePermit");
       Class<?> nativeManager=load(parent,"org.powernukkitx.level.generator.object.BlockManager"),test=load(tests,"stage764.ContractWorld764");
       req(nativeWorld.getClassLoader()==plugin&&nativePermit.getClassLoader()==plugin&&nativeManager.getClassLoader()==parent&&test.getClassLoader()==tests&&test.getSuperclass()==nativeWorld,"actual exact cross-loader identity");
       req(Class.forName(nativeManager.getName(),false,plugin)==nativeManager,"adapter primitive core method resolves to parent");
       guard(nativePermit);test.getMethod("run",boolean.class).invoke(null,expected);
    }
    System.out.println("P121_STAGE764_LINK_CONTRACT_PASS enabled="+expected+" nativeServer=false");
 }
}
