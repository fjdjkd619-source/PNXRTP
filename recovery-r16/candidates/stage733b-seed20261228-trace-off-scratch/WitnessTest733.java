import com.dfsek.terra.addons.noise.samplers.noise.ExpressionFunction;
import com.dfsek.terra.addons.noise.paralithic.noise.SeedContext;
import com.dfsek.paralithic.eval.parser.Parser;
import com.dfsek.paralithic.functions.dynamic.*;
import com.dfsek.paralithic.node.Statefulness;
import org.powernukkitx.terra.probe.ScratchWitness733;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;
import java.nio.file.*;
public class WitnessTest733{
 public static void main(String[] args)throws Exception{
  var inner=new ExpressionFunction(Map.of(),"x+z",Map.of(),new Parser.ParseOptions());
  DynamicFunction nested=new DynamicFunction(){
   public int getArgNumber(){return 1;}
   public Statefulness statefulness(){return Statefulness.CONTEXTUAL;}
   public double eval(double... x){throw new AssertionError();}
   public double eval(Context ctx,double... x){return inner.getNoiseRaw(((SeedContext)ctx).getSeed(),x[0],0,2);}
  };
  var outer=new ExpressionFunction(Map.of("nested",nested),"nested(x)+z",Map.of(),new Parser.ParseOptions());
  AtomicInteger ids=new AtomicInteger(); var p=new ForkJoinPool(2,pool->{var w=ForkJoinPool.defaultForkJoinWorkerThreadFactory.newThread(pool);w.setName("ComputeThreadPool-thread-"+ids.getAndIncrement());return w;},null,false);
  CountDownLatch barrier=new CountDownLatch(2);
  Runnable load=()->{try{barrier.countDown();if(!barrier.await(3,TimeUnit.SECONDS))throw new AssertionError();for(int i=0;i<1000;i++)if(outer.getNoiseRaw(999,1,0,3)!=6)throw new AssertionError();}catch(Exception e){throw new RuntimeException(e);}};
  var a=p.submit(load);var b=p.submit(load);a.get();b.get();
  ScratchWitness733.submit(p,outer.getClass().getClassLoader(),Path.of(args[0]),Boolean.getBoolean("pnxterra.stage711.expressionScratch"),"fresh");
  p.shutdown();if(!p.awaitTermination(15,TimeUnit.SECONDS))throw new AssertionError();
 }
}