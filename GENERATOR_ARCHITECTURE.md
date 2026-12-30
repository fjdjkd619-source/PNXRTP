# Архитектура генератора PNXRTP

## Назначение и границы достоверности

Генератор соединяет PowerNukkitX Core, Terra 6.6.1, PNX-Terra Adapter и мигрированный Fantasy ConfigPack. Он должен создавать детерминированный Bedrock-мир, сохраняя структуры, пересекающие чанки, через журнал размещений и подтверждаемую финализацию. Техническое задание находится в [GENERATOR_REQUIREMENTS.md](GENERATOR_REQUIREMENTS.md), контекст и версии — в [PROJECT_MASTER.md](PROJECT_MASTER.md), причины изменений — в [GENERATOR_TECHNICAL_HISTORY.md](GENERATOR_TECHNICAL_HISTORY.md), методология и доказательства — в [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md) и [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md).

**Статус: NOT COMPLETE / NOT ACCEPTED; release BLOCKED.** Наличие механизма в исходниках, успешная компиляция, контрактная проверка, интеграционный прогон и приёмка на игровом сервере имеют разный смысл. В этом документе «реализован» означает подтверждённый исходниками механизм, а не доказанную работу всего генератора. Последний полный 420-секундный smoke state123 завершился 0/5 durable targets; state124 остановился с exit143 до проверки targets; более поздний state125 остановился при резервировании памяти до terrain. Успешных сквозных save/reload/replay и Bedrock gameplay доказательств нет.

Снимок консолидации: `fjdjkd619-source/PNXRTP@89ccc25272d96ada24a50cfc2eabb16c25f27ea1`. Действующее состояние разработки уточняют [CODEX_RECOVERY_STATE.md](CODEX_RECOVERY_STATE.md), [PROJECT_EXECUTION_LEDGER.md](PROJECT_EXECUTION_LEDGER.md) и [PROJECT_COMPLETION_ROADMAP.md](PROJECT_COMPLETION_ROADMAP.md). В исходном recovery checkpoint state124 отстаёт от поздних записей ledger state125; это различие сохраняется явно, а не превращается в фиктивный успешный прогон.

## Компоненты и закреплённые источники

| Компонент | Действующая роль и ревизия |
|---|---|
| PowerNukkitX Core | Bedrock registry, чанки/LevelDB, асинхронные стадии, Level scheduler, жизненный цикл мира, сущности и сеть. Standalone integration base `94366754702c88cdeea4a2f6316a6785c1099251`. |
| Terra | Terrain sampler, biome provider, feature stages, TerraScript, Sponge schematic loader и root/nested placement API; 6.6.1-BETA, `016961c19c41c2501737599175937ae40699beb1`. |
| PNX-Terra Adapter | Делегаты Terra↔PNX, guarded placements, scheduler, WAL, проекции, intents, финализация и lifecycle; upstream 1.0.0, `74318b4a1eae95322550f12d5eb8a76d92a93731` плюс проектный overlay. |
| ConfigPack | `PolyhedralDev/TerraOverworldConfig@445848bc9f9f28fab1d760f01f9a552d93944681`, миграция под Terra 6.6.1, additive Fantasy overlay manifest `0.9.21`. |
| Историческая база | PNX 3.0.6 `c57499365737654eca32df008751ef6bca5af142`, successor `ff86b15d18e3699459c7913eb1ebec16521b7ad0`, Origen 2.2.0 `228426bb192a8d6029952aae1a77008dea5f3cda`. Эти refs объясняют старые отчёты и не заменяют active standalone base. |

Исторический Terra `05ddc8b8a66e17412670647cce78ef837b091256` относится к 7.0.0, а не к целевой 6.6.1; успешная сборка этой ревизии не подтверждает целевой adapter. Java source compatibility 21 сохраняется там, где она задана; Terra собирается JDK21. Standalone Core artifact state124 имеет class major69 и требует Java25. Проверять фактический toolchain каждого checkout и `start.sh`, а не выводить runtime из языка исходников. Adapter compile against Core Java25 требует подходящего JDK; scratch-обход Lombok описан ниже.

В каталоге [PNX-Terra-stages1-36-unified-candidate](PNX-Terra-stages1-36-unified-candidate) находятся проектные `source/`, `tests/`, `patches/`, `tools/`, `validation/`, `content-pack/` и `deployment/`. Это дерево overlay и цепочка интеграции, а не самостоятельный Gradle-проект трёх upstream компонентов. Корень репозитория содержит PNX Core; имя candidate-каталога историческое и не ограничивает текущие стадии числом36.

## Поток генерации и владельцы выполнения

1. `TerraPlugin`/`PNXPlatform` загружают addons и пакеты из plugin data folder, регистрируют `terra` до создания overworld. `TerraGenerator` выбирает ConfigPack и создаёт world-scoped runtime.
2. PNX запрашивает требуемое состояние чанка. Terrain создаётся через `PNXProtoChunk` и Terra samplers; feature population исполняется через `PNXServerWorld` с активной anchor session.
3. Terra выбирает feature/structure/origin/rotation. Root guard допускает только известный профиль; nested placements становятся savepoints одного root. Данные собираются в stage-local `BlockManager`, detached BlockEntities, entity captures и physics intents.
4. Root commit сериализует полную запись в WAL и выполняет force до публикации. Только anchor-local block writes попадают в текущий stage manager; соседние чанки не загружаются и не изменяются генерационным worker.
5. Target ждёт durable completion каждого source anchor, чей максимально возможный footprint пересекает target. После barrier вычисляется детерминированная проекция всех записей, относящихся к target.
6. Finalizer применяет проекцию к уже загруженному target, подготавливает intents, ждёт PNX `COMPLETE`, делает durable LevelDB save, активирует staged объекты/обновления и лишь затем записывает WAL `ChunkApplied` с digest.
7. Повторная загрузка строит состояние из checkpoint и WAL, восстанавливает derived indexes и проверяет idempotency; незавершённые anchors и неподтверждённые targets требуют повторного завершения.

`ChunkGenerationManager` в Core владеет очередями, demand target upgrades и зависимостями стадий. Патчи `51-core-generation-target-state-api.patch`, `52-core-async-generation-task-api.patch`, `53-core-nonblocking-async-generation.patch` добавляют target-state demands, `GenerateStage.applyAsync()`/`Generator.runGenerationTaskAsync()` и освобождение `inFlight`, пока async stage ждёт dependencies. Синхронная обёртка сохранена. Нельзя удерживать весь compute pool заблокированными ожиданием соседей.

Worker-origin `driveDemand()` передаёт работу Level scheduler через `driveScheduled` deduplication. Callback сохраняет current target, вызывает `retainDriven()` и повторную оценку center, закрывая обнаруженную потерю reevaluation. Cancellation, закрытие Level и ошибка scheduler завершают future exceptionally. Диагностика показывает driven chunks, pending/inFlight, request state и ожидающий handoff. Focused root test state124: 3/3 PASS; успешная live durable финализация после fix не доказана.

PNX имеет режим общего main loop и режим отдельных Level threads (`level-settings.levelThread`). World/chunk/entity мутации должны выполняться у владельца Level, а не произвольным async worker; `PnxLevelExecutor` использует scheduler Level. `isPrimaryThread()` сам по себе не является универсальным доказательством владения всеми мирами. Бюджет default tick20TPS/50ms настраивается; авторитетен `Server#getNanosPerTick()`.

## Межчанковые зависимости и повтор запросов

[CrossChunkDependencyScheduler.java](PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.java) управляет anchor sessions, tickets, target barriers, reverse index `barriersByAnchor` и общими `requestedAnchors`/`submittingAnchors`. Сам scheduler не загружает и не генерирует чанки: это обязанность проверенного requester PNX.

Для target `[16x,16x+15] × [16z,16z+15]` и reach `rx, rz` множество source anchors строится консервативно:

```text
minAnchorX = ceil((16*x - rx - 15) / 16)
maxAnchorX = floor((16*x + 15 + rx) / 16)
minAnchorZ = ceil((16*z - rz - 15) / 16)
maxAnchorZ = floor((16*z + 15 + rz) / 16)
```

Расчёт использует long и floor/ceil division, поэтому отрицательные координаты корректны. Reach ограничен4096 блоками, число expected anchors —8192 до выделения множества. Исторический reach32 давал до25 anchors; актуальный runtime-bounded radius256 даёт1089 для симметричного footprint и требует отдельного измерения ресурсов. Read halo профиля и реальная зарегистрированная оболочка должны учитываться по актуальному каталогу; старое число25 не является текущей универсальной нагрузкой.

**Неразрешённое расхождение source:** `OrigenBoundsCatalog.maxHorizontalReach()` исключает profiles с evidence `RUNTIME_BOUNDED_FALLBACK`, объясняя это комментарием об их отклонении adapter. Однако `PNXServerWorld.beginPlacement()` отклоняет только объект `boundedFallbackProfile()` — неизвестный zero-budget sentinel; известные runtime-bounded entries каталога проходят этот тест. Поэтому нельзя объявлять соответствие вычисленного dependency horizon всем admitted writes доказанным. Нужна отдельная сверка/регрессия soundness barrier и фактического набора enabled roots; при консолидации логика не менялась.

Anchor session открывается до регистрации target dependencies, иначе target запрашивает повторную генерацию собственного активного anchor. Принятый PNX request не переотправляется, пока `Level.isChunkGenerating()` показывает его в очереди. Отказанные запросы повторяются; если принятый request исчез без durable anchor-complete, отметка снимается и запрос можно повторить. Retry выполняется daemon executor раз в250ms, не блокируя compute worker; overlapping barriers разделяют один запрос. Completion обновляет только зависимые barriers через reverse index. Dependency-prefetch target можно зарегистрировать без рекурсивного запроса dependencies, затем активировать при реальном спросе.

Ticket удерживает root до commit/abort; anchor completion публикуется после закрытия root placements и durable маркера. Повтор старта незавершённого anchor допустим, завершённого — отклоняется. Scheduler shutdown прекращает новые submissions, отменяет retries и ждёт quiescence с ограничением45s. Runtime владеет pending/active finalizations и persistence отдельно, с60s close budget; graceful close должен дать сохранениям закончиться до закрытия provider/WAL.

## Транзакции размещения и детерминированность

[PNXServerWorld.java](PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java) требует guarded root для мутаций. Scope thread-confined, закрывается LIFO; повторное открытие root при active root запрещено. Nested scope использует общий guard/root origin, отдельный staged buffer и объединяется в parent при успешном commit. Ошибка частичного merge отравляет общий root guard, чтобы parent не смог опубликовать неполную запись. `close()` незавершённого scope вызывает abort. При ошибке setup/commit освобождаются ticket и ThreadLocal guard, cleanup failures сохраняются suppressed.

`PlacementKey` включает worldKey, world seed, anchor chunk, feature/structure IDs, originXYZ, quarter-turn rotation и `placementOrdinal`. Stable ID — SHA-256 UTF-8 канонической последовательности с разделителем U+001F. Разделитель запрещён в свободных полях, rotation0..3, ordinal≥0. Уникальный ordinal выдаётся под scheduler lock; переполнение явно отклоняется. При replay незавершённой session счётчик начинается с0, поэтому Terra обязана повторять root calls в том же порядке. Параллельная недетерминированная перестановка feature calls не исправляется этим идентификатором.

`PlacementRecord` содержит канонические block writes обеих layers, BlockEntity intents, physics intents и entity spawn intents, привязанные к target chunks. Проекция выбирает стабильного победителя по placement key, а не по порядку прихода worker; digest охватывает содержимое target. Старый priority/conflict enum из Stage3 не является текущим контрактом. `REPLACEABLE_ONLY` отложен до появления стабильного pre-placement terrain snapshot и подтверждённого источника политики Terra.

WAL-first commit не равен немедленной публикации соседних блоков. Legacy construction без journal допускает только anchor-local blocks, а BE/physics/entities и cross-chunk отвергает. Пустой placement aborts ticket без фиктивной WAL записи. Отказы bounds/state/codec/journal не должны превращаться в частичный root commit.

Незагруженные чанки нельзя force-load с generation worker. `getChunkAt()` использует `getChunkIfLoaded`, поскольку даже `Level.getChunk(..., create=false)` в проверенном PNX вызывает `forceLoadChunk`. В актуальном source read-only terrain scans и bounded unavailable reads могут вернуть AIR вместо отсутствующего соседнего terrain, с диагностикой; внутри placement read envelope и бюджет продолжают проверяться. Это текущая консервативная обработка неизвестного terrain, которая способна изменить выбор boundary features и ещё требует проверки детерминированности независимо от порядка загрузки. Она не разрешает запись в незагруженный соседний чанк.

## WAL, контрольные точки, компактация и восстановление

Авторитетные файлы — WAL, опубликованный checkpoint и recovery marker. `.scratch` event history и `.indexes` являются derived данными и перестраиваются только после получения эксклюзивного process lock. World key включает имя Level, seed и dimension; filename WAL — SHA-256 этого ключа плюс `.pnxterra.wal`. Один world runtime разделяется его population workers; другой process не может открыть тот же WAL.

WAL frame: magic `PXJ1`, 4-byte payload length, versioned payload, CRC32C(payload). Writer v4 сохраняет чтение v1–v3. События: placement, anchor-started, anchor-completed, chunk-applied. Максимум payload64MiB проверяется во время encoding, до неограниченного роста буфера; append не создаёт второй полный frame buffer. Запись выполняется под journal lock, `channel.force(true)` предшествует успешному возврату и изменению публичного состояния. Повтор того же ID с тем же payload возвращает прежнюю sequence; иной payload под тем же ID — collision и IOException.

Recovery различает доказанный torn tail и полную повреждённую запись. Можно обрезать только совпавший partial magic/header либо valid header, объявляющий frame за EOF. Полный frame с неправильными magic/length/CRC/payload/sequence, неподходящий trailing garbage и gap дают IOException без изменения исходного WAL. Перед truncation точный suffix сохраняется в sibling `.torn-<offset>` через CREATE_NEW; при совпадении имени добавляется numeric suffix, прежние evidence не перезаписываются. Один bounded payload buffer и отдельные4 CRC bytes ограничивают transient allocation. После append failure с неудачным rollback/truncation journal становится poisoned; дальнейшие записи запрещены.

`JournalCheckpoint` использует versioned `PXCP`, deterministic event codec, strict UTF-8, SHA-256 и limits payload/count. Snapshot захватывает единый committed prefix и sequence watermark под lock. Публикация: same-directory temp, force contents, atomic replace, parent-directory fsync; неподдерживаемое atomic move — fail-closed. Stage43 не вращал WAL; современная Stage44 compaction использует checksum marker и порядок:

```text
canonical retained events → checkpoint force/atomic publish → marker force/publish
→ WAL truncate/force → marker remove/directory force
```

Recovery завершает interrupted rotation только после проверки checkpoint/marker, replay пропускает покрытый prefix и отвергает конфликтующие identities/gaps. Исправление R16 сначала сокращает canonical event snapshot, затем checkpoint; прежний порядок записывал нескомпактированную историю. Авторитетные placement identities, anchor idempotency, applied digests и entity UUID ownership нельзя удалять по TTL/LRU.

Stage51 journal развил этот механизм последовательно:

- A–C: incremental checkpoint encoding в payload temp, копирование через64KiB buffer с прежним SHA format, streaming bounded read и no-copy publication без второй event-list копии. Temp payload/publication удаляются после completion и pre-publication failure.
- D: `readEach` сначала полностью валидирует checkpoint без удержания событий, затем replay через тот же open descriptor и повторную digest-проверку. Ошибка не выпускает частично построенный journal.
- E–H: length-bounded/CRC32C disk spool, external sort runs, latest event по logical identity, затем строго возрастающий sequence; checkpoint получает compaction stream. Resident `List<JournalEvent>` заменён rebuildable disk history. Чтение spool не запрещает последующий append; stale scratch убирается под process lock. Spool — scratch, не отдельный источник durability.
- J–N: derived disk shards для placement records/sequences, target membership, entity ownership, started/completed anchors и applied chunk digests/sequences. O убирает resident `placementSequences`; P удаляет лишь abandoned index-temp; Q ограничивает external merge fan-in2 и runs по count/bytes.

Публичные `events()` и `checkpointSnapshot()` сохраняют совместимость и могут материализовать полный snapshot по явному запросу. Это не bounded-memory API для бесконечной истории. Текущий single-file checkpoint не доказывает реализацию целевого paged/multi-file checkpoint design из требований Stage51. Полная crash-point matrix, долгий мир и capacity/runtime certification остаются открытыми.

### Текущие пределы и admission

| Ограничитель исходников | Значение и смысл |
|---|---|
| WAL frame |64MiB; checkpoint file ограничен12+256MiB+32 bytes. |
| Authoritative counts |100000 started/completed anchors,100000 applied chunks,100000 entity UUID owners,250000 target-index entries; history compacts при450000 events. |
| Identity |world key≤256 UTF-8 bytes, aggregate anchor/applied identity≤32MiB; placement target fan-out≤256 chunks. |
| Derived shard index |key≤4096 bytes, value≤64MiB,≤4096 entries/shard,≤80MiB/shard,≤320MiB total. Исторический64GiB total больше не действует. |
| Event spool |≤5000000 records,≤16GiB internal scratch ceiling; это не разрешение занять16GiB на сервере15GB. Более строгий global disk admission применяется раньше. |
| Maintenance |JVM-local fair semaphore сериализует disk-heavy recovery/compaction/publication до per-journal lock; maintenance disk reservation1536MiB, heap envelope1060MiB. |
| Empty open |В экспортированном source пустой WAL без checkpoint/marker использует16MiB heap reservation; process lock, disk reservation и повторная проверка отсутствия recovery input сохранены. Для непустого журнала сохраняется полный budget. Повторный runtime после state125 failure не зафиксирован. |

| Disk reserve lifecycle | Maintenance envelope `S=1.5 GiB` освобождается при завершении maintenance, включая ошибки. Retained write leases привязаны к нормализованным WAL/checkpoint/marker или scratch/index paths; verified cleanup/reconciliation снимает только совпадающие scopes. Ранее полный maintenance lease удерживался после failed open/checkpoint/compaction и накапливался между ошибочными открытиями; это объясняет тестовое требование около `2 GiB + 1.5 GiB × число неудачных операций`, включая «около 5 GiB» после одного сбоя сверх текущего envelope. Это lifecycle defect, не дополнительный safety reserve. |
| Checkpoint admission | Перед публикацией оцениваются точные payload bytes из disk spool, final encoded file size и суммарный пик payload + final temporary. Текущая 256 MiB граница остаётся format guard, а не обязательный reserve пустого snapshot. Target FileStore calibration остаётся открытой. |
| Disk reserve |Не менее max(2GiB,20% FileStore capacity), плюс maintenance headroom1536MiB; committed journal admission ограничивается также20% capacity и реальным usable space. FileStore может не отражать hosting quota15GB — её надо проверять отдельно. |

Пределы25,000 placements и64MiB суммарного placement payload из раннего R16 описывали resident maps; актуальный placement store ограничивается disk shards. Остальные finite fail-closed quotas не исчезли с переносом на диск. Достижение capacity приостанавливает новые writes/recovery с diagnostic IOException, не выталкивает identities и не даёт обещания «бесконечного» мира. `JournalCommittedDiskUsage` учитывает sibling WALs и committed growth; неучтённые остатки после ошибки сохраняют reservation. Точное соответствие heap estimates JDK25 и целевому cgroup остаётся предметом измерения.

`stats()` сообщает WAL bytes, event/placement/anchor/applied counts, last sequence, recovery duration и recovered-tail bytes. Torn evidence имеет отдельный summary. Close idempotent, пытается force, release lock и close channel со suppressed I/O errors; append после close запрещён. `RuntimeCloseSequence` пытается закрыть все ресурсы даже при ошибке одного.

## Финализация target и durable граница

[ChunkFinalizationCoordinator.java](PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.java) разделяет block projection worker и Level-owned intent executor. `prepare()` ждёт dependency barrier, делает loaded-only lookup, проверяет координаты и loaded/generated/initiated состояние, вычисляет digest и пропускает уже acknowledged projection. Затем применяет block winners, BE winners, entity intents и chunk-only staging; failure откатывает только принадлежащие попытке объекты.

`PnxChunkHandle.applyProjection()` полностью декодирует/валидирует все writes до chunk lock, затем batch-applies их и читает назад каждый state: PNX `batchProcess` способен логировать и проглатывать callback exception, поэтому отсутствие exception недостаточно. После применения пересчитываются heightmap, light-populated=false, changed и obfuscation state. Это постановка освещения на дальнейший расчёт, не доказательство корректной видимой lighting.

`persist()` требует тот же exact chunk instance и неизменившийся digest; PNX state должен быть `COMPLETE`. Только pinned `LevelDBProvider` допускается: `writeChunkDurable` использует `WriteOptions.sync(true)`, обычный autosave `saveChunk()` с sync(false) не эквивалентен. Dirty flag очищается перед сериализацией, чтобы concurrent mutation могла снова отметить dirty; save failure восстанавливает flag. Успех save предшествует entity activation, BE confirm, physics dispatch и WAL `appendChunkApplied()`/force. При failure ack удерживается; durable entities после уже состоявшегося save не удаляются ошибочным rollback, а остаются для replay. Это порядок текущего source, более поздний, чем ранняя Stage47 формулировка «early save» внутри prepare.

## BlockState, BlockEntity, NBT, контейнеры и лут

`PNXBlockStateDelegate` принимает exact property ID, Java type и полный набор значений; serialization использует `getSerializedValue()`. Неподдержанное свойство/значение не превращается в false/null. `BlockStatePropertyBridge` поддерживает явные aliases, но полный audited non-identity alias catalogue не доказан. `PNXChunkDelegate.getX/getZ` возвращает реальные координаты IChunk. `PNXWorldHandle`, `SpongeBlockStateSanitizer` и `SpongeSnbtParser` обрабатывают канонический PNX block state и inline SNBT; успешный parser test не доказывает live replacement всех блоков.

Вне active placement BlockEntity wrapper read-only и читает уже loaded chunk. Внутри placement staged Sign, MobSpawner и inventory container не изменяют живой объект: `update(false)` записывает typed journal intent с canonical little-endian PNX NBT и hash marker. Sign сохраняет `text0..text3`; MobSpawner — документированные Terra свойства, включая persisted Delay; container — проверенную вместимость и inventory/loot. Неизвестный BE type/capacity отклоняется. Default BE intents создаются и для staged поддержанных блоков без явного state update.

PNX intent applier проверяет target/height/type/coordinates/hash и применяет detached данные у владельца Level. Container inventory и сгенерированный loot должны стать частью NBT, а не повторно случайно заполняться после replay. Новые BE текущей попытки закрываются при pre-save staging failure; confirmation снимает rollback ownership. Сквозные non-empty chest/loot, spawner/sign и new-process reload остаются acceptance gates.

Patch54 сохраняет Sponge schematic BlockEntity payload через Terra loader/conversion вместо потери NBT. Patch55 связывает root/nested feature guards с реальными Terra entry points и stable ID fallback (`StringIdentifiable`/class name); offset `BufferedWorld` должен входить в guarded origin. Focused converter/guard tests проходили в обозначенных snapshots; Mob Room schematic payload audit четырёх schematic не является physical structure save/reload. Payload, loader, adapter journal и PNX LevelDB следует проверять единой fixture.

## Сущности и их активация

`EntitySpawnIntent` immutable, проверяет canonical namespaced type, finite transform и bounded payload. UUID детерминирован из placement ID и local spawn ordinal; разные placement keys не могут владеть одним UUID. WALv4, target index, projection и digest включают spawns. PNX applier проверяет chunk/height/UUID; идентичный replay entity использует повторно, конфликтующий отклоняет. Opaque NBT payload пока отвергается.

Stage35 задерживал только `spawnToAll()`, но обычный `Entity.init()` уже регистрировал entity в Level/tick до durable save. Stage36 вводит scoped ThreadLocal `createEntityForGeneration(...)`: object и cancellable spawn event создаются без chunk/Level/tick регистрации. `registerForGenerationSave()` включает entity лишь в chunk save set. После sync save confirm добавляет её в Level, планирует ticks и публикует клиентам. Rollback-only close обходит cancellable despawn path и удаляет только объекты этой попытки; ранее существовавший replay match не удаляется. Persisted-but-inactive entity можно idempotently активировать после restart.

**Разрешение противоречия источников:** ранние Stage27–36 и recovery state124 пишут, что Terra `spawnEntity` всё ещё fail-closed. В актуальном `PNXServerWorld.spawnEntity()` присутствует `PNXStagedEntityDelegate`; root commit превращает captures в intents, nested scopes объединяют их, movement проверяется guard повторно перед serialization. В source реализован Stage47 capture type/position с default yaw/pitch и empty NBT, поскольку pinned Terra API не передаёт orientation/NBT. Journal-less path и неподдержанные entity types/payload остаются fail-closed. Следовательно, нельзя описывать весь capture как отсутствующий и нельзя объявлять entity-bearing structures runtime-certified: подтверждён source path, live creation/save/replay/client visibility остаются непроверенными.

## Физика, обновления блоков и Bedrock layers

`PhysicsIntentBatch` дедуплицирует target-scoped intents, сортирует координаты и использует supplied Level executor. Stage45 подключает реальный `PnxChunkHandle.applyPhysicsIntents()` к `Level.updateAround()`. Перед вызовом проверяется exact loaded target и все пересекающие границу соседи для шести направлений; unloaded neighbor даёт IOException, а не force-load. PNX затем ставит normal updates для обеих layers в tick queue. Порядок/retry после save failure, реальные fluid/neighbor effects и отсутствие повторных побочных эффектов требуют runtime проверки. Ранний статус «callback вообще не подключён» исторический.

`WaterLayerPolicy` применяется и к terrain `PNXProtoChunk`, и к structure/population writes. Она различает intrinsic water plants (kelp/seagrass), waterloggable blocks, explicit waterlogged property и обычные блоки. При замене воды waterloggable блоком сохраняется исходный still/flowing state в layer1; stale water очищается, постороннее содержимое второй layer не удаляется. Active placement cache имеет приоритет над live layers, accessor не force-load. Вода внутри статического pond/bridge/river config не подтверждает корректный Bedrock waterlogging/flow; нужны round-trip обеих layers, растения, replacement/clearing, boundary updates и lighting.

## Границы структур и правила допуска

`ScriptBoundsProfile` задаёт write AABB, read AABB, operation budgets, entity budget, nested dependencies и evidence. `PlacementRuntimeGuard` проверяет координаты с rotation/root origin и весь root shared budget, включая nested calls; выход за envelope отравляет и aborts root, а не обрезает структуру. Convention Terra CW90 сопоставлена обратному enum quarter-turn bounds guard в adapter. Read envelope обязан включать writes; Sponge rotated AABB получает conservative horizontal halo1 и vertical halo2, volume — верхнюю оценку бюджета.

Неизвестный ID — zero-budget `UNVERIFIED_DENY_ALL`, root отклоняется до открытия ticket. Built-in singleton имеет отдельное доказательство: один `setBlockState` в origin и implicit prior-state inspection того же блока, charged к write budget. Externally audited manifest validator проверяет duplicates/evidence/dependencies и не допускает wildcard как static proof. Генерируемые runtime-bounded profiles могут явно содержать wildcard nested dependency, но сохраняют finite guard и не становятся static profiles от этого.

`tools/generate_bounds_profiles.py` требует floor≥200 roots, все13 Fantasy roots и static interval proof для каждого, полные read/write envelopes и positive bounded budgets. Apply preflight требует уже сгенерированный каталог с≥228 entries и deny-all sentinel только вне admitted roots; stale placeholder запрещён. Pipeline должен сначала мигрировать ConfigPack, применить overlay, построить inventory, затем regenerate каталог. Source parity `cmp` проверяет, что adapter получил canonical catalogue и WAL files.

Счётчики привязаны к snapshot: ранний Origen имел3 exact profiles и fallback X/Z±32, Y±128,65536 reads/writes; audit231 roots имел44 static/187 runtime; R16 2026-12-01 —235 и118/117; state124 —235 и122/113,300 scripts,107 dynamic nested targets,602 literal block states и0 identifier/property mismatches. В current source finite runtime profiles используют write radius256 во всех осях, read halo257/258, budgets2000000 reads/writes и128 entities. Эти caps — предел abort, а не геометрическое доказательство успешности всех структур. Исторические206 unresolved upstream dynamic expressions относятся к указанному анализатору/snapshot; Fantasy overlay не имел unresolved dynamic block expressions. Реальный успех каждого admitted root и полная таблица динамических состояний не подтверждены.

## Fantasy ConfigPack: биомы и устройство мира

Manifest 0.9.29 содержит14 custom feature roots/14 TerraScript structures и12 biome definitions. Это частичный авторский overlay; 235 upstream feature roots не равны235 завершённым fantasy structures и не закрывают требования≥60 biomes/≥150 structures. Подключены существующие native RED_DESERT_WELLS и underground bee-nest/honey-drip и lush-cave feature roots в совместимые arid/cave ecosystems. Локальный controller выбора погоды использует PNX biome registry temperature/downfall через Terra `PlatformBiome`, а четыре сезона меняют модель температуры/осадков; физическое сезонное изменение блоков/растительности и in-world региональное качество не приняты. Нет доказанной полной региональной системы или всемирной сети дорог. Номинальная continental модель scale2, offset0, spread1, target land50% требует измерения: biome IDs и generated terrain blocks — разные выборки.

| Биом/семейство | Terrain и размещение |
|---|---|
| Oceanic temperate |`CRYSTAL_HIGHLANDS` EQ_MOUNTAINS; `ANCIENT_HIGHLANDS` EQ_ROCKY; `ENCHANTED_GROVE` EQ_MULTI_TERRACED_LAND; `FANTASY_WHISPERING_PLAINS` EQ_FLAT_BUMPY; `FANTASY_WHISPERING_VALLEYS` EQ_ERODED_MOUNTAINS. |
| Mediterranean |`CRYSTAL_HIGHLANDS_MEDITERRANEAN`, `ANCIENT_HIGHLANDS_MEDITERRANEAN`, `FANTASY_CANYONLANDS` EQ_ROCKY_BUTTES, red-sand/terracotta slants. Dry highlands включаются только в matching climate buckets. |
| Subtropical humid |`ENCHANTED_GROVE_SUBTROPICAL`, matching lowland bucket и multi-terraced terrain. |
| Crystal Caves |`FANTASY_CRYSTAL_CAVES`, CAVE/BASE, ancient/deepslate palettes, crystals, crypts/halls/catacombs, spore blossoms/berries/dripleaf; glow lichen is inherited from BASE. |
| Moss Grotto |`FANTASY_MOSS_GROTTO`, native lush/deepslate palette, pools, azalea landforms, moss/vines/dripleaf, underground hall. |
| Deepslate Abyss |`FANTASY_DEEPSLATE_ABYSS`, ancient/deepslate palettes, fossils, suspicious deposits, trial remnants, crypts/catacombs. |

Три cave variants добавлены weight1 в native `LAND_CAVES` cellular extrusion с сохранением SELF/LUSH_CAVES/DRIPSTONE_CAVES. Все поверхности сохраняют land carving и river integration. Четыре highland variants используют pinned `TRAVERTINE_WATER` preprocessor/`TRAVERTINE_WATERFALLS` postprocessor для редких calcite springs/waterfalls; valley config также содержит waterfall wiring. BASE наследует underground water lakes/streams. Это config wiring; непрерывность rivers, carving, переходов и потоков на границах не сертифицирована.

`PADDED_GRID` Terra6.6.1 выбирает один deterministic point в active width каждой ячейки `width+padding`. Current surface ordinary roots имеют width320–640, gap64–96, floating islands512/64, ancient cities2048/512; caves width192–384, gap64–96. Старые пары512/128,768/192,3072/768 относятся к промежуточному R15 tuning. Stage50 фиксирует точные пары каждого feature, а увеличение opportunity density не является измеренной placement rate. Девять surface discovery roots installer добавляет во все concrete land biomes; underground landmarks остаются cave-scoped.

| Структура | Устройство и сохранённые геометрические контракты |
|---|---|
| Floating island |Большой high-altitude каменный остров с многослойным underside, grove, crystals и spring; ceilingY280. |
| Crystal cluster |Большая underground amethyst geode: basalt shell, calcite transition, crystal core. |
| Ruined watchtower |Многоуровневая башня, landings/parapet; 1065 writes/1065 coordinates.18 east-facing rungs X=-4, Z=1, Y1..18 с backing X=-5, stone bricks доY17/wallY18. Бывшие32 unsupported central ladders удалены. East entrance X5, Z0..1, Y1..2:4 air cells,2 sill blocks, clear two-high route к лестнице. |
| Castle keep |Средневековая fortress с curtain walls, gatehouse,4 towers, central keep, courtyard; это один feature family, не полный castle catalogue. |
| Homestead |Gabled timber house, fenced yard, crops/farm storage; 4 floor-supported lanterns X±3, Z±2, Y1, cobblestone floorY0. |
| Underground crypt |Несколько burial rooms, altar, pillars, crystal niche; 2 internal side doorways:12 air cells и6 deepslate-brick lintels; 4 cardinal three-wide corridors, height2,306 carved air cells. |
| Ancient sanctuary |Stepped shrine с colonnades, raised sanctuary/crystal altar. |
| Water bridge |Длинный каменный мост с parapets, lanterns, piers; water locator от sea-level доtop-y, чтобы учитывать elevated rivers. |
| Underground hall |Nave/aisles, pillars, crystal alcoves, pool; 4 cardinal corridors,351 carved air cells. |
| Underground catacombs |3 chambers, boundsX±14, Y-7..0, Z±9; 2401 block calls в указанном snapshot. ПерегородкиX±5 имеют проходыZ-1..1, Y-6..-1:36 clear cells; 96 wall positions на каждую partition.4 corridors,405 carved air cells. Approved overlap42 repeated coordinates:12 conflicting/30 identical. |
| Village |3-house hamlet, paved plaza, lamps, gardens, branching roads; 1591 calls, boundsX/Z±30 в R15 snapshot.4 three-wide gravel approach arms,132 final road cells. |
| Ancient city |Ruined district:perimeter wall,4 civic ruins, stepped temple, broken avenues.4 three-wide approaches доX/Z±32, Y0..15; 216 final gravel cells. Это local access, не world-scale connected road graph. |
| Lake |Stepped pond сwaterlogged basin, stone/gravel shoreline, mossy rim. |

Crypt/hall/catacomb locators пробуют12 heights, требуют solid ceiling с air ниже и floor соответственно-6/-5/-7; clear air5/4/6 blocks. `ADJACENT_PATTERN`/`MATCH_AIR`, `match-all:false` требует natural cave air в соседней cardinal column по corridor height. Это заменяет прежние две wall portals; доступность в живой пещере ещё не доказана. Семь surface roots (village, castle, homestead, ancient city, sanctuary, watchtower, lake) используют `AND(SURFACE, ADJACENT_PATTERN MATCH_SOLID offset:-1 match-all:true)` — поддержку четырёх соседних columns, а не proof flatness/support всего footprint.

Stage50 проверяет final writes, а не наличие промежуточного gravel/air в script: дороги216/132 cells, crypt air/lintels, полный corridor volume, wall surrounds и лестницу с backing. Только4 структуры имеют intentional repeated coordinates (city, lake, catacomb, village), остальные9 должны иметь0 duplicates. Итоговый static snapshot после lighting/ladder corrections:29086 calls,28531 unique coordinates,537 repeated coordinates (498 conflicting,39 identical); промежуточные29099/29103 не подменяют его. Literal geometry и допущенные layered writes ещё требуют runtime traversal/order/collision проверки.

## Сборка и подключение компонентов

Эти команды описывают воспроизводимый workflow разработки; тяжёлые сборки не нужны для изменения документации.

1. Использовать существующие exact-ref checkout Core/Terra/Adapter и pinned ConfigPack. Проверить JDK/toolchain каждого. Мигрировать pack под Terra6.6.1 штатными tools; выполнить `content-pack/apply-fantasy-pack.sh --terra-config PATH`. Installer idempotent, регистрирует13 features,9 surface climate biomes и3 cave variants; после копирования сравнивает SHA-256 всех13 feature,13 script и12 biome assets.
2. Построить inventory и generated bounds catalogue из точного post-overlay pack; не устанавливать deny-all placeholder. Проверить PNX block registry, property variants, dynamic expressions и все13 static Fantasy proofs.
3. Из candidate directory применить полный workflow:

   ```bash
   bash apply-stages1-55.sh --standalone-core --pnx /path/to/PowerNukkitX --terra /path/to/Terra --adapter /path/to/PNX-Terra
   ```

   `apply-stages1-48.sh` ведёт раннюю цепочку и canonical overlays, затем55-runner проверяет точный Terra HEAD и применяет54 Sponge capture/55 placement guard. Standalone-specific Core API51–53 подключаются выбранным режимом ранней цепочки. Исторический `apply-stages1-26.sh` не включает поздние Core API; прототипы3–6/duplicate patches/experimental26 не накладывать повторно.
4. Собирать последовательно Terra target distribution, patched Core, Adapter против локальных patched artifacts. Adapter ожидает Maven coordinates `org.powernukkitx:Terra:6.6.1-BETA`, а не внутренние `com.dfsek.terra` modules; он shades Terra implementation. CompileOnly PNX должен указывать на exact built Core JAR вместо floating nightly. Successful static/apply check не заменяет Gradle compilation.
5. Записать source commits, реальные toolchains, dependency resolutions, JAR hashes и test scope. Переходить к runtime/packaging только по [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md).

Ранние `verify-upstream-build.sh` и workflows сохраняют исторические defaults PNXc574993/JDK21 и compatibility rewrites; их нельзя без изучения считать turnkey standalone build. Исторические препятствия: Beta7/Camera API mismatch, плавающий nightly class-major69, Terra7 mistaken pin, Loom `ClosedFileSystemException`, Allay неопубликованный `org.allaymc:stateupdater:master-SNAPSHOT`. Целевой state124 Terra build использовал JDK21/Gradle8.12 и Bukkit-common/addon tasks; Allay не входит в target adapter integration. Scratch Adapter JDK25 потребовал Lombok1.18.48 вместо несовместимого1.18.30 (`TypeTag::UNKNOWN`); branch build file этим экспериментом не исправлен. Adapter `assemble`/`shadowJar`/`compileTestJava` и12 main-based contracts не равны успешному Gradle JUnit discovery/test.

Chain1–55 application и component builds state124 подтверждены только названными snapshot/hashes в evidence; full Core1442 tests/272 suites прошли, Stage50 после Core classpath/JAVA_RELEASE25 harness correction прошёл. Это не снимает runtime blockers. После переноса status в [PROJECT_MASTER.md](PROJECT_MASTER.md) release packager требует точную строку `**Production/release gate: ACCEPTED**` и отдельные `UPSTREAM-BUILD-PASS`/`RUNTIME-CERTIFICATION-PASS` markers; действующий статус BLOCKED и отсутствие markers оставляют gate закрытым. Проверять actual script перед использованием: packaging bundle overlay не превращается автоматически в installable server distribution.

## Установка и запуск на целевом сервере

Цель — **Nexuz.ru, Pterodactyl, AMD Ryzen7 5700X, CPU quota200%, RAM4096MiB, disk15GB,2 players**, собственная Java оператора и `start.sh`. Не считать CPU quota двумя выделенными ядрами; не переносить характеристики Cloud/Codespaces на Nexuz. Trial profile:1 compute worker, view6, tick radius4, G1, heap512–2560MiB, `ActiveProcessorCount=2`, free disk reserve2–3GB. Проверять actual cgroup CPU/RAM/swap, native memory/page cache и весь диск (Java, worlds, WAL, indexes, scratch, logs, backups), затем измерять. Это стартовые настройки, не доказанная оптимальная конфигурация.

Production deployment пока закрыт. Для отдельного acceptance world требуются:

- В `plugins/` только `PNX-Terra-1.0.0.jar` как adapter plugin. Отдельный `Terra-common-6.6.1-...-shaded.jar` не является PNX plugin и preflight его отвергает. Terra уже shaded в adapter.
- Adapter `plugin.yml`: entrypoint/API PNX-Terra и `load: STARTUP`, чтобы `terra` зарегистрировался до default overworld.
- Pack layout: `plugins/PNX-Terra/packs/OVERWORLD/pack.yml`. `Platform.getDataFolder()/packs` указывает именно на plugin data folder, не произвольный `./terra`.
- ConfigPack ID `OVERWORLD`; preset `pack: overworld` разрешается uppercase fallback в тот же pack.

Из candidate directory до старта:

```bash
bash deployment/configure-terra-world.sh --server-root /path/to/server --world world
```

Helper проверяет plugin.yml/shaded classes/pack ID и устанавливает generator `terra` для dimension0 в `worlds/<world>/config.json`; Nether/End оставляет PNX. Seed и остальные options сохраняет; signed64-bit seed изменяет только при явном `--seed`. Перед изменением существующего config создаёт backup. При другом default folder использовать тот же `--world` и server default level name. Смена generator влияет только на новые chunks; для чистой acceptance нужен новый мир с выбранным generator до первого startup.

`start.sh` должен использовать Java25 для pinned runnable Core; сначала проверить её версию. После boot ожидается `[PNX-Terra] TerraGenerator successfully attached to world!`. Plugin loaded и pack ready отдельно не доказывают, что default world выбрал Terra. Даже attachment не доказывает feature completion/durable targets.

## Диагностика и открытые архитектурные проверки

`GenerationStageGuard` публикует structured failure ровно один раз, сохраняет RuntimeException/Error, wraps checked failures и восстанавливает interrupted status. Sink и stage guard существуют; покрытие всех реальных Terra/PNX entry points и всех cancellation/cleanup failures ещё не доказано. Trace flags для demands/anchor requests bounded; отсутствие ошибок в tail не объясняет внешний SIGTERM.

Terrain diagnostics разделяет4096-point biome-provider sample и≥1280 generated columns из≥5chunks, включая layer1 water и ice. Должно выполняться `land+ocean=columns`, percent пересчитывается с точностью0.02pp. Spawn-neighborhood columns — local consistency diagnostic, не world-scale land/ocean ratio. Измеренные67.19% land-biome IDs приoffset0 и90.23% при0.35 относятся к конкретному seed/provider snapshot, а не подтверждают номинальные50% terrain. State124 local sample1280/1280 land также не глобальная оценка.

Последующие события не устраняют blockers автоматически:

- state123:420s,0/5 durable targets,45 perimeter demands приpending/inFlight/dirtyCenters0 и пустых очередях. Handoff fix реализован и focused-tested, положительного live rerun нет.
- state124:13 generation stages/attachment,10 terrain chunks, затем exit143 примерно через16s; five-target phase не достигнута, sender SIGTERM неизвестен.
- state125:проверены cpu.max200000/100000, memory.max4294967296, swap0; disk quota не эмулирована. До первого terrain maintenance запросил1111490560 bytes приavailable1041372587; peak cgroup1499881472, OOM0. Это admission failure, не OOM. В exported source уже есть empty-open16MiB path, но его successful constrained rerun не записан.
- state125 shutdown:после console stop thread исполнял scheduler loop изforceShutdown с несовпадающими units nextTick milliseconds/tickCounter. Текущий root `Server.forceShutdown()` использует `getTick()+10000`; runtime-проверка этого exported изменения не зафиксирована. Этот дефект не доказывает причину исторического SIGTERM.

Остаются: полный Bedrock-compatible content catalogue, реальные biome/terrain/structure samples по seeds/regions, boundary rotation/collision и read-order determinism, BE/fullNBT/non-empty loot/entity factory/replay, lights/water/physics, LevelDB+WAL target acknowledgement, new-process reload, crash-point/failure/capacity matrix,60min load и6–24h soak,2-player TPS/tick percentiles иtarget memory/disk. Названия stages и static PASS не являются критериями готовности.

## Происхождение и тематическое распределение

Прочитаны и переработаны все девять исходников в коммите `89ccc25272d96ada24a50cfc2eabb16c25f27ea1`; точные версии доступны через `git show 89ccc25272d96ada24a50cfc2eabb16c25f27ea1:<путь>`:

| Исходный путь внутри `PNX-Terra-stages1-36-unified-candidate/` | Сохранённая тема |
|---|---|
| [README.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/README.md) |Компоненты, pins, patch workflow, ordinal/durable-save/scheduler hardening, исторический fallback иограничения. |
| [STATUS.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/STATUS.md) |Эволюция WAL/checkpoint/index, source fixes, geometry/density ипротиворечащие snapshot statuses. |
| [STAGE35.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/STAGE35.md) |UUID replay, transaction-owned rollback, PNX factory seam. |
| [STAGE36.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/STAGE36.md) |Pre-save isolation, chunk-only save staging, post-save Level/client activation. |
| [STAGES27-34.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/STAGES27-34.md) |WALv4 entities, physics/alias/diagnostic/bounds/shutdown contracts, build/release gates. |
| [STAGES38-42.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/STAGES38-42.md) |Torn-tail evidence, corruption fail-closed, bounded decode, idempotency stats, poison/close. |
| [STAGES43-50.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/STAGES43-50.md) |Checkpoint/compaction, live executor, layers, capture, bounds, content, geometry contracts. |
| [content-pack/fantasy/README.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/README.md) |13 families,12 biomes, climate/caves/hydrology, installer иpartial catalogue. |
| [deployment/README.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/deployment/README.md) |JAR/plugin/pack layout, STARTUP, world selection, seed/backup/attachment. |

Полные даты, числа suites, checksums, workflow links и failed attempts из этих источников относятся к [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md) и исходным Git blobs; причины отказа от ранних реализаций — к [GENERATOR_TECHNICAL_HISTORY.md](GENERATOR_TECHNICAL_HISTORY.md). Более поздние source confirmations в этом документе получены из `PNXServerWorld`, `PnxChunkHandle`, `ChunkFinalizationCoordinator`, `PlacementJournal`, `JournalCheckpoint`, `JournalShardedIndex`, `JournalMaintenanceGate`, `CrossChunkDependencyScheduler`, `PnxGenerationJournalRuntime`, root `ChunkGenerationManager`/`Server`, manifest0.9.21 иapply1–48/55; новые результаты тестов при консолидации не придумывались.
