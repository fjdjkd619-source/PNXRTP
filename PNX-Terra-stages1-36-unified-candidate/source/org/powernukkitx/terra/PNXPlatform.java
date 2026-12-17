package org.powernukkitx.terra;

import org.powernukkitx.Server;
import org.powernukkitx.block.BlockState;
import org.powernukkitx.registry.RegisterException;
import org.powernukkitx.registry.Registries;
import org.powernukkitx.registry.mappings.MappingRegistries;
import org.powernukkitx.terra.delegate.PNXBiomeDelegate;
import org.powernukkitx.terra.handles.PNXItemHandle;
import org.powernukkitx.terra.handles.PNXWorldHandle;
import com.dfsek.tectonic.api.TypeRegistry;
import com.dfsek.terra.AbstractPlatform;
import com.dfsek.terra.api.event.events.platform.PlatformInitializationEvent;
import com.dfsek.terra.api.handle.ItemHandle;
import com.dfsek.terra.api.handle.WorldHandle;
import com.dfsek.terra.api.world.biome.PlatformBiome;
import org.jetbrains.annotations.NotNull;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;

/** Terra 6.6.1 platform bootstrap adapted to the standalone PNX lifecycle. */
public final class PNXPlatform extends AbstractPlatform {
    private static volatile PNXPlatform instance;
    private static final PNXWorldHandle WORLD_HANDLE = new PNXWorldHandle();
    private static final PNXItemHandle ITEM_HANDLE = new PNXItemHandle();
    public static final File DATA_PATH;

    static {
        Class<? extends org.powernukkitx.level.generator.Generator> registered = Registries.GENERATOR.get("terra");
        if (registered == null) {
            try {
                Registries.GENERATOR.register("terra", TerraGenerator.class);
            } catch (RegisterException e) {
                throw new ExceptionInInitializerError(e);
            }
        } else if (registered != TerraGenerator.class) {
            throw new ExceptionInInitializerError("Generator key 'terra' is already owned by " + registered.getName());
        }
        var plugin = TerraPlugin.getInstance();
        DATA_PATH = plugin == null ? new File("./terra") : plugin.getDataFolder();
        if (!DATA_PATH.exists() && !DATA_PATH.mkdirs()) {
            throw new ExceptionInInitializerError("Could not create Terra data directory " + DATA_PATH);
        }
        File config = new File(DATA_PATH, "config.yml");
        if (!config.exists()) {
            try (var input = PNXPlatform.class.getClassLoader().getResourceAsStream("terra_default_config.yml")) {
                if (input != null) {
                    Files.copy(input, config.toPath(), StandardCopyOption.REPLACE_EXISTING);
                }
            } catch (IOException e) {
                throw new ExceptionInInitializerError(e);
            }
        }
    }

    public static synchronized PNXPlatform getInstance() {
        if (instance == null) {
            PNXPlatform created = new PNXPlatform();
            created.load();
            created.getEventManager().callEvent(new PlatformInitializationEvent());
            instance = created;
        }
        return instance;
    }

    private static PNXBiomeDelegate parseBiome(String identifier) {
        int registeredId = Registries.BIOME.getBiomeId(identifier);
        if (identifier.equals("minecraft:" + Registries.BIOME.getBiomeName(registeredId))) {
            return PNXAdapter.adapt(registeredId);
        }
        Integer id = MappingRegistries.BIOME.get().inverse().get(identifier);
        if (id == null) {
            throw new IllegalArgumentException("Terra biome has no exact PNX registry mapping: " + identifier);
        }
        return PNXAdapter.adapt(id);
    }

    @Override
    public boolean reload() {
        getTerraConfig().load(this);
        getRawConfigRegistry().clear();
        return getRawConfigRegistry().loadAll(this);
    }

    @Override @NotNull public String platformName() { return "PowerNukkitX"; }

    @Override
    public void runPossiblyUnsafeTask(@NotNull Runnable task) {
        TerraPlugin plugin = TerraPlugin.getInstance();
        if (plugin == null) throw new IllegalStateException("TerraPlugin is not loaded");
        Server.getInstance().getScheduler().scheduleTask(plugin, task);
    }

    @Override @NotNull public WorldHandle getWorldHandle() { return WORLD_HANDLE; }
    @Override @NotNull public File getDataFolder() { return DATA_PATH; }
    @Override @NotNull public ItemHandle getItemHandle() { return ITEM_HANDLE; }
    @Override @NotNull public String getVersion() { return super.getVersion(); }

    @Override
    public void register(TypeRegistry registry) {
        super.register(registry);
        registry.registerLoader(PlatformBiome.class, (type, object, loader, depthTracker) -> parseBiome((String) object))
                .registerLoader(BlockState.class, (type, object, loader, depthTracker) -> WORLD_HANDLE.createBlockState((String) object));
    }
}
