import java.lang.reflect.Method;
import java.net.*;
import java.nio.file.*;
/** Actual split classloader negative; never instantiate or initialize Server/Level. */
public final class Stage775LoaderContract {
    static final class Split extends URLClassLoader {
        Split(URL[] urls,ClassLoader parent){super(urls,parent);}
        @Override protected Class<?> loadClass(String name,boolean resolve)throws ClassNotFoundException{
            if (!name.equals("org.powernukkitx.Server")&&!name.equals("org.powernukkitx.terra.probe.Stage763OwnerPhaseProbe"))return super.loadClass(name,resolve);
            synchronized(getClassLoadingLock(name)){
                Class<?> c=findLoadedClass(name);
                if(c==null)c=findClass(name);
                if(resolve)resolveClass(c);
                return c;
            }
        }
    }
    public static void main(String[] args)throws Exception{
        if(args.length!=2)throw new AssertionError("metrics,engine");
        Path metrics=Path.of(args[0]).toRealPath(),engine=Path.of(args[1]).toRealPath();
        try(Split child=new Split(new URL[]{metrics.toUri().toURL(),engine.toUri().toURL()},Stage775LoaderContract.class.getClassLoader())){
            Class<?> level=Class.forName("org.powernukkitx.level.Level",false,child);
            Class<?> server=Class.forName("org.powernukkitx.Server",false,child);
            if(level.getClassLoader()==server.getClassLoader()||server.getClassLoader()!=child||level.getClassLoader()!=Stage775LoaderContract.class.getClassLoader())throw new AssertionError("not actual split loader");
            if(!Path.of(level.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(engine)||!Path.of(server.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(engine))throw new AssertionError("wrong engine origin");
            Class<?> helper=Class.forName("org.powernukkitx.terra.probe.Stage763OwnerPhaseProbe",true,child);
            Method create=helper.getDeclaredMethod("create");create.setAccessible(true);
            Object result=create.invoke(null);
            Method available=helper.getDeclaredMethod("availableForContract");available.setAccessible(true);
            if(Boolean.TRUE.equals(available.invoke(result)))throw new AssertionError("split loader admitted");
            System.out.println("P121_STAGE775_SPLIT_LOADER_REFUSED exactOrigins=true noServerOrLevelStarted=true");
        }
    }
}