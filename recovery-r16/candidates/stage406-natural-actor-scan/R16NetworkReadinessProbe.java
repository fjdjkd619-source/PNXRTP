package org.powernukkitx.terra.probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.generator.ChunkGenerationState;
import java.util.*;
public final class R16NetworkReadinessProbe extends PluginBase{
 private int[][] SITES;
 private boolean started;private int index;private Level level;private Object generator;private boolean detached;
 @Override public void onEnable(){
  if(!Boolean.getBoolean("pnxterra.fixture.detachedAnchorTranscript")||Runtime.getRuntime().availableProcessors()!=3)throw new IllegalStateException("fixture only");
  getServer().getComputeThreadPool().setParallelism(2);detached=Boolean.getBoolean("pnxterra.fixture.detachedMode");
  getServer().getScheduler().scheduleRepeatingTask(this,this::start,20);
 }
 private void start(){
  if(started||getServer().getDefaultLevel()==null)return;started=true;level=getServer().getDefaultLevel();generator=level.getGenerator();getServer().getComputeThreadPool().execute(()->{try{SITES=(int[][])generator.getClass().getMethod("fixtureNaturalGridCandidates").invoke(generator);next();}catch(Throwable e){fail(e);}});
 }
 private void next(){
  if(index>=SITES.length){System.out.println("P121_ANCHOR_TRANSCRIPT_DONE mode="+detached+" count="+index);return;}
  int[] site=SITES[index];int x=site[0],z=site[1];long begin=System.nanoTime();
  if(detached)getServer().getComputeThreadPool().execute(()->collect(x,z,begin));
  else level.requestChunkGenerationToState(x,z,ChunkGenerationState.NEEDS_POPULATION).whenComplete((c,err)->{
   if(err!=null){fail(err);return;}getServer().getComputeThreadPool().execute(()->collect(x,z,begin));
  });
 }
 private void collect(int x,int z,long begin){
  try{
   String method=detached?"fixtureDetachedAnchorTranscript":"fixtureOrdinaryAnchorTranscript";
   String result=(String)generator.getClass().getMethod(method,int.class,int.class).invoke(generator,x,z);
   System.out.printf(Locale.ROOT,"P121_ANCHOR_TRANSCRIPT mode=%b x=%d z=%d ms=%.3f %s%n",detached,x,z,(System.nanoTime()-begin)/1e6,result);
   index++;next();
  }catch(Throwable e){fail(e);}
 }
 private void fail(Throwable e){e.printStackTrace();System.out.println("P121_ANCHOR_TRANSCRIPT_FAILURE "+e);}
}
