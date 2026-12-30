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
import com.dfsek.terra.api.config.ConfigPack;
import org.powernukkitx.terra.crosschunk.bounds.PinnedPackReach;
import org.powernukkitx.terra.crosschunk.identity.GenerationInputFingerprint;
import org.powernukkitx.terra.crosschunk.identity.LoadedGenerationInputs;
import java.util.Optional;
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
    private record VerifiedPack(ConfigPack pack, PinnedPackReach.Snapshot snapshot) {}
    private volatile VerifiedPack verifiedPack;
    private static final boolean CAPTURE_GENERATION_IDENTITY=Boolean.getBoolean("pnx.terra.captureGenerationIdentity");
    private record VerifiedGenerationInputs(ConfigPack pack,LoadedGenerationInputs.Evidence evidence){}
    private volatile VerifiedGenerationInputs verifiedGenerationInputs;
    private Optional<GenerationInputFingerprint.Snapshot> loadedAddonIdentity=Optional.empty();
    private Optional<GenerationInputFingerprint.Snapshot> beforeConfigIdentity=Optional.empty();
    private Optional<LoadedGenerationInputs.Engine> beforeEngineIdentity=Optional.empty();
    private boolean identityStarted;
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
            created.beginGenerationIdentity();
            created.load();
            var before = PinnedPackReach.capture(DATA_PATH.toPath().resolve("packs"));
            var identityBefore = created.capturePackIdentity();
            created.getEventManager().callEvent(new PlatformInitializationEvent());
            created.verifyPack(before);
            created.finishGenerationIdentity(identityBefore);
            instance = created;
        }
        return instance;
    }

    private java.util.Optional<String> verifiedAddonStamp = java.util.Optional.empty();
    @Override
    protected com.dfsek.terra.addon.InternalAddon loadAddons() {
        var path = DATA_PATH.toPath().resolve("addons");
        var before = PinnedPackReach.captureAddons(path);
        var identityBefore = CAPTURE_GENERATION_IDENTITY ? LoadedGenerationInputs.captureAddons(path)
                : Optional.<GenerationInputFingerprint.Snapshot>empty();
        var addon = super.loadAddons();
        if (before.isPresent() && before.equals(PinnedPackReach.captureAddons(path))) verifiedAddonStamp = before;
        if(identityBefore.isPresent()&&identityBefore.equals(LoadedGenerationInputs.captureAddons(path)))
            loadedAddonIdentity=identityBefore;
        else loadedAddonIdentity=Optional.empty();
        return addon;
    }

    private void beginGenerationIdentity(){
        verifiedGenerationInputs=null;
        if(!CAPTURE_GENERATION_IDENTITY)return;
        beforeConfigIdentity=LoadedGenerationInputs.captureConfig(DATA_PATH.toPath().resolve("config.yml"));
        // A config/pack reload does not reload the actual JVM engine classes.
        // Never re-attest a replacement executable as if its classes had loaded.
        if(!identityStarted){
            identityStarted=true;
            beforeEngineIdentity=LoadedGenerationInputs.captureEngine(Server.class,PNXPlatform.class);
        }
    }

    private Optional<LoadedGenerationInputs.Packs> capturePackIdentity(){
        return CAPTURE_GENERATION_IDENTITY?LoadedGenerationInputs.capturePacks(DATA_PATH.toPath().resolve("packs")):Optional.empty();
    }

    private void finishGenerationIdentity(Optional<LoadedGenerationInputs.Packs> before){
        if(!CAPTURE_GENERATION_IDENTITY)return;
        var loaded=getConfigRegistry().entries();
        if(loaded.size()!=1){System.err.println("GENERATION_IDENTITY_REFUSED registryCount="+loaded.size());return;}
        ConfigPack pack=loaded.iterator().next();
        if(!pack.getLoader().getClass().getName().equals("com.dfsek.terra.config.fileloaders.FolderLoader")){
            System.err.println("GENERATION_IDENTITY_REFUSED non-folder pack");return;
        }
        LoadedGenerationInputs.complete(before,loadedAddonIdentity,beforeConfigIdentity,beforeEngineIdentity,
                DATA_PATH.toPath(),Server.class,PNXPlatform.class)
                .ifPresent(e->verifiedGenerationInputs=new VerifiedGenerationInputs(pack,e));
        if(verifiedGenerationInputs==null)reportIdentityRefusal("load",before,loadedAddonIdentity,beforeConfigIdentity,beforeEngineIdentity);
    }

    private void reportIdentityRefusal(String phase,Optional<LoadedGenerationInputs.Packs> packs,
            Optional<GenerationInputFingerprint.Snapshot> addons,Optional<GenerationInputFingerprint.Snapshot> config,
            Optional<LoadedGenerationInputs.Engine> engine){
        System.err.printf("GENERATION_IDENTITY_REFUSED phase=%s pack=%s addons=%s config=%s engine=%s%n",
                phase,identityStatus(packs,LoadedGenerationInputs.capturePacks(DATA_PATH.toPath().resolve("packs"))),
                identityStatus(addons,LoadedGenerationInputs.captureAddons(DATA_PATH.toPath().resolve("addons"))),
                identityStatus(config,LoadedGenerationInputs.captureConfig(DATA_PATH.toPath().resolve("config.yml"))),
                identityStatus(engine,LoadedGenerationInputs.captureEngine(Server.class,PNXPlatform.class)));
    }
    private static String identityStatus(Optional<?> before,Optional<?> after){
        return before.isEmpty()?"missing-before":after.isEmpty()?"missing-now":before.equals(after)?"same":"changed";

    }

    /** Revalidate at an explicit lifecycle boundary, never per chunk.
     * This does not select immutable base generation or create a world receipt. */
    public synchronized Optional<LoadedGenerationInputs.Evidence> verifiedGenerationInputs(ConfigPack pack){
        var verified=verifiedGenerationInputs;
        if(verified==null||verified.pack()!=pack)return Optional.empty();
        if(!LoadedGenerationInputs.revalidate(verified.evidence(),DATA_PATH.toPath(),Server.class,PNXPlatform.class)){
            var e=verified.evidence();
            reportIdentityRefusal("revalidate",Optional.of(e.packs()),Optional.of(e.addons()),Optional.of(e.config()),Optional.of(e.engine()));
            verifiedGenerationInputs=null;return Optional.empty();
        }
        return Optional.of(verified.evidence());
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

    private void verifyPack(java.util.Optional<PinnedPackReach.Snapshot> before) {
        if (verifiedAddonStamp.isEmpty() || !verifiedAddonStamp.equals(PinnedPackReach.captureAddons(DATA_PATH.toPath().resolve("addons")))
                || before.isEmpty() || !before.equals(PinnedPackReach.capture(DATA_PATH.toPath().resolve("packs")))) return;
        var loaded = getConfigRegistry().entries();
        if (loaded.size() != 1) return;
        ConfigPack pack = loaded.iterator().next();
        if (!pack.getLoader().getClass().getName().equals("com.dfsek.terra.config.fileloaders.FolderLoader")
                || pack.getStages().size() != 13) return;
        // FeatureGenerationStage generates inside its source chunk (resolution divides 16).
        // Biome blending changes the sampled column, never the root placement origin.
        for (var stage : pack.getStages()) {
            if (!stage.getClass().getName().equals("com.dfsek.terra.addons.generation.feature.FeatureGenerationStage")) return;
        }
        verifiedPack = new VerifiedPack(pack, before.orElseThrow());
    }

    int dependencyReach(ConfigPack pack) {
        var selection = verifiedPack;
        return PinnedPackReach.forPack(selection != null && selection.pack() == pack ? selection.snapshot() : null);
    }

    @Override
    public synchronized boolean reload() {
        verifiedPack = null;
        beginGenerationIdentity();
        getTerraConfig().load(this);
        getRawConfigRegistry().clear();
        var before = PinnedPackReach.capture(DATA_PATH.toPath().resolve("packs"));
        var identityBefore = capturePackIdentity();
        boolean loaded = getRawConfigRegistry().loadAll(this);
        if (loaded) {
            verifyPack(before);
            finishGenerationIdentity(identityBefore);
        }
        return loaded;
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
