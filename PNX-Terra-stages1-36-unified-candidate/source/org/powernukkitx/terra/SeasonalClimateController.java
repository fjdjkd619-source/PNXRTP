package org.powernukkitx.terra;

import org.cloudburstmc.math.vector.Vector3f;
import org.cloudburstmc.protocol.bedrock.data.LevelEvent;
import org.cloudburstmc.protocol.bedrock.packet.LevelEventPacket;
import org.powernukkitx.Player;
import org.powernukkitx.Server;
import org.powernukkitx.level.Level;
import org.powernukkitx.registry.Registries;

import java.util.concurrent.atomic.AtomicBoolean;

/** Applies deterministic local weather to active players in Terra worlds without saving weather state. */
public final class SeasonalClimateController implements Runnable {
    // Accessed only by the synchronous controller task. Never retain disconnected players.
    private final java.util.Set<Player> intensePlayers =
            java.util.Collections.newSetFromMap(new java.util.WeakHashMap<>());
    private static final java.util.Map<Player, SeasonalClimateModel.Mist> mists = new java.util.WeakHashMap<>();
    private static final int RAIN_INTENSITY = 36_000;
    private static final int THUNDER_INTENSITY = 58_000;
    private static final AtomicBoolean REPORTED_FAILURE = new AtomicBoolean();

    @Override
    public void run() {
        for (Level level : Server.getInstance().getLevels().values()) {
            if (!(level.getGenerator() instanceof TerraGenerator generator)) {
                if (!mists.isEmpty()) for (Player player : level.getPlayers().values()) {
                    try {
                        fog(player, SeasonalClimateModel.Mist.NONE);
                    } catch (RuntimeException failure) {
                        reportFailure(failure);
                    }
                }
                continue;
            }
            for (Player player : level.getPlayers().values()) {
                try {
                    apply(level, generator, player);
                } catch (RuntimeException failure) {
                    reportFailure(failure);
                }
            }
        }
    }

    public static void resetOnlinePlayers() {
        try {
            for (Level level : Server.getInstance().getLevels().values()) {

                for (Player player : level.getPlayers().values()) {
                    try {
                        fog(player, SeasonalClimateModel.Mist.NONE);
                        if (level.getGenerator() instanceof TerraGenerator) level.sendWeather(player);
                    } catch (RuntimeException failure) {
                        reportFailure(failure);
                    }
                }
            }
        } catch (RuntimeException failure) {
            reportFailure(failure);
        }
    }

    private void apply(Level level, TerraGenerator generator, Player player) {
        int x = player.getFloorX();
        int y = Math.max(level.getDimensionData().getMinHeight(), Math.min(player.getFloorY(), level.getDimensionData().getMaxHeight()));
        int z = player.getFloorZ();
        var biomeProvider = generator.getBiomeProvider();
        var biome = biomeProvider.getBaseBiome(x, z, level.getSeed())
                .orElseGet(() -> biomeProvider.getBiome(x, y, z, level.getSeed()));
        String biomeId = biome.getID();
        Object platformBiomeId = biome.getPlatformBiome().getHandle();
        var registeredBiome = platformBiomeId instanceof Number number
                ? Registries.BIOME.get(number.intValue()) : null;
        SeasonalClimateModel.State climate = registeredBiome == null
                ? SeasonalClimateModel.resolve(biomeId, level.getSeed(), Math.max(0L, level.getTime()), x >> 8, z >> 8)
                : SeasonalClimateModel.resolve(biomeId, registeredBiome.second().getTemperature(),
                registeredBiome.second().getDownfall(), level.getSeed(), Math.max(0L, level.getTime()), x >> 8, z >> 8);
        Level.WeatherDisplay desired = switch (climate.weather()) {
            case CLEAR -> Level.WeatherDisplay.NONE;
            case RAIN -> Level.WeatherDisplay.RAIN;
            case THUNDER -> Level.WeatherDisplay.THUNDER;
        };
        transition(player, desired, climate.intense());
        fog(player, SeasonalClimateModel.mist(climate, biomeId,
                registeredBiome == null ? 0 : registeredBiome.second().getDownfall(),
                Math.max(0L, level.getTime()), level.getSeed(), x >> 8, z >> 8));
        String effect = SeasonalClimateModel.precipitation(climate, biomeId);
        if (effect == null) {
            effect = SeasonalClimateModel.ambient(climate, biomeId,
                    registeredBiome == null ? 0 : registeredBiome.second().getDownfall(),
                    Math.max(0L, level.getTime()));
        }
        if (effect == null) return;
        if (!(level.getChunkIfLoaded(x >> 4, z >> 4) instanceof org.powernukkitx.level.format.Chunk chunk)
                || !chunk.isGenerationComplete() || !chunk.isAvailable()
                || y < chunk.getRainHeight(x & 15, z & 15)) return;
        // One bounded burst per controller pass. Never query neighbouring chunks.
        boolean fireflies = effect.equals("minecraft:firefly_particle");
        for (int i = 0; i < 4; i++) {
            level.addParticleEffect(new org.powernukkitx.math.Vector3(
                    x + .5 + (i % 2 == 0 ? -.4 : .4), y + (fireflies ? .4 : 2.5) + i * .35,
                    z + .5 + (i < 2 ? -.4 : .4)), effect, -1L, null, player);
        }
    }

    // Overlay a vanilla preset without writing transient climate to player NBT.
    private static void fog(Player player, SeasonalClimateModel.Mist desired) {
        if (mists.getOrDefault(player, SeasonalClimateModel.Mist.NONE) == desired) return;
        if (desired == SeasonalClimateModel.Mist.NONE) {
            player.sendFogStack();
            mists.remove(player);
            return;
        }
        var packet = new org.cloudburstmc.protocol.bedrock.packet.PlayerFogPacket();
        packet.getFogStack().addAll(player.getFogStack());
        packet.getFogStack().add(switch (desired) {
            case GROVE -> "minecraft:fog_warped_forest";
            case WHITEOUT -> "minecraft:fog_basalt_deltas";
            case VALLEY -> "minecraft:fog_pale_garden";
            default -> throw new IllegalArgumentException();
        });
        player.sendPacketImmediately(packet);
        mists.put(player, desired);
    }

    private void transition(Player player, Level.WeatherDisplay desired, boolean intense) {
        Level.WeatherDisplay current = player.getShownWeather();
        boolean changed = intensePlayers.contains(player) != intense;
        if (current == desired && !changed) return;
        if (current == Level.WeatherDisplay.THUNDER && desired != Level.WeatherDisplay.THUNDER) {
            send(player, LevelEvent.STOP_THUNDERSTORM, 0);
        }
        if (desired == Level.WeatherDisplay.NONE) {
            if (current != Level.WeatherDisplay.NONE) send(player, LevelEvent.STOP_RAINING, 0);
            player.setShownWeather(Level.WeatherDisplay.NONE);
            intensePlayers.remove(player);
            return;
        }
        if (current == Level.WeatherDisplay.NONE || changed) {
            send(player, LevelEvent.START_RAINING, intense ? 60_000 : RAIN_INTENSITY);
        }
        if (desired == Level.WeatherDisplay.THUNDER) {
            send(player, LevelEvent.START_THUNDERSTORM, intense ? 65_535 : THUNDER_INTENSITY);
        }
        player.setShownWeather(desired);
        if (intense) intensePlayers.add(player);
        else intensePlayers.remove(player);
    }

    private static void send(Player player, LevelEvent type, int intensity) {
        LevelEventPacket packet = new LevelEventPacket();
        packet.setType(type);
        packet.setPosition(Vector3f.ZERO);
        if (intensity > 0) packet.setData(intensity);
        player.sendPacket(packet);
    }

    private static void reportFailure(RuntimeException failure) {
        TerraPlugin plugin = TerraPlugin.getInstance();
        if (plugin != null && REPORTED_FAILURE.compareAndSet(false, true)) {
            plugin.getLogger().error("[PNX-Terra] Local climate update failed; future cycles will retry", failure);
        }
    }
}
