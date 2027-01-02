package org.powernukkitx.terra.probe;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.concurrent.CompletableFuture;
import org.powernukkitx.blockentity.BlockEntitySculkSensor;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.vibration.VibrationListenerStorage;
import org.powernukkitx.plugin.PluginBase;

/** Isolated hosted native witness probe. No fake COMPLETE, no block writes, no world mutation except real demand. */
public final class Stage797TargetProbe extends PluginBase {
    private static final int CX=-1, CZ=-30, X=-13, Y=-26, Z=-478;
    private static final String INTENT_HASH_TAG="PNXTerraIntentHash";
    private CompletableFuture<IChunk> demand;
    private boolean done;
    private String phase, expected;
    private Level originalLevel;

    @Override public void onEnable() {
        try {
            if (!"true".equals(System.getenv("GITHUB_ACTIONS")) || getServer().isLevelThreadMode())
                throw new IllegalStateException("Stage797 requires hosted shared-owner fixture only");
            Path root=Path.of(".").toRealPath();
            String claimed=System.getProperty("pnxterra.stage797.targetProbeRoot","");
            Path marker=root.resolve(".pnxterra-stage797-target-probe");
            if (!root.toString().equals(claimed) || Files.isSymbolicLink(marker) || !Files.isRegularFile(marker)
                    || !Files.readString(marker).equals("PNXRTP-STAGE797-CLOUD-TARGET-v1\n"+root+"\n")) {
                throw new IllegalStateException("Missing exact Stage797 disposable target probe marker");
            }
            phase=System.getProperty("pnxterra.stage797.targetProbePhase","");
            expected=System.getProperty("pnxterra.stage797.targetProbeHash","");
            if (!("fresh".equals(phase)||"cold".equals(phase)||"old".equals(phase)) || !expected.matches("[a-f0-9]{64}"))
                throw new IllegalStateException("Invalid Stage797 phase/hash");
            getServer().getScheduler().scheduleRepeatingTask(this, this::sample, 20);
        } catch (Exception failure) {
            throw new IllegalStateException("Stage797 probe refused",failure);
        }
    }

    private void sample() {
        if (done) return;
        try {
            if (!getServer().isPrimaryThread() || getServer().isLevelThreadMode() || !getServer().getOnlinePlayers().isEmpty())
                throw new IllegalStateException("Stage797 owner/player guard");
            Level level=getServer().getDefaultLevel();
            if (level==null) return;
            if (!"world".equals(level.getFolderName()) || level.getSeed()!=999L || level.getDimension()!=0)
                throw new IllegalStateException("Stage797 world identity mismatch");
            if (demand==null) {
                originalLevel=level;
                System.out.println("P121_STAGE797_TARGET_REQUEST phase="+phase+" chunk=-1,-30 seed=999");
                demand=level.requestChunkGenerationToState(CX,CZ,ChunkGenerationState.COMPLETE);
                if (demand==null) throw new IllegalStateException("Stage797 native demand missing");
                return;
            }
            if (level!=originalLevel) throw new IllegalStateException("Stage797 world lifetime changed");
            if (!demand.isDone()) return;
            IChunk value=demand.join();
            if (!(value instanceof Chunk chunk) || chunk.getX()!=CX || chunk.getZ()!=CZ || chunk.getLevel()!=level)
                throw new IllegalStateException("Stage797 native result identity mismatch");
            Chunk published=level.getChunkIfLoaded(CX,CZ) instanceof Chunk c ? c : null;
            if (published!=chunk || !chunk.isGenerationComplete() || !chunk.isLightingReady()
                    || chunk.isGenerationPublicationPending() || !chunk.isAvailable()) return;
            if (!"minecraft:sculk_sensor".equals(chunk.getBlockState(X&15,Y,Z&15,0).getIdentifier()))
                throw new IllegalStateException("Stage797 actual terrain witness missing");
            if (!(chunk.getTile(X&15,Y,Z&15) instanceof BlockEntitySculkSensor sensor) || sensor.closed
                    || sensor.chunk!=chunk || sensor.getLevel()!=level || sensor.getFloorX()!=X
                    || sensor.getFloorY()!=Y || sensor.getFloorZ()!=Z || !sensor.isBlockEntityValid())
                throw new IllegalStateException("Stage797 native SculkSensor missing/invalid");
            var nbt=sensor.getNbt().copy();
            if (!expected.equals(nbt.getString(INTENT_HASH_TAG)) || !"SculkSensor".equals(nbt.getString("id"))
                    || nbt.getInt("x")!=X || nbt.getInt("y")!=Y || nbt.getInt("z")!=Z
                    || !VibrationListenerStorage.getListener(nbt).equals(VibrationListenerStorage.createIdle())
                    || VibrationListenerStorage.hasScheduledVibration(nbt))
                throw new IllegalStateException("Stage797 native witness NBT mismatch");
            if ("old".equals(phase)) throw new IllegalStateException("Old witness unexpectedly reached acceptance");
            done=true;
            System.out.println("P121_STAGE797_TARGET_PASS phase="+phase+" chunk=-1,-30 pos=-13,-26,-478 hash="+expected
                    +" complete=true lighting=true available=true nativeSculkSensor=true idleListener=true");
        } catch (Throwable failure) {
            done=true;
            System.out.println("P121_STAGE797_TARGET_FAIL phase="+phase+" reason="+failure.getClass().getName()+": "+failure.getMessage());
        }
    }
}
