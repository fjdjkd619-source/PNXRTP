import java.net.*;
import java.nio.file.*;
import java.lang.reflect.*;
public final class VerifyActivation {
  static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
  public static void main(String[] args)throws Exception{
    if(args.length!=2)throw new IllegalArgumentException("metrics path, mode");
    String mode=args[1];Path metrics=Path.of(args[0]).toRealPath();
    ClassLoader parent=VerifyActivation.class.getClassLoader();
    Class<?> probe=Class.forName("stage778.HeartbeatProbe",false,parent);
    Class<?> server=Class.forName("org.powernukkitx.Server",false,parent);
    Class<?> level=Class.forName("org.powernukkitx.level.Level",false,parent);
    Class<?> scheduler=Class.forName("org.powernukkitx.scheduler.ServerScheduler",false,parent);
    check(probe.getClassLoader()==level.getClassLoader()&&level.getClassLoader()==server.getClassLoader()&&scheduler.getClassLoader()==parent,"core split");
    // No generic public arm(level,scheduler,thread...) remains.
    for(Method method:probe.getMethods())check(!method.getName().equals("arm"),"old arbitrary arm remains");
    check(Boolean.FALSE.equals(probe.getMethod("prepare").invoke(null)),"arbitrary caller prepared");
    try(URLClassLoader child=new URLClassLoader(new URL[]{metrics.toUri().toURL()},parent)){
        Class<?> helper=Class.forName("org.powernukkitx.terra.probe.Stage763OwnerPhaseProbe",true,child);
        check(helper.getClassLoader()==child,"metrics not child");
        Method create=helper.getDeclaredMethod("create");create.setAccessible(true);
        Object result=create.invoke(null);
        Method available=helper.getDeclaredMethod("availableForContract");available.setAccessible(true);
        check(Boolean.TRUE.equals(available.invoke(result))==!mode.equals("missing-marker"),"layout/setup guard");
        check(Boolean.FALSE.equals(probe.getMethod("armVerified",server).invoke(null,new Object[]{null})),"arbitrary caller or null Server armed");
    }
    Class<?> session=Class.forName("stage778.HeartbeatProbe$Session",false,parent);
    Constructor<?> ctor=session.getDeclaredConstructor(level,scheduler,Thread.class,int.class,int.class);ctor.setAccessible(true);
    Object synthetic=ctor.newInstance(null,null,Thread.currentThread(),32,32);
    Method selected=session.getDeclaredMethod("selected",int.class);selected.setAccessible(true);
    int count=0,last=-1;for(int i=0;i<1100;i++)if(Boolean.TRUE.equals(selected.invoke(synthetic,i))){count++;last=i;check(i%32==0,"ordinal drift");}
    check(count==32&&last==992,"ordinal coverage math");
    check(((long[][])probe.getMethod("snapshot").invoke(null)).length==0,"unexpected real arm");
    System.out.println("P121_STAGE778B_BUILD_GUARD mode="+mode+" setupOnly=true ordinalPlanExact=true noServerOrLevelStarted=true");
  }
}
