package ru.leshaxarisha.pnxrtp;

import org.iq80.leveldb.DBIterator;
import org.powernukkitx.Player;
import org.powernukkitx.block.Block;
import org.powernukkitx.command.Command;
import org.powernukkitx.command.CommandSender;
import org.powernukkitx.event.player.PlayerTeleportEvent;
import org.powernukkitx.level.Level;
import org.powernukkitx.level.Location;
import org.powernukkitx.level.Position;
import org.powernukkitx.level.format.leveldb.LevelDBProvider;
import org.powernukkitx.level.format.leveldb.LevelDBStorage;
import org.powernukkitx.level.generator.ChunkGenerationState;
import org.powernukkitx.level.util.LevelDBKeyUtil;
import org.powernukkitx.plugin.PluginBase;

import java.io.BufferedReader;
import java.io.File;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.nio.file.AtomicMoveNotSupportedException;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;
import java.util.Set;
import java.util.UUID;
import java.time.LocalTime;
import java.time.format.DateTimeParseException;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.atomic.AtomicBoolean;

/** PNXRTP for PowerNukkitX 3.0.6 / API 3.0.6. */
public class PNXRTP extends PluginBase {
    private static final int HISTORY_LIMIT = 5;
    private static final int MIN_RTP_DISTANCE = 512;
    private static final int DEFAULT_AVOID_PLAYERS = 50;
    private static final int DEFAULT_COOLDOWN_SECONDS = 60;
    private static final int DEFAULT_GENERATION_RADIUS = 1000;
    private static final int MAX_GENERATION_RADIUS = 10000;

    private final Map<String, WorldIndex> indexes = new ConcurrentHashMap<>();
    private final Map<UUID, Map<String, Deque<SavedPoint>>> history = new ConcurrentHashMap<>();
    private final Map<UUID, Long> cooldowns = new ConcurrentHashMap<>();
    private final Map<UUID, Map<String, SavedLocation>> backLocations = new ConcurrentHashMap<>();
    private final AtomicBoolean generatorTaskRunning = new AtomicBoolean(false);
    private boolean purgeResetPending;

    private File dataFolder;
    private File configFile;
    private File progressFile;
    private File historyFile;
    private File eventFile;
    private final Properties config = new Properties();

    private volatile boolean generating;
    private volatile boolean paused;
    private volatile boolean autoPaused;
    private volatile boolean autoStopped;
    private volatile boolean schedulePaused;
    private boolean invalidScheduleLogged;
    private volatile boolean loadPaused;
    private int targetBiomeId = -1;
    private String activeRegionName = "";
    private final Set<String> completedRegionNames = ConcurrentHashMap.newKeySet();
    private long quotaWindowStart = System.currentTimeMillis();
    private long quotaRequests;
    private Level generationLevel;
    private int generationRadius = DEFAULT_GENERATION_RADIUS;
    private int speed = 1;
    private int ring;
    private int side;
    private int offset;
    private String regionShape = "circle";
    private boolean customRegionCenter;
    private int regionCenterX;
    private int regionCenterZ;
    private long generationStartedAt;
    private long sessionFinishedBaseline;
    private long skippedExistingChunks;
    private long requestAttempts;
    private long acceptedRequests;
    private long rejectedRequests;
    private long finishedQueueEntries;
    private long tickCounter;
    private final GenerationQueue generationQueue = new GenerationQueue();

    @Override
    public void onEnable() {
        dataFolder = getDataFolder();
        if (!dataFolder.exists() && !dataFolder.mkdirs()) {
            getLogger().error("PNXRTP: cannot create plugin data folder");
            return;
        }
        configFile = new File(dataFolder, "config.properties");
        progressFile = new File(dataFolder, "rtpgen-progress.txt");
        historyFile = new File(dataFolder, "rtp-history.txt");
        eventFile = new File(dataFolder, "events.log");
        loadConfig();
        loadProgress();
        purgeResetPending = consumeWorldPurgeMarker();
        loadHistory();
        getLogger().info("PNXRTP 1.5.2 enabled for PowerNukkitX API 3.0.6");
        journal("INFO", "Plugin enabled");
        Level defaultLevel = getServer().getDefaultLevel();
        if (defaultLevel != null) buildIndex(defaultLevel);
        if (purgeResetPending) {
            getLogger().warning("PNXRTP: world purge marker detected; saved generator cursor was reset. Starting generation for the purged world.");
            startGenerator(getServer().getConsoleSender(), false);
            if (!generating) getLogger().warning("PNXRTP: generator did not start; world-purge.marker was retained for retry or manual start.");
        } else if (Boolean.parseBoolean(config.getProperty("generator.auto-start", "false"))) {
            startGenerator(getServer().getConsoleSender(), false);
        }
    }

    @Override
    public void onDisable() {
        if (generating) {
            generating = false;
            paused = false;
            getServer().getScheduler().cancelTask(this);
        }
        generatorTaskRunning.set(false);
        saveProgress();
        saveHistory();
        savePluginConfig();
        journal("INFO", "Plugin disabled; state saved");
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        boolean english = args.length > 0 && args[args.length - 1].equalsIgnoreCase("ENG");
        if (english) args = java.util.Arrays.copyOf(args, args.length - 1);
        if (label.equalsIgnoreCase("rtpgen")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                send(sender, english, "§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            handleGeneratorCommand(sender, args, english);
            return true;
        }
        if (!label.equalsIgnoreCase("rtp")) return false;

        if (args.length > 0 && args[0].equalsIgnoreCase("reload")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                send(sender, english, "§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            if (hasUnsettledGeneration(sender, english)) return true;
            if (generating) {
                send(sender, english, "§cСначала останови генератор перед перезагрузкой конфигурации.");
                return true;
            }
            loadConfig();
            journal("INFO", "Configuration reloaded");
            send(sender, english, "§aКонфигурация PNXRTP перезагружена.");
            return true;
        }
        if (args.length > 0 && args[0].equalsIgnoreCase("reindex")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                send(sender, english, "§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            Level target = sender instanceof Player p ? p.getLevel() : getServer().getDefaultLevel();
            if (target == null) {
                send(sender, english, "§cМир не найден.");
                return true;
            }
            String key = worldKey(target);
            WorldIndex current = indexes.get(key);
            if (current != null && current.building) {
                send(sender, english, "§eИндекс этого мира уже строится.");
                return true;
            }
            indexes.remove(key);
            buildIndex(target);
            send(sender, english, "§aПерестроение индекса сохранённых чанков запущено: " + key);
            return true;
        }
        if (args.length > 0 && args[0].equalsIgnoreCase("cleanup")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                send(sender, english, "§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            handleCleanupPreview(sender, english);
            return true;
        }
        if (args.length > 0 && args[0].equalsIgnoreCase("purge")) {
            if (!sender.hasPermission("pnxrtp.admin")) {
                send(sender, english, "§cНедостаточно прав. Требуется pnxrtp.admin.");
                return true;
            }
            send(sender, english, "§6Полный сброс мира выполняется только офлайн через OfflineWorldPurger. Сейчас формируется предварительный список чанков Overworld.");
            handleCleanupPreview(sender, english);
            return true;
        }
        if (args.length > 0 && args[0].equalsIgnoreCase("status")) {
            Level statusLevel = sender instanceof Player p ? p.getLevel() : getServer().getDefaultLevel();
            WorldIndex index = statusLevel == null ? null : indexes.get(worldKey(statusLevel));
            send(sender, english, "§e----- PNXRTP -----");
            send(sender, english, "§eИндекс мира: " + (index == null ? "§cне запущен" : index.building ? "§eстроится" : index.failure != null ? "§cошибка" : index.initialized ? "§aготов" : "§eожидание"));
            if (index != null) send(sender, english, "§eСохранённых чанков в индексе: §f" + index.chunks.size());
            send(sender, english, "§eГенератор: " + (generating ? paused ? autoPaused ? "§6автопауза" : "§eпауза" : "§aработает" : autoStopped ? "§6остановлен автоматически" : "§cостановлен"));
            send(sender, english, "§eПамять контейнера/JVM: §f" + memoryPercent() + "%");
            return true;
        }
        if (!(sender instanceof Player player)) {
            send(sender, english, "§cЭту команду может использовать только игрок.");
            return true;
        }
        if (args.length > 0 && args[0].equalsIgnoreCase("back")) {
            performRtpBack(player, english);
            return true;
        }
        performRtp(player, english);
        return true;
    }

    private void send(CommandSender sender, boolean english, String message) {
        sender.sendMessage(english ? translate(message) : message);
    }

    private String translate(String message) {
        String[][] phrases = {
                {"Недостаточно прав. Требуется pnxrtp.admin.", "Insufficient permissions. Requires pnxrtp.admin."},
                {"Конфигурация PNXRTP перезагружена.", "PNXRTP configuration reloaded."},
                {"Индекс мира:", "World index:"},
                {"не запущен", "not started"}, {"строится", "building"}, {"готов", "ready"},
                {"Сохранённых чанков в индексе:", "Saved chunks in index:"},
                {"Генератор:", "Generator:"}, {"автопауза", "auto-paused"}, {"пауза", "paused"},
                {"работает", "running"}, {"остановлен автоматически", "stopped automatically"}, {"остановлен", "stopped"},
                {"Память контейнера/JVM:", "Container/JVM memory:"},
                {"Эту команду может использовать только игрок.", "Only players can use this command."},
                {"Мир не найден.", "World not found."}, {"RTP отключён в этом мире.", "RTP is disabled in this world."},
                {"Подожди ещё ", "Wait another "}, {" сек. перед следующим RTP.", " sec. before the next RTP."},
                {"Индекс сохранённых чанков ещё строится. Попробуй /rtp немного позже.", "The saved-chunk index is still building. Try /rtp again shortly."},
                {"В этом мире пока не найдено сохранённых чанков.", "No saved chunks have been found in this world yet."},
                {"Ты телепортирован в случайное безопасное место!", "You were teleported to a random safe location!"},
                {"Телепортация не удалась.", "Teleportation failed."},
                {"Не найдено безопасное место на нужном расстоянии. Возможно, территория мира слишком мала.", "No safe location was found at the required distance. The world area may be too small."},
                {"Генератор уже остановлен.", "The generator is already stopped."},
                {"Генерация остановлена. Прогресс сохранён.", "Generation stopped. Progress saved."},
                {"Генератор не запущен.", "The generator is not running."},
                {"Генерация приостановлена.", "Generation paused."}, {"Генерация продолжена.", "Generation resumed."},
                {"Прогресс генератора сброшен.", "Generator progress reset."},
                {"Команды:", "Commands:"}, {"число", "number"},
                {"Генератор уже работает.", "The generator is already running."},
                {"Выбранный мир не загружен или не найден. Используй /rtpgen world <имя>.", "The selected world is not loaded or was not found. Use /rtpgen world <name>."},
                {"Генератор отключён для этого мира в конфигурации.", "The generator is disabled for this world in the configuration."},
                {"Память уже выше 85%. Сначала снизь нагрузку или перезапусти сервер.", "Memory is already above 85%. Reduce the load or restart the server first."},
                {"Задача генератора уже зарегистрирована. Выполни /rtpgen stop и попробуй снова.", "A generator task is already registered. Run /rtpgen stop and try again."},
                {"Не удалось запустить задачу генератора. Проверь журнал сервера.", "Could not start the generator task. Check the server log."},
                {"Генерация запущена. Безопасный режим: ", "Generation started. Safe mode: "},
                {" запрос(а) на интервал.", " request(s) per interval."},
                {"Мир генератора:", "Generator world:"}, {"не найден", "not found"}, {"нет", "none"},
                {"Выбор: /rtpgen world <имя мира>", "Usage: /rtpgen world <world name>"},
                {"Мир не найден среди загруженных. Проверь имя мира.", "World not found among loaded worlds. Check the world name."},
                {"Мир генератора выбран:", "Generator world selected:"},
                {"Использование: /rtpgen radius <100-10000>", "Usage: /rtpgen radius <100-10000>"},
                {"Радиус генерации:", "Generation radius:"}, {" блоков.", " blocks."},
                {"Укажи число от 100 до 10000.", "Enter a number from 100 to 10000."},
                {"Использование: /rtpgen speed <1-4>", "Usage: /rtpgen speed <1-4>"},
                {"Скорость генератора установлена: ", "Generator speed set to "},
                {". Чем выше число, тем чаще запросы.", ". Higher values send requests more frequently."},
                {"Укажи число от 1 до 4.", "Enter a number from 1 to 4."},
                {"Статус:", "Status:"}, {"Автопауза", "Auto-paused"}, {"Пауза", "Paused"},
                {"Работает", "Running"}, {"Остановлен автоматически", "Stopped automatically"}, {"Остановлен", "Stopped"},
                {"Мир:", "World:"}, {"Радиус:", "Radius:"}, {"Скорость:", "Speed:"},
                {"Сначала останови генератор перед перезагрузкой конфигурации.", "Stop the generator before reloading configuration."},
                {"Подтверждено известных чанков:", "Known chunks verified:"},
                {"Дождись завершения COMPLETE-запросов перед сменой мира, региона, радиуса или сбросом:", "Wait for COMPLETE requests before changing world, region, radius or resetting:"},
                {"Позиция спирали:", "Spiral position:"}, {"кольцо ", "ring "}, {", сторона ", ", side "}, {", смещение ", ", offset "},
                {"Попыток запросов:", "Request attempts:"}, {"Принято очередью:", "Accepted by queue:"},
                {"Отклонено/не подтверждено:", "Rejected/unconfirmed:"}, {"Ожидают COMPLETE:", "Awaiting COMPLETE:"},
                {"Подтверждено COMPLETE (не доказательство записи на диск):", "Confirmed COMPLETE (not a durable-save proof):"},
                {"Порог автопаузы:", "Auto-pause threshold:"}, {"%, автопродолжения:", "%, auto-resume:"}, {"%, остановки:", "%, stop:"},
                {"Регион генерации обновлён:", "Generation region updated:"}, {"Использование: /rtpgen region <circle|square> [centerX centerZ]", "Usage: /rtpgen region <circle|square> [centerX centerZ]"},
                {"Укажи обе координаты центра: /rtpgen region <circle|square> <X> <Z>", "Provide both center coordinates: /rtpgen region <circle|square> <X> <Z>"},
                {"Координаты центра должны быть целыми числами.", "Center coordinates must be integers."},
                {"Координаты центра должны быть в диапазоне от -30000000 до 30000000.", "Center coordinates must be between -30000000 and 30000000."}, {"Регион:", "Region:"}, {"радиус:", "radius:"},
                {"Центр:", "Center:"}, {"Последние события", "Recent events"}, {"Журнал событий пока пуст.", "The event log is empty."},
                {"Не удалось прочитать журнал событий.", "Could not read the event log."}, {"Резервная копия создана. Файлов:", "Backup created. Files:"},
                {"Не удалось создать резервную копию:", "Could not create backup:"}, {"Сначала выбери загруженный мир: /rtpgen world <имя>.", "Select a loaded world first: /rtpgen world <name>."},
                {"Индекс мира ещё строится. Повтори /rtpgen map позже.", "World index is still building. Run /rtpgen map again later."},
                {"Карта чанков экспортирована:", "Chunk map exported:"}, {"Не удалось экспортировать карту чанков.", "Could not export the chunk map."}, {"Сначала останови генератор перед изменением региона.", "Stop the generator before changing its region."},
                {"Диагностика PNXRTP", "PNXRTP diagnostics"}, {"Использование памяти:", "Memory usage:"},
                {"Флаг задачи генератора:", "Generator task flag:"}, {"Ожидающие чанки:", "Pending chunks:"},
                {"Индекс мира:", "World index:"}, {"отсутствует", "missing"}, {"строится", "building"},
                {"готов", "ready"}, {"Чанков в индексе:", "Indexed chunks:"},
                {"Папка данных доступна для записи:", "Data directory writable:"},
                {"Файл прогресса существует:", "Progress file exists:"}, {"Журнал событий существует:", "Event log exists:"},
                {"Завершений за сессию:", "Session completions:"}, {"скорость:", "rate:"}, {"чанков/мин", "chunks/min"},
                {"Целевой биом ID:", "Target biome ID:"}, {"Использование: /rtpgen biome <ID|here|off>", "Usage: /rtpgen biome <ID|here|off>"},
                {"ID биома должен быть числом от 0 до 65535, here или off.", "Biome ID must be between 0 and 65535, or off."},
                {"Фильтр биома установлен:", "Biome filter set:"}, {"Расписание:", "Schedule:"}, {"выключено", "disabled"},
                {"Использование: /rtpgen schedule <off|HH:mm HH:mm>", "Usage: /rtpgen schedule <off|HH:mm HH:mm>"},
                {"Укажи время начала и окончания: /rtpgen schedule <HH:mm> <HH:mm>", "Provide start and end time: /rtpgen schedule <HH:mm> <HH:mm>"},
                {"Время указывается в формате HH:mm; начало и конец не должны совпадать.", "Time must use HH:mm; start and end must differ."},
                {"Расписание выключено.", "Schedule disabled."}, {"Расписание установлено:", "Schedule set:"},
                {"Автозапуск генератора:", "Generator auto-start:"}, {"Использование: /rtpgen autostart <on|off>", "Usage: /rtpgen autostart <on|off>"},
                {"Укажи on или off.", "Enter on or off."}, {"Автозапуск включён. Генератор будет продолжать сохранённый прогресс после перезапуска сервера.", "Auto-start enabled. The generator will continue saved progress after a server restart."}, {"Автозапуск выключен.", "Auto-start disabled."},
                {"Производительность PNXRTP", "PNXRTP performance"}, {"TPS средний:", "Average TPS:"},
                {"Нагрузка тиков:", "Tick usage:"}, {"Проверка завершена. Ошибок:", "Validation complete. Errors:"},
                {"Предупреждение: сервер пока не предоставил корректное значение TPS.", "Warning: server has not provided a valid TPS value yet."},
                {"Базовые параметры конфигурации корректны.", "Base configuration is valid."},
                {"Сохранённые регионы (", "Saved regions ("}, {"Останови генератор перед изменением профилей регионов.", "Stop the generator before changing region profiles."},
                {"Использование: /rtpgen region add <name> <circle|square> <centerX> <centerZ> <radius>", "Usage: /rtpgen region add <name> <circle|square> <centerX> <centerZ> <radius>"},
                {"Регион с таким именем уже существует.", "A region with this name already exists."}, {"Регион сохранён:", "Region saved:"},
                {"Активирован регион ", "Activated region "}, {"Активный регион:", "Active region:"}, {"Регион не найден.", "Region not found."},
                {"Регион удалён.", "Region removed."}, {"Карта 21x21 чанков:", "21x21 chunk map:"}, {"известен индексу", "known to index"}, {"не отмечен", "not indexed"}, {"Средний TPS:", "Average TPS:"}, {"Загрузка тиков:", "Tick usage:"},
                {"Память:", "Memory:"}, {"Запросов за час:", "Requests this hour:"}, {"Пауза по нагрузке:", "Load pause:"},
                {"по расписанию:", "schedule pause:"},
                {"Сначала выбери мир: /rtpgen world <name>.", "Select a world first: /rtpgen world <name>."},
                {"Индекс ещё строится.", "Index is still building."},
                {"Нет сохранённой точки возврата. Сначала используй /rtp.", "No return point is saved. Use /rtp first."},
                {"Ты вернулся на предыдущую позицию.", "You returned to your previous position."},
                {"Не найдено безопасное место на нужном расстоянии. Проверь радиус и доступные сохранённые чанки.", "No safe location was found at the required distance. Check the radius and available saved chunks."},
                {"Координаты или радиус имеют неверное значение.", "The coordinates or radius are invalid."},
                {"Использование: /rtpgen region use <name>", "Usage: /rtpgen region use <name>"},
                {"После завершения генератор перейдёт к следующему сохранённому региону.", "After completion, the generator will move to the next saved region."},
                {"Использование: /rtpgen region remove <name>", "Usage: /rtpgen region remove <name>"},
                {"Команда: /rtpgen region <circle|square> [centerX centerZ]", "Command: /rtpgen region <circle|square> [centerX centerZ]"},
                {" | центр ", " | center "}, {" | радиус ", " | radius "},
                {"Использование: /rtpgen exclude <rtp|generator> <add x1 z1 x2 z2|clear>", "Usage: /rtpgen exclude <rtp|generator> <add x1 z1 x2 z2|clear>"},
                {"Зоны исключения очищены:", "Exclusion zones cleared:"},
                {"Использование: /rtpgen exclude <rtp|generator> add <x1> <z1> <x2> <z2>", "Usage: /rtpgen exclude <rtp|generator> add <x1> <z1> <x2> <z2>"},
                {"Зона исключения добавлена для ", "Exclusion zone added for "},
                {"Координаты должны быть целыми числами в диапазоне ±30000000.", "Coordinates must be integers in the range ±30000000."},
                {" (-1 = любой)", " (-1 = any)"},
                {"Ошибка: memory.resume должен быть меньше memory.pause, а pause меньше memory.stop.", "Error: memory.resume must be lower than memory.pause, and pause must be lower than memory.stop."},
                {"Ошибка: радиус генерации вне допустимого диапазона.", "Error: generation radius is outside the allowed range."},
                {"Ошибка: неверный формат расписания.", "Error: invalid schedule format."},
                {"Ошибка: ID целевого биома вне диапазона.", "Error: target biome ID is out of range."},
                {"Ошибка: generator.tps.resume-above должен быть выше pause-below.", "Error: generator.tps.resume-above must be higher than pause-below."},
                {", предупреждений: ", ", warnings: "},
                {"Биом RTP ID:", "RTP biome ID:"},
                {"Не удалось вернуться на предыдущую позицию.", "Could not return to your previous position."},
                {"Индекс этого мира уже строится.", "The index for this world is already being built."},
                {"Полный сброс мира выполняется только офлайн через OfflineWorldPurger. Сейчас формируется предварительный список чанков Overworld.", "Full world purge must be run offline with OfflineWorldPurger. A preliminary Overworld chunk list is being prepared."},
                {"Перестроение индекса сохранённых чанков запущено:", "Saved-chunk index rebuild started:"},
                {"ошибка", "error"}, {"ожидание", "pending"},
                {"Не удалось прочитать базу мира при построении индекса. Администратор может выполнить /rtp reindex.", "Could not read the world database while building the index. An administrator can run /rtp reindex."},
                {"Ошибка: начало и конец расписания не должны совпадать.", "Error: schedule start and end must not be equal."}
        };
        // Replace longer phrases first so short fragments (for example, "не найден")
        // cannot corrupt a complete translation that appears later in the table.
        java.util.Arrays.sort(phrases, (left, right) -> Integer.compare(right[0].length(), left[0].length()));
        String translated = message;
        for (String[] phrase : phrases) translated = translated.replace(phrase[0], phrase[1]);
        return translated;
    }

    private void performRtp(Player player, boolean english) {
        Level level = player.getLevel();
        if (level == null) {
            send(player, english, "§cМир не найден.");
            return;
        }
        String world = worldKey(level);
        if (!worldEnabled(world, "rtp-enabled", true)) {
            send(player, english, "§cRTP отключён в этом мире.");
            return;
        }
        long now = System.currentTimeMillis();
        long next = cooldowns.getOrDefault(player.getUniqueId(), 0L);
        if (now < next && !player.hasPermission("pnxrtp.cooldown.bypass")) {
            send(player, english, "§eПодожди ещё " + ((next - now + 999) / 1000) + " сек. перед следующим RTP.");
            return;
        }
        WorldIndex index = indexes.get(world);
        if (index == null || index.building) {
            buildIndex(level);
            send(player, english, "§eИндекс сохранённых чанков ещё строится. Попробуй /rtp немного позже.");
            return;
        }
        if (index.failure != null) {
            send(player, english, "§cНе удалось прочитать базу мира при построении индекса. Администратор может выполнить /rtp reindex.");
            return;
        }
        List<Long> chunks = index.chunks;
        if (chunks.isEmpty()) {
            send(player, english, "§cВ этом мире пока не найдено сохранённых чанков.");
            return;
        }

        Deque<SavedPoint> previous = history
                .computeIfAbsent(player.getUniqueId(), k -> new ConcurrentHashMap<>())
                .computeIfAbsent(world, k -> new ArrayDeque<>());
        int avoidPlayers = intConfig(world, "avoid-player-distance", DEFAULT_AVOID_PLAYERS, 0, 512);
        int minDistance = intConfig(world, "min-distance", 512, 0, 30000);
        int maxDistance = intConfig(world, "max-distance", 10000, Math.max(1, minDistance), 30000);
        double originX = player.getFloorX();
        double originZ = player.getFloorZ();
        long minDistanceSquared = (long) minDistance * minDistance;
        long maxDistanceSquared = (long) maxDistance * maxDistance;
        ThreadLocalRandom random = ThreadLocalRandom.current();

        // Pre-filter indexed chunks by their centers. The old implementation sampled
        // only 40 arbitrary chunks, so sparse worlds often failed despite valid chunks.
        List<Long> candidates = new ArrayList<>();
        for (long packed : chunks) {
            int chunkX = (int) (packed >> 32);
            int chunkZ = (int) packed;
            double centerX = (chunkX << 4) + 8.0;
            double centerZ = (chunkZ << 4) + 8.0;
            double dx = centerX - originX;
            double dz = centerZ - originZ;
            double distanceSquared = dx * dx + dz * dz;
            // A chunk is 16x16; allow a small margin, then validate exact block distance.
            double margin = 12.0;
            double minCenter = Math.max(0.0, minDistance - margin);
            double maxCenter = maxDistance + margin;
            if (distanceSquared >= minCenter * minCenter && distanceSquared <= maxCenter * maxCenter) {
                candidates.add(packed);
            }
        }
        java.util.Collections.shuffle(candidates);
        int chunksToInspect = Math.min(candidates.size(), 512);

        for (int candidate = 0; candidate < chunksToInspect; candidate++) {
            long packed = candidates.get(candidate);
            int chunkX = (int) (packed >> 32);
            int chunkZ = (int) packed;
            // Never generate a new chunk as part of RTP.
            if (!level.loadChunk(chunkX, chunkZ, false)) continue;

            for (int sample = 0; sample < 4; sample++) {
                int x = (chunkX << 4) + random.nextInt(16);
                int z = (chunkZ << 4) + random.nextInt(16);
                long dxFromPlayer = (long) x - (long) originX;
                long dzFromPlayer = (long) z - (long) originZ;
                long distanceSquared = dxFromPlayer * dxFromPlayer + dzFromPlayer * dzFromPlayer;
                if (distanceSquared < minDistanceSquared || distanceSquared > maxDistanceSquared) continue;
                synchronized (previous) {
                    if (!farEnoughFromHistory(x, z, previous)) continue;
                }
                if (avoidPlayers > 0 && tooCloseToPlayer(player, level, x + 0.5, z + 0.5, avoidPlayers)) continue;

                // PNX 3.0.6 height maps already store the top solid-block Y; do not subtract one.
                int groundY = level.getHighestBlockAt(x, z);
                int feetY = groundY + 1;
                if (feetY < level.getMinHeight() || feetY + 1 >= level.getMaxHeight()) continue;
                Block ground = level.getBlock(x, groundY, z);
                Block feet = level.getBlock(x, feetY, z);
                Block head = level.getBlock(x, feetY + 1, z);
                if (!ground.isSolid() || ground.isAir() || !feet.isAir() || !head.isAir()) continue;
                if (isUnsafe(ground) || isUnsafe(feet) || isUnsafe(head)) continue;
                int requiredBiome = intConfig(world, "target-biome-id", targetBiomeId, -1, 65535);
                if (requiredBiome >= 0 && level.getBiomeId(x, feetY, z) != requiredBiome) continue;
                String rtpExclusions = config.getProperty("world." + world + ".rtp-exclusions", config.getProperty("rtp.exclusions", ""));
                if (isInsideAnyExclusion(rtpExclusions, x, z)) continue;

                Location destination = new Location(x + 0.5, feetY, z + 0.5, level);
                SavedLocation returnPoint = new SavedLocation(player.getFloorX(), player.getFloorY(), player.getFloorZ());
                if (player.teleport(destination, PlayerTeleportEvent.TeleportCause.PLUGIN)) {
                    backLocations.computeIfAbsent(player.getUniqueId(), k -> new ConcurrentHashMap<>()).put(world, returnPoint);
                    synchronized (previous) {
                        previous.addFirst(new SavedPoint(x + 0.5, z + 0.5));
                        while (previous.size() > HISTORY_LIMIT) previous.removeLast();
                    }
                    cooldowns.put(player.getUniqueId(), now + cooldownSeconds(world) * 1000L);
                    saveHistory();
                    send(player, english, "§aТы телепортирован в случайное безопасное место!");
                } else {
                    send(player, english, "§cТелепортация не удалась.");
                }
                return;
            }
        }

        journal("WARN", "RTP failed for player " + player.getUniqueId() + " in " + world
                + ": indexed=" + chunks.size() + ", in-range=" + candidates.size()
                + ", inspected=" + chunksToInspect + ", min=" + minDistance + ", max=" + maxDistance);
        send(player, english, "§cНе найдено безопасное место на нужном расстоянии. Проверь радиус и доступные сохранённые чанки.");
    }

    private void performRtpBack(Player player, boolean english) {
        Level level = player.getLevel();
        if (level == null) {
            send(player, english, "§cМир не найден.");
            return;
        }
        String world = worldKey(level);
        Map<String, SavedLocation> locations = backLocations.get(player.getUniqueId());
        SavedLocation previous = locations == null ? null : locations.get(world);
        if (previous == null) {
            send(player, english, "§eНет сохранённой точки возврата. Сначала используй /rtp.");
            return;
        }
        Location destination = new Location(previous.x + 0.5, previous.y, previous.z + 0.5, level);
        if (player.teleport(destination, PlayerTeleportEvent.TeleportCause.PLUGIN)) {
            locations.remove(world);
            if (locations.isEmpty()) backLocations.remove(player.getUniqueId(), locations);
            send(player, english, "§aТы вернулся на предыдущую позицию.");
        } else {
            send(player, english, "§cНе удалось вернуться на предыдущую позицию.");
        }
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

    private void buildIndex(Level level) {
        if (level == null) return;
        String key = worldKey(level);
        WorldIndex existing = indexes.get(key);
        // An empty index is still a completed scan. Do not rescan LevelDB on every /rtp request.
        if (existing != null && (existing.building || existing.initialized)) return;

        WorldIndex index = new WorldIndex();
        index.building = true;
        indexes.put(key, index);
        Runnable scan = () -> {
            List<Long> found = new ArrayList<>();
            DBIterator iterator = null;
            String failure = null;
            try {
                if (!(level.getProvider() instanceof LevelDBProvider provider)) {
                    throw new IllegalStateException("World provider is not LevelDBProvider");
                }
                LevelDBStorage storage = provider.getStorage();
                byte[] template = LevelDBKeyUtil.VERSION.getKey(0, 0, provider.getDimensionData());
                byte typeByte = template[template.length - 1];
                iterator = storage.getDb().iterator();
                iterator.seekToFirst();
                while (iterator.hasNext()) {
                    Map.Entry<byte[], byte[]> entry = iterator.next();
                    byte[] keyBytes = entry.getKey();
                    if (keyBytes.length != template.length || keyBytes[keyBytes.length - 1] != typeByte) continue;
                    boolean dimensionMatches = true;
                    for (int i = 8; i < keyBytes.length - 1; i++) {
                        if (keyBytes[i] != template[i]) { dimensionMatches = false; break; }
                    }
                    if (!dimensionMatches) continue;
                    ByteBuffer buffer = ByteBuffer.wrap(keyBytes).order(ByteOrder.LITTLE_ENDIAN);
                    int x = buffer.getInt();
                    int z = buffer.getInt();
                    found.add(pack(x, z));
                }
            } catch (Throwable error) {
                failure = error.getClass().getSimpleName();
                getLogger().error("PNXRTP: failed to scan saved chunk index for " + key, error);
            } finally {
                if (iterator != null) {
                    try { iterator.close(); }
                    catch (Exception closeError) {
                        getLogger().warning("PNXRTP: could not close chunk index iterator for " + key + ": " + closeError.getMessage());
                    }
                }
            }

            // Never expose a partial index as valid after a failed database scan.
            if (failure != null) found.clear();
            found.sort(Long::compare);
            index.chunks = List.copyOf(found);
            index.chunkSet = Set.copyOf(found);
            index.failure = failure;
            index.initialized = true;
            index.building = false;
            if (failure == null) {
                getLogger().info("PNXRTP: indexed " + found.size() + " saved chunk records in world " + key);
            } else {
                getLogger().warning("PNXRTP: saved chunk index failed for " + key + "; use /rtp reindex after resolving the cause");
            }
        };

        try {
            CompletableFuture.runAsync(scan);
        } catch (RuntimeException error) {
            index.failure = error.getClass().getSimpleName();
            index.initialized = true;
            index.building = false;
            getLogger().error("PNXRTP: could not schedule saved chunk index scan for " + key, error);
        }
    }

    private void handleGeneratorCommand(CommandSender sender, String[] args, boolean english) {
        if (args.length == 0 || args[0].equalsIgnoreCase("status")) {
            sendGeneratorStatus(sender, english);
            return;
        }
        switch (args[0].toLowerCase(Locale.ROOT)) {
            case "start" -> startGenerator(sender, english);
            case "stop" -> {
                if (!generating) { send(sender, english, "§eГенератор уже остановлен."); return; }
                stopGenerator(false);
                send(sender, english, "§cГенерация остановлена. Прогресс сохранён.");
            }
            case "pause" -> {
                if (!generating) { send(sender, english, "§eГенератор не запущен."); return; }
                paused = true;
                autoPaused = false;
                journal("INFO", "Generation manually paused");
                saveProgress();
                send(sender, english, "§eГенерация приостановлена.");
            }
            case "resume" -> {
                if (!generating) { startGenerator(sender, english); return; }
                paused = false;
                autoPaused = false;
                journal("INFO", "Generation manually resumed");
                send(sender, english, "§aГенерация продолжена.");
            }
            case "radius" -> setRadius(sender, args, english);
            case "speed" -> setSpeed(sender, args, english);
            case "world" -> selectGeneratorWorld(sender, args, english);
            case "region" -> handleRegionCommand(sender, args, english);
            case "preview" -> sendRegionPreview(sender, english);
            case "diagnostics" -> sendDiagnostics(sender, english);
            case "dashboard" -> {
                sendGeneratorStatus(sender, english);
                sendDiagnostics(sender, english);
                sendPerformance(sender, english);
            }
            case "performance" -> sendPerformance(sender, english);
            case "schedule" -> configureSchedule(sender, args, english);
            case "autostart" -> configureAutoStart(sender, args, english);
            case "biome" -> configureBiome(sender, args, english);
            case "validate" -> validateConfiguration(sender, english);
            case "exclude" -> configureExclusion(sender, args, english);
            case "history" -> sendRecentEvents(sender, english);
            case "backup" -> createBackup(sender, english);
            case "map" -> {
                if (args.length > 1 && args[1].equalsIgnoreCase("preview")) renderChunkMap(sender, english);
                else exportChunkMap(sender, english);
            }
            case "reset" -> {
                if (hasUnsettledGeneration(sender, english)) return;
                if (generating) stopGenerator(false);
                ring = side = offset = 0;
                requestAttempts = acceptedRequests = rejectedRequests = finishedQueueEntries = skippedExistingChunks = 0;

                completedRegionNames.clear();
                config.setProperty("generator.regions.completed", "");
                List<String> profiles = regionProfiles();
                if (!profiles.isEmpty()) activateRegionProfile(profiles.get(0).split(",", 5));
                else {
                    activeRegionName = "";
                    customRegionCenter = false;
                    regionCenterX = 0;
                    regionCenterZ = 0;
                    regionShape = "circle";
                    config.setProperty("generator.region.active", "");
                    config.setProperty("generator.region.custom-center", "false");
                    config.setProperty("generator.region.center-x", "0");
                    config.setProperty("generator.region.center-z", "0");
                    config.setProperty("generator.region.shape", "circle");
                }
                savePluginConfig();
                saveProgress();
                send(sender, english, "§aПрогресс генератора сброшен.");
            }
            default -> send(sender, english, "§eКоманды: /rtpgen start|stop|pause|resume|status|radius|speed|world|region|preview|biome|schedule|autostart|performance|validate|exclude|diagnostics|dashboard|history|backup|map|reset");
        }
    }

    private void startGenerator(CommandSender sender, boolean english) {
        if (generating) {
            if (paused) { paused = false; autoPaused = false; send(sender, english, "§aГенерация продолжена."); }
            else send(sender, english, "§eГенератор уже работает.");
            return;
        }
        generationLevel = resolveGeneratorWorld();
        if (generationLevel == null) { send(sender, english, "§cВыбранный мир не загружен или не найден. Используй /rtpgen world <имя>."); return; }
        buildIndex(generationLevel);
        if (activeRegionName.isBlank()) generationRadius = intConfig(worldKey(generationLevel), "generator-radius", generationRadius, 100, MAX_GENERATION_RADIUS);
        speed = intConfig(worldKey(generationLevel), "generator-speed", speed, 1, 4);
        if (!worldEnabled(worldKey(generationLevel), "generator-enabled", true)) {
            send(sender, english, "§cГенератор отключён для этого мира в конфигурации.");
            return;
        }
        int memory = memoryPercent();
        if (memory >= 85) {
            send(sender, english, "§cПамять уже выше 85%. Сначала снизь нагрузку или перезапусти сервер.");
            return;
        }
        if (!generatorTaskRunning.compareAndSet(false, true)) {
            send(sender, english, "§cЗадача генератора уже зарегистрирована. Выполни /rtpgen stop и попробуй снова.");
            journal("ERROR", "Start refused: scheduler task flag was already set");
            return;
        }
        generating = true;
        paused = false;
        autoPaused = false;
        autoStopped = false;
        loadPaused = false;
        schedulePaused = false;
        tickCounter = 0;
        generationStartedAt = System.currentTimeMillis();
        sessionFinishedBaseline = finishedQueueEntries;
        journal("INFO", "Generation started: world=" + worldKey(generationLevel) + ", radius=" + generationRadius + ", speed=" + speed);
        try {
            getServer().getScheduler().scheduleRepeatingTask(this, this::generatorTick, 20);
        } catch (RuntimeException error) {
            generating = false;
            generatorTaskRunning.set(false);
            journal("ERROR", "Could not schedule generator task: " + error.getClass().getSimpleName());
            getLogger().error("PNXRTP: could not schedule generator task", error);
            send(sender, english, "§cНе удалось запустить задачу генератора. Проверь журнал сервера.");
            return;
        }
        saveProgress();
        if (purgeResetPending) {
            acknowledgeWorldPurgeMarker();
            purgeResetPending = false;
        }
        send(sender, english, "§aГенерация запущена. Безопасный режим: " + speed + " запрос(а) на интервал.");
    }

    private void stopGenerator(boolean automatic) {
        generating = false;
        paused = false;
        autoPaused = false;
        autoStopped = automatic;
        journal(automatic ? "WARN" : "INFO", automatic ? "Generation stopped automatically" : "Generation stopped");
        generatorTaskRunning.set(false);
        getServer().getScheduler().cancelTask(this);
        saveProgress();
    }

    private void generatorTick() {
        try {
            generatorTickInternal();
        } catch (RuntimeException error) {
            journal("ERROR", "Unhandled generator tick failure: " + error.getClass().getSimpleName());
            getLogger().error("PNXRTP: unhandled generator tick failure; stopping safely", error);
            if (generating) stopGenerator(true);
        }
    }

    private void generatorTickInternal() {
        if (!generating || generationLevel == null) return;
        int memory = memoryPercent();
        int pauseAt = parseInt(config.getProperty("generator.memory.pause", "75"), 75, 50, 95);
        int stopAt = parseInt(config.getProperty("generator.memory.stop", "85"), Math.max(85, pauseAt + 1), pauseAt + 1, 99);
        int resumeAt = parseInt(config.getProperty("generator.memory.resume", "60"), Math.min(60, pauseAt - 1), 30, pauseAt - 1);
        if (memory >= stopAt) {
            journal("WARN", "Generation stopped automatically: memory=" + memory + "%");
            getLogger().warning("RTPGen stopped: memory reached " + memory + "%");
            stopGenerator(true);
            return;
        }
        if (memory >= pauseAt && !paused) {
            paused = true;
            autoPaused = true;
            saveProgress();
            journal("WARN", "Generation auto-paused: memory=" + memory + "%");
        } else if (paused && autoPaused && memory <= resumeAt) {
            paused = false;
            autoPaused = false;
            journal("INFO", "Generation auto-resumed: memory=" + memory + "%");
        }
        updateFinishedChunks();
        if (!generating) return;
        if (isScheduleEnabled() && !isInsideSchedule()) {
            if (!schedulePaused) {
                schedulePaused = true;
                journal("INFO", "Generation paused by daily schedule");
            }
            return;
        }
        if (schedulePaused) {
            schedulePaused = false;
            journal("INFO", "Generation resumed by daily schedule");
        }
        float tps = getServer().getTicksPerSecondAverage();
        float pauseTps = parseFloat(config.getProperty("generator.tps.pause-below", "14.0"), 14.0f, 1.0f, 19.9f);
        float resumeTps = parseFloat(config.getProperty("generator.tps.resume-above", "18.0"), 18.0f, pauseTps + 0.1f, 20.0f);
        if (tps > 0 && tps < pauseTps) loadPaused = true;
        else if (tps >= resumeTps) loadPaused = false;
        if (paused || loadPaused) return;
        long now = System.currentTimeMillis();
        if (now - quotaWindowStart >= 3600000L) {
            quotaWindowStart = now;
            quotaRequests = 0;
        }
        long hourlyLimit = parseLong(config.getProperty("generator.max-requests-per-hour", "0"), 0L, 0L, 1000000L);
        if (hourlyLimit > 0 && quotaRequests >= hourlyLimit) return;
        tickCounter++;
        if (tickCounter % 25 == 0) saveProgress();
        int adaptiveSpeed = speed;
        if (tps > 0 && tps < parseFloat(config.getProperty("generator.tps.throttle-below", "18.0"), 18.0f, 5.0f, 20.0f)) adaptiveSpeed = 1;
        if (pendingCount() >= pendingLimit()) return;
        int interval = memory >= 65 ? Math.max(2, 4 / adaptiveSpeed) : Math.max(1, 2 / adaptiveSpeed);
        if (tickCounter % interval != 0) return;

        WorldIndex index = indexes.get(worldKey(generationLevel));
        if (index == null || index.building) return;
        if (index.failure != null) {
            journal("ERROR", "Generation stopped because the saved-chunk index failed for " + worldKey(generationLevel));
            getLogger().error("PNXRTP: generation stopped; saved-chunk index is unavailable. Run /rtp reindex after resolving the database issue.");
            stopGenerator(true);
            return;
        }
        int maxRing = (generationRadius + 15) / 16;
        Position spawn = generationLevel.getSpawnLocation();
        int centerX = (customRegionCenter ? regionCenterX : spawn.getFloorX()) >> 4;
        int centerZ = (customRegionCenter ? regionCenterZ : spawn.getFloorZ()) >> 4;
        for (int checked = 0; checked < 64; checked++) {
            GenerationCursor cursor = currentCursor();
            GenerationCursor.Step step = cursor.next(maxRing);
            if (step == null) {
                // Traversal exhaustion is not generation completion. Keep polling the tail.
                if (pendingCount() != 0) return;
                if (advanceRegionProfile()) {
                    getLogger().info("RTPGen completed a region and advanced to the next saved region.");
                    return;
                }
                getLogger().info("RTPGen reached configured radius.");
                stopGenerator(false);
                return;
            }
            restoreCursor(step.next());
            int x = centerX + step.x();
            int z = centerZ + step.z();
            int blockX = step.x() * 16 + 8;
            int blockZ = step.z() * 16 + 8;
            if (regionShape.equals("circle")
                    && (long) blockX * blockX + (long) blockZ * blockZ > (long) generationRadius * generationRadius) {
                continue;
            }
            long packed = pack(x, z);
            if (isChunkIntersectingExclusion(config.getProperty("generator.exclusions", ""), x, z)) continue;
            if (generationQueue.contains(packed)) continue;
            // A VERSION index record or dependency-only generation is not evidence of COMPLETE.
            // Explicit COMPLETE promotes existing demands and drives headless lighting neighbours.
            requestAttempts++;
            quotaRequests++;
            try {
                boolean accepted = generationQueue.submit(packed, cursor, pendingLimit(),
                        () -> generationLevel.requestChunkGenerationToState(x, z, ChunkGenerationState.COMPLETE));
                if (accepted) {
                    acceptedRequests++;
                } else {
                    restoreCursor(cursor);
                }
            } catch (RuntimeException error) {
                rejectedRequests++;
                restoreCursor(cursor);
                journal("ERROR", "COMPLETE request failed at " + x + "," + z + ": " + error.getClass().getSimpleName());
                getLogger().error("PNXRTP: COMPLETE request failed; stopped with retry checkpoint", error);
                stopGenerator(true);
            }
            if (requestAttempts % 25 == 0) saveProgress();
            return;
        }
    }

    private GenerationCursor currentCursor() {
        return new GenerationCursor(ring, side, offset);
    }

    private void restoreCursor(GenerationCursor cursor) {
        ring = cursor.ring();
        side = cursor.side();
        offset = cursor.offset();
    }

    private int pendingCount() {
        return generationQueue.size();
    }

    private int pendingLimit() {
        return parseInt(config.getProperty("generator.max-pending", "1"), 1, 1, 8);
    }

    private boolean hasUnsettledGeneration(CommandSender sender, boolean english) {
        updateFinishedChunks();
        if (pendingCount() == 0) return false;
        send(sender, english, "§cДождись завершения COMPLETE-запросов перед сменой мира, региона, радиуса или сбросом: " + pendingCount());
        return true;
    }

    private void markChunkAsExisting(WorldIndex index, long packed) {
        if (index == null || index.chunkSet.contains(packed)) return;
        synchronized (index) {
            if (index.chunkSet.contains(packed)) return;
            List<Long> updatedChunks = new ArrayList<>(index.chunks);
            updatedChunks.add(packed);
            updatedChunks.sort(Long::compare);
            index.chunks = List.copyOf(updatedChunks);
            Set<Long> updatedSet = new java.util.HashSet<>(index.chunkSet);
            updatedSet.add(packed);
            index.chunkSet = Set.copyOf(updatedSet);
        }
    }

    private void updateFinishedChunks() {
        if (generationLevel == null) return;
        WorldIndex index = indexes.get(worldKey(generationLevel));
        boolean failed = false;
        for (GenerationQueue.Completion completion : generationQueue.poll()) {
            if (completion.failure() != null) {
                rejectedRequests++;
                if (completion.checkpoint().compareTo(currentCursor()) < 0) restoreCursor(completion.checkpoint());
                failed = true;
                journal("ERROR", "COMPLETE future failed for chunk=" + completion.chunk()
                        + ": " + completion.failure().getClass().getSimpleName());
                getLogger().error("PNXRTP: generation failed; stopped with retry checkpoint", completion.failure());
            } else {
                // Runtime completion only: durable save still requires a separate restart/readback proof.
                finishedQueueEntries++;
                if (index != null && index.chunkSet.contains(completion.chunk())) skippedExistingChunks++;
                markChunkAsExisting(index, completion.chunk());
            }
        }
        if (failed) {
            if (generating) stopGenerator(true);
            else saveProgress();
        }
    }

    private void selectGeneratorWorld(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2) {
            Level selected = generationLevel != null ? generationLevel : resolveGeneratorWorld();
            send(sender, english, "§eМир генератора: §f" + (selected == null ? "не найден" : worldKey(selected)));
            send(sender, english, "§7Выбор: /rtpgen world <имя мира>");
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
            send(sender, english, "§cМир не найден среди загруженных. Проверь имя мира.");
            return;
        }
        if (hasUnsettledGeneration(sender, english)) return;
        if (generating) stopGenerator(false);
        generationLevel = found;
        generationRadius = intConfig(worldKey(found), "generator-radius", generationRadius, 100, MAX_GENERATION_RADIUS);
        speed = intConfig(worldKey(found), "generator-speed", speed, 1, 4);
        config.setProperty("generator.world", found.getFolderName());
        savePluginConfig();
        saveProgress();
        send(sender, english, "§aМир генератора выбран: §f" + worldKey(found));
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

    private void setRadius(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2) { send(sender, english, "§eИспользование: /rtpgen radius <100-10000>"); return; }
        if (hasUnsettledGeneration(sender, english)) return;
        try {
            int value = Integer.parseInt(args[1]);
            if (value < 100 || value > MAX_GENERATION_RADIUS) throw new NumberFormatException();
            generationRadius = value;
            config.setProperty("generator.radius", String.valueOf(value));
            if (generationLevel != null) config.setProperty("world." + worldKey(generationLevel) + ".generator-radius", String.valueOf(value));
            savePluginConfig();
            saveProgress();
            send(sender, english, "§aРадиус генерации: " + value + " блоков.");
        } catch (NumberFormatException e) { send(sender, english, "§cУкажи число от 100 до 10000."); }
    }

    private void setSpeed(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2) { send(sender, english, "§eИспользование: /rtpgen speed <1-4>"); return; }
        try {
            int value = Integer.parseInt(args[1]);
            if (value < 1 || value > 4) throw new NumberFormatException();
            speed = value;
            config.setProperty("generator.speed", String.valueOf(value));
            if (generationLevel != null) config.setProperty("world." + worldKey(generationLevel) + ".generator-speed", String.valueOf(value));
            savePluginConfig();
            send(sender, english, "§aСкорость генератора установлена: " + value + ". Чем выше число, тем чаще запросы.");
        } catch (NumberFormatException e) { send(sender, english, "§cУкажи число от 1 до 4."); }
    }

    private void handleRegionCommand(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2) {
            setRegion(sender, args, english);
            return;
        }
        String action = args[1].toLowerCase(Locale.ROOT);
        if (action.equals("list")) {
            List<String> profiles = regionProfiles();
            send(sender, english, "§eСохранённые регионы (" + profiles.size() + "):");
            for (String profile : profiles) {
                String[] p = profile.split(",", 5);
                if (p.length == 5) send(sender, english, "§7- " + p[0] + " | " + p[1] + " | центр " + p[2] + "," + p[3] + " | радиус " + p[4]);
            }
            return;
        }
        if (generating) {
            send(sender, english, "§cОстанови генератор перед изменением профилей регионов.");
            return;
        }
        if (hasUnsettledGeneration(sender, english)) return;
        if (action.equals("add")) {
            if (args.length != 7 || !args[3].matches("(?i)circle|square") || !args[2].matches("[A-Za-z0-9_-]{1,24}")) {
                send(sender, english, "§eИспользование: /rtpgen region add <name> <circle|square> <centerX> <centerZ> <radius>");
                return;
            }
            try {
                int x = Integer.parseInt(args[4]);
                int z = Integer.parseInt(args[5]);
                int radius = Integer.parseInt(args[6]);
                if (Math.abs((long)x) > 30000000L || Math.abs((long)z) > 30000000L || radius < 100 || radius > MAX_GENERATION_RADIUS) throw new NumberFormatException();
                List<String> profiles = regionProfiles();
                for (String profile : profiles) if (profile.split(",", 5)[0].equalsIgnoreCase(args[2])) {
                    send(sender, english, "§cРегион с таким именем уже существует.");
                    return;
                }
                profiles.add(args[2] + "," + args[3].toLowerCase(Locale.ROOT) + "," + x + "," + z + "," + radius);
                config.setProperty("generator.regions", String.join(";", profiles));
                savePluginConfig();
                send(sender, english, "§aРегион сохранён: " + args[2]);
            } catch (NumberFormatException ex) {
                send(sender, english, "§cКоординаты или радиус имеют неверное значение.");
            }
            return;
        }
        if (action.equals("use")) {
            if (args.length != 3) {
                send(sender, english, "§eИспользование: /rtpgen region use <name>");
                return;
            }
            for (String profile : regionProfiles()) {
                String[] p = profile.split(",", 5);
                if (p.length == 5 && p[0].equalsIgnoreCase(args[2])) {
                    completedRegionNames.clear();
                    config.setProperty("generator.regions.completed", "");
                    activateRegionProfile(p);
                    send(sender, english, "§aАктивирован регион " + p[0] + ". После завершения генератор перейдёт к следующему сохранённому региону.");
                    return;
                }
            }
            send(sender, english, "§cРегион не найден.");
            return;
        }
        if (action.equals("remove")) {
            if (args.length != 3) {
                send(sender, english, "§eИспользование: /rtpgen region remove <name>");
                return;
            }
            List<String> profiles = regionProfiles();
            boolean removed = profiles.removeIf(p -> p.split(",", 5)[0].equalsIgnoreCase(args[2]));
            if (!removed) {
                send(sender, english, "§cРегион не найден.");
                return;
            }
            config.setProperty("generator.regions", String.join(";", profiles));
            completedRegionNames.removeIf(name -> name.equalsIgnoreCase(args[2]));
            config.setProperty("generator.regions.completed", String.join(",", completedRegionNames));
            if (activeRegionName.equalsIgnoreCase(args[2])) {
                String[] nextProfile = null;
                for (String profile : profiles) {
                    String[] candidate = profile.split(",", 5);
                    if (candidate.length == 5 && !completedRegionNames.contains(candidate[0])) {
                        nextProfile = candidate;
                        break;
                    }
                }
                if (nextProfile != null) {
                    activateRegionProfile(nextProfile);
                } else {
                    activeRegionName = "";
                    customRegionCenter = false;
                    regionCenterX = 0;
                    regionCenterZ = 0;
                    regionShape = "circle";
                    ring = side = offset = 0;
                    config.setProperty("generator.region.active", "");
                    config.setProperty("generator.region.custom-center", "false");
                    config.setProperty("generator.region.center-x", "0");
                    config.setProperty("generator.region.center-z", "0");
                    config.setProperty("generator.region.shape", "circle");
                }
            }
            savePluginConfig();
            saveProgress();
            send(sender, english, "§aРегион удалён.");
            return;
        }
        setRegion(sender, args, english);
    }

    private List<String> regionProfiles() {
        String encoded = config.getProperty("generator.regions", "");
        List<String> result = new ArrayList<>();
        if (encoded.isBlank()) return result;
        for (String profile : encoded.split(";")) {
            String[] p = profile.split(",", 5);
            if (p.length != 5 || !p[0].matches("[A-Za-z0-9_-]{1,24}")) continue;
            try {
                if (!p[1].equalsIgnoreCase("circle") && !p[1].equalsIgnoreCase("square")) continue;
                int centerX = Integer.parseInt(p[2]);
                int centerZ = Integer.parseInt(p[3]);
                int radius = Integer.parseInt(p[4]);
                if (Math.abs((long)centerX) > 30000000L || Math.abs((long)centerZ) > 30000000L
                        || radius < 100 || radius > MAX_GENERATION_RADIUS) continue;
                result.add(profile);
            } catch (NumberFormatException ignored) { }
        }
        return result;
    }

    private void activateRegionProfile(String[] p) {
        activeRegionName = p[0];
        regionShape = p[1].toLowerCase(Locale.ROOT);
        regionCenterX = Integer.parseInt(p[2]);
        regionCenterZ = Integer.parseInt(p[3]);
        generationRadius = Integer.parseInt(p[4]);
        customRegionCenter = true;
        config.setProperty("generator.region.active", activeRegionName);
        config.setProperty("generator.region.shape", regionShape);
        config.setProperty("generator.region.custom-center", "true");
        config.setProperty("generator.region.center-x", String.valueOf(regionCenterX));
        config.setProperty("generator.region.center-z", String.valueOf(regionCenterZ));
        config.setProperty("generator.radius", String.valueOf(generationRadius));
        ring = side = offset = 0;
        savePluginConfig();
        saveProgress();
    }

    private boolean advanceRegionProfile() {
        List<String> profiles = regionProfiles();
        if (profiles.isEmpty() || activeRegionName.isBlank()) return false;
        completedRegionNames.add(activeRegionName);
        config.setProperty("generator.regions.completed", String.join(",", completedRegionNames));
        savePluginConfig();
        int activeIndex = -1;
        for (int i = 0; i < profiles.size(); i++) {
            if (profiles.get(i).split(",", 5)[0].equalsIgnoreCase(activeRegionName)) {
                activeIndex = i;
                break;
            }
        }
        if (activeIndex < 0) return false;
        for (int i = activeIndex + 1; i < profiles.size(); i++) {
            String[] candidate = profiles.get(i).split(",", 5);
            if (!completedRegionNames.contains(candidate[0])) {
                activateRegionProfile(candidate);
                journal("INFO", "Advanced to next saved region: " + activeRegionName);
                return true;
            }
        }
        journal("INFO", "All saved regions have been processed");
        return false;
    }

    private void setRegion(CommandSender sender, String[] args, boolean english) {
        if (hasUnsettledGeneration(sender, english)) return;
        if (generating) {
            send(sender, english, "§cСначала останови генератор перед изменением региона.");
            return;
        }
        if (args.length < 2) {
            sendRegionPreview(sender, english);
            return;
        }
        String shape = args[1].toLowerCase(Locale.ROOT);
        if (!shape.equals("circle") && !shape.equals("square")) {
            send(sender, english, "§eИспользование: /rtpgen region <circle|square> [centerX centerZ]");
            return;
        }
        if (args.length == 3 || args.length > 4) {
            send(sender, english, "§eУкажи обе координаты центра: /rtpgen region <circle|square> <X> <Z>");
            return;
        }
        if (args.length == 4) {
            try {
                regionCenterX = Integer.parseInt(args[2]);
                regionCenterZ = Integer.parseInt(args[3]);
                if (regionCenterX < -30000000 || regionCenterX > 30000000
                        || regionCenterZ < -30000000 || regionCenterZ > 30000000) {
                    send(sender, english, "§cКоординаты центра должны быть в диапазоне от -30000000 до 30000000.");
                    return;
                }
                customRegionCenter = true;
            } catch (NumberFormatException error) {
                send(sender, english, "§cКоординаты центра должны быть целыми числами.");
                return;
            }
        } else {
            customRegionCenter = false;
        }
        regionShape = shape;
        config.setProperty("generator.region.shape", regionShape);
        activeRegionName = "";
        config.setProperty("generator.region.active", "");
        config.setProperty("generator.region.custom-center", String.valueOf(customRegionCenter));
        config.setProperty("generator.region.center-x", String.valueOf(regionCenterX));
        config.setProperty("generator.region.center-z", String.valueOf(regionCenterZ));
        savePluginConfig();
        ring = side = offset = 0;
        saveProgress();
        journal("INFO", "Generation region changed: shape=" + regionShape + ", customCenter=" + customRegionCenter
                + ", center=" + regionCenterX + "," + regionCenterZ);
        send(sender, english, "§aРегион генерации обновлён: " + regionShape + ".");
        sendRegionPreview(sender, english);
    }

    private void sendRegionPreview(CommandSender sender, boolean english) {
        Position spawn = generationLevel == null ? getServer().getDefaultLevel() == null ? null : getServer().getDefaultLevel().getSpawnLocation() : generationLevel.getSpawnLocation();
        int centerX = customRegionCenter ? regionCenterX : spawn == null ? 0 : spawn.getFloorX();
        int centerZ = customRegionCenter ? regionCenterZ : spawn == null ? 0 : spawn.getFloorZ();
        send(sender, english, "§eРегион: §f" + regionShape + ", радиус: " + generationRadius + " блоков.");
        send(sender, english, "§eЦентр: §f" + centerX + ", " + centerZ + (customRegionCenter ? " (custom)" : " (spawn)"));
        send(sender, english, "§7Команда: /rtpgen region <circle|square> [centerX centerZ]");
    }

    private void configureExclusion(CommandSender sender, String[] args, boolean english) {
        if (args.length < 3 || !(args[1].equalsIgnoreCase("rtp") || args[1].equalsIgnoreCase("generator"))) {
            send(sender, english, "§eИспользование: /rtpgen exclude <rtp|generator> <add x1 z1 x2 z2|clear>");
            return;
        }
        String key = args[1].equalsIgnoreCase("rtp") ? "rtp.exclusions" : "generator.exclusions";
        if (args[2].equalsIgnoreCase("clear")) {
            config.setProperty(key, "");
            savePluginConfig();
            send(sender, english, "§aЗоны исключения очищены: " + args[1]);
            return;
        }
        if (!args[2].equalsIgnoreCase("add") || args.length != 7) {
            send(sender, english, "§eИспользование: /rtpgen exclude <rtp|generator> add <x1> <z1> <x2> <z2>");
            return;
        }
        try {
            int x1 = Integer.parseInt(args[3]);
            int z1 = Integer.parseInt(args[4]);
            int x2 = Integer.parseInt(args[5]);
            int z2 = Integer.parseInt(args[6]);
            if (Math.abs((long)x1) > 30000000L || Math.abs((long)x2) > 30000000L
                    || Math.abs((long)z1) > 30000000L || Math.abs((long)z2) > 30000000L) throw new NumberFormatException();
            String existing = config.getProperty(key, "");
            String zone = x1 + "," + z1 + "," + x2 + "," + z2;
            config.setProperty(key, existing.isBlank() ? zone : existing + ";" + zone);
            savePluginConfig();
            send(sender, english, "§aЗона исключения добавлена для " + args[1] + ".");
        } catch (NumberFormatException ex) {
            send(sender, english, "§cКоординаты должны быть целыми числами в диапазоне ±30000000.");
        }
    }

    private void configureBiome(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2) {
            send(sender, english, "§eЦелевой биом ID: §f" + targetBiomeId + " (-1 = любой)");
            send(sender, english, "§7Использование: /rtpgen biome <ID|here|off>");
            return;
        }
        if (args[1].equalsIgnoreCase("here") && sender instanceof Player player) {
            targetBiomeId = player.getLevel().getBiomeId(player.getFloorX(), player.getFloorY(), player.getFloorZ());
        } else if (args[1].equalsIgnoreCase("off")) {
            targetBiomeId = -1;
        } else {
            try {
                targetBiomeId = Integer.parseInt(args[1]);
                if (targetBiomeId < 0 || targetBiomeId > 65535) throw new NumberFormatException();
            } catch (NumberFormatException ex) {
                send(sender, english, "§cID биома должен быть числом от 0 до 65535, here или off.");
                return;
            }
        }
        config.setProperty("rtp.target-biome-id", String.valueOf(targetBiomeId));
        savePluginConfig();
        send(sender, english, "§aФильтр биома установлен: " + targetBiomeId);
    }

    private void configureAutoStart(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2 || args[1].equalsIgnoreCase("status")) {
            send(sender, english, "§eАвтозапуск генератора: §f" + config.getProperty("generator.auto-start", "false"));
            send(sender, english, "§7Использование: /rtpgen autostart <on|off>");
            return;
        }
        if (!args[1].equalsIgnoreCase("on") && !args[1].equalsIgnoreCase("off")) {
            send(sender, english, "§cУкажи on или off.");
            return;
        }
        boolean enabled = args[1].equalsIgnoreCase("on");
        config.setProperty("generator.auto-start", String.valueOf(enabled));
        savePluginConfig();
        send(sender, english, enabled
                ? "§aАвтозапуск включён. Генератор будет продолжать сохранённый прогресс после перезапуска сервера."
                : "§aАвтозапуск выключен.");
    }

    private void configureSchedule(CommandSender sender, String[] args, boolean english) {
        if (args.length < 2 || args[1].equalsIgnoreCase("status")) {
            send(sender, english, "§eРасписание: §f" + (isScheduleEnabled() ? config.getProperty("generator.schedule.start") + "-" + config.getProperty("generator.schedule.end") : "выключено"));
            send(sender, english, "§7Использование: /rtpgen schedule <off|HH:mm HH:mm>");
            return;
        }
        if (args[1].equalsIgnoreCase("off")) {
            config.setProperty("generator.schedule.enabled", "false");
            savePluginConfig();
            schedulePaused = false;
            invalidScheduleLogged = false;
            send(sender, english, "§aРасписание выключено.");
            return;
        }
        if (args.length < 3) {
            send(sender, english, "§cУкажи время начала и окончания: /rtpgen schedule <HH:mm> <HH:mm>");
            return;
        }
        try {
            LocalTime.parse(args[1]);
            LocalTime.parse(args[2]);
            if (args[1].equals(args[2])) throw new DateTimeParseException("equal schedule endpoints", args[1], 0);
            config.setProperty("generator.schedule.start", args[1]);
            config.setProperty("generator.schedule.end", args[2]);
            config.setProperty("generator.schedule.enabled", "true");
            invalidScheduleLogged = false;
            savePluginConfig();
            send(sender, english, "§aРасписание установлено: " + args[1] + "-" + args[2]);
        } catch (DateTimeParseException ex) {
            send(sender, english, "§cВремя указывается в формате HH:mm; начало и конец не должны совпадать.");
        }
    }

    private boolean isScheduleEnabled() {
        return Boolean.parseBoolean(config.getProperty("generator.schedule.enabled", "false"));
    }

    private boolean isInsideSchedule() {
        try {
            LocalTime start = LocalTime.parse(config.getProperty("generator.schedule.start", "00:00"));
            LocalTime end = LocalTime.parse(config.getProperty("generator.schedule.end", "23:59"));
            LocalTime now = LocalTime.now();
            if (start.isBefore(end)) return !now.isBefore(start) && now.isBefore(end);
            return !now.isBefore(start) || now.isBefore(end);
        } catch (DateTimeParseException ex) {
            if (!invalidScheduleLogged) {
                journal("ERROR", "Invalid daily generation schedule; generation remains paused");
                invalidScheduleLogged = true;
            }
            return false;
        }
    }

    private void sendPerformance(CommandSender sender, boolean english) {
        float tps = getServer().getTicksPerSecondAverage();
        float usage = getServer().getTickUsageAverage();
        send(sender, english, "§e----- Производительность PNXRTP -----");
        send(sender, english, "§eСредний TPS: §f" + String.format(Locale.ROOT, "%.2f", tps));
        send(sender, english, "§eЗагрузка тиков: §f" + String.format(Locale.ROOT, "%.1f%%", usage));
        send(sender, english, "§eПамять: §f" + memoryPercent() + "%");
        send(sender, english, "§eОжидающие чанки: §f" + pendingCount());
        send(sender, english, "§eЗапросов за час: §f" + quotaRequests + "/" + config.getProperty("generator.max-requests-per-hour", "0"));
        send(sender, english, "§eПауза по нагрузке: §f" + loadPaused + ", по расписанию: " + schedulePaused);
    }

    private void validateConfiguration(CommandSender sender, boolean english) {
        int errors = 0;
        int warnings = 0;
        int pause = parseInt(config.getProperty("generator.memory.pause", "75"), 75, 50, 95);
        int resume = parseInt(config.getProperty("generator.memory.resume", "60"), 60, 30, 94);
        int stop = parseInt(config.getProperty("generator.memory.stop", "85"), 85, 51, 99);
        if (resume >= pause || pause >= stop) {
            errors++;
            send(sender, english, "§cОшибка: memory.resume должен быть меньше memory.pause, а pause меньше memory.stop.");
        }
        if (generationRadius < 100 || generationRadius > MAX_GENERATION_RADIUS) {
            errors++;
            send(sender, english, "§cОшибка: радиус генерации вне допустимого диапазона.");
        }
        try {
            if (isScheduleEnabled()) {
                LocalTime start = LocalTime.parse(config.getProperty("generator.schedule.start", "00:00"));
                LocalTime end = LocalTime.parse(config.getProperty("generator.schedule.end", "23:59"));
                if (start.equals(end)) {
                    errors++;
                    send(sender, english, "§cОшибка: начало и конец расписания не должны совпадать.");
                }
            }
        } catch (DateTimeParseException ex) {
            errors++;
            send(sender, english, "§cОшибка: неверный формат расписания.");
        }
        if (targetBiomeId > 65535 || targetBiomeId < -1) {
            errors++;
            send(sender, english, "§cОшибка: ID целевого биома вне диапазона.");
        }
        float tpsPause = parseFloat(config.getProperty("generator.tps.pause-below", "14.0"), 14.0f, 1.0f, 19.9f);
        float tpsResume = parseFloat(config.getProperty("generator.tps.resume-above", "18.0"), 18.0f, 1.0f, 20.0f);
        if (tpsResume <= tpsPause) {
            errors++;
            send(sender, english, "§cОшибка: generator.tps.resume-above должен быть выше pause-below.");
        }
        if (getServer().getTicksPerSecondAverage() <= 0) {
            warnings++;
            send(sender, english, "§eПредупреждение: сервер пока не предоставил корректное значение TPS.");
        }
        send(sender, english, "§eПроверка завершена. Ошибок: " + errors + ", предупреждений: " + warnings + ".");
        if (errors == 0) send(sender, english, "§aБазовые параметры конфигурации корректны.");
    }

    private boolean isChunkIntersectingExclusion(String encoded, int chunkX, int chunkZ) {
        if (encoded == null || encoded.isBlank()) return false;
        long minX = (long) chunkX * 16L;
        long minZ = (long) chunkZ * 16L;
        long maxX = minX + 15L;
        long maxZ = minZ + 15L;
        for (String zone : encoded.split(";")) {
            String[] p = zone.trim().split(",");
            if (p.length != 4) continue;
            try {
                long x1 = Integer.parseInt(p[0].trim());
                long z1 = Integer.parseInt(p[1].trim());
                long x2 = Integer.parseInt(p[2].trim());
                long z2 = Integer.parseInt(p[3].trim());
                long zoneMinX = Math.min(x1, x2);
                long zoneMaxX = Math.max(x1, x2);
                long zoneMinZ = Math.min(z1, z2);
                long zoneMaxZ = Math.max(z1, z2);
                if (maxX >= zoneMinX && minX <= zoneMaxX
                        && maxZ >= zoneMinZ && minZ <= zoneMaxZ) return true;
            } catch (NumberFormatException ignored) { }
        }
        return false;
    }

    private boolean isInsideAnyExclusion(String encoded, int x, int z) {
        if (encoded == null || encoded.isBlank()) return false;
        for (String zone : encoded.split(";")) {
            String[] p = zone.trim().split(",");
            if (p.length != 4) continue;
            try {
                int x1 = Integer.parseInt(p[0].trim());
                int z1 = Integer.parseInt(p[1].trim());
                int x2 = Integer.parseInt(p[2].trim());
                int z2 = Integer.parseInt(p[3].trim());
                if (x >= Math.min(x1, x2) && x <= Math.max(x1, x2)
                        && z >= Math.min(z1, z2) && z <= Math.max(z1, z2)) return true;
            } catch (NumberFormatException ignored) { }
        }
        return false;
    }

    private static float parseFloat(String value, float fallback, float min, float max) {
        try { return Math.max(min, Math.min(max, Float.parseFloat(value))); }
        catch (Exception ignored) { return fallback; }
    }

    private static long parseLong(String value, long fallback, long min, long max) {
        try { return Math.max(min, Math.min(max, Long.parseLong(value))); }
        catch (Exception ignored) { return fallback; }
    }

    private void sendDiagnostics(CommandSender sender, boolean english) {
        Level diagnosticLevel = generationLevel == null ? resolveGeneratorWorld() : generationLevel;
        WorldIndex index = diagnosticLevel == null ? null : indexes.get(worldKey(diagnosticLevel));
        send(sender, english, "§e----- Диагностика PNXRTP -----");
        send(sender, english, "§eИспользование памяти: §f" + memoryPercent() + "%");
        send(sender, english, "§eФлаг задачи генератора: §f" + generatorTaskRunning.get());
        send(sender, english, "§eОжидающие чанки: §f" + pendingCount());
        send(sender, english, "§eИндекс мира: §f" + (index == null ? "отсутствует" : index.building ? "строится" : index.failure != null ? "ошибка" : index.initialized ? "готов" : "ожидание"));
        send(sender, english, "§eЧанков в индексе: §f" + (index == null ? 0 : index.chunks.size()));
        send(sender, english, "§eTPS средний: §f" + String.format(Locale.ROOT, "%.2f", getServer().getTicksPerSecondAverage()));
        send(sender, english, "§eНагрузка тиков: §f" + String.format(Locale.ROOT, "%.1f%%", getServer().getTickUsageAverage()));
        send(sender, english, "§eРасписание: §f" + (isScheduleEnabled() ? config.getProperty("generator.schedule.start") + "-" + config.getProperty("generator.schedule.end") : "off"));
        send(sender, english, "§eБиом RTP ID: §f" + targetBiomeId);
        send(sender, english, "§eПапка данных доступна для записи: §f" + (dataFolder != null && dataFolder.isDirectory() && dataFolder.canWrite()));
        send(sender, english, "§eФайл прогресса существует: §f" + (progressFile != null && progressFile.exists()));
        send(sender, english, "§eЖурнал событий существует: §f" + (eventFile != null && eventFile.exists()));
    }

    private void sendRecentEvents(CommandSender sender, boolean english) {
        if (eventFile == null || !eventFile.exists()) {
            send(sender, english, "§eЖурнал событий пока пуст.");
            return;
        }
        try {
            Deque<String> recent = new ArrayDeque<>();
            try (var reader = Files.newBufferedReader(eventFile.toPath(), StandardCharsets.UTF_8)) {
                String line;
                while ((line = reader.readLine()) != null) {
                    if (recent.size() == 10) recent.removeFirst();
                    recent.addLast(line);
                }
            }
            send(sender, english, "§e----- Последние события -----");
            for (String line : recent) sender.sendMessage("§7" + line);
        } catch (IOException error) {
            send(sender, english, "§cНе удалось прочитать журнал событий.");
            journal("ERROR", "Could not read event journal: " + error.getMessage());
        }
    }

    private void createBackup(CommandSender sender, boolean english) {
        try {
            File backups = new File(dataFolder, "backups");
            if (!backups.exists() && !backups.mkdirs()) throw new IOException("Cannot create backup directory");
            File target = new File(backups, "backup-" + System.currentTimeMillis());
            if (!target.mkdirs()) throw new IOException("Cannot create backup snapshot");
            File[] sources = {configFile, progressFile, historyFile, eventFile};
            int copied = 0;
            for (File source : sources) {
                if (source != null && source.isFile()) {
                    Files.copy(source.toPath(), new File(target, source.getName()).toPath(), StandardCopyOption.REPLACE_EXISTING);
                    copied++;
                }
            }
            send(sender, english, "§aРезервная копия создана. Файлов: " + copied + ".");
            journal("INFO", "Backup created: " + target.getName() + ", files=" + copied);
        } catch (IOException error) {
            send(sender, english, "§cНе удалось создать резервную копию: " + error.getMessage());
            journal("ERROR", "Backup failed: " + error.getMessage());
        }
    }

    private void renderChunkMap(CommandSender sender, boolean english) {
        if (generationLevel == null) {
            send(sender, english, "§cСначала выбери мир: /rtpgen world <name>.");
            return;
        }
        WorldIndex index = indexes.get(worldKey(generationLevel));
        if (index == null || index.building) {
            send(sender, english, "§eИндекс ещё строится.");
            return;
        }
        Position spawn = generationLevel.getSpawnLocation();
        int centerX = (customRegionCenter ? regionCenterX : spawn.getFloorX()) >> 4;
        int centerZ = (customRegionCenter ? regionCenterZ : spawn.getFloorZ()) >> 4;
        Set<Long> pending = generationQueue.chunks();
        send(sender, english, "§eКарта 21x21 чанков: §a# §7известен индексу, §6+ §7в очереди, §8. §7не отмечен");
        for (int z = centerZ - 10; z <= centerZ + 10; z++) {
            StringBuilder row = new StringBuilder("§7");
            for (int x = centerX - 10; x <= centerX + 10; x++) {
                long packed = pack(x, z);
                if (pending.contains(packed)) row.append("§6+");
                else if (index.chunkSet.contains(packed)) row.append("§a#");
                else row.append("§8.");
            }
            sender.sendMessage(row.toString());
        }
    }

    private void exportChunkMap(CommandSender sender, boolean english) {
        try {
            if (generationLevel == null) generationLevel = resolveGeneratorWorld();
            if (generationLevel == null) {
                send(sender, english, "§cСначала выбери загруженный мир: /rtpgen world <имя>.");
                return;
            }
            WorldIndex index = indexes.get(worldKey(generationLevel));
            if (index == null || index.building) {
                buildIndex(generationLevel);
                send(sender, english, "§eИндекс мира ещё строится. Повтори /rtpgen map позже.");
                return;
            }
            File output = new File(dataFolder, "chunks-map-" + worldKey(generationLevel) + ".csv");
            try (var writer = Files.newBufferedWriter(output.toPath(), StandardCharsets.UTF_8)) {
                writer.write("chunk_x,chunk_z,status");
                writer.newLine();
                for (long packed : index.chunks) {
                    writer.write(((int) (packed >> 32)) + "," + ((int) packed) + ",indexed");
                    writer.newLine();
                }
                for (long packed : generationQueue.chunks()) {
                    if (index.chunkSet.contains(packed)) continue;
                    writer.write(((int) (packed >> 32)) + "," + ((int) packed) + ",pending");
                    writer.newLine();
                }
            }
            send(sender, english, "§aКарта чанков экспортирована: " + output.getName() + " (" + index.chunks.size() + " indexed).");
            journal("INFO", "Chunk map exported for " + worldKey(generationLevel));
        } catch (IOException error) {
            send(sender, english, "§cНе удалось экспортировать карту чанков.");
            journal("ERROR", "Chunk map export failed: " + error.getMessage());
        }
    }

    /**
     * Creates a non-destructive cleanup manifest. The spawn chunk is snapshotted once
     * and the protected square is always 21x21 chunks (center +/- 10 on X and Z).
     * Actual LevelDB deletion is deliberately not performed by a live server process.
     */
    private void handleCleanupPreview(CommandSender sender, boolean english) {
        Level target = sender instanceof Player player ? player.getLevel() : getServer().getDefaultLevel();
        if (target == null) {
            send(sender, english, "§cМир не найден.");
            return;
        }
        WorldIndex index = indexes.get(worldKey(target));
        if (index == null || index.building || !index.initialized || index.failure != null) {
            send(sender, english, "§eСначала дождись успешного индекса или выполни /rtp reindex.");
            return;
        }

        int centerX;
        int centerZ;
        String maintenancePrefix = "maintenance." + worldKey(target) + ".";
        boolean hasSnapshot = config.containsKey(maintenancePrefix + "protected-center-x")
                && config.containsKey(maintenancePrefix + "protected-center-z");
        if (hasSnapshot) {
            try {
                centerX = Integer.parseInt(config.getProperty(maintenancePrefix + "protected-center-x"));
                centerZ = Integer.parseInt(config.getProperty(maintenancePrefix + "protected-center-z"));
            } catch (NumberFormatException malformed) {
                send(sender, english, "§cСохранённый центр защищённой зоны повреждён. Исправь config.properties вручную.");
                return;
            }
        } else {
            Position spawn = target.getSpawnLocation();
            centerX = spawn.getFloorX() >> 4;
            centerZ = spawn.getFloorZ() >> 4;
            config.setProperty(maintenancePrefix + "protected-center-x", Integer.toString(centerX));
            config.setProperty(maintenancePrefix + "protected-center-z", Integer.toString(centerZ));
            savePluginConfig();
            journal("INFO", "Protected cleanup center snapshotted for " + target.getFolderName()
                    + ": chunk " + centerX + "," + centerZ);
        }

        List<Long> deletionCandidates = new ArrayList<>();
        int protectedCount = 0;
        for (long packed : index.chunks) {
            int x = (int) (packed >> 32);
            int z = (int) packed;
            if (Math.abs((long) x - centerX) <= 10 && Math.abs((long) z - centerZ) <= 10) {
                protectedCount++;
            } else {
                deletionCandidates.add(packed);
            }
        }

        File manifest = new File(dataFolder, "cleanup-manifest-" + worldKey(target) + ".csv");
        try (var writer = Files.newBufferedWriter(manifest.toPath(), StandardCharsets.UTF_8)) {
            writer.write("chunk_x,chunk_z,action");
            writer.newLine();
            for (long packed : deletionCandidates) {
                writer.write(((int) (packed >> 32)) + "," + ((int) packed) + ",candidate");
                writer.newLine();
            }
        } catch (IOException error) {
            send(sender, english, "§cНе удалось создать manifest: " + error.getMessage());
            journal("ERROR", "Cleanup manifest failed: " + error.getMessage());
            return;
        }

        send(sender, english, "§eПредварительная очистка (без удаления): §f" + target.getFolderName());
        send(sender, english, "§eЦентр защиты (чанк): §f" + centerX + "," + centerZ);
        send(sender, english, "§aЗащищённая зона: §f21x21 = 441 чанк (центр ±10)");
        send(sender, english, "§eНайдено в защищённой зоне: §f" + protectedCount);
        send(sender, english, "§eКандидатов на очистку вне зоны: §f" + deletionCandidates.size());
        send(sender, english, "§aManifest создан: §f" + manifest.getName());
        send(sender, english, "§cЭто только отчёт. Чанки не удалялись.");
        send(sender, english, "§cДля удаления нужна отдельная офлайн-процедура при полностью остановленном сервере и полной резервной копии мира.");
        journal("INFO", "Cleanup preview for " + target.getFolderName() + ": protected=" + protectedCount
                + ", candidates=" + deletionCandidates.size() + ", center=" + centerX + "," + centerZ);
    }

    private void sendGeneratorStatus(CommandSender sender, boolean english) {
        updateFinishedChunks();
        send(sender, english, "§e----- RTPGen -----");
        send(sender, english, "§eСтатус: " + (generating ? paused ? autoPaused ? "§6Автопауза" : "§eПауза" : "§aРаботает" : autoStopped ? "§6Остановлен автоматически" : "§cОстановлен"));
        send(sender, english, "§eМир: §f" + (generationLevel == null ? getServer().getDefaultLevel() == null ? "нет" : worldKey(getServer().getDefaultLevel()) : worldKey(generationLevel)));
        send(sender, english, "§eРадиус: §f" + generationRadius + " блоков");
        send(sender, english, "§eСкорость: §f" + speed + " (1-4)");
        send(sender, english, "§eАктивный регион: §f" + (activeRegionName.isBlank() ? regionShape : activeRegionName));
        send(sender, english, "§eПодтверждено известных чанков: §f" + skippedExistingChunks);
        send(sender, english, "§eПозиция спирали: §fкольцо " + ring + ", сторона " + side + ", смещение " + offset);
        send(sender, english, "§eПопыток запросов: §f" + requestAttempts);
        send(sender, english, "§eПринято очередью: §f" + acceptedRequests);
        send(sender, english, "§eОтклонено/не подтверждено: §f" + rejectedRequests);
        send(sender, english, "§eОжидают COMPLETE: §f" + pendingCount() + "/" + pendingLimit());
        send(sender, english, "§eПодтверждено COMPLETE (не доказательство записи на диск): §f" + finishedQueueEntries);
        send(sender, english, "§eПамять контейнера/JVM: §f" + memoryPercent() + "%");
        send(sender, english, "§eРегион: §f" + regionShape + ", центр " + (customRegionCenter ? regionCenterX + "," + regionCenterZ : "spawn"));
        long elapsed = generationStartedAt > 0 ? Math.max(1L, System.currentTimeMillis() - generationStartedAt) : 0L;
        long sessionDone = Math.max(0L, finishedQueueEntries - sessionFinishedBaseline);
        long perMinute = elapsed > 0 ? Math.round(sessionDone * 60000.0 / elapsed) : 0L;
        send(sender, english, "§eЗавершений за сессию: §f" + sessionDone + ", скорость: " + perMinute + " чанков/мин");
        send(sender, english, "§7Порог автопаузы: " + config.getProperty("generator.memory.pause", "75") + "%, автопродолжения: " + config.getProperty("generator.memory.resume", "60") + "%, остановки: " + config.getProperty("generator.memory.stop", "85") + "%");
    }

    private int memoryPercent() {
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
                if (max > 0 && max < (1L << 60)) return (int) Math.min(100.0, ((double) used / (double) max) * 100.0);
            } catch (Exception ignored) { }
        }
        Runtime runtime = Runtime.getRuntime();
        long used = runtime.totalMemory() - runtime.freeMemory();
        return (int) Math.min(100.0, ((double) used / (double) runtime.maxMemory()) * 100.0);
    }

    private void loadConfig() {
        config.clear();
        config.setProperty("generator.radius", String.valueOf(DEFAULT_GENERATION_RADIUS));
        config.setProperty("generator.speed", "1");
        config.setProperty("generator.max-pending", "1");
        config.setProperty("generator.region.shape", "circle");
        config.setProperty("generator.region.custom-center", "false");
        config.setProperty("generator.region.center-x", "0");
        config.setProperty("generator.region.center-z", "0");
        config.setProperty("generator.regions", "");
        config.setProperty("generator.regions.completed", "");
        config.setProperty("rtp.cooldown-seconds", String.valueOf(DEFAULT_COOLDOWN_SECONDS));
        config.setProperty("rtp.avoid-player-distance", String.valueOf(DEFAULT_AVOID_PLAYERS));
        config.setProperty("rtp.min-distance", "512");
        config.setProperty("rtp.max-distance", "10000");
        config.setProperty("generator.memory.pause", "75");
        config.setProperty("generator.memory.resume", "60");
        config.setProperty("generator.memory.stop", "85");
        config.setProperty("generator.tps.pause-below", "14.0");
        config.setProperty("generator.tps.resume-above", "18.0");
        config.setProperty("generator.tps.throttle-below", "18.0");
        config.setProperty("generator.schedule.enabled", "false");
        config.setProperty("generator.schedule.start", "00:00");
        config.setProperty("generator.schedule.end", "23:59");
        config.setProperty("generator.max-requests-per-hour", "0");
        config.setProperty("rtp.target-biome-id", "-1");
        config.setProperty("rtp.exclusions", "");
        config.setProperty("generator.exclusions", "");
        if (configFile.exists()) {
            try (var in = Files.newBufferedReader(configFile.toPath(), StandardCharsets.UTF_8)) { config.load(in); }
            catch (IOException e) { getLogger().warning("Could not load config.properties: " + e.getMessage()); }
        }
        generationRadius = parseInt(config.getProperty("generator.radius"), DEFAULT_GENERATION_RADIUS, 100, MAX_GENERATION_RADIUS);
        speed = parseInt(config.getProperty("generator.speed"), 1, 1, 4);
        regionShape = config.getProperty("generator.region.shape", "circle").equalsIgnoreCase("square") ? "square" : "circle";
        activeRegionName = config.getProperty("generator.region.active", "");
        completedRegionNames.clear();
        String completed = config.getProperty("generator.regions.completed", "");
        if (!completed.isBlank()) completedRegionNames.addAll(List.of(completed.split(",")));
        customRegionCenter = Boolean.parseBoolean(config.getProperty("generator.region.custom-center", "false"));
        regionCenterX = parseInt(config.getProperty("generator.region.center-x"), 0, -30000000, 30000000);
        regionCenterZ = parseInt(config.getProperty("generator.region.center-z"), 0, -30000000, 30000000);
        targetBiomeId = parseInt(config.getProperty("rtp.target-biome-id", "-1"), -1, -1, 65535);
        if (!activeRegionName.isBlank() && regionProfiles().stream().noneMatch(profile -> profile.split(",", 5)[0].equalsIgnoreCase(activeRegionName))) {
            activeRegionName = "";
            customRegionCenter = false;
            config.setProperty("generator.region.active", "");
            config.setProperty("generator.region.custom-center", "false");
        }
        savePluginConfig();
    }

    private void savePluginConfig() {
        if (configFile == null) return;
        try {
            java.io.ByteArrayOutputStream bytes = new java.io.ByteArrayOutputStream();
            try (var out = new java.io.OutputStreamWriter(bytes, StandardCharsets.UTF_8)) {
                config.store(out, "PNXRTP configuration. Per-world keys: world.<folder>.<setting>");
            }
            atomicWrite(configFile, bytes.toString(StandardCharsets.UTF_8));
        } catch (IOException e) { getLogger().error("Could not save PNXRTP config", e); }
    }

    private boolean worldEnabled(String world, String setting, boolean fallback) {
        return Boolean.parseBoolean(config.getProperty("world." + world + "." + setting, String.valueOf(fallback)));
    }

    private int intConfig(String world, String setting, int fallback, int min, int max) {
        return parseInt(config.getProperty("world." + world + "." + setting,
                config.getProperty("rtp." + setting, String.valueOf(fallback))), fallback, min, max);
    }

    private int cooldownSeconds(String world) {
        return intConfig(world, "cooldown-seconds", DEFAULT_COOLDOWN_SECONDS, 0, 3600);
    }

    private static int parseInt(String value, int fallback, int min, int max) {
        try { return Math.max(min, Math.min(max, Integer.parseInt(value))); }
        catch (Exception ignored) { return fallback; }
    }

    private boolean consumeWorldPurgeMarker() {
        File marker = new File(dataFolder, "world-purge.marker");
        if (!marker.isFile()) return false;
        try {
            List<String> lines = Files.readAllLines(marker.toPath(), StandardCharsets.UTF_8);
            if (lines.size() < 3 || lines.get(0).isBlank()) {
                getLogger().error("PNXRTP: invalid world-purge.marker; generator was not reset.");
                return false;
            }
            String worldFolder = lines.get(0).trim();
            int centerX = Integer.parseInt(lines.get(1).trim());
            int centerZ = Integer.parseInt(lines.get(2).trim());
            config.setProperty("generator.world", worldFolder);
            ring = side = offset = 0;
            requestAttempts = acceptedRequests = rejectedRequests = finishedQueueEntries = skippedExistingChunks = 0;

            completedRegionNames.clear();
            config.setProperty("generator.regions.completed", "");
            savePluginConfig();
            saveProgress();
            journal("WARN", "Offline world purge marker processed for " + worldFolder
                    + "; generator cursor reset; protected center chunk=" + centerX + "," + centerZ);
            return true;
        } catch (Exception error) {
            getLogger().error("PNXRTP: could not process world-purge.marker; marker was retained.", error);
            return false;
        }
    }

    private void acknowledgeWorldPurgeMarker() {
        File marker = new File(dataFolder, "world-purge.marker");
        try {
            Files.deleteIfExists(marker.toPath());
            journal("INFO", "World purge marker acknowledged after generator start");
        } catch (IOException error) {
            getLogger().warning("PNXRTP: generator started but purge marker could not be removed: " + error.getMessage());
        }
    }

    private void loadProgress() {
        if (!progressFile.exists()) return;
        try (BufferedReader in = Files.newBufferedReader(progressFile.toPath(), StandardCharsets.UTF_8)) {
            ring = Integer.parseInt(in.readLine());
            side = Integer.parseInt(in.readLine());
            offset = Integer.parseInt(in.readLine());
            requestAttempts = Long.parseLong(in.readLine());
            acceptedRequests = Long.parseLong(in.readLine());
            rejectedRequests = Long.parseLong(in.readLine());
            String savedWorld = in.readLine();
            if (savedWorld != null && !savedWorld.isBlank()) config.setProperty("generator.world", savedWorld);
            String savedRadius = in.readLine();
            if (savedRadius != null) generationRadius = parseInt(savedRadius, generationRadius, 100, MAX_GENERATION_RADIUS);
            String savedSpeed = in.readLine();
            if (savedSpeed != null) speed = parseInt(savedSpeed, speed, 1, 4);
            String savedSkipped = in.readLine();
            if (savedSkipped != null) skippedExistingChunks = Math.max(0, Long.parseLong(savedSkipped));
            String savedFinished = in.readLine();
            if (savedFinished != null) finishedQueueEntries = Math.max(0, Long.parseLong(savedFinished));
            if (ring < 0 || side < 0 || side > 3 || offset < 0 || (ring > 0 && offset >= ring * 2)
                    || requestAttempts < 0 || acceptedRequests < 0 || rejectedRequests < 0
                    || skippedExistingChunks < 0 || finishedQueueEntries < 0) {
                throw new IllegalArgumentException("Invalid saved spiral cursor");
            }
            String checkpointFormat = in.readLine();
            if (!"complete-future-v1".equals(checkpointFormat)) {
                ring = side = offset = 0;
                requestAttempts = acceptedRequests = rejectedRequests = finishedQueueEntries = skippedExistingChunks = 0;
                completedRegionNames.clear();
                config.setProperty("generator.regions.completed", "");
                getLogger().warning("PNXRTP: replaying legacy generator cursor from region origin; old queue observations did not prove COMPLETE.");
            }
        } catch (Exception e) {
            ring = side = offset = 0;
            requestAttempts = acceptedRequests = rejectedRequests = 0;
            getLogger().warning("Could not load generator progress; starting from spawn.");
        }
    }

    private void saveProgress() {
        if (progressFile == null) return;
        try {
            String savedWorld = generationLevel == null ? config.getProperty("generator.world", "default") : generationLevel.getFolderName();
            GenerationCursor checkpoint = generationQueue.checkpoint(currentCursor());
            String content = checkpoint.ring() + "\n" + checkpoint.side() + "\n" + checkpoint.offset() + "\n" + requestAttempts + "\n" + acceptedRequests + "\n" + rejectedRequests + "\n" + savedWorld + "\n" + generationRadius + "\n" + speed + "\n" + skippedExistingChunks + "\n" + finishedQueueEntries + "\ncomplete-future-v1\n";
            atomicWrite(progressFile, content);
        } catch (IOException e) { getLogger().error("Could not save generator progress", e); }
    }

    private void loadHistory() {
        if (!historyFile.exists()) return;
        int skippedRows = 0;
        try (BufferedReader in = Files.newBufferedReader(historyFile.toPath(), StandardCharsets.UTF_8)) {
            String line;
            while ((line = in.readLine()) != null) {
                try {
                    String[] p = line.split("\\|", 5);
                    if (p.length != 5) { skippedRows++; continue; }
                    UUID uuid = UUID.fromString(p[0]);
                    double x = Double.parseDouble(p[3]);
                    double z = Double.parseDouble(p[4]);
                    if (!Double.isFinite(x) || !Double.isFinite(z)) { skippedRows++; continue; }
                    Deque<SavedPoint> points = history.computeIfAbsent(uuid, k -> new ConcurrentHashMap<>())
                            .computeIfAbsent(p[1], k -> new ArrayDeque<>());
                    points.addLast(new SavedPoint(x, z));
                    while (points.size() > HISTORY_LIMIT) points.removeFirst();
                } catch (RuntimeException malformedRow) {
                    skippedRows++;
                }
            }
            if (skippedRows > 0) getLogger().warning("PNXRTP: skipped " + skippedRows + " malformed RTP history rows");
        } catch (IOException e) {
            getLogger().warning("Could not load RTP history: " + e.getMessage());
        }
    }

    private synchronized void saveHistory() {
        if (historyFile == null) return;
        try {
            StringBuilder content = new StringBuilder();
            for (var playerEntry : history.entrySet()) {
                for (var worldEntry : playerEntry.getValue().entrySet()) {
                    Deque<SavedPoint> points = worldEntry.getValue();
                    synchronized (points) {
                        for (SavedPoint point : points) content.append(playerEntry.getKey()).append('|').append(worldEntry.getKey()).append("|0|").append(point.x).append('|').append(point.z).append('\n');
                    }
                }
            }
            atomicWrite(historyFile, content.toString());
        } catch (IOException e) { getLogger().error("Could not save RTP history", e); }
    }

    private void journal(String level, String message) {
        if (eventFile == null) return;
        String line = java.time.Instant.now() + " [" + level + "] " + message + System.lineSeparator();
        try {
            Files.writeString(eventFile.toPath(), line, StandardCharsets.UTF_8,
                    java.nio.file.StandardOpenOption.CREATE, java.nio.file.StandardOpenOption.APPEND);
        } catch (IOException e) { getLogger().warning("Could not append PNXRTP event journal: " + e.getMessage()); }
    }

    private static void atomicWrite(File target, String content) throws IOException {
        File temp = new File(target.getParentFile(), target.getName() + ".tmp");
        Files.writeString(temp.toPath(), content, StandardCharsets.UTF_8);
        try {
            Files.move(temp.toPath(), target.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
        } catch (AtomicMoveNotSupportedException ignored) {
            Files.move(temp.toPath(), target.toPath(), StandardCopyOption.REPLACE_EXISTING);
        }
    }

    private static String worldKey(Level level) {
        return level == null ? "unknown" : level.getFolderName().replaceAll("[^A-Za-z0-9._-]", "_");
    }

    private static long pack(int x, int z) {
        return ((long) x << 32) | (z & 0xffffffffL);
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
        volatile boolean initialized;
        volatile String failure;
        volatile List<Long> chunks = List.of();
        volatile Set<Long> chunkSet = Set.of();
    }

    private static final class SavedLocation {
        final int x;
        final int y;
        final int z;
        SavedLocation(int x, int y, int z) { this.x = x; this.y = y; this.z = z; }
    }

    private static final class SavedPoint {
        final double x;
        final double z;
        SavedPoint(double x, double z) { this.x = x; this.z = z; }
    }
}
