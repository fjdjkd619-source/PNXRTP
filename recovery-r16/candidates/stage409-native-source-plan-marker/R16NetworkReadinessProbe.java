package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.ChunkGenerationState;
import java.util.*;
public final class R16NetworkReadinessProbe extends PluginBase{
 private static final int[][] SITES={{64,-64},{-63,64},{127,127},{-128,-128},{192,-177},{-201,183}};
 private String phase;private boolean started;private int index;private Level level;private Object generator;private boolean detached;
 @Override public void onEnable(){
  if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")||Runtime.getRuntime().availableProcessors()!=3)throw new IllegalStateException("fixture only");
  getServer().getComputeThreadPool().setParallelism(2);phase=System.getProperty("pnxterra.fixture.planPhase","native");detached=!phase.equals("native");
  getServer().getScheduler().scheduleRepeatingTask(this,this::start,20);
 }
 private void start(){
  if(started||getServer().getDefaultLevel()==null)return;started=true;level=getServer().getDefaultLevel();generator=level.getGenerator();next();
 }
 private void next(){
  if(index>=SITES.length){System.out.println((phase.equals("plan")?"P121_PLAN_PHASE_DONE":"P121_ANCHOR_TRANSCRIPT_DONE")+" mode="+detached+" count="+index);return;}
  int[] site=SITES[index];int x=site[0],z=site[1];long begin=System.nanoTime();
  if(detached)getServer().getComputeThreadPool().execute(()->{
   try{
    String plan=(String)generator.getClass().getMethod(phase.equals("plan")?"fixtureDetachedAnchorTranscript":"fixtureLoadDetachedPlan",int.class,int.class).invoke(generator,x,z);
    System.out.printf(Locale.ROOT,(phase.equals("plan")?"P121_ANCHOR_PLAN":"P121_RESUMED_PLAN")+" x=%d z=%d ms=%.3f %s%n",x,z,(System.nanoTime()-begin)/1e6,plan);
    if(phase.equals("plan")){index++;if(index==3)generator.getClass().getMethod("fixtureSealPlannedSources").invoke(generator);next();}else materialize(x,z,begin);
   }catch(Throwable e){fail(e);}
  });else materialize(x,z,begin);
 }
 private void materialize(int x,int z,long begin){
  level.requestChunkGenerationToState(x,z,ChunkGenerationState.NEEDS_POPULATION).whenComplete((c,err)->{
   if(err!=null){fail(err);return;}getServer().getComputeThreadPool().execute(()->collect(x,z,begin));
  });
 }
 private void collect(int x,int z,long begin){
  try{
   String method="fixtureOrdinaryAnchorTranscript";
   String result=(String)generator.getClass().getMethod(method,int.class,int.class).invoke(generator,x,z);
   System.out.printf(Locale.ROOT,"P121_ANCHOR_TRANSCRIPT mode=%b x=%d z=%d ms=%.3f %s%n",detached,x,z,(System.nanoTime()-begin)/1e6,result);
   index++;next();
  }catch(Throwable e){fail(e);}
 }
 private void fail(Throwable e){e.printStackTrace();System.out.println("P121_ANCHOR_TRANSCRIPT_FAILURE "+e);}
}
