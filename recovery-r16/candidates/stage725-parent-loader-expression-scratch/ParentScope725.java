import java.lang.reflect.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;
public final class ParentScope725 {
 static void req(boolean b,String why){if(!b)throw new IllegalStateException(why);}
 static void equal(double a,double b){req(Double.doubleToRawLongBits(a)==Double.doubleToRawLongBits(b),"raw mismatch");}
 public static void main(String[] args)throws Exception{
  req(args.length==3,"parent adapter, child addon, arm");
  boolean on=Boolean.parseBoolean(args[2]);
  Path a=Path.of(args[0]).toRealPath(),b=Path.of(args[1]).toRealPath();
  try(URLClassLoader parent=new URLClassLoader(new URL[]{a.toUri().toURL()},ParentScope725.class.getClassLoader())){
   Class<?> bootstrap=Class.forName("com.dfsek.terra.api.addon.bootstrap.BootstrapAddonClassLoader",true,parent);
   try(URLClassLoader child=(URLClassLoader)bootstrap.getConstructor(URL[].class,ClassLoader.class).newInstance(new URL[]{b.toUri().toURL()},parent)){
    String base="com.dfsek.paralithic.";
    for(String name:List.of("Expression","eval.parser.Parser","eval.ExpressionBuilder","util.DynamicClassLoader","util.ExpressionScratch711")){
     Class<?> c=Class.forName(base+name,true,child);
     req(c.getClassLoader()==parent&&c.getProtectionDomain().getCodeSource().getLocation().toURI().equals(a.toUri()),"parent origin "+name);
    }
    Class<?> helper=Class.forName(base+"util.ExpressionScratch711",true,parent);
    Class<?> expr=Class.forName("com.dfsek.terra.addons.noise.samplers.noise.ExpressionFunction",true,child);
    req(expr.getClassLoader()==child&&expr.getProtectionDomain().getCodeSource().getLocation().toURI().equals(b.toUri()),"child noise origin");
    Class<?> options=Class.forName(base+"eval.parser.Parser$ParseOptions",true,parent);
    Object parseOptions=options.getConstructor().newInstance();
    Constructor<?> ctor=expr.getConstructor(Map.class,String.class,Map.class,options);
    Object sampler=ctor.newInstance(Map.of(),"x",Map.of(),parseOptions);
    Field f=expr.getDeclaredField("scratch711");f.setAccessible(true);
    Object ticket=f.get(sampler);
    req(ticket!=null&&ticket.getClass().getClassLoader()==parent,"actual parent ticket claimed in child noise");
    Field generated=expr.getDeclaredField("expression");generated.setAccessible(true);
    Object evaluator=generated.get(sampler);
    ClassLoader defining=evaluator.getClass().getClassLoader();
    req(defining.getClass()==Class.forName(base+"util.DynamicClassLoader",true,parent)&&defining.getParent()==parent,"actual generated parent definition identity");
    Method raw=expr.getMethod("getNoiseRaw",long.class,double.class,double.class,double.class);
    double[] samples={0,-0.0,Double.MIN_VALUE,Double.POSITIVE_INFINITY,Double.longBitsToDouble(0x7ff8000000000033L)};
    for(double x:samples)equal((double)raw.invoke(sampler,999L,x,1.,2.),x);
    long[] counters=(long[])helper.getMethod("diagnostic").invoke(null);
    req(counters[0]==0&&counters[2]==samples.length&&counters[3]==samples.length&&counters[4]==(on?samples.length:0),"real parent scratch counters");
    System.out.println("P121_STAGE725_PARENT_SCOPE mode="+on+" noiseChild=true helperParent=true exactClass=true eligible="+counters[3]+" used="+counters[4]);
   }
  }
 }
}
