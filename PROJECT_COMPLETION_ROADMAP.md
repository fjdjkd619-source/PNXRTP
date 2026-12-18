# Указатель и уточнение текущего статуса — 2026-12-18

Документация консолидирована на исходном дереве `89ccc25272d96ada24a50cfc2eabb16c25f27ea1`.
Текущая разрешённая ветка — `codespace-special-engine-x9p9577r6jpf9vwr`;
историческую `pnx-terra-standalone-integration` не изменять.
[PROJECT_MASTER.md](PROJECT_MASTER.md) содержит карту десяти основных документов;
[GENERATOR_REQUIREMENTS.md](GENERATOR_REQUIREMENTS.md) — полное ТЗ R16;
[GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md) — acceptance gates;
[GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md) — точные результаты.
Технические stage reports перенесены в [архитектуру](GENERATOR_ARCHITECTURE.md)
и [историю](GENERATOR_TECHNICAL_HISTORY.md), полные первичные протоколы доступны
по точным исходным Git-ссылкам. Нижеследующий план и прежние статусы сохранены;
эти уточнения заменяют только более ранние сведения об очередном шаге.

Последний state125 FAIL до terrain из-за heap admission пустого WAL новее state124.
Текущий exported source содержит16MiB empty-open и shutdown `getTick()` correction;
успешного повторного runtime доказательства нет. Первые проверки следующей
разработки: admission/stop на exact final artifacts,5durable targets/420s,
WAL+LevelDB acknowledgment и отдельный process reload/replay. Далее сохраняются
все content/BE/entity/границы/crash/нагрузка/Bedrock gates ниже. Не запускать новый
тест поверх сохранённых миров. Для текущей документационной задачи сборки/сервер
не требуются. Проект **NOT COMPLETE / NOT ACCEPTED**; цель≥60биомов/≥150структур
и Nexuz15ГБ/4096МБ/CPU200%/два игрока остаются обязательными.

---

# PNXRTP — дорожная карта завершения генератора

Обновлено: 2026-12-17. Это план и реестр критериев приёмки, а не журнал ежедневных работ. Подтверждённое состояние checkout и непосредственный следующий шаг находятся в [CODEX_RECOVERY_STATE.md](CODEX_RECOVERY_STATE.md); последовательность событий и ссылки на доказательства — в [PROJECT_EXECUTION_LEDGER.md](PROJECT_EXECUTION_LEDGER.md).

## Цель и границы

Создать работающий генератор Minecraft Bedrock Edition на PowerNukkitX, использующий Terra 6.6.1 и совместимый ConfigPack, с детерминированным безопасным размещением структур через границы чанков, корректными BlockStates, BlockEntities/NBT и содержимым контейнеров, сущностями и физикой, WAL/LevelDB сохранением, восстановлением после перезапуска и достаточным fantasy-контентом. Проектная спецификация требует не менее 60 биомов (30 базовых и 30 редких), не менее 150 структур, региональное разнообразие, сезоны и локальные климат/погоду; эти требования не выполнены нынешним частичным паком из 12 биомов и 13 feature/structure roots. См. [R16 world-generation requirements](GENERATOR_REQUIREMENTS.md).

В корне также существует отдельный исторический плагин `PNXRTP/` (RTP/поиск чанков), самостоятельный PNX Core и исследования поведения PNX. Их нельзя смешивать с PNX-Terra адаптером и приёмкой генератора. BDS research выведен из активного scope 2026-12-15.

## Архитектура и границы ответственности

1. **Terra + ConfigPack** выбирают biome/feature, исполняют TerraScript и формируют координатные чтения, записи и запросы сущностей. Пин ConfigPack: `445848bc9f9f28fab1d760f01f9a552d93944681`; Terra 6.6.1: `016961c19c41c2501737599175937ae40699beb1`.
2. **PNX-Terra Adapter** регистрирует генератор при `STARTUP`, конвертирует биомы, блоки, свойства, чанки и данные BlockEntity по проверенным реестрам. Неизвестные/несовместимые значения должны отклоняться, а чтение отсутствующего чанка не должно вызывать force-load.
3. **Placement scope + bounds guard** открывает root transaction на feature, поддерживает вложенные savepoints и ограничения чтения/записи/сущностей. Только проверенный root может передать намерения планировщику. Неизвестные границы — fail-closed либо доказанный конечный runtime budget; runtime budget не равен статическому доказательству.
4. **Cross-chunk dependency scheduler** связывает source anchor с каждым целевым чанком, дедуплицирует placements, соблюдает порядок/конфликты и не финализирует цель до завершения всех потенциально затрагивающих её источников. Работа генерации должна передаваться владельцу Level scheduler; текущий state123 показывает потерянные GenerationDemand при вызове с generation worker.
5. **PlacementJournal / WAL** — авторитетный источник идемпотентности и восстановления. PXJ1, CRC32C, последовательности, fsync, checkpoint/marker/compaction; disk-backed derived shards и event spool не заменяют WAL. Идентификаторы нельзя TTL/LRU удалять. Лимиты должны отказывать безопасно.
6. **Chunk finalization** применяет детерминированную проекцию блоков/слоёв и intents, затем синхронно сохраняет chunk в LevelDB (`sync(true)`); только после успешной записи добавляет durable `ChunkApplied` в WAL. Physics и entity activation/network visibility должны происходить в согласованной транзакционной последовательности.
7. **BlockEntities и NBT** проходят путь ConfigPack/Sponge или inline → Terra capture → каноническое NBT намерение → журнал → PNX chunk state/LevelDB → повторное открытие процесса. Наличие loader-теста или контролируемого journal fixture не доказывает сквозную генерацию реальной структуры.
8. **Packaging/deployment/runtime** связывает shaded Terra adapter, выбранный default-world generator и ConfigPack под `plugins/PNX-Terra/packs/OVERWORLD`. Загрузка плагина сама по себе не доказывает прикрепление Terra к миру.

## Словарь статусов

`PLANNED` — запланировано; `INSPECTED` — исходники/контракт изучены; `IMPLEMENTED` — код/пачка присутствуют; `BUILT` — названная сборка прошла; `TESTED` — названный тест прошёл; `RUNTIME PARTIAL` — ограниченное наблюдение в живом процессе; `ACCEPTED` — все критерии данного gate с доказательствами. Статусы не наследуются автоматически между уровнями. Ни одна запись ниже не означает финальную игровую приёмку.

## Формальная дорожная карта исполнения (10 этапов)

Эти десять этапов из execution plan — рабочие контрольные группы; это не номера технических Stage 1–55 и не календарный порядок. Их зависимости идут по таблице слева направо.

| № | Содержание / компоненты | Текущий статус | Зависимость и критерий выхода |
|---|---|---|---|
| 1 | Инвентаризация, baseline, WAL policy, стабилизация, регрессии, полная интеграционная сборка (mini 1.1–1.5) | 1.1 CERTIFIED; 1.2 CERTIFIED в пределах source/policy design; 1.3 и 1.4 закрыты по журналу 15 Dec; 1.5 IN PROGRESS | Зафиксировать точные upstream refs/toolchains; выполнить воспроизводимую совместную сборку всех изменённых компонентов и артефактные gates. Не считать старые CI снимки доказательством текущего HEAD. |
| 2 | Совместимость Standalone Core ↔ Terra API | Target-state API и worker→Level-scheduler handoff реализованы; root focused regressions прошли 3/3. На pinned Core с patch51 и отдельно последовательной цепью patch51–53 прошли полные 1,442 Gradle tests; Core shadowJar и ZIP integrity PASS. Полный Stages1–55 apply workflow завершился на точных clean scratch refs; full-chain PNX tests сейчас выполняются. Интеграционный runtime не проверен. | Точные API, lifecycle, chunk state и scheduler contracts; повторная обработка/отмена/ошибка без потерянных demand; полный Core/Terra/Adapter gate. |
| 3 | Adapter bootstrap, registries, conversions, async/cross-chunk contracts | Части IMPLEMENTED и контрактно TESTED; полный точный-ref интеграционный аудит не закрыт | Все block/property/item/biome/entity/BE mapping по реестрам; отсутствие force-load; adapter build/tests против выбранного Core/Terra. |
| 4 | Terra lifecycle и назначение `terra` default world | Частичный runtime: Terra/ConfigPack boot и attachment наблюдались в state120/121/123 | Startup plugin и ConfigPack путь подтверждены; runtime smoke создаёт мир выбранным генератором и повторяемо генерирует чанки. |
| 5 | ConfigPack migration, биомы, terrain, structures, bounds | Частичный content; static audit historical pass, runtime acceptance BLOCKED | Исправный мигрированный pinned pack; ≥60 биомов/≥150 структур по спецификации; для каждого включённого root доказанные bounds/бюджеты, block mapping и seed sampling. |
| 6 | Cross-chunk placement, WAL durability/recovery, determinism, failure/cancel | Handoff implementation and focused root test exist; state123 runtime remains FAIL and no post-fix smoke exists. | Run exact patch chain and Core suites; then prove durable target save + WAL ack; a new process reads LevelDB/WAL and replays without duplicates; run fault/crash/retry gates. |
| 7 | Unit, API/contract, integration, stress и CI | Часть тестов PASS на обозначенных snapshot; текущая полная post-fix проверка отсутствует | Повторить Core/Adapter/Terra suites на итоговых исходниках; единый acceptance runner без скрытых пропусков; stress/capacity/fault evidence. |
| 8 | Toolchain, pinned source, чистая сборка, JAR/package/release candidate | Раздельные сборки прошли на нескольких исторических кандидатах; current final chain NOT CERTIFIED | Зафиксировать согласованные refs/JDK/Gradle; чистое воспроизводимое применение patch chain, сборки и SHA256 артефактов. |
| 9 | Серверная среда, layout, конфиги, запас, мониторинг/readiness | Частично описано и проверено deployment tooling; production readiness NOT TESTED | Дисковый/WAL бюджет, каталог плагина/паков, backup/readiness checks и безопасный отдельный мир. |
| 10 | Реальный PNX startup, мир, gameplay, save/reload/crash recovery/soak | NOT ACCEPTED | Фактический Bedrock gameplay: биомы/структуры/BE/loot/entities, границы чанков, перезапуск, replay/crash matrix, долгий прогон и профиль памяти. Только пользовательская приёмка может закрыть gameplay. |

## Технические стадии кандидата (по назначению, не по дате)

Стадии не заменяют десятиэтапный план. В каждой строке различай исходный код, тестовый контракт и runtime доказательство. Подробные изменения и исторические вариации описаны в документах candidate overlay, которые пока сохраняются как технические записи.

| Стадии | Назначение и текущая оценка |
|---|---|
| 1–2 | Terra root/nested placement scope; PNX transaction receiver. Прототип и дальнейшие overlay имеются. Ранний prototype не доказывал cross-chunk durability. |
| 3–6 | Ранние journal/worker/adapter прототипы; их обязанности позже объединены в Stage 7–11. Архивные snapshots не накладывать повторно. |
| 7–11 | PNX async pipeline, adapter core, transaction coordinator/finalization, LevelDB durable write `sync(true)`. Кандидат реализован; точный финальный end-to-end gate зависит от runtime. |
| 12–15 | Footprints, deterministic placement/bounds, Origen guard and strict mapping. Stage 13 audit оставил 159 scripts UNKNOWN; Stage 14 bounded only waterfall/dripstone/mangrove; позже R15/R16 inventory другая и не эквивалентна. Результаты snapshots не объединять. |
| 16–20 | PlacementJournal/WAL, per-target dependency scheduler, finalization/recovery and stress. Unit/contracts exist; state123 proves a live scheduler handoff defect remains. |
| 21–26 | State bridge, BlockEntity intents, water/physics/diagnostics/finalization, deterministic ordinal. Контракты частично PASS; production callbacks/runtime не закрыты. |
| 27–34 | Entity intent format/WAL v4, physics dispatch contract, aliases, stage guard, bounds manifest, shutdown sequencing, exact-ref build and release fail-closed gates. Source/tests exist; API wiring/runtime/build incomplete. |
| 35–36 | PNX entity rollback/deferred lifecycle: construct without Level registration, stage in chunk before save, activate/publish only after durable save. Contract checks pass historically; Terra spawn capture still fails closed and full upstream build/runtime open. |
| 37–42 | WAL recovery corruption semantics, bounded frame read, indexed idempotency, stats, close/poison safety. Core tests pass historical snapshots; exact full integration/runtime still open. |
| 43–44 | Versioned SHA-256 checkpoint + crash-safe compaction/retention. Source includes codec/marker; history has differing test status by snapshot. Current branch's Stage51 disk work advances this area. |
| 45–47 | PNX physics executor; two-layer/water handling; transactional Terra entity capture/finalization. Source/patches and static/contracts exist; runtime and some production callbacks remain unverified. |
| 48 | Bounds and block-state inventory. Historical snapshots variously report 231/235 roots and 44/118 static, 187/117 runtime profiles. These counts refer to different ConfigPack revisions/scanners; use exact artifact refs per report. Current code must be regenerated/verified, not inferred from old count. |
| 49 | Fantasy content overlay: 13 feature roots / 13 structure scripts / 12 biomes in manifest snapshot. Partial content, far below ≥60/≥150 requirements; representative runtime placement absent. |
| 50 | Unified static/source/contract acceptance harness. Historical static PASS only; post-change integrated monolithic gate wasn’t rerun after final harness repairs; runtime fails separately. |
| 51 (candidate) | WAL disk-backed index/event history and streaming checkpoint/compaction. A–H: streaming checkpoint write/read, no-copy publication, two-pass replay, CRC32C spool and external compaction/event history. J–N: disk-backed placement records, target membership, entity owners, anchor indexes and applied-chunk digest/sequences. O removes `placementSequences`; P safely cleans only abandoned `*.idx*.tmp`; Q bounded external merge (fan-in 2, count/byte-limited runs). Historical regression/patch-chain/full build passes exist on named R16 commits; authoritative state and compatibility snapshot paths still have finite limits and full fault/recovery/runtime acceptance remains open. |
| 51 (Core patch name) | `patches/51-core-generation-target-state-api.patch` is a distinct PNX Core API patch, not candidate journal Stage 51. Its diff was reconstructed and applied to an isolated clean copy of pinned Core `9436675`; apply checks pass and full `./gradlew test` passed 1,442 tests. The consecutive patch51–53 test suite also passed; shadowJar is running. Runtime remains open. |
| 52 | `52-core-async-generation-task-api.patch`: adds `GenerateStage.applyAsync()` and `Generator.runGenerationTaskAsync()` CompletableFuture stage chaining while preserving synchronous wrapper. Patch exists; exact current chain/build and async lifecycle acceptance are not established. |
| 53 | `53-core-nonblocking-async-generation.patch`: lets `ChunkGenerationManager` suspend asynchronous stage tasks, release `inFlight` capacity while waiting, and finish/reconcile the request when its future completes so dependencies can dispatch. Source patch exists; live state123 shows a related worker-origin demand handoff is still defective. |
| 54 | Sponge BlockEntity payload capture and conversion path. Focused loader conversion and four Mob Room schematic payload audit passed on a historical state; source-to-live-save/reload is open. |
| 55 | Terra root/nested placement guard wiring. Four focused guard cases and builds passed historically; state120+ runtime still failed at durable cross-chunk targets, so patch success did not close runtime. |

## Current priority order

1. Repair the malformed patch 51 against the precise Standalone Core base while preserving current candidate and external checkout. Exclude temporary diagnostic instrumentation. Add a deterministic regression for worker → Level scheduler handoff with duplicate scheduling and scheduling failure.
2. Apply/check the complete patch chain on isolated exact pinned checkouts; build Core, Terra and Adapter sequentially with declared JDK/Gradle. Do not treat contract stubs as upstream builds.
3. Run a fresh preserved runtime smoke with unchanged 420-second / five durable-target criteria. Require cross-chunk target LevelDB write and WAL `ChunkApplied`, then launch a new process against the same preserved world and verify load/replay/idempotency.
4. Complete deterministic real Terra feature fixture through blocks + Sponge/inline NBT + non-empty inventory/loot + WAL + LevelDB + fresh process. Include cross-chunk Mob Room, spawner, sign, chest, rollback and nested placement.
5. Sample actual biome/terrain/structure behavior across seeds and regions; verify bounds, rotations, collision, water layers, lighting and physics on loaded chunks. Expand content to the requirements and measure rarity/distribution rather than infer from YAML.
6. Run failure injection, WAL/storage admission and long soak at target memory/disk conditions; complete clean packaging and checksums.
7. Hand a concrete Bedrock test plan to a human with client access; record actual gameplay results. Do not self-certify gameplay.

## Acceptance criteria

Project acceptance requires all of the following with preserved artifact/hash/log/world evidence and exact revision/toolchain identity:

- Clean reproducible build of pinned Core, Terra 6.6.1, Adapter and packaged ConfigPack; no unresolved API or resource mapping fallback.
- ConfigPack loads in PNX and is the generator selected for a new world. At least the required world-content catalogue exists and is reachable in measured multi-seed sampling.
- Cross-chunk structures produce deterministic, conflict-safe writes; no unloaded chunk force-load or partial placement escape; all source dependencies are durably acknowledged before target sealing.
- BlockStates/properties and both layers survive; BlockEntities retain type, coordinates, canonical NBT, sign/spawner state, chest inventory/loot semantics; entity UUID/idempotency/rollback and physics semantics are defined.
- WAL and LevelDB agree after normal save, process restart, interrupted write, torn tail, checkpoint/compaction, and injected failures; replay is idempotent and evidence is retained.
- Runtime sampling, load/stability and memory/disk acceptance pass at declared target limits.
- Bedrock gameplay manually verifies appearance, interaction, save/reload, and absence of generation corruption.

No current evidence meets all acceptance criteria. Generator status: **NOT COMPLETE / NOT ACCEPTED**.

## Evidence and retained source documents (historical retention decision)

> Следующий абзац описывает прежнее решение о сохранении файлов до консолидации
> 2026-12-18. Теперь115исходных документов заменены6тематическими документами,
> а полные протоколы закреплены точными Git-ссылками. Машинные манифесты, код,
> scripts/tests/patches, ConfigPack, реестры и миры сохранены. Существование прежних
> внешних `/tmp` путей в новом Cloud не утверждается.

The old stage reports, dossers, validation outputs, scripts, patch files and runtime artifacts are retained. The Ledger summarizes their dated unique findings and links to primary evidence. Exact technical inventories, full per-test logs, archived source snapshots and hash manifests remain in place because copying their entire text into a daily ledger would duplicate and detach the underlying evidence. No technical evidence is designated disposable by this roadmap.

## Актуальная оценка стадий после state124 (заменяет более ранние статусы выше)

- **Stages 1–55 / pinned integration:** chain application PASS на чистых exact-ref scratch checkouts. Core full suite PASS 1,442/1,442 и runnable shadowJar PASS; Terra target Bukkit-common/addon tests + shadowJar PASS; Adapter assemble/shadowJar + compileTestJava PASS и 12/12 main-based contracts PASS. Эти component gates не заменяют runtime.
- **Stage50:** полный static/source/Java regression/contract runner PASS на Terra ConfigPack pin 445848b. Текущий inventory: 235 roots, 122 static + 113 runtime-bounded profiles, 300 scripts. Оценка не обещает реального размещения каждого root и не закрывает неполный content pack.
- **Stages 2–4:** worker-to-Level-scheduler fix реализован и root focused tests PASS 3/3. В state124 live smoke PNX загрузил addons и ConfigPack, прикрепил terra к overworld и начал terrain chunks, затем завершился с exit 143 примерно через 16 секунд. Feature-stage completion и durable target отсутствуют; причина process exit не установлена. Runtime gate BLOCKED/FAIL, исправление handoff не считается доказанным.
- **Stages 5, 9:** 12 fantasy biomes и 13 feature/structure roots остаются частичным паком против требований ≥60 biomes/≥150 structures; actual structure placement, biome distribution по нескольким регионам/seeds и 4 GiB server memory acceptance не подтверждены.
- **Stages 6, 10:** state123 остаётся действительным FAIL 0/5 durable cross-chunk targets за 420 секунд. State124 post-handoff smoke остановился раньше и не проходил этот критерий. LevelDB + WAL target acknowledgement, new-process reload/replay и Bedrock gameplay по-прежнему NOT ACCEPTED.

## Непосредственный порядок работы

1. Read-only диагностика state124 раннего exit 143 в сохранённых server.log, runner-status и preserved world; установи источник сигнала и почему процесс завершился после terrain generation.
2. После удаления двух проверенных trailing spaces из patch51 root `git diff --check` прошёл до commit `8546618d`; осталось подтвердить application patch51 на новом чистом точном Core pin, не меняя внешний dirty Core checkout.
3. После объяснения раннего exit провести новый сохранённый smoke в уникальной директории на том же seed и исходном критерии 420s/5 targets. Затем выполнить restart на той же копии мира и подтвердить LevelDB/WAL reload/replay.
4. Продолжить BE/NBT/container/loot/entity и cross-chunk fixture end-to-end, multi-region biome/structure sampling, fault/soak и целевое memory/disk измерение.
5. Передать конкретный Bedrock gameplay acceptance plan человеку с клиентом. Не объявлять проект принятым до реального gameplay, save/reload и stability доказательств.

Генератор остаётся **NOT COMPLETE / NOT ACCEPTED**: статические и компонентные gates прошли, а последняя live попытка завершилась до проверки feature placement и durable cross-chunk save.

## Актуальная оценка стадий после state124 (заменяет более ранние статусы выше)

- **Stages 1–55 / pinned integration:** chain application PASS на чистых exact-ref scratch checkouts. Core full suite PASS 1,442/1,442 и runnable shadowJar PASS; Terra target Bukkit-common/addon tests + shadowJar PASS; Adapter assemble/shadowJar + compileTestJava PASS и 12/12 main-based contracts PASS. Эти component gates не заменяют runtime.
- **Stage50:** полный static/source/Java regression/contract runner PASS после передачи pinned Core classpath; content/bounds inventory: 235 roots, 122 static + 113 runtime-bounded profiles, 300 scripts. Это не доказывает физическое размещение каждого root и не закрывает неполный content pack.
- **Stages 2–4:** worker-to-Level-scheduler fix реализован и root focused tests PASS 3/3. State124 live smoke загрузил addons и ConfigPack, прикрепил terra к overworld и начал terrain chunks, затем завершился с exit 143 примерно через 16 секунд. Feature-stage completion и durable target отсутствуют; причина process exit не установлена. Runtime gate BLOCKED/FAIL, handoff исправление в runtime не подтверждено.
- **Stages 5, 9:** 12 fantasy biomes и 13 feature/structure roots остаются частичным паком против требований ≥60 biomes/≥150 structures; actual structure placement, biome distribution по нескольким регионам/seeds и 4 GiB server memory acceptance не подтверждены.
- **Stages 6, 10:** state123 остаётся действительным FAIL 0/5 durable cross-chunk targets за 420 секунд. State124 post-handoff smoke остановился раньше и не проходил этот критерий. LevelDB + WAL target acknowledgement, new-process reload/replay и Bedrock gameplay по-прежнему NOT ACCEPTED.

## Непосредственный порядок работы

1. Read-only диагностика state124 раннего exit 143 в сохранённых server.log, runner-status и preserved world; установи источник сигнала и почему процесс завершился после terrain generation.
2. После удаления двух проверенных trailing spaces из patch51 root `git diff --check` прошёл до commit `8546618d`; осталось подтвердить application patch51 на новом чистом точном Core pin, не меняя внешний dirty Core checkout.
3. После объяснения раннего exit провести новый сохранённый smoke в уникальной директории на том же seed и исходном критерии 420s/5 targets. Затем выполнить restart на той же копии мира и подтвердить LevelDB/WAL reload/replay.
4. Продолжить BE/NBT/container/loot/entity и cross-chunk fixture end-to-end, multi-region biome/structure sampling, fault/soak и целевое memory/disk измерение.
5. Передать конкретный Bedrock gameplay acceptance plan человеку с клиентом. Не объявлять проект принятым до реального gameplay, save/reload и stability доказательств.

Генератор остаётся **NOT COMPLETE / NOT ACCEPTED**: статические и компонентные gates прошли, а последняя live попытка завершилась до проверки feature placement и durable cross-chunk save.
