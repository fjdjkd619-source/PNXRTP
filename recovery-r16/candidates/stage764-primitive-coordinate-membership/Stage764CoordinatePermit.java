package org.powernukkitx.terra.delegate;
import java.nio.file.*;
import org.powernukkitx.level.generator.object.BlockManager;

/** Isolated build or fixed-target cloud candidate only. No live-host activation. */
public final class Stage764CoordinatePermit {
 static final String PROPERTY="pnxterra.fixture.stage764.primitiveCoordinates";
 static final String BUILD=".pnxterra-stage764-build-link", NATIVE=".pnxterra-stage764-native", DRIVER=".stage765-cloud-only";
 public static final boolean ENABLED=enabled();
 private static boolean marker(Path root,String name,String text)throws Exception{
    Path p=root.resolve(name);String value=text+"\n"+root+"\n";
    return Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)&&Files.size(p)==value.getBytes(java.nio.charset.StandardCharsets.UTF_8).length&&Files.readString(p).equals(value);
 }
 private static Path source(Class<?> c)throws Exception{
    return Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
 }
 static Path executable(Path root,boolean flag){
    try{
       if(!flag||!root.equals(root.toRealPath())||!root.getFileName().toString().equals("paired-on")||!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS))return null;
       Path original=root.resolve("powernukkitx.jar"),engine=root.resolve("engine"),executable=engine.resolve("powernukkitx.jar");
       Path plugins=root.resolve("plugins"),adapter=plugins.resolve("PNX-Terra-1.0.0.jar");
       if(!Files.isRegularFile(original,LinkOption.NOFOLLOW_LINKS)||!Files.isDirectory(plugins,LinkOption.NOFOLLOW_LINKS)
          ||!Files.isRegularFile(adapter,LinkOption.NOFOLLOW_LINKS)||Files.exists(root.resolve("start.sh"),LinkOption.NOFOLLOW_LINKS))return null;
       String parent=root.getParent().getFileName().toString();
       if(parent.equals("build764")&&marker(root,BUILD,"PNXRTP-STAGE764-BUILD-LINK-v1")
           &&!Files.exists(root.resolve(NATIVE),LinkOption.NOFOLLOW_LINKS)&&!Files.exists(root.resolve(DRIVER),LinkOption.NOFOLLOW_LINKS)&&!Files.exists(engine,LinkOption.NOFOLLOW_LINKS))return original;
       if(parent.equals("cloud-stage765")&&marker(root,NATIVE,"PNXRTP-STAGE764-NATIVE-v1")
           &&marker(root,DRIVER,"stage765-cloud-terrain-v1")&&!Files.exists(root.resolve(BUILD),LinkOption.NOFOLLOW_LINKS)
           &&Files.isDirectory(engine,LinkOption.NOFOLLOW_LINKS)&&Files.isRegularFile(executable,LinkOption.NOFOLLOW_LINKS)
           &&!Files.isSameFile(original,executable))return executable;
       return null;
    }catch(Exception e){return null;}
 }
 private static boolean enabled(){
    try{
       if(!Boolean.getBoolean(PROPERTY))return false;
       Path root=Path.of(".").toRealPath(),core=executable(root,true);
       return core!=null&&source(BlockManager.class).equals(core.toRealPath())&&source(Stage764CoordinatePermit.class).equals(root.resolve("plugins/PNX-Terra-1.0.0.jar").toRealPath());
    }catch(Exception e){return false;}
 }
 private Stage764CoordinatePermit(){}
}
