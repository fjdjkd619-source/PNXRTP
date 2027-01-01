package ru.leshaxarisha.pnxrtp;

import org.iq80.leveldb.DBIterator;
import org.iq80.leveldb.ReadOptions;
import org.powernukkitx.level.format.Chunk;
import org.powernukkitx.level.format.ChunkFinalizationState;
import org.powernukkitx.level.format.IChunk;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.generator.PermanentGenerationException;
import org.powernukkitx.Player;
import org.powernukkitx.block.Block;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.event.player.PlayerTeleportEvent;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.Location;
import org.powernukkitx.level.Position;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.plugin.PluginBase;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.File;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ThreadLocalRandom;
import java.util.LinkedHashMap;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Comparator;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.CompletionException;
import java.util.concurrent.RejectedExecutionException;

/** PNXRTP for the audited custom P121 PowerNukkitX (Java 25). */
public class PNXRTP extends PluginBase {
    private static final int HISTORY_LIMIT = 5;
    private static final int MIN_RTP_DISTANCE = 512;
    private static final int RTP_ATTEMPTS = 40;
    private static final int DEFAULT_AVOID_PLAYERS = 50;
    private static final int DEFAULT_COOLDOWN_SECONDS = 60;
    private static final int DEFAULT_GENERATION_RADIUS = 128;
    private static final int MAX_PENDING = 2;
    private static final int MAX_CANDIDATES = 24;
    private static final int MAX_TRACKED_PLAYERS = 32;
    private static final int MAX_OBSERVED_CACHE = 4096;
    private static final int RTP_INDEX_SAMPLE = 8192;
    private static final int RTP_INDEX_SCAN_LIMIT = 500_000;
    private static final long SEEN_TTL_NANOS = TimeUnit.MINUTES.toNanos(2);
    private static final long RETRY_TTL_NANOS = TimeUnit.SECONDS.toNanos(30);
    private enum Mode { TRAVEL, SPAWN }
    private record Motion(double x, double z, double dx, double dz) {}
    private record Target(Level level, PrefetchPlanner.Coord coord) {}
    private record Probe(Level level, long epoch, Map<PrefetchPlanner.Coord,StoredChunkCheck.Result> results) {}
    private record Flight(CompletableFuture<Boolean> result, long startedNanos, AtomicInteger dispatch) {}
    private static final int MAX_GENERATION_RADIUS = 10000;

    private final Map<String, WorldIndex> indexes = new ConcurrentHashMap<>();
    private final Map<UUID, Map<String, Deque<SavedPoint>>> history = new ConcurrentHashMap<>();
    private final Map<UUID, Long> cooldowns = new ConcurrentHashMap<>();
    private final ExecutorService reads = new ThreadPoolExecutor(1,1,0L,TimeUnit.MILLISECONDS,
            new ArrayBlockingQueue<>(1), r -> {
                Thread t = new Thread(r,"PNXRTP-storage-probe");
                t.setDaemon(true);
                return t;
            },new ThreadPoolExecutor.AbortPolicy());
    private File dataFolder;
    private File configFile;
    private File historyFile;
    private final Properties config = new Properties();

    private volatile boolean generating;
    private volatile boolean paused;
    private volatile boolean autoPaused;
    private volatile boolean disabling;
    private volatile Level generationLevel;
    private Mode mode = Mode.TRAVEL;
    private int generationRadius = DEFAULT_GENERATION_RADIUS;
    private int speed = 1;
    private int lead = 2;
    private boolean nearCorridor;
    private long travelDiagnosticTicks,travelStartAttempts,travelStartCompleted,travelStartNative,travelStartDeferred;
    private final java.util.concurrent.atomic.AtomicLong nativeEntries=new java.util.concurrent.atomic.AtomicLong();
    private final AtomicInteger nativeOutstanding=new AtomicInteger();
    private long deferredRequests;
    private Level cadenceLevel;
    private boolean measuredLevelSeen;
    private final PrefetchAdmission.Tickets<Level,PrefetchPlanner.Coord> tickets=new PrefetchAdmission.Tickets<>();
    private int firstPlayer;
    private volatile long epoch;
    private long tickCounter, lastIssuedTick;
    private long requestAttempts, completedRequests, failedRequests, persistedObservations, runtimeReadySkips;
    private String waitReason = "остановлен";
    private final Map<Target,Flight> pending = new LinkedHashMap<>();
    private final FailureCircuit failures = new FailureCircuit();
    private final LinkedHashMap<Target,Long> observed = new LinkedHashMap<>(128,.75f,true);
    private final LinkedHashMap<Target,Long> retry = new LinkedHashMap<>(128,.75f,true);
    private final Map<UUID,Motion> motion = new HashMap<>();
    private PrefetchPlanner.SpawnCursor spawnCursor;
    private final Deque<PrefetchPlanner.Coord> spawnBatch = new ArrayDeque<>();
    private CompletableFuture<Probe> probe;
    private final Set<PrefetchPlanner.Coord> activeCorridor = new HashSet<>();

    @Override
    public void onEnable() {
        dataFolder = getDataFolder();
        if (!dataFolder.exists() && !dataFolder.mkdirs()) {
            getLogger().error("PNXRTP: cannot create plugin data folder");
            return;
        }
        configFile = new File(dataFolder, "config.properties");
        historyFile = new File(dataFolder, "rtp-history.txt");
        loadConfig();
        loadHistory();
        getLogger().info("PNXRTP 1.2.0: bounded directional pre-generation; idle until /rtpgen start");
        getServer().getScheduler().scheduleRepeatingTask(this,this::generatorTick,20);
    }

    @Override
    public void onDisable() {
        generating = false;
        disabling = true;
        invalidatePlan();
        getServer().getScheduler().cancelTask(this);
        reads.shutdownNow();
        // Never cancel shared core demands. Only stop our producer; the kernel
        // controls generation completion, suspension and shutdown rollback.
        pending.clear();
        saveHistory();
        savePluginConfig();
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        if (label.equalsIgnoreCase("rtpgen")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                sender.sendMessage("§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            handleGeneratorCommand(sender, args);
            return true;
        }
        if (!label.equalsIgnoreCase("rtp")) return false;

        if (args.length > 0 && args[0].equalsIgnoreCase("reload")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                sender.sendMessage("§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            loadConfig();
            sender.sendMessage("§aКонфигурация PNXRTP перезагружена.");
            return true;
        }
        if (args.length > 0 && args[0].equalsIgnoreCase("status")) {
            WorldIndex index = sender instanceof Player p ? indexes.get(indexKey(p.getLevel())) : null;
            sender.sendMessage("§e----- PNXRTP -----");
            sender.sendMessage("§eИндекс мира: " + (index == null ? "§cне запущен" : index.building ? "§eстроится" : "§aвыборка готова"));
            if (index != null) sender.sendMessage("§eКандидатов RTP в ограниченной выборке: §f" + index.chunks.size());
            sender.sendMessage("§eГенератор: " + (generating ? paused ? "§eпауза" : "§aработает" : "§cостановлен"));
            sender.sendMessage("§eПамять контейнера/JVM: §f" + memoryPercent() + "%");
            return true;
        }
        if (!(sender instanceof Player player)) {
            sender.sendMessage("§cЭту команду может использовать только игрок.");
            return true;
        }
        performRtp(player);
        return true;
    }

    private void performRtp(Player player) {
        Level level = player.getLevel();
        if (level == null) {
            player.sendMessage("§cМир не найден.");
            return;
        }
        String world = worldKey(level);
        if (!worldEnabled(world, "rtp-enabled", true)) {
            player.sendMessage("§cRTP отключён в этом мире.");
            return;
        }
        long now = System.currentTimeMillis();
        long next = cooldowns.getOrDefault(player.getUniqueId(), 0L);
        if (now < next) {
            player.sendMessage("§eПодожди ещё " + ((next - now + 999) / 1000) + " сек. перед следующим RTP.");
            return;
        }
        WorldIndex index = indexes.get(indexKey(level));
        if (index == null || index.building || index.chunks.isEmpty()
                || System.nanoTime() - index.updatedNanos > TimeUnit.MINUTES.toNanos(10)) {
            buildIndex(level);
            WorldIndex current=indexes.get(indexKey(level));
            player.sendMessage(current!=null&&!current.building&&current.chunks.isEmpty()
                    ?"§cВ проверенной ограниченной выборке пока нет подходящих сохранённых чанков."
                    :"§eИндекс сохранённых чанков ещё строится. Попробуй /rtp немного позже.");
            return;
        }
        List<Long> chunks = index.chunks;
        if (chunks.isEmpty()) {
            player.sendMessage("§cВ этом мире пока не найдено сохранённых чанков.");
            return;
        }

        Deque<SavedPoint> previous = history
                .computeIfAbsent(player.getUniqueId(), k -> new ConcurrentHashMap<>())
                .computeIfAbsent(world, k -> new ArrayDeque<>());
        int avoidPlayers = intConfig(world, "avoid-player-distance", DEFAULT_AVOID_PLAYERS, 0, 512);
        ThreadLocalRandom random = ThreadLocalRandom.current();

        for (int attempt = 0; attempt < RTP_ATTEMPTS; attempt++) {
            long packed = chunks.get(random.nextInt(chunks.size()));
            int chunkX = (int) (packed >> 32);
            int chunkZ = (int) packed;
            int x = (chunkX << 4) + random.nextInt(16);
            int z = (chunkZ << 4) + random.nextInt(16);
            if (!farEnoughFromHistory(x, z, previous)) continue;
            if (avoidPlayers > 0 && tooCloseToPlayer(player, level, x + 0.5, z + 0.5, avoidPlayers)) continue;

            // create=false is essential: RTP must never generate a new chunk.
            if (!level.loadChunk(chunkX, chunkZ, false)) continue;
            if (!(level.getChunkIfLoaded(chunkX,chunkZ) instanceof Chunk ready)
                    || !ready.isStorageResolved() || ready.getFinalizationState()!=ChunkFinalizationState.DONE
                    || ready.hasPersistentGenerationPublicationHold() || ready.isGenerationPublicationPending()
                    || ready.isDiscarded()) continue;
            int groundY = level.getHighestBlockAt(x, z) - 1;
            int feetY = groundY + 1;
            if (feetY < level.getMinHeight() || feetY + 1 >= level.getMaxHeight()) continue;
            Block ground = level.getBlock(x, groundY, z);
            Block feet = level.getBlock(x, feetY, z);
            Block head = level.getBlock(x, feetY + 1, z);
            if (!ground.isSolid() || ground.isAir() || !feet.isAir() || !head.isAir()) continue;
            if (isUnsafe(ground) || isUnsafe(feet) || isUnsafe(head)) continue;

            Location destination = new Location(x + 0.5, feetY, z + 0.5, level);
            if (player.teleport(destination, PlayerTeleportEvent.TeleportCause.PLUGIN)) {
                previous.addFirst(new SavedPoint(x + 0.5, z + 0.5));
                while (previous.size() > HISTORY_LIMIT) previous.removeLast();
                cooldowns.put(player.getUniqueId(), now + cooldownSeconds(world) * 1000L);
                saveHistory();
                player.sendMessage("§aТы телепортирован в случайное безопасное место!");
            } else {
                player.sendMessage("§cТелепортация не удалась.");
            }
            return;
        }
        player.sendMessage("§cНе найдено безопасное место на нужном расстоянии. Возможно, территория мира слишком мала.");
    }

    private boolean farEnoughFromHistory(int x, int z, Deque<SavedPoint> points) {
        long min2 = (long) MIN_RTP_DISTANCE * MIN_RTP_DISTANCE;
        for (SavedPoint point : points) {
            double dx = x + 0.5 - point.x;
            double dz = z + 0.5 - point.z;
            if (dx * dx + dz * dz < min2) return false;
        }
        return true;
    }

    private boolean tooCloseToPlayer(Player self, Level level, double x, double z, int distance) {
        long min2 = (long) distance * distance;
        for (Player other : getServer().getOnlinePlayers().values()) {
            if (other == self || other.getLevel() != level) continue;
            double dx = other.getFloorX() - x;
            double dz = other.getFloorZ() - z;
            if (dx * dx + dz * dz < min2) return true;
        }
        return false;
    }

    /** Lazy bounded RTP reservoir. Never scan world storage during server startup
     * or use VERSION alone as proof that a chunk completed generation. */
    private void buildIndex(Level level) {
        String key = indexKey(level);
        WorldIndex existing = indexes.get(key);
        if (existing != null && (existing.building
                || System.nanoTime()-existing.updatedNanos < TimeUnit.SECONDS.toNanos(30))) return;
        // Limit cached worlds as well as coordinates (no startup full-world copies).
        if (indexes.size() >= 4 && existing == null) {
            indexes.entrySet().removeIf(e -> !e.getValue().building
                    && System.nanoTime()-e.getValue().updatedNanos > TimeUnit.MINUTES.toNanos(10));
            if (indexes.size() >= 4) return;
        }
        WorldIndex index = new WorldIndex();
        index.building = true;
        indexes.put(key,index);
        try {
            reads.execute(() -> {
                var found = new ArrayList<Long>(RTP_INDEX_SAMPLE);
                long seen = 0;
                try {
                    if (!(level.getProvider() instanceof LevelDBProvider provider) || level.isClosing()) return;
                    var db = provider.getStorage().getDb();
                    var dim = provider.getDimensionData();
                    byte[] template = LevelDBKeyUtil.CHUNK_FINALIZED_STATE.getKey(0,0,dim);
                    try (var snapshot = db.getSnapshot()) {
                        var opts = new ReadOptions().snapshot(snapshot).fillCache(false).verifyChecksums(true);
                        try (DBIterator it = db.iterator(opts)) {
                            it.seekToFirst();
                            for (int checked = 0; checked < RTP_INDEX_SCAN_LIMIT && it.hasNext()
                                    && !Thread.currentThread().isInterrupted() && !level.isClosing(); checked++) {
                                var entry = it.next(); byte[] k = entry.getKey(), v = entry.getValue();
                                if (k.length != template.length || v.length != 4
                                        || ByteBuffer.wrap(v).order(ByteOrder.LITTLE_ENDIAN).getInt() != 2) continue;
                                boolean match = true;
                                for (int i=8;i<k.length;i++) if (k[i]!=template[i]) { match=false; break; }
                                if (!match) continue;
                                var pos = ByteBuffer.wrap(k).order(ByteOrder.LITTLE_ENDIAN);
                                int x = pos.getInt(), z = pos.getInt();
                                long slot = ThreadLocalRandom.current().nextLong(++seen);
                                if (slot < RTP_INDEX_SAMPLE) {
                                    var c = new PrefetchPlanner.Coord(x,z);
                                    if (StoredChunkCheck.inspect(db,opts,dim,c) != StoredChunkCheck.Result.PERSISTED_DONE) continue;
                                    if (found.size() < RTP_INDEX_SAMPLE) found.add(c.packed());
                                    else found.set((int)slot,c.packed());
                                }
                            }
                        }
                    }
                    index.chunks = List.copyOf(found);
                    getLogger().info("PNXRTP RTP sample: "+found.size()+" checked finalized coordinates (bounded, not exhaustive)");
                } catch (Exception e) {
                    getLogger().warning("PNXRTP RTP sample failed: "+e.getMessage());
                } finally {
                    index.updatedNanos = System.nanoTime();
                    index.building = false;
                }
            });
        } catch (RejectedExecutionException e) {
            indexes.remove(key,index);
        }
    }

    private void handleGeneratorCommand(CommandSender sender, String[] args) {
        if (args.length == 0 || args[0].equalsIgnoreCase("status")) {
            sendGeneratorStatus(sender); return;
        }
        switch (args[0].toLowerCase(Locale.ROOT)) {
            case "start" -> startGenerator(sender);
            case "stop" -> {
                stopGenerator(false);
                sender.sendMessage("§eНовые запросы остановлены; уже выданные ядру завершаются штатно.");
            }
            case "pause" -> {
                paused = true; autoPaused = false; invalidatePlan();
                sender.sendMessage("§eНовые запросы приостановлены.");
            }
            case "resume" -> {
                if (!generating) startGenerator(sender);
                else { paused = autoPaused = false; failures.reset(); sender.sendMessage("§aГенерация продолжена."); }
            }
            case "mode" -> {
                if (args.length < 2) { sender.sendMessage("§eРежим: "+mode+"; /rtpgen mode travel|spawn"); return; }
                try {
                    mode = Mode.valueOf(args[1].toUpperCase(Locale.ROOT));
                    config.setProperty("generator.mode",mode.name().toLowerCase(Locale.ROOT));
                    resetPlan(); savePluginConfig();
                    sender.sendMessage("§aРежим: "+mode);
                } catch (IllegalArgumentException ex) { sender.sendMessage("§cРежим travel или spawn."); }
            }
            case "radius" -> setRadius(sender,args);
            case "speed" -> setSpeed(sender,args);
            case "world" -> selectGeneratorWorld(sender,args);
            case "reset" -> {
                if (!pending.isEmpty()) { sender.sendMessage("§cДождись завершения уже выданных запросов."); return; }
                stopGenerator(false); resetPlan(); observed.clear(); retry.clear();
                requestAttempts = completedRequests = failedRequests = persistedObservations = runtimeReadySkips = deferredRequests = 0;
                nativeEntries.set(0);
                sender.sendMessage("§aСчётчики сброшены; мир не удалялся.");
            }
            default -> sender.sendMessage("§e/rtpgen start|stop|pause|resume|status|mode travel|spawn|radius|speed|world|reset");
        }
    }

    private void startGenerator(CommandSender sender) {
        if (generating) {
            paused = autoPaused = false; failures.reset();
            sender.sendMessage("§aГенератор работает."); return;
        }
        Level selected = resolveGeneratorWorld();
        if (selected == null || selected.isClosing() || !(selected.getProvider() instanceof LevelDBProvider)) {
            sender.sendMessage("§cТребуется загруженный мир с LevelDB."); return;
        }
        if (generationLevel != selected) { generationLevel = selected; resetPlan(); }
        generationRadius = intConfig(worldKey(selected),"generator-radius",generationRadius,32,MAX_GENERATION_RADIUS);
        speed = intConfig(worldKey(selected),"generator-speed",speed,1,4);
        lead = intConfig(worldKey(selected),"generator-lead",lead,1,4);
        if (!worldEnabled(worldKey(selected),"generator-enabled",true)) {
            sender.sendMessage("§cГенерация отключена для выбранного мира."); return;
        }
        if (memoryPercent() >= 85) { sender.sendMessage("§cПамять выше 85%, запрос не выдан."); return; }
        generating = true; paused = autoPaused = false; failures.reset();
        waitReason = "ожидание"; tickCounter = 0; lastIssuedTick = -4;
        if(mode==Mode.TRAVEL){travelDiagnosticTicks=0;travelStartAttempts=requestAttempts;travelStartCompleted=completedRequests;travelStartNative=nativeEntries.get();travelStartDeferred=deferredRequests;}
        sender.sendMessage("§aРежим "+mode+"; максимум "+MAX_PENDING+" собственных незавершённых запросов. "
                +(mode==Mode.TRAVEL?"Без движущихся игроков территория не расширяется.":"Радиус спавна: "+generationRadius+" блоков."));
    }

    private void invalidatePlan() { tickets.clear(); epoch++; motion.clear(); activeCorridor.clear(); }
    private void resetPlan() {
        invalidatePlan(); spawnCursor = null; spawnBatch.clear(); firstPlayer = 0;
    }
    private void stopGenerator(boolean automatic) {
        generating = false; paused = false; autoPaused = automatic;
        invalidatePlan(); waitReason = automatic ? "ошибка ядра/хранилища" : "остановлен";
    }

    private static void remember(LinkedHashMap<Target,Long> cache,Target t,long ttl) {
        cache.put(t,System.nanoTime()+ttl);
        while (cache.size()>MAX_OBSERVED_CACHE) cache.remove(cache.keySet().iterator().next());
    }
    private static boolean fresh(LinkedHashMap<Target,Long> cache,Target t) {
        Long until=cache.get(t);
        if(until==null)return false;
        if(until-System.nanoTime()<=0){cache.remove(t);return false;}
        return true;
    }

    private void collectFinished() {
        var it=pending.entrySet().iterator();
        while(it.hasNext()) {
            var entry=it.next(); var flight=entry.getValue(); var result=flight.result();
            // The level scheduler may drop a queued task during unload. Only an
            // undispatched wrapper may be retired; an entered native demand is
            // never cancelled or overwritten by the producer.
            if(entry.getKey().level().isClosing() && flight.dispatch().compareAndSet(0,2)) result.complete(false);
            if(!result.isDone())continue;
            Target target=entry.getKey(); it.remove();
            try {
                if(Boolean.TRUE.equals(result.getNow(false))) {
                    completedRequests++; failures.reset();
                    // Runtime publication observed, not a promise of disk persistence.
                    // Brief retry gap lets the native durable write/readback settle.
                    remember(retry,target,TimeUnit.SECONDS.toNanos(2));
                } else if(flight.dispatch().get()==2) {
                    // A wrapper which never entered native generation is a
                    // deferral, not an accepted native failure or completion.
                    deferredRequests++; remember(retry,target,TimeUnit.SECONDS.toNanos(2));
                } else {
                    failedRequests++; remember(retry,target,RETRY_TTL_NANOS);
                }
            } catch (RuntimeException error) {
                failedRequests++; remember(retry,target,RETRY_TTL_NANOS);
                Throwable cause=error instanceof CompletionException && error.getCause()!=null?error.getCause():error;
                if(cause instanceof PermanentGenerationException) {
                    getLogger().error("PNXRTP paused: core reported permanent generation failure",cause);
                    stopGenerator(true);
                } else {
                    getLogger().warning("PNXRTP chunk request failed (30s backoff): "+cause);
                    if(failures.failed()) {
                        paused=true;autoPaused=false;invalidatePlan();
                        waitReason="три последовательные ошибки ядра; новые запросы остановлены";
                        getLogger().warning("PNXRTP failure circuit opened: three consecutive native request failures; diagnose before /rtpgen resume");
                    }
                }
            }
        }
        if (!pending.isEmpty()) {
            for (var entry:pending.entrySet()) {
                // A slow future is not cancelled/replaced: that would abandon a
                // live native request and let plugin pressure grow without bound.
                if (System.nanoTime()-entry.getValue().startedNanos() > TimeUnit.MINUTES.toNanos(5)) {
                    waitReason="ядро ещё обрабатывает запрос >5 мин; новый не форсируется";
                    break;
                }
            }
        }
    }

    private List<PrefetchPlanner.Coord> planned(Level level) {
        if(mode==Mode.SPAWN){
            if(spawnCursor==null){
                var p=level.getSpawnLocation();
                spawnCursor=new PrefetchPlanner.SpawnCursor(p.getFloorX()>>4,p.getFloorZ()>>4,generationRadius);
            }
            if(spawnBatch.isEmpty())spawnBatch.addAll(spawnCursor.batch(MAX_CANDIDATES,128));
            return List.copyOf(spawnBatch);
        }
        var players=getServer().getOnlinePlayers().values().stream()
                .filter(p->p.spawned&&p.isOnline()&&p.getLevel()==level)
                .sorted(Comparator.comparing(Player::getUniqueId)).limit(MAX_TRACKED_PLAYERS).toList();
        var rows=new ArrayList<List<PrefetchPlanner.Coord>>(players.size());
        var online=new HashSet<UUID>();
        for(Player p:players){
            UUID id=p.getUniqueId(); online.add(id);
            double x=p.getX(),z=p.getZ(); Motion old=motion.get(id);
            double dx=old==null?0:x-old.x(),dz=old==null?0:z-old.z();
            // Ignore jump between unrelated positions. No gaze-only expansion.
            boolean moving=Math.hypot(dx,dz)>=.75&&Math.hypot(dx,dz)<=96;
            if(moving&&Math.hypot(old.dx(),old.dz())>0&&dx*old.dx()+dz*old.dz()>0){
                dx=.7*dx+.3*old.dx();dz=.7*dz+.3*old.dz();
            }
            if(!moving){dx=0;dz=0;}
            motion.put(id,new Motion(x,z,dx,dz));
            rows.add(nearCorridor?PrefetchPlanner.approach(x,z,dx,dz,p.getViewDistance(),lead):PrefetchPlanner.ahead(x,z,dx,dz,p.getViewDistance(),lead));
        }
        motion.keySet().retainAll(online);
        return PrefetchPlanner.mergeFair(rows,firstPlayer,MAX_CANDIDATES);
    }

    private boolean nearPlayer(Level level,PrefetchPlanner.Coord c){
        for(Player player:getServer().getOnlinePlayers().values()){
            if(player.spawned&&player.isOnline()&&player.getLevel()==level&&Math.max(Math.abs((long)c.x()-player.getChunkX()),Math.abs((long)c.z()-player.getChunkZ()))<=3)return true;
        }
        return false;
    }
    private boolean nativeDemandExists(Level level,PrefetchPlanner.Coord c){
        // A retained anchor/projection can be generating without a COMPLETE
        // demand. A real nearby forward coordinate may request ordinary COMPLETE;
        // the native manager shares/deduplicates the demand and owns every stage.
        if(mode==Mode.TRAVEL&&nearCorridor&&nearPlayer(level,c))return level.hasCompleteChunkGenerationDemand(c.x(),c.z());
        return level.isChunkGenerating(c.x(),c.z());
    }
    private void generatorTick() {
        try {
            collectFinished();
            Probe ready=null;
            if(probe!=null&&probe.isDone()){
                try{ready=probe.getNow(null);}catch(RuntimeException e){
                    getLogger().warning("PNXRTP read-only storage check failed: "+e);
                    paused=true;autoPaused=false;invalidatePlan();waitReason="ошибка проверки LevelDB; /rtpgen resume после диагностики";
                }finally{probe=null;}
            }
            if(!generating||paused&&!autoPaused||disabling)return;
            Level level=generationLevel;
            if(level==null||level.isClosing()||!getServer().getLevels().containsValue(level)){
                stopGenerator(true);return;
            }
            int memory=memoryPercent(); float tps=getServer().getTicksPerSecondAverage();
            if(cadenceLevel!=level){cadenceLevel=level;measuredLevelSeen=false;}
            float actualTps=level.getMeasuredTps();
            if(Float.isFinite(actualTps)&&actualTps>0)measuredLevelSeen=true;
            boolean warmup=actualTps==0&&!measuredLevelSeen;
            if(memory>=75||!Float.isFinite(tps)||!Float.isFinite(actualTps)
                    ||tps<18f||actualTps<0||!warmup&&actualTps<18f){
                autoPaused=paused=true;waitReason="автопауза: память "+memory+"%, TPS "+tps+", Level TPS "+actualTps;
                invalidatePlan();return;
            }
            if(autoPaused){
                if(memory>=65||tps<19f||!warmup&&actualTps<19f)return;
                paused=autoPaused=false;
            }
            tickCounter++;
            // Recompute corridor each second even while a storage probe is in flight.
            var wanted=planned(level); activeCorridor.clear();activeCorridor.addAll(wanted);
            tickets.publish(new PrefetchAdmission.Ticket<>(level,epoch,System.nanoTime(),activeCorridor,
                    mode==Mode.TRAVEL,nearCorridor,memory,warmup));
            if(mode==Mode.SPAWN&&spawnCursor!=null&&spawnCursor.exhausted()&&spawnBatch.isEmpty()){
                stopGenerator(false);getLogger().info("PNXRTP: requested spawn area has verified persisted finalization records.");return;
            }
            if(wanted.isEmpty()){waitReason="нет движущихся игроков / цель пуста";return;}
            int interval=memory>=65?Math.max(4,8/speed):Math.max(1,4/speed);
            var center=wanted.getFirst();
            var d=level.getChunkGenerationDiagnostic(center.x(),center.z());
            var admission=PrefetchAdmission.decide(memory,tps,actualTps,warmup,d.pendingCount(),
                    d.suspended(),d.inFlightCount(),mode==Mode.TRAVEL,nearCorridor);
            if(!admission.allowed()){
                waitReason="приоритет игроков: "+admission.reason()+", очередь ядра="+d.pendingCount()+", suspended="+d.suspended();return;
            }
            int cap=admission.cap();
            boolean nearPriority=admission.nearOnly();
            if(ready!=null&&ready.level()==level&&ready.epoch()==epoch){
                for(var entry:ready.results().entrySet()){
                    var coord=entry.getKey();var target=new Target(level,coord);
                    if(!activeCorridor.contains(coord)||(nearPriority&&!nearPlayer(level,coord)))continue;
                    switch(entry.getValue()){
                        case PERSISTED_DONE -> {
                            if(!fresh(observed,target))persistedObservations++;
                            remember(observed,target,SEEN_TTL_NANOS);
                            if(mode==Mode.SPAWN)spawnBatch.remove(coord);
                        }
                        case HOLD,INVALID -> {
                            // Never bypass durable publication holds or malformed
                            // storage metadata. Administrator may recover/restart.
                            paused=true;autoPaused=false;invalidatePlan();waitReason="LevelDB: "+entry.getValue()+" "+coord;
                            getLogger().warning("PNXRTP: "+waitReason);return;
                        }
                        case MISSING,INCOMPLETE -> {
                            if(pending.size()>=cap||pending.containsKey(target)||fresh(retry,target))continue;
                            if(nativeDemandExists(level,coord))continue;
                            IChunk loaded=level.getPhysicalChunkIfLoaded(coord.x(),coord.z());
                            if(loaded instanceof Chunk chunk&&!chunk.isDiscarded()&&chunk.isGenerationComplete()
                                    &&!chunk.isGenerationPublicationPending()&&chunk.isLightingReady()){
                                runtimeReadySkips++;remember(retry,target,TimeUnit.SECONDS.toNanos(5));continue;
                            }
                            // Exactly one new request per tick, never call syncGenerate or join.
                            if(tickCounter-lastIssuedTick<interval)continue;
                            issue(target);lastIssuedTick=tickCounter;firstPlayer++; // rotate queue owner after issued request
                            waitReason="выдан запрос "+coord;
                            return;
                        }
                    }
                }
            }
            if(tickCounter-lastIssuedTick<interval||pending.size()>=cap||probe!=null){waitReason="ограничение частоты/незавершённых запросов";return;}
            var examine=new ArrayList<PrefetchPlanner.Coord>(MAX_CANDIDATES);
            for(var c:wanted){
                Target t=new Target(level,c);
                if(pending.containsKey(t)||fresh(retry,t))continue;
                if(fresh(observed,t)){if(mode==Mode.SPAWN)spawnBatch.remove(c);continue;}
                if((nearPriority&&!nearPlayer(level,c))||nativeDemandExists(level,c))continue;
                examine.add(c);
                if(examine.size()==MAX_CANDIDATES)break;
            }
            if(examine.isEmpty()){waitReason="готовые/занятые чанки";return;}
            final long planEpoch=epoch;final List<PrefetchPlanner.Coord> snapshot=List.copyOf(examine);
            probe=CompletableFuture.supplyAsync(()->readStorage(level,planEpoch,snapshot),reads);
            waitReason="проверка LevelDB";
        }catch(RejectedExecutionException e){waitReason="занят ограниченный работник LevelDB";}
        catch(RuntimeException e){paused=true;autoPaused=false;invalidatePlan();waitReason="ошибка планировщика";getLogger().error("PNXRTP prefetch paused",e);}
        finally{
            if(generating&&mode==Mode.TRAVEL&&++travelDiagnosticTicks%4==0)
                getLogger().info("P121_TRAVEL_STATUS near="+nearCorridor+" requests="+(requestAttempts-travelStartAttempts)
                        +" nativeEntries="+(nativeEntries.get()-travelStartNative)+" deferred="+(deferredRequests-travelStartDeferred)
                        +" completed="+(completedRequests-travelStartCompleted)+" pending="+pending.size()
                        +" nativeOutstanding="+nativeOutstanding.get()+" corridor="+activeCorridor.size()+" reason="+waitReason);
        }
    }

    private static Probe readStorage(Level level,long epoch,List<PrefetchPlanner.Coord> coords){
        if(level.isClosing()||!(level.getProvider() instanceof LevelDBProvider provider))
            throw new IllegalStateException("Selected Level is closing or is not LevelDB");
        var db=provider.getStorage().getDb();
        var map=new LinkedHashMap<PrefetchPlanner.Coord,StoredChunkCheck.Result>();
        try(var snapshot=db.getSnapshot()){
            var opts=new ReadOptions().snapshot(snapshot).fillCache(false).verifyChecksums(true);
            for(var c:coords){
                if(level.isClosing()||Thread.currentThread().isInterrupted())throw new IOException("Storage probe cancelled");
                map.put(c,StoredChunkCheck.inspect(db,opts,provider.getDimensionData(),c));
            }
        }catch(IOException e){throw new CompletionException(e);}
        return new Probe(level,epoch,map);
    }

    private void deferBeforeNative(Flight flight,Target target,boolean travel,String reason){
        flight.dispatch().set(2);
        if(travel)getLogger().info("P121_TRAVEL_DISPATCH_DEFER target="+target.coord().x()+","+target.coord().z()+" reason="+reason);
        flight.result().complete(false);
    }

    private void issue(Target target){
        var result=new CompletableFuture<Boolean>();
        var flight=new Flight(result,System.nanoTime(),new AtomicInteger());
        pending.put(target,flight);requestAttempts++;
        long requestEpoch=epoch; boolean wasTravel=mode==Mode.TRAVEL;
        // The level scheduler may be delayed while a player reverses course,
        // disconnects, changes world or the level's actual cadence falls.
        // Check a coherent current ticket at the native entry point; no direct
        // writes, forced readiness, cancellation or modification of entered work.
        try{
            target.level().getScheduler().scheduleTask(this,()->{
                if(!flight.dispatch().compareAndSet(0,1))return;
                Level level=target.level(); var coord=target.coord();
                if(disabling||!generating||paused||epoch!=requestEpoch||generationLevel!=level||level.isClosing()){
                    deferBeforeNative(flight,target,wasTravel,"producer-stopped");return;
                }
                var ticket=tickets.claim(level,requestEpoch,coord,System.nanoTime());
                if(ticket==null){deferBeforeNative(flight,target,wasTravel,"stale-corridor");return;}
                try{
                    boolean near=ticket.travel()&&ticket.nearMode()&&nearPlayer(level,coord);
                    var d=level.getChunkGenerationDiagnostic(coord.x(),coord.z());
                    var admission=PrefetchAdmission.decide(ticket.memory(),getServer().getTicksPerSecondAverage(),
                            level.getMeasuredTps(),ticket.warmup(),d.pendingCount(),d.suspended(),d.inFlightCount(),
                            ticket.travel(),ticket.nearMode());
                    if(!admission.allowed()||admission.nearOnly()&&!near){
                        deferBeforeNative(flight,target,wasTravel,admission.reason());return;
                    }
                    if(near?level.hasCompleteChunkGenerationDemand(coord.x(),coord.z()):level.isChunkGenerating(coord.x(),coord.z())){
                        deferBeforeNative(flight,target,wasTravel,"native-demand-exists");return;
                    }
                    IChunk loaded=level.getPhysicalChunkIfLoaded(coord.x(),coord.z());
                    if(loaded instanceof Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()
                            &&!c.isGenerationPublicationPending()&&c.isLightingReady()) {
                        deferBeforeNative(flight,target,wasTravel,"runtime-ready");return;
                    }
                    if(!PrefetchAdmission.reserve(nativeOutstanding,admission.cap())){
                        deferBeforeNative(flight,target,wasTravel,"native-cap");return;
                    }
                    // Linearize admission on the latest immutable ticket. If
                    // producer changes it during diagnostics, release only our
                    // unused slot. A claim that wins is accepted even if stop
                    // or turn arrives immediately afterwards.
                    if(tickets.claim(level,requestEpoch,coord,System.nanoTime())!=ticket){
                        PrefetchAdmission.release(nativeOutstanding);
                        deferBeforeNative(flight,target,wasTravel,"corridor-replaced");return;
                    }
                    flight.dispatch().set(3);
                    try {
                        long entry=nativeEntries.incrementAndGet();
                        if(ticket.travel())getLogger().info("P121_TRAVEL_REQUEST nearMode="+ticket.nearMode()
                                +" target="+coord.x()+","+coord.z()+" nearPlayer="+near
                                +" entry="+entry+" levelTps="+level.getMeasuredTps()+" atNanos="+System.nanoTime());
                        level.requestChunkGenerationToState(coord.x(),coord.z(),ChunkGenerationState.COMPLETE)
                                .whenComplete((chunk,error)->{
                                    try {
                                        if(error!=null)result.completeExceptionally(error);
                                        else result.complete(chunk instanceof Chunk c&&!c.isDiscarded()&&c.isGenerationComplete()
                                                &&!c.isGenerationPublicationPending()&&c.isLightingReady());
                                    } finally { PrefetchAdmission.release(nativeOutstanding); }
                                });
                    } catch(RuntimeException e) {
                        PrefetchAdmission.release(nativeOutstanding);result.completeExceptionally(e);
                    }
                }catch(RuntimeException e){result.completeExceptionally(e);}
            });
        }catch(RuntimeException e){result.completeExceptionally(e);}
    }

    private void selectGeneratorWorld(CommandSender sender, String[] args) {
        if (args.length < 2) {
            Level selected = generationLevel != null ? generationLevel : resolveGeneratorWorld();
            sender.sendMessage("§eМир генератора: §f" + (selected == null ? "не найден" : worldKey(selected)));
            sender.sendMessage("§7Выбор: /rtpgen world <имя мира>");
            return;
        }
        String requested = args[1];
        Level found = null;
        for (Level level : getServer().getLevels().values()) {
            if (level.getFolderName().equalsIgnoreCase(requested)
                    || level.getProvider().getName().equalsIgnoreCase(requested)) {
                found = level;
                break;
            }
        }
        if (found == null) found = getServer().getLevelByName(requested);
        if (found == null) {
            sender.sendMessage("§cМир не найден среди загруженных. Проверь имя мира.");
            return;
        }
        if (generating) stopGenerator(false);
        generationLevel = found; resetPlan();
        generationRadius = intConfig(worldKey(found), "generator-radius", generationRadius, 32, MAX_GENERATION_RADIUS);
        speed = intConfig(worldKey(found), "generator-speed", speed, 1, 4);
        config.setProperty("generator.world", found.getFolderName());
        savePluginConfig();
        sender.sendMessage("§aМир генератора выбран: §f" + worldKey(found));
    }

    private Level resolveGeneratorWorld() {
        String configured = config.getProperty("generator.world", "default");
        if (configured.equalsIgnoreCase("default")) return getServer().getDefaultLevel();
        for (Level level : getServer().getLevels().values()) {
            if (level.getFolderName().equalsIgnoreCase(configured)
                    || level.getProvider().getName().equalsIgnoreCase(configured)) return level;
        }
        return getServer().getLevelByName(configured);
    }

    private void setRadius(CommandSender sender, String[] args) {
        if (args.length < 2) { sender.sendMessage("§eИспользование: /rtpgen radius <32-10000>"); return; }
        try {
            int value = Integer.parseInt(args[1]);
            if (value < 32 || value > MAX_GENERATION_RADIUS) throw new NumberFormatException();
            generationRadius = value; resetPlan();
            config.setProperty("generator.radius", String.valueOf(value));
            if (generationLevel != null) config.setProperty("world." + worldKey(generationLevel) + ".generator-radius", String.valueOf(value));
            savePluginConfig();
                sender.sendMessage("§aРадиус генерации: " + value + " блоков.");
        } catch (NumberFormatException e) { sender.sendMessage("§cУкажи число от 32 до 10000."); }
    }

    private void setSpeed(CommandSender sender, String[] args) {
        if (args.length < 2) { sender.sendMessage("§eИспользование: /rtpgen speed <1-4>"); return; }
        try {
            int value = Integer.parseInt(args[1]);
            if (value < 1 || value > 4) throw new NumberFormatException();
            speed = value;
            config.setProperty("generator.speed", String.valueOf(value));
            if (generationLevel != null) config.setProperty("world." + worldKey(generationLevel) + ".generator-speed", String.valueOf(value));
            savePluginConfig();
            sender.sendMessage("§aСкорость генератора установлена: " + value + ". Чем выше число, тем чаще запросы.");
        } catch (NumberFormatException e) { sender.sendMessage("§cУкажи число от 1 до 4."); }
    }

    private void sendGeneratorStatus(CommandSender sender) {
        sender.sendMessage("§e----- RTPGen 1.2 -----");
        sender.sendMessage("§eСтатус: "+(generating?paused?"§eПауза":"§aРаботает":"§cОстановлен")+" §7"+waitReason);
        sender.sendMessage("§eМир: "+worldKey(generationLevel)+" §eРежим: "+mode+"; radius="+generationRadius+"; lead="+lead);
        sender.sendMessage("§eОбёртки запросов: "+requestAttempts+"; входов в ядро: "+nativeEntries.get()
                +"; отложено до входа: "+deferredRequests+"; COMPLETE+lighting без hold: "+completedRequests+"; ошибок/отмен: "+failedRequests);
        sender.sendMessage("§eПодтверждённые записи DONE в LevelDB (наблюдения, не уникальный итог мира): "+persistedObservations
                +"; готовые в памяти: "+runtimeReadySkips);
        sender.sendMessage("§eНезавершённые собственные запросы: "+pending.size()+"/"+MAX_PENDING+"; память "+memoryPercent()+"%; TPS "+getServer().getTicksPerSecondAverage());
    }

    private int memoryPercent() {
        try {
            var directory=PrefetchAdmission.unifiedDirectory(Files.readString(java.nio.file.Path.of("/proc/self/cgroup")),
                    java.nio.file.Path.of("/sys/fs/cgroup"));
            if(directory!=null){
                // Check the actual process hierarchy before host-root fallback.
                String maxText=Files.readString(directory.resolve("memory.max")).trim();
                if(!maxText.equals("max")){
                    long max=Long.parseLong(maxText),used=Long.parseLong(Files.readString(directory.resolve("memory.current")).trim());
                    if(max>0&&max<(1L<<60)&&used>=0)return (int)Math.min(100.0,100.0*used/max);
                }
            }
        } catch(Exception ignored) { /* old root/cgroup-v1/heap fallback below */ }
        String[][] paths = {
                {"/sys/fs/cgroup/memory.current", "/sys/fs/cgroup/memory.max"},
                {"/sys/fs/cgroup/memory/memory.usage_in_bytes", "/sys/fs/cgroup/memory/memory.limit_in_bytes"}
        };
        for (String[] pair : paths) {
            try {
                String usedText = Files.readString(new File(pair[0]).toPath()).trim();
                String maxText = Files.readString(new File(pair[1]).toPath()).trim();
                if (maxText.equals("max")) continue;
                long used = Long.parseLong(usedText);
                long max = Long.parseLong(maxText);
                if (max > 0 && max < (1L << 60)) return (int) Math.min(100, used * 100L / max);
            } catch (Exception ignored) { }
        }
        Runtime runtime = Runtime.getRuntime();
        long used = runtime.totalMemory() - runtime.freeMemory();
        return (int) Math.min(100, used * 100L / runtime.maxMemory());
    }

    private void loadConfig() {
        config.clear();
        config.setProperty("generator.radius", String.valueOf(DEFAULT_GENERATION_RADIUS));
        config.setProperty("generator.speed", "1");
        config.setProperty("generator.mode", "travel");
        config.setProperty("generator.lead", "2");
        config.setProperty("rtp.cooldown-seconds", String.valueOf(DEFAULT_COOLDOWN_SECONDS));
        config.setProperty("rtp.avoid-player-distance", String.valueOf(DEFAULT_AVOID_PLAYERS));
        if (configFile.exists()) {
            try (var in = Files.newInputStream(configFile.toPath())) { config.load(in); }
            catch (IOException e) { getLogger().warning("Could not load config.properties: " + e.getMessage()); }
        }
        generationRadius = parseInt(config.getProperty("generator.radius"), DEFAULT_GENERATION_RADIUS, 32, MAX_GENERATION_RADIUS);
        speed = parseInt(config.getProperty("generator.speed"), 1, 1, 4);
        lead = parseInt(config.getProperty("generator.lead"), 2, 1, 4);
        nearCorridor=Boolean.parseBoolean(System.getProperty("pnxterra.prefetch.near",config.getProperty("generator.near-corridor","false")));
        try { mode=Mode.valueOf(config.getProperty("generator.mode","travel").toUpperCase(Locale.ROOT)); }
        catch(IllegalArgumentException ignored){mode=Mode.TRAVEL;}
        resetPlan();
        savePluginConfig();
    }

    private void savePluginConfig() {
        if (configFile == null) return;
        try (BufferedWriter out = Files.newBufferedWriter(configFile.toPath(), StandardCharsets.UTF_8)) {
            config.store(out, "PNXRTP configuration. Per-world keys: world.<folder>.<setting>");
        } catch (IOException e) { getLogger().error("Could not save PNXRTP config", e); }
    }

    private boolean worldEnabled(String world, String setting, boolean fallback) {
        return Boolean.parseBoolean(config.getProperty("world." + world + "." + setting, String.valueOf(fallback)));
    }

    private int intConfig(String world, String setting, int fallback, int min, int max) {
        return parseInt(config.getProperty("world." + world + "." + setting,
                config.getProperty(setting.startsWith("generator-") ? "generator."+setting.substring(10) : "rtp."+setting, String.valueOf(fallback))), fallback, min, max);
    }

    private int cooldownSeconds(String world) {
        return intConfig(world, "cooldown-seconds", DEFAULT_COOLDOWN_SECONDS, 0, 3600);
    }

    private static int parseInt(String value, int fallback, int min, int max) {
        try { return Math.max(min, Math.min(max, Integer.parseInt(value))); }
        catch (Exception ignored) { return fallback; }
    }

    private void loadHistory() {
        if (!historyFile.exists()) return;
        try (BufferedReader in = Files.newBufferedReader(historyFile.toPath(), StandardCharsets.UTF_8)) {
            String line;
            while ((line = in.readLine()) != null) {
                String[] p = line.split("\\|", 5);
                if (p.length != 5) continue;
                UUID uuid = UUID.fromString(p[0]);
                double x = Double.parseDouble(p[3]);
                double z = Double.parseDouble(p[4]);
                Deque<SavedPoint> points = history.computeIfAbsent(uuid, k -> new ConcurrentHashMap<>())
                        .computeIfAbsent(p[1], k -> new ArrayDeque<>());
                points.addLast(new SavedPoint(x, z));
                while (points.size() > HISTORY_LIMIT) points.removeFirst();
            }
        } catch (Exception e) { getLogger().warning("Could not load RTP history: " + e.getMessage()); }
    }

    private synchronized void saveHistory() {
        if (historyFile == null) return;
        try (BufferedWriter out = Files.newBufferedWriter(historyFile.toPath(), StandardCharsets.UTF_8)) {
            for (var playerEntry : history.entrySet()) {
                for (var worldEntry : playerEntry.getValue().entrySet()) {
                    for (SavedPoint point : worldEntry.getValue()) {
                        out.write(playerEntry.getKey() + "|" + worldEntry.getKey() + "|0|" + point.x + "|" + point.z + "\n");
                    }
                }
            }
        } catch (IOException e) { getLogger().error("Could not save RTP history", e); }
    }

    private static String worldKey(Level level) {
        return level == null ? "unknown" : level.getFolderName().replaceAll("[^A-Za-z0-9._-]", "_");
    }

    private static String indexKey(Level level) {
        return worldKey(level)+"/"+level.getDimension()+"/"+level.getId();
    }

    private boolean isUnsafe(Block block) {
        String id = block.getId().toLowerCase(Locale.ROOT);
        return id.contains("magma_block") || id.contains("cactus") || id.contains("campfire")
                || id.contains("fire") || id.contains("lava") || id.contains("powder_snow")
                || id.contains("sweet_berry_bush") || id.contains("pointed_dripstone")
                || id.contains("wither_rose") || id.contains("berry_bush");
    }

    private static final class WorldIndex {
        volatile boolean building;
        volatile List<Long> chunks = List.of();
        volatile long updatedNanos;
    }

    private static final class SavedPoint {
        final double x;
        final double z;
        SavedPoint(double x, double z) { this.x = x; this.z = z; }
    }
}
