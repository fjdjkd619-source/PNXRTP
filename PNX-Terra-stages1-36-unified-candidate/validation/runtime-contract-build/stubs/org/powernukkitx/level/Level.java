package org.powernukkitx.level;
import org.powernukkitx.level.format.IChunk;
public class Level {
  private boolean closing;
  private final Scheduler scheduler = new Scheduler();
  public record GenerationDiagnostic(org.powernukkitx.level.generator.ChunkGenerationState chunkState,
      org.powernukkitx.level.generator.ChunkGenerationState demandTarget,
      org.powernukkitx.level.generator.ChunkGenerationState requestState,
      boolean queued, int pendingCount, int inFlightCount) { }
  public void haltChunkGeneration(org.powernukkitx.level.generator.PermanentGenerationException failure){}
  public String getName(){return "test";} public long getSeed(){return 1L;}
  public boolean isClosing(){return closing;} public void beginClosing(){closing=true;}
  public record Server(boolean isRunning) {}
  public Server getServer(){return new Server(!closing);}
  public Scheduler getScheduler(){return scheduler;}
  public static final class Scheduler {
    private final java.util.List<Runnable> tasks = new java.util.ArrayList<>();
    private boolean rejecting;
    public void reject(boolean value){rejecting=value;}
    public void scheduleTask(Runnable task){
      if(rejecting)throw new java.util.concurrent.RejectedExecutionException();
      tasks.add(task);
    }
    public void scheduleDelayedTask(Runnable task,int delay){
      if(delay!=1)throw new AssertionError("not a next tick");
      scheduleTask(task);
    }
    public int queuedTasks(){return tasks.size();}
    public void runScheduledTasks(){var batch=java.util.List.copyOf(tasks);tasks.clear();for(Runnable task:batch)task.run();}
  }
  public IChunk getChunkIfLoaded(int x,int z){return null;}
  public boolean isChunkGenerating(int x,int z){return false;}
  public GenerationDiagnostic getChunkGenerationDiagnostic(int x,int z){return new GenerationDiagnostic(null,null,null,false,0,0);}
  public boolean generateChunkToStage(int x,int z,String stage,boolean recover){return true;}
  public java.util.concurrent.CompletableFuture<IChunk> requestChunkGenerationToState(int x,int z,org.powernukkitx.level.generator.ChunkGenerationState state){return java.util.concurrent.CompletableFuture.completedFuture(null);}
}
