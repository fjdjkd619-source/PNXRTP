# PNXRTP — проект, версии и рабочий контекст

Консолидация по дереву `89ccc25272d96ada24a50cfc2eabb16c25f27ea1`, 2026-12-18.
Генератор **NOT COMPLETE / NOT ACCEPTED**. Машинно читаемый статус выпуска:

**Production/release gate: BLOCKED**

## 1. Назначение и карта документации

Цель проекта — непрерывный medieval/fantasy мир Minecraft Bedrock с разнообразным
ландшафтом, климатом, подземельями, водными системами и детерминированными
межчанковыми структурами. Основной продукт — согласованный комплект PowerNukkitX
Core + Terra 6.6.1 + PNX-Terra Adapter + мигрированный Fantasy ConfigPack.
Ключевое качество — сохранность мира: намерения размещения, данные чанков,
BlockEntity и сущности должны переживать повтор, отмену, выгрузку и аварию.

| Документ | Единственная основная роль |
|---|---|
| [AGENTS.md](AGENTS.md) | Правила работы агентов и ограничения целевой среды |
| [CODEX_RECOVERY_STATE.md](CODEX_RECOVERY_STATE.md) | Точка продолжения, сохранённые миры и текущие блокеры |
| [PROJECT_EXECUTION_LEDGER.md](PROJECT_EXECUTION_LEDGER.md) | Датированная хронология изменений и попыток |
| [PROJECT_COMPLETION_ROADMAP.md](PROJECT_COMPLETION_ROADMAP.md) | План завершения и незакрытые критерии |
| [PROJECT_MASTER.md](PROJECT_MASTER.md) | Проектный контекст, версии, направления, разбор противоречий |
| [GENERATOR_ARCHITECTURE.md](GENERATOR_ARCHITECTURE.md) | Работа компонентов, алгоритмы, установка и запуск |
| [GENERATOR_REQUIREMENTS.md](GENERATOR_REQUIREMENTS.md) | Полное действующее ТЗ, включая R16 |
| [GENERATOR_TECHNICAL_HISTORY.md](GENERATOR_TECHNICAL_HISTORY.md) | Причины технических решений и смены реализаций |
| [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md) | Методики, команды, уровни доказательств и приёмка |
| [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md) | Реальные результаты запусков, ошибки, хеши и первичные протоколы |

Это десять основных проектных документов. Обязательная upstream-документация,
документация отдельного старого плагина, машинные манифесты и ресурсы тестовых
миров сохраняются дополнительно; число файлов с расширением MD/TXT поэтому больше десяти.

## 2. Компоненты и границы ответственности

Корневой `src/` — самостоятельное серверное ядро PNX: миры, LevelDB, scheduler,
генерация, entities, network, plugin API и regression suites. Корневой Gradle
не объявляет Terra и adapter отдельными subprojects. Наличие Java overlay в
репозитории не заменяет сборку соответствующих upstream-компонентов.

`PNX-Terra-stages1-36-unified-candidate/` — интеграционный overlay, историческое
название каталога не ограничивает его стадиями 1–36. В нём находятся:

- `source/` — adapter/delegates, cross-chunk scheduler, WAL, bounds и lifecycle;
- `patches/` и `apply-stages*.sh` — упорядоченные изменения точных upstream refs;
- `tests/` и `validation/` — действующие проверки, fixtures и build/deployment harness;
- `content-pack/fantasy/` — YAML биомов/features, TerraScript и manifest;
- `deployment/` — настройка plugin/world layout;
- `history/` — исходные архивы, экспериментальные и duplicate patches, API snapshots
  и машинные реестры. Архивные патчи нельзя повторно накладывать поверх финальной цепочки.

Terra рассчитывает terrain, biome и feature/structure pipeline. Adapter связывает
его ProtoWorld/BlockState/structure API с PNX, записывает транзакционные намерения
и управляет финализацией. Core предоставляет владение Level, асинхронные стадии,
durable chunk write и отложенный lifecycle entities. ConfigPack задаёт содержание;
даже валидный YAML ещё не доказывает достижимость биома или размещение структуры.

`PNXRTP/` — отдельный Maven RTP-плагин. Его ограничения описаны в разделе 8;
он не является adapter и не подменяет Terra pipeline. BDS research — отдельное
историческое направление, исключённое из активного дерева 2026-12-15.

## 3. Закреплённые версии и происхождение

| Назначение | Точная ревизия / версия |
|---|---|
| Standalone Core integration baseline | `94366754702c88cdeea4a2f6316a6785c1099251` |
| Terra 6.6.1-BETA | `016961c19c41c2501737599175937ae40699beb1` |
| PowerNukkitX-Bundle/PNX-Terra upstream adapter | `74318b4a1eae95322550f12d5eb8a76d92a93731` |
| PolyhedralDev/TerraOverworldConfig | `445848bc9f9f28fab1d760f01f9a552d93944681` |
| Origen 2.2.0, исторический bounds reference | `228426bb192a8d6029952aae1a77008dea5f3cda` |
| Импортированный PowerNukkitX `beta` source snapshot | commit `7e92d94b01bd75fe0e8741f73fcaf05b924e8233`, tree `6e200290956a8afb9bf30491fb680b3d55555068` |
| Старый PNX 3.0.6 API pin | `c57499365737654eca32df008751ef6bca5af142` |

Импорт root source — снимок дерева, без переноса всей upstream Git history.
Upstream Actions сохранены в `upstream-ci/workflows/`, отдельно от активных
`.github/workflows/`. Фраза старого baseline «runtime source intentionally not
modified» относится к моменту импорта: последующие Core изменения существуют.
Старый Terra ref `05ddc8b...` относился к Terra 7.0.0 и был исправлен на указанный
6.6.1 pin. Ни старый API pin, ни import baseline не заменяют integration baseline.

Terra собирается JDK 21 / Gradle 8.12; standalone Core — JDK 25 / Gradle 9.9.3;
adapter использует wrapper 8.13 и JDK 25 для текущего Core. Class major 69 требует
Java 25 при запуске. Указание Java 21 в общем upstream разделе AGENTS относится
к source policy, но не отменяет фактический Core toolchain. Проверять декларации
каждого checkout; не переносить настройки одного build на другой.

В историческом inventory от 2026-12-03 закреплены библиотеки: game data
`r-26_u6-SNAPSHOT`, Bedrock protocol `3.0.0.Beta8-SNAPSHOT`, Netty `4.2.21.Final`,
LevelDB `1.1.0-PNX-3.1.0-SNAPSHOT`, LevelDB JNI `0.1.0-SNAPSHOT`, Gson `2.15.0`,
Guava `33.8.0-jre`, FastUtil `8.5.19`, SnakeYAML `2.7`, JUnit Jupiter `6.1.3`,
Mockito Jupiter `5.24.0`, Lombok `1.18.48`, Caffeine `3.3.1`, OSHI `7.8.0`.
Актуальные зависимости определяют `gradle/libs.versions.toml`, `build.gradle.kts`
и upstream build files; floating SNAPSHOT не является неизменным бинарным pin.
Dependency lockfiles и verification metadata в исходном аудите не обнаружены.
Adapter upstream Lombok 1.18.30 несовместим с JDK25; state124 собирался с 1.18.48
только в scratch. Этот успех не означает изменения upstream build file.

## 4. Целевой сервер и рабочие среды

Действующий сервер: **Nexuz.ru, AMD Ryzen 7 5700X, CPU quota 300%, 6144 МБ
оперативной памяти, 25 ГБ диска, два игрока, Pterodactyl, собственная Java,
запуск через `start.sh`**. Квота эквивалентна трём ядрам по времени CPU, но не гарантирует выделенные ядра.
Проверять версию Java оператора, effective cgroup, swap и filesystem quota.

Стартовый пробный профиль: один compute worker, view 6, tick radius 4, G1,
heap 512–2560 MiB, до трёх видимых процессоров, 2–3 GB свободного дискового резерва.
Это параметры для измерения; весь лимит памяти включает native/direct memory,
thread stacks, page cache и JVM, а диск — миры, Java, плагины, логи, backup и temps.
При давлении тормозить новые запросы, сохраняя возможность завершить зависимости,
save и recovery. Полное ТЗ и критерии нагрузки находятся в требованиях/валидации.

Исторические документы обсуждают расширение диска 15→100 GB и сообщение оператора
«100 GB, занято менее 500 MB». Это неподтверждённые старые сведения и design envelope;
они не заменяют текущий лимит 25 GB. Аналогично Codespaces 16 GB, Android ARM64
с 150 GiB свободного диска и swap 6.1 GiB — среды разработки, а не Nexuz.

## 5. Основные решения и ограничения

Placement scope обеспечивает read-your-writes и nested savepoints, передавая
детерминированный набор full BlockState/BE/physics/entity intents в единый WAL.
Стабильный ключ включает world/dimension/seed, anchor, feature/structure, origin,
rotation и ordinal, выданный под scheduler lock. Conflict winner определяется
стабильной идентичностью, а не порядком прихода worker. Проверки на основании
уже частично изменённого live terrain приводили к order dependence и отклонены.

Cross-chunk dependencies должны завершиться до sealing target. Force-load из
небезопасного контекста запрещён. Save target с `sync(true)` предшествует durable
`ChunkApplied`; entity activation/publication допускается после durable save.
WAL/checkpoint авторитетны; derived indexes и scratch восстанавливаются из них.
Все детали протоколов и реализации приведены в архитектуре, а причины отказа от
предыдущих подходов — в технической истории.

Ёмкость намеренно конечна. В текущем source сохранены по100000
started/completed/applied identities и UUID owners,250000target links,
450000retained events,32MiB identity bytes, world key≤256UTF-8bytes,
≤256target chunks на placement и frame≤64MiB. Старые25 000placements/
64MiB aggregate encoded placement payload относятся к resident-map baseline;
в текущем `ensurePlacementCapacity()` этих двух проверок нет, placement records
ограничены disk shards/index admission. Их историческая policy и доказательства
сохранены в требованиях/истории, а эквивалентность эксплуатационной ёмкости требует
приёмки. Это defensive ceilings, а не масштаб бесконечного мира.
Нельзя освобождать место через TTL/LRU committed IDs или терять replay evidence.

Stage1.2 source audit исходно нашёл per-root64GiB index, whole-shard TreeMap/copies,
спул16GiB, run64MiB/16 384records/fan-in2 и отсутствие глобального admission.
Позднее появились disk/heap gates, streaming/counting paths и index320MiB.
Исторический policy erratum исправил total budget:
`Jmax=min(20%*C,max(0,F+Jc-R-S))`, где `R=max(2GiB,20%*C)`, `S=1.5GiB`, а `Jc`
включает все journal-owned bytes на FileStore, в том числе закрытые миры.
Эта формула требует полного inventory; карта только открытых WAL не доказывает
глобальную квоту. Encoded bytes, object graph, native memory и disk scratch — разные бюджеты.

В старом audit оценки checkpoint203.83MiB, WAL196.42/209.39MiB и scratch~1.06GiB
являются расчётами конкретного baseline, не измерениями. Некоторые выводы
используют одновременно максимальные количества категорий и требуют повторной
проверки как строгие верхние границы; безопаснее сохранять более свободную
оценку checkpoint `64MiB+450000*345+12=222358876 bytes` при прежнем формате.
Эта свободная оценка тоже применима только к старому baseline с aggregate64MiB:
для нынешних disk-backed placements она не является установленной верхней границей.
Изменение формата/лимитов требует нового доказательства. Файловый shard80MiB
не равен heap80MiB; во время decode/encode сосуществуют несколько представлений.

Runtime admission исторически резервировал maintenance1060MiB, heavy shard320MiB,
placement `3*64MiB+64KiB`, spool `3*countedBytes+64KiB`. Некалиброванный вес может
блокировать даже пустой WAL (state125). В экспортированном source есть отдельное
открытие доказанно пустого WAL с16MiB; успешный повтор после изменения не записан.
`pnxterra.journal.heap.testOnlyAllowHeapOnly=true` допустим только в тестовом harness,
в deployment запрещён. Точные значения и пробелы доказательств сверять с исходниками.

## 6. Текущее состояние и разрешение противоречий

Формальные основные стадии1–10, mini-stages1.1–1.5, технические stages1–55,
номера patches и state123/124/125 — независимые шкалы. «Stage1.2 CERTIFIED»
означает принятие аудита/дизайна в оговорённом scope, не runtime capacity.
Старое ограничение контекста «работать только1.3» относится к своей дате;
порядок завершения теперь задаёт сохранённая дорожная карта.

| Утверждение | Согласованная интерпретация |
|---|---|
| Сборка/contract PASS | Только указанные refs, команды, компоненты и исключения |
| Terra spawnEntity отсутствует | Верно для раннего prototype; текущий source содержит staged capture, live save/reload не принят |
| Physics не реализована | Историческое ограничение; production source/patch wiring существует, gameplay не подтверждён |
| Bounds 222/231/235 и44/118/122static | Разные refs/scanners; не складывать и не выбирать максимальное как вечную истину |
| Fantasy12biomes/13structures | Частичный custom overlay; полное ТЗ ≥60биомов/≥150структур остаётся обязательным |
| Верх recovery описывает state124 | Ledger содержит более поздний state125; его failure надо учитывать отдельно |
| В старых доках рабочая ветка integration/R16 | История; текущая документационная операция разрешена только в `codespace-special-engine-x9p9577r6jpf9vwr` |

Последняя полная 420s попытка state123: **FAIL0/5 durable targets**, 45 stranded
GenerationDemand. После worker→Level scheduler handoff state124 загрузил
ConfigPack/13stages, attached generator, создал10terrain chunks (1280land columns),
затем exit143 около16s. Five-target phase не достигнута, отправитель SIGTERM неизвестен.
State125 на CPU2/4GiB завершился до terrain: запрос1111490560bytes при доступных
1041372587, cgroup peak1499881472, OOM0. Это admission refusal, не OOM и не исправление
исторического SIGTERM. Stop выявил передачу milliseconds `nextTick` вместо
`tickCounter`; exported source уже исправлен на `getTick()`, runtime повтор не записан.

Результаты сборок, hashes, tests и сохранённые абсолютные evidence paths сведены
в [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md). Пути старых `/tmp` относятся
к прежним сессиям: наличие ссылки не означает наличие данных в текущем Cloud.
Cross-chunk durable target, WAL/LevelDB ack + fresh-process reload, complete content,
target-host soak и Bedrock gameplay по-прежнему не приняты.

## 7. Самостоятельные изменения PNX Core

Core worklog описывает отдельный track, а не готовность генератора. Реализовывались:

- A*: overflow-safe F-cost comparison и remove/reinsert после decrease-key;
  serialised mutable route finder, завершение через finally при ошибке, запрет
  stale route при смене цели, retry и отдельный thrown-search regression;
- исправления workstation/crop target при горизонтальном расстоянии≤1, чтобы
  не нормализовать нулевой вектор; обычный one-block approach сохранён;
- restore profession до defaults, trade seed/clothing до rebuild offers,
  очистка recipe IDs, нет offers у unemployed/nitwit, корректные tradeExp/tier/maxTier,
  `buyCountB`; `canTrade` имеет приоритет, иначе читается legacy `isTrade`;
- willing pairing в одной деревне≤16blocks, gossip tick/workstation-loss handling;
  потреблять ровно12food points: bread4, carrot/potato/beetroot1 (пример10bread+20carrots
  расходует3bread); food sharing включает potatoes threshold24, исключает non-food,
  farmer wheat→bread3:1 с сохранением остатка; HOME POI освобождается по head/pillow,
  хотя bed хранится foot coordinate;
- bounded AsyncPool: fixed workers, queue256/worker минимум256, AbortPolicy,
  без emergency threads/caller-runs. Scheduled one-shot retry next heartbeat,
  repeating сохраняет period; warning suppression. Direct executor clients
  получают rejection и отвечают за него;
- lifecycle registration/close serialised, cancel callbacks вне lock и не более
  одного раза, natural completion не вызывает onCancel, async callback получает
  scheduled tick; cancelAll очищает deferred bookkeeping; tick rollover обрабатывается
  equality-loop по каждому tick; общий scheduler pool закрывается после Levels;
- ChunkIoTaskTracker учитывает create=true и deduplicated reads, откатывает count
  при rejection, запрещает new work при closing. Scheduler и I/O drain предшествуют
  autosave/provider close; при30s timeout provider оставляется открытым с ошибкой;
- chunk I/O очередь от unbounded перешла к ArrayBlockingQueue64operations/worker,
  минимум64 максимум4096. Serialization helpers при rejection завершают работу на
  своём worker. Worker defaults резервируют CPU для tick/network: async и I/O
  примерно половина processors минимум1, shared compute/pathfinding оставляют1CPU,
  explicit level-thread mode≥2workers. View8→6 (~41% меньше visible square),
  per-player chunk loads32→12; tick radius4, AI/redstone/random ticks сохранены.

Регрессии включают `SimpleFlatAStarRouteFinderTest`, `RouteFindingTaskTest`,
`TradeRecipeBuildUtilsTest`, `EntityVillagerV2RegressionTest`, `WorkExecutorTest`,
`AsyncPoolTest`, `ServerSchedulerBackpressureTest`, `ChunkIoTaskTrackerTest` и
`ChunkIoExecutorConfigurationTest`. В разные даты CI фиксировал1412/1430/1434/1437/1438tests;
pending notes нельзя превращать в PASS следующего commit. Последний food-sharing
worklog оставлял свой CI pending. Runtime Bedrock parity этими suites не установлен.

## 8. Старый PNXRTP plugin — отдельная поставка

Сохранён [PNXRTP/README.txt](PNXRTP/README.txt): версия1.1.0, Java21, PNX API3.0.6,
`load: POSTWORLD`, `ru.leshaxarisha.pnxrtp.PNXRTP`, команды `/rtp`, `/rtpgen`,
permissions `pnxrtp.use/admin`. POM использует machine-local systemPath
`${user.home}/storage/downloads/powernukkitx.jar`, не root Gradle module.

RTP асинхронно индексирует LevelDB VERSION records; индекс — startup snapshot,
новые chunks требуют restart/re-index. Выбирает только indexed chunks и вызывает
`loadChunk(x,z,false)`. Это намерение не создавать новые chunks, а не универсальная
гарантия отсутствия force-load любого API. Generation counters означают attempts/
queue acceptance: API не даёт надёжный per-request completion callback; проверяется
`isChunkGenerating` до/после с консервативным интервалом. Memory slows65%, pauses75%,
stops85%, cgroupv2/v1 с JVM fallback. Текущий target — default world;
`world.<folder>.<setting>` описан как возможность расширения. Для этого plugin
заменяют plugin source/resources и пересобирают plugin, а не серверный JAR.
Поздние исторические версии1.2–1.5 не меняют фактическую metadata этого дерева.

## 9. BDS research — исторический контекст

Исследовался BDS1.26.66.1. Старые сводки сообщали651containers,9214entries,
7625JSON,312restoredMCB,2155schemas,267effectiveentitydefs,148AI/navigation/tradekeys,
33trade documents,121tier containers,556trade groups/offers,66spawn rules,20POI,
0archive extraction errors. Это метрики конкретных output revisions, не generator acceptance.
Effective overlay по относительным путям/max vanilla layer — статическое приближение.
Legacy villager `trade_table`, villager_v2 economy trade/resupply/work/sleep,
wandering trader и zombie villager различались. Изолированный BDS smoke с `testfor`
двух жителей не проверял UI торговли или успешную сделку.

ZIP/ELF checksum, GNU Build ID и runtime Build ID не взаимозаменяемы; чужой
PDB/GUID/Age не доказывает символы данного бинарника. Ghidra pseudocode —
интерпретация machine code, не восстановленный C++ source. Различавшиеся function
counts не объединяются без output provenance. Исторические материалы удалены
2026-12-15 как не относящиеся к генератору; повторно скачивать их для этой задачи не нужно.

## 10. Сборочный контекст и экономия ресурсов

Codespaces audit2026-12-16 (`2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`) обнаружил
устаревший recovery и отсутствие старого `/tmp/PNXRTP-stage15/terra`; roadmap
восстанавливался как provisional A–G, затем заменён текущим десятиэтапным планом.
Исходные пользовательские `.gitignore`, `gradle.properties`, `.devcontainer/`
сохранялись. Gradle9.9.3 запускался Microsoft JDK21.0.13, но toolchain компонентов
нужно отличать от launcher JVM.

Persistent Gradle home `/workspaces/PNXRTP/.gradle-user-home` (~318MiB тогда)
задаётся devcontainer; shell требовал явного GRADLE_USER_HOME. Daemon, VFS watch,
build/config caches и incremental compile включены;3workers, heap3GiB,
metaspace768MiB — профиль development16GB, не deploy. Test JVMs могли иметь2GiB
каждая. `Test.onlyIf` исправлялся от execution-time Project/provider capture к
Boolean при configuration, без изменения skipTests semantics. Archive order
reproducible/timestamps off; copyDependencies side-effectful; git properties могут
меняться вместе с Git. Deprecated `sourceSets.creating` и Gradle10 compatibility
остались отдельным вопросом. Exact measurements/FROM-CACHE evidence — в тестовых доказательствах.

Android Stage1.5 план: последовательные builds, Terra2workers;4workers приводили
к завершению процесса без final result,1worker был медленнее. Исторический TLS EOF
для error_prone_annotations2.21.1 позже сменился HTTP200; Paperweight setupMacheSources
занял4m32s, но snapshot активной compileJava не означал PASS. Vineflower `-Xmx4G`
нельзя накладывать на другой тяжёлый JVM build. Не удалять caches/не запускать clean
между итерациями; offline только при подтверждённых cached artifacts; narrow retries
429/502/503/504 и подтверждённые TLS repositories вместо случайной смены зависимостей.
Планы продолжить зависший build по старому `/tmp` не являются активными процессами Cloud.

## 11. Происхождение консолидации и полнота

Все14 корневых источников ниже прочитаны и распределены: проектный контекст сюда,
функциональные требования в ТЗ, механизмы в архитектуру, техническая эволюция в
историю, команды проверки в validation, результаты и первичные протоколы в evidence.
Старые file inventories — снимки своих refs, их длинные списки не являются
действующим каталогом; текущий каталог воспроизводится `git ls-files`.
Сохранённые ссылки на точный исходный Git commit позволяют открыть первоначальные
протоколы без создания архивной папки. Четыре обязательных документа остаются раздельными.

- [CODEX_CODESPACES_INITIAL_AUDIT.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/CODEX_CODESPACES_INITIAL_AUDIT.md)
- [GRADLE_PERFORMANCE_REPORT.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/GRADLE_PERFORMANCE_REPORT.md)
- [PNXRTP_CODEX_CONTEXT.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNXRTP_CODEX_CONTEXT.md)
- [PNXRTP_PNX_CORE_WORKLOG.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNXRTP_PNX_CORE_WORKLOG.md)
- [PROJECT_DOCUMENT_CATALOG.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOCUMENT_CATALOG.md)
- [PROJECT_DOSSIER_MASTER.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_MASTER.md)
- [PROJECT_DOSSIER_R15.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_R15.txt)
- [PROJECT_DOSSIER_R16.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_R16.txt)
- [PROJECT_EXECUTION_LEDGER_10_STAGES.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_EXECUTION_LEDGER_10_STAGES.md)
- [R16_CONTEXT_REVIEW_2026-12-01.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/R16_CONTEXT_REVIEW_2026-12-01.md)
- [STAGE_1_1_SOURCE_INVENTORY.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/STAGE_1_1_SOURCE_INVENTORY.md)
- [STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md)
- [STAGE_1_5_ACCELERATION_PLAN.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/STAGE_1_5_ACCELERATION_PLAN.md)
- [UPSTREAM_BASELINE.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/UPSTREAM_BASELINE.txt)

Остальные группы источников перечислены в тематических документах. Исходные
CSV/JSON bounds registry (159 UNKNOWN profiles, Origen pin228426bb) остаются
машинными историческими артефактами, а не актуальным каталогом235roots.
`validation/SHA256SUMS.txt` остаётся исполняемым checksum-входом; историческая
версия и её прежние расхождения сохранены в доказательствах.
