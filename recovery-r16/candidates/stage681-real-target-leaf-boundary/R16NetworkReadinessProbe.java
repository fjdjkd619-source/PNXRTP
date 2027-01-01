package org.powernukkitx.terra.probe;

import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import java.nio.file.*;
import java.util.concurrent.CompletableFuture;

/** Disposable native headless diagnostic. All generation through real requestToState; no fake states. */
public final class R16NetworkReadinessProbe extends PluginBase{
    private Level level;
    private CompletableFuture<IChunk> source,target;
    private boolean retained,done;
    private int tick;
    private static boolean ready(Chunk c){
       return !c.isDiscarded()&&c.isGenerationComplete()&&!c.isGenerationPublicationPending()&&c.isAvailable();
    }
    private static boolean admitted(){
       if(!Boolean.getBoolean("pnxterra.fixture.stage681.target"))return false;
       try{
          Path root=Path.of(".").toRealPath(), marker=root.resolve(".pnxterra-local-protocol-fixture");
          return Files.isRegularFile(marker,LinkOption.NOFOLLOW_LINKS)&&Files.readString(marker).equals("pnxterra-local-protocol-fixture-v1\n"+root+"\n");
       }catch(Exception e){return false;}
    }
    @Override public void onEnable(){
       if(!admitted())throw new IllegalStateException("Stage681 isolated fixture required");
       int computeBudget=Integer.getInteger("pnxterra.fixture.computeWorkers",2);
       if(computeBudget<2||computeBudget>3||Runtime.getRuntime().availableProcessors()!=3)throw new IllegalStateException("fixture compute budget invalid");
       var pool=getServer().getComputeThreadPool();
       pool.setParallelism(computeBudget);
       if(pool.getParallelism()!=computeBudget)throw new IllegalStateException("fixture pool setting refused");
       getServer().getScheduler().scheduleRepeatingTask(this,this::sample,20);
    }
    private void sample(){
       if(done)return;
       try{
          if(!Files.isRegularFile(Path.of(".stage681-start")))return;
          if(!Files.readString(Path.of(".stage681-start")).equals("isolated native explicit target diagnostic\n"))throw new IllegalStateException("bad target marker");
          if(level==null){
             level=getServer().getDefaultLevel();
             if(level==null)return;
             if(!level.getName().equals("world")||level.getGenerator()==null||!level.getGenerator().requiresDurableChunkPublication())throw new IllegalStateException("exact native durable world absent");
             for(int x=4;x<=5;x++)for(int z=11;z<=12;z++)level.retainGenerationTask(Level.chunkHash(x,z));
             retained=true;
             System.out.println("P121_STAGE681_REQUEST phase=source x=4 z=11 state=COMPLETE");
             source=level.requestChunkGenerationToState(4,11,ChunkGenerationState.COMPLETE);
          }
          if(++tick%20==0){
             var a=level.getPhysicalChunkIfLoaded(4,11);var b=level.getPhysicalChunkIfLoaded(5,12);
             System.out.printf("P121_STAGE681_PROGRESS source=%s target=%s%n",a==null?"absent":a.getGenerationState(),b==null?"absent":b.getGenerationState());
          }
          if(target==null&&source.isDone()){
             var exact=source.join();
             if(!(exact instanceof Chunk c)||level.getPhysicalChunkIfLoaded(4,11)!=c)throw new IllegalStateException("source future not exact owner");
             if(!ready(c))return;
             if(level.getPhysicalChunkIfLoaded(5,12) instanceof Chunk p&&p.isGenerationComplete()&&!p.isGenerationPublicationPending())throw new IllegalStateException("target already published before explicit request");
             System.out.println("P121_STAGE681_REQUEST phase=target x=5 z=12 state=COMPLETE sourcePublished=true");
             target=level.requestChunkGenerationToState(5,12,ChunkGenerationState.COMPLETE);
          }
          if(target!=null&&target.isDone()){
             if(target.isCompletedExceptionally()){
                try{target.join();}catch(Exception e){System.out.println("P121_STAGE681_TARGET_FUTURE_FAILED "+e.getClass().getName()+": "+e.getMessage());}
                done=true;return;
             }
             var exact=target.join();
             if(!(exact instanceof Chunk c)||level.getPhysicalChunkIfLoaded(5,12)!=c)throw new IllegalStateException("target future not exact owner");
             if(!ready(c))return;
             System.out.println("P121_STAGE681_TARGET_READY target=5,12 complete=true pending=false available=true");
             done=true;
          }
       }catch(Exception error){System.out.println("P121_STAGE681_TARGET_ERROR "+error.getClass().getName()+": "+error.getMessage());done=true;}
    }
    @Override public void onDisable(){
       if(retained&&level!=null)for(int x=4;x<=5;x++)for(int z=11;z<=12;z++)level.releaseGenerationTask(Level.chunkHash(x,z));
    }
}
