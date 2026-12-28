package probe;
import org.powernukkitx.plugin.PluginBase;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import java.nio.file.*;
import java.util.concurrent.*;
import java.security.*;
import java.nio.ByteBuffer;
import java.util.HexFormat;

public final class CoreChunkProbe extends PluginBase {
    static final int[][] POS={{12,12},{13,12},{-12,9},{12,-13},{-10,-10}};
    public void onEnable(){getServer().getScheduler().scheduleDelayedTask(this,this::start,20);}
    void start(){
        try{
            Level level=getServer().getDefaultLevel();
            boolean reopen=Files.exists(Path.of("chunk-fingerprints.txt"));
            if(reopen){ if(verify(level,true)) resume(level); return; }
            CompletableFuture<?>[] tasks=new CompletableFuture<?>[POS.length];
            for(int i=0;i<POS.length;i++) tasks[i]=level.requestChunkGenerationToState(POS[i][0],POS[i][1],ChunkGenerationState.COMPLETE);
            CompletableFuture.allOf(tasks).whenComplete((ok,error)->getServer().getScheduler().scheduleTask(this,()->{
                if(error!=null){getLogger().error("CORE_PROBE_FAILURE",error);return;}
                verify(level,false);
            }));
        } catch(Throwable t){getLogger().error("CORE_PROBE_FAILURE",t);}
    }
    void resume(Level level){
        CompletableFuture<?>[] tasks=new CompletableFuture<?>[POS.length];
        for(int i=0;i<POS.length;i++) tasks[i]=level.requestChunkGenerationToState(POS[i][0],POS[i][1],ChunkGenerationState.COMPLETE);
        CompletableFuture.allOf(tasks).whenComplete((ok,error)->getServer().getScheduler().scheduleTask(this,()->{
            if(error!=null){getLogger().error("CORE_PROBE_FAILURE",error);return;}
            for(int[] p:POS) if(!(level.getChunk(p[0],p[1],false) instanceof Chunk ch)||!ch.isGenerationComplete()){getLogger().error("CORE_PROBE_FAILURE resume incomplete");return;}
            if(verify(level,true)) getLogger().info("CORE_PROBE_RESUMED 5/5");
        }));
    }
    boolean verify(Level level,boolean reopen){
        try {
            StringBuilder result=new StringBuilder();
            for(int[] p:POS){
                IChunk c=level.getChunk(p[0],p[1],false);
                if(!(c instanceof Chunk ch))throw new IllegalStateException("chunk absent "+p[0]+","+p[1]);
                getLogger().info("CORE_PROBE_STATE "+p[0]+","+p[1]+" "+ch.getGenerationState()+" "+ch.getFinalizationState());
                if(!reopen && !ch.isGenerationComplete())throw new IllegalStateException("fresh chunk not complete");
                if(reopen && ch.getFinalizationState()!=org.powernukkitx.level.format.ChunkFinalizationState.DONE)throw new IllegalStateException("persisted chunk not DONE");
                MessageDigest md=MessageDigest.getInstance("SHA-256");
                ByteBuffer buf=ByteBuffer.allocate(4);
                int nonair=0;
                for(int y=-64;y<=319;y++)for(int x=0;x<16;x++)for(int z=0;z<16;z++)for(int layer=0;layer<=1;layer++){
                    var st=c.getBlockState(x,y,z,layer);
                    if(!st.getIdentifier().equals("minecraft:air"))nonair++;
                    md.update(buf.clear().putInt(st.blockStateHash()).array());
                }
                if(nonair==0) throw new IllegalStateException("empty chunk");
                result.append(p[0]).append(",").append(p[1]).append(" ").append(nonair).append(" ").append(HexFormat.of().formatHex(md.digest())).append("\n");
                if(!reopen)level.getProvider().saveChunk(p[0],p[1],c);
            }
            if(reopen){ if(!Files.readString(Path.of("chunk-fingerprints.txt")).equals(result.toString()))throw new IllegalStateException("fingerprint mismatch"); }
            else{level.save(true);Files.writeString(Path.of("chunk-fingerprints.txt"),result.toString());}
            getLogger().info("CORE_PROBE_PASS " + (reopen?"REOPEN":"GENERATED")+" 5/5 block state fingerprints");
            return true;
        }catch(Throwable t){getLogger().error("CORE_PROBE_FAILURE",t);return false;}
    }
}
