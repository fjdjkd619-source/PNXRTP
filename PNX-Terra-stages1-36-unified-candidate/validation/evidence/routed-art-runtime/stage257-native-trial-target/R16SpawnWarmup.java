package org.powernukkitx.terra.admin;

import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.command.ConsoleCommandSender;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.scheduler.TaskHandler;

/** Explicit console-only spawn preparation. No action on enable, no player,
 * network, world migration or direct writes; requests the normal durable
 * COMPLETE path in bounded batches on a separate immutable new-world server.
 * On cancellation, stop new work and drain already accepted futures.
 */
public final class R16SpawnWarmup extends PluginBase {
 private boolean anchorPhase;
 private static final int MAX_PENDING=4;
 private static final long LIMIT_NS=20L*60*1_000_000_000L;
 private Level level;
 private List<SpawnWarmupPlan.Target> plan=List.of();
 private final LinkedHashMap<SpawnWarmupPlan.Target,CompletableFuture<IChunk>> pending=new LinkedHashMap<>();
 private TaskHandler task;
 private int submitted,completed; private long begin; private String stopReason;
 @Override public boolean onCommand(CommandSender sender,Command command,String label,String[] args){
  if(!command.getName().equalsIgnoreCase("r16warmup"))return false;
  if(!(sender instanceof ConsoleCommandSender)){sender.sendMessage("R16 warmup is console-only for a separate immutable test world.");return true;}
  try{
   if(args.length==1&&args[0].equalsIgnoreCase("status")){
    sender.sendMessage(status());return true;
   }
   if(args.length==1&&args[0].equalsIgnoreCase("cancel")){
    if(task!=null&&stopReason==null)stopReason="operator cancelled further submissions";
    sender.sendMessage(status());return true;
   }
   if(args.length!=2||!args[0].equalsIgnoreCase("start")){sender.sendMessage("Usage: r16warmup start <radius 1..6> | status | cancel");return true;}
   if(task!=null){sender.sendMessage("Already running: "+status());return true;}
   int radius=Integer.parseInt(args[1]);
   if((radius!=1&&radius!=2)||!Files.isRegularFile(Path.of(getServer().getDataPath(),".pnxterra-native-trial-collision"),LinkOption.NOFOLLOW_LINKS))throw new IllegalStateException("Pinned separate natural-site fixture, radius2 only");
   Level active=getServer().getDefaultLevel();
   if(active==null||active.isClosing()||!getServer().getOnlinePlayers().isEmpty()||active.getDimensionData().getDimensionId()!=0||!active.getFolderName().equals("world")||!active.getGenerator().getClass().getName().equals("org.powernukkitx.terra.TerraGenerator")||!hasPrivateVersionBoundReceipt())
    throw new IllegalStateException("Requires empty-player, default Overworld Terra, explicit version-bound new-world receipt.");
   anchorPhase=radius==1; int cx=anchorPhase?-31:-30,cz=anchorPhase?218:223; // exact native Pass40 distributor witness seed20261228 origin(-507,71,3647), rotation-envelope square
   List<SpawnWarmupPlan.Target> next=List.of(new SpawnWarmupPlan.Target(cx,cz));
   level=active;plan=next;submitted=completed=0;stopReason=null;begin=System.nanoTime();
   task=getServer().getScheduler().scheduleRepeatingTask(this,this::tick,2);
   String message="R16_SPAWN_WARMUP_START targets="+plan.size()+" radius="+radius+" center="+cx+","+cz+" maxPending="+MAX_PENDING+" noPlayers=true";
   getLogger().info(message);sender.sendMessage(message);
  }catch(Exception e){sender.sendMessage("R16 warmup refused: "+e.getMessage());}
  return true;
 }
 private boolean hasPrivateVersionBoundReceipt(){
  Path journal=Path.of(getServer().getDataPath(),"plugins","PNX-Terra","journal");
  if(!Files.isDirectory(journal,LinkOption.NOFOLLOW_LINKS))return false;
  try(var paths=Files.list(journal)){
   var r=paths.filter(p->p.getFileName().toString().endsWith(".pnxterra.wal.generation-policy")).toList();
   if(r.size()!=1||!Files.isRegularFile(r.getFirst(),LinkOption.NOFOLLOW_LINKS)||Files.size(r.getFirst())>4096)return false;
   var lines=Files.readAllLines(r.getFirst());
   String expected=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(("world|"+getServer().getDefaultLevel().getSeed()+"|dimension=0").getBytes(java.nio.charset.StandardCharsets.UTF_8)));
   if(lines.size()!=7||!lines.get(0).equals("pnxterra-generation-policy-v1")||!lines.get(1).equals("immutable-base-v1")||!lines.get(2).equals(expected)||!r.getFirst().getFileName().toString().equals(expected+".pnxterra.wal.generation-policy"))return false;
   for(int i=2;i<7;i++)if(!lines.get(i).matches("[0-9a-f]{64}"))return false;
   return true;
  }catch(Exception e){return false;}
 }
 private String status(){return "R16 warmup "+(task==null?"idle":stopReason==null?"running":"draining")+" completed="+completed+"/"+plan.size()+" submitted="+submitted+" inFlight="+pending.size()+(stopReason==null?"":" reason="+stopReason);}
 private void tick(){
  if(task==null)return;
  if(stopReason==null){
   if(level==null||level.isClosing()||!getServer().isRunning())stopReason="owning level/server is closing";
   else if(!getServer().getOnlinePlayers().isEmpty())stopReason="player joined; no further warmup submissions";
   else if(System.nanoTime()-begin>LIMIT_NS)stopReason="operator warmup time limit; drain outstanding";
  }
  var iter=pending.entrySet().iterator();
  while(iter.hasNext()){
   var e=iter.next();if(!e.getValue().isDone())continue;
   var pos=e.getKey();
   try{
    IChunk i=e.getValue().join();
    if(anchorPhase ? i.getGenerationState().getNativeId()<ChunkGenerationState.NEEDS_POPULATION.getNativeId() : (!(i instanceof Chunk c)||c!=level.getChunkIfLoaded(pos.x(),pos.z())||!c.isInitiated()||!c.isStorageResolved()||!c.isGenerationComplete()||c.isGenerationPublicationPending()||!c.isLightingReady()||!c.isAvailable()||!c.getExtraData().getString("pnxterra:projection-v1").matches("[0-9a-f]{64}")))
     throw new IllegalStateException("requested chunk did not reach durable network-ready boundary "+pos);
    completed++;
    if(completed%8==0||completed==plan.size())getLogger().info("R16_SPAWN_WARMUP_PROGRESS "+status());
   }catch(RuntimeException failure){
    if(stopReason==null)stopReason="native completion failed";
    getLogger().error("R16 warmup target failed "+pos,failure);
   }finally{
    level.releaseGenerationTask(Level.chunkHash(pos.x(),pos.z()));iter.remove();
   }
  }
  while(stopReason==null&&pending.size()<MAX_PENDING&&submitted<plan.size()){
   var pos=plan.get(submitted++);long key=Level.chunkHash(pos.x(),pos.z());
   level.retainGenerationTask(key);
   try{pending.put(pos,level.requestChunkGenerationToState(pos.x(),pos.z(),anchorPhase?ChunkGenerationState.NEEDS_POPULATION:ChunkGenerationState.COMPLETE));}
   catch(RuntimeException failure){level.releaseGenerationTask(key);stopReason="generation request refused";getLogger().error("R16 warmup submission failed "+pos,failure);}
  }
  if(pending.isEmpty()&&(stopReason!=null||submitted==plan.size())){
   if(stopReason==null&&completed==plan.size())getLogger().info("R16_SPAWN_WARMUP_COMPLETE "+completed+"/"+plan.size()+(anchorPhase?" originAnchorComplete=true elapsedSeconds=":" allDurableAndLightingReady=true elapsedSeconds=")+((System.nanoTime()-begin)/1000000000L));
   else getLogger().warning("R16_SPAWN_WARMUP_STOPPED "+status());
   task.cancel();task=null;level=null; // retain only the small coordinate plan for useful last-run status
  }
 }
 @Override public void onDisable(){
  if(task!=null){task.cancel();task=null;}
  if(level!=null)for(var pos:pending.keySet())level.releaseGenerationTask(Level.chunkHash(pos.x(),pos.z()));
  pending.clear();level=null;plan=List.of();
 }
}
