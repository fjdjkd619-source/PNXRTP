# PNXRTP — методология проверки и границы доказательств

## Назначение и актуальность

Этот документ объединяет 19 Markdown-аудитов из `PNX-Terra-stages1-36-unified-candidate/validation/` и два документа `validation/evidence/`. Полные текстовые результаты запусков систематизированы в [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md); причины технических изменений — в [GENERATOR_TECHNICAL_HISTORY.md](GENERATOR_TECHNICAL_HISTORY.md), устройство — в [GENERATOR_ARCHITECTURE.md](GENERATOR_ARCHITECTURE.md), обязательные свойства итогового мира — в [GENERATOR_REQUIREMENTS.md](GENERATOR_REQUIREMENTS.md). Общий журнал сохраняется отдельно: [PROJECT_EXECUTION_LEDGER.md](PROJECT_EXECUTION_LEDGER.md).

База консолидации — `89ccc25272d96ada24a50cfc2eabb16c25f27ea1`. Даты и статусы ниже относятся к названным снимкам исходников. Консолидация документации не создаёт нового результата компиляции, теста или игрового прогона. Генератор **NOT COMPLETE / NOT ACCEPTED**.

Последняя запись Ledger — **state125 от 2026-12-17**; она новее state124 в Recovery State. Исторические `BLOCKED`, `design-only`, `IN PROGRESS` и сообщения об отсутствующих классах нельзя автоматически переносить на нынешний код: последующие изменения закрыли часть source/build-проблем, но runtime-приёмку не закрыли.

| Последний применимый факт | Доказательство и предел вывода |
|---|---|
| Stage1–55 exact-pin Core | state124: 1,442 теста, 0 failures/errors/skips, 272 suites; shadowJar PASS. Это компонентная сборка и тесты Core |
| Terra 6.6.1 | state124: JDK21, feature-stage tests + Bukkit-common shadowJar PASS, 127 actionable tasks. Не сборка каждой платформы Terra |
| Adapter | state124: assemble/shadowJar + compileTestJava PASS с Lombok 1.18.48 **только в scratch**; 12/12 main-based контрактов PASS. Не Gradle `test` PASS и не воспроизводимое исправление branch build configuration |
| Stage50 | state124: полный static/source/regression/contract runner PASS после исправления Core classpath/Java release; 235 roots, 122 static +113 runtime-bounded, 300 scripts, 107 dynamic nested targets, 602 literal states, 0 identifier/property mismatches. Это не физическое размещение всех структур |
| Exact source transfer | state124/fullchain126: Stage1–55 apply PASS, три `git diff --check`, пять overlay `cmp`; эта отдельная копия не собиралась. state125: отдельные patch51 check/apply/diff-check на Core `9436675…` PASS |
| Продолжительный runtime smoke | state123: **FAIL, 0/5 durable targets за 420 секунд**, 45 stranded GenerationDemand при незагруженных queues/workers. Root handoff regression 3/3 после исправления не заменяет новый smoke |
| Post-handoff runtime | state124: seed `20261220`, addons + ConfigPack + default-world Terra attachment, 10 terrain chunks и локальная выборка 1,280 land columns; примерно через 16 с exit143, runner1, phase `terra_generator_attached`. До feature completion и пяти durable targets не дошёл; отправитель SIGTERM неизвестен |
| Ограниченный runtime | state125: cpu.max `200000/100000`, memory.max `4294967296`, swap0; диск 15 GB не эмулирован. FAIL **до первого terrain**: пустой WAL, JournalMaintenanceGate reservation `1111490560` > estimated available `1041372587` bytes; cgroup peak `1499881472`, OOM0. Это отказ допуска, а не OOM |
| Shutdown state125 | Операторский `stop` 19:02:27, unload 19:02:48, JVM exit0, runner1. В историческом прогоне `forceShutdown` передавал миллисекунды `nextTick` вместо ticks в scheduler. В экспортированном source уже `mainThreadHeartbeat(this.getTick() + 10000)`; повторный runtime после исправления не зафиксирован. Этот случай не объясняет state124 SIGTERM |

State125 evidence: `/tmp/PNXRTP-continuation/state125-rPmtGa/baseline`, мир `/tmp/tmp.BzYPbV4uGV`. State124: `/tmp/PNXRTP-continuation/state124/runtime-smoke-seed-20261220-posthandoff/`, мир `/tmp/tmp.75GDq9fycj`. Это точные исторические внешние пути, а не утверждение об их доступности в новом Cloud checkout. Сохранённые миры/логи нельзя перезаписывать или использовать как новый чистый smoke.

## 1. Уровни проверки

Каждый PASS должен указывать уровень; повышение уровня требует самостоятельного доказательства.

| Уровень | Что устанавливает | Чего не устанавливает |
|---|---|---|
| Статический аудит | Наличие символов, схем, YAML/JSON entries, буквальных states, source call path, finite bounds | Выполнение реального API, корректное размещение, сохранность мира |
| Синтаксис | `bash -n`, Python compile, `git apply --stat` | Применимость патча или успешная Java-сборка |
| Contract / fixture | Компиляция и поведение ограниченного интерфейса; часто narrow API stubs или synthetic baseline | Полный upstream classpath, реальная PNX lifecycle, Bedrock gameplay |
| Exact-ref application | Вся последовательность патчей применяется к указанным clean pins; overlay byte-parity | Gradle compile/test или исполнимый JAR |
| Compile/package | Реальные зависимости и исходники компилируются, JAR собирается и имеет проверенный состав/hash | Исполнение исключённых тестов, генерация/рестарт сервера |
| Component/integration test | Заявленный путь нескольких компонентов или конкретная fixture выполнены | Весь ConfigPack, каждый seed, реальные игроки, долговременная стабильность |
| Headless runtime | Реальный сервер стартовал, загрузил pack и выполнил наблюдаемые операции | Bedrock взаимодействие, редкие структуры, ограничения Nexuz, если они не воспроизведены |
| Constrained / Nexuz runtime | Измеренные результаты при зафиксированных cgroup, RAM/disk/CPU и конфигурации | Результат для других лимитов или реального хостинга без проверки |
| Человеческая Bedrock-приёмка | Внешний вид, взаимодействие, gameplay/save/reload на клиенте | Неизмеренные fault/soak-сценарии |

Число загруженных addons, сообщение `terra registered`, завершение terrain, статическое присутствие LootTable, число roots или успешный `javac` по отдельности не являются окончательной приёмкой.

Для каждого запуска хранить: дату/UTC, branch и полный SHA candidate, upstream pins, dirty/overlay diff, JDK/Gradle/flags, команды и exit codes, списки executed/skipped suites, исходный лог и XML/JSON, размеры/hash JAR и pack, seed/координаты/rotation, cgroup/heap/native/cache/disk, конфигурацию worlds и `levelThread`, сохранённый мир и способ повторного запуска. Pending/aborted/failed попытки не заменять поздним PASS. Сравнивать повторные прогоны только при совпадающих условиях; число assertions не равно числу test classes или suite executions.

## 2. Сборка, pins и точное применение

### Актуальная standalone-матрица

| Компонент | Pin | Build runtime и назначение |
|---|---|---|
| PNX Core | `94366754702c88cdeea4a2f6316a6785c1099251` | Java25, Core Gradle9.9.3; standalone baseline, поверх него согласованная patch-chain |
| Terra6.6.1 | `016961c19c41c2501737599175937ae40699beb1` | JDK21, собственный wrapper; Bukkit-common shaded distribution и addons |
| PNX-Terra | `74318b4a1eae95322550f12d5eb8a76d92a93731` | Java25 для classpath с Core major69; Core wrapper с `-p <adapter-directory>` согласно build matrix |
| Overworld pack | `445848bc9f9f28fab1d760f01f9a552d93944681` | Миграция под6.6.1 → fantasy overlay → inventory → bounds/catalog → установка → patch-chain |

Terra embedded Groovy/ASM не читает Java25 major69 и может упасть до Java compile. Старый adapter wrapper Gradle8.13 несовместим с этой комбинацией; JDK21 также не читает Core major69. Исторический state119/124 scratch применял Gradle9.8.2 и Lombok1.18.48; branch upstream Lombok1.18.30 выдавал `NoSuchFieldException: com.sun.tools.javac.code.TypeTag :: UNKNOWN`. Такое scratch-обхождение необходимо явно декларировать, пока воспроизводимая toolchain-конфигурация не закрыта. Source Java21 в исторических независимых контрактах и runtime Java25 standalone — разные контексты.

Рабочие точки входа: [apply-stages1-55.sh](PNX-Terra-stages1-36-unified-candidate/apply-stages1-55.sh), [verify-standalone-core-build.sh](PNX-Terra-stages1-36-unified-candidate/validation/verify-standalone-core-build.sh), [verify-upstream-build.sh](PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh). Команды сборок выполняются в соответствующем upstream checkout, не в произвольном root. Перед применением проверять точный pin и соответствие режима `--standalone-core`: старые Stage7/18 call sites `Level.chunkGenerationQueue` нельзя переносить механически в `ChunkGenerationManager`.

### Исторический R16 packaging contract

`build-tasks.md` фиксировал следующие команды с `--build-cache --parallel --max-workers=2 --stacktrace`:

```bash
# В Terra checkout:
./gradlew --build-cache --parallel --max-workers=2 assemble :platforms:bukkit:common:shadowJar --stacktrace
# В PNX checkout:
./gradlew --build-cache --parallel --max-workers=2 assemble buildForGithubAction publishToMavenLocal --stacktrace
# В adapter checkout:
./gradlew --build-cache --parallel --max-workers=2 assemble shadowJar -PpnxJar="$PNX_BUILT_JAR" --stacktrace
```

Это pin-era `c57499365737654eca32df008751ef6bca5af142`, не standalone Core. PNX `buildForGithubAction` зависит от `compileJava`, `processResources`, `classes`, `jar`, `shadowJar` (runnable `build/powernukkitx.jar`), не от `test/check/testFast/checkFast`. `publishToMavenLocal` привязывает adapter к точному patched Core. Terra `shadowJar` финализируется `installAddons`; `processResources` задействует default-pack download/resource-manifest. Terra root `build` с дополнительным `check` lifecycle не входил в этот packaging job.

Ранние compile-only runs использовали `-x test`; поздний blocking packaging contract не вызывал ни `build/check/test`, ни `-x test`: tests принадлежали отдельным `test-required` и `test-full-report`. Отсутствие `-x test` не означает выполнение тестов. При смене pin повторно исследовать task graph. Следовать реально проверенному wrapper/flags; историческая рекомендация после `ClosedFileSystemException` — `--no-configuration-cache --max-workers=1 --stacktrace`. Последующие state124 целевые tasks выполнялись с `--max-workers=2` и отдельно зафиксированы.

### Правила patch/source gate

1. `git apply --stat` проверяет только parse; далее нужен `git apply --check` и последовательное реальное применение ко всем exact pins.
2. Проверять Maven roots `src/main/java`/`src/test/java`: ранние Stage21–25 package-root hunks были неверны.
3. Stage7→11→18→22→35→36 в старой PNX-chain должны учитывать предыдущие изменения. Stage18 был rebased поверх Stage7; Stage11 использует отдельный `WriteOptions.sync(true)` перед `db.write`; Stage36 проверяет spawn-event до регистрации в chunk/Level.
4. [check-stage37-42-patch.sh](PNX-Terra-stages1-36-unified-candidate/validation/check-stage37-42-patch.sh) проверяет Stage37–42 на точном Stage36 baseline и byte-parity. Исторически для воспроизведения требовалась полная Git-история candidate (`fetch-depth:0`); shallow checkout недостаточен для того replay.
5. Генерировать catalog до Stage48 apply; не принимать checked-in empty deny-all placeholder за итоговый generated artifact. Installer должен копировать и byte-compare canonical `PlacementJournal`, `PlacementRecord`, `JournalCheckpoint`, а для актуального пути также `PnxLevelExecutor`, `SpongeSnbtParser`, `PNXBlockEntityState`.
6. Проверять JAR descriptor `plugin.yml`, STARTUP bootstrap `TerraPlugin`, `PNXPlatform`, `TerraGenerator`, lifecycle/journal/finalization и bounds classes, ConfigPack/manifest и checksum artifacts. Совместимость отдельного `terraIntegration` source set не означает его включение в main/shadowJar.
7. Fail-closed [package-release.sh](PNX-Terra-stages1-36-unified-candidate/validation/package-release.sh) после консолидации читает root PROJECT_MASTER.md: нужна точная отдельная строка `**Production/release gate: ACCEPTED**`, отсутствие блокирующих `BLOCKED`, `not a complete integrated build`, `Do not deploy` и оба прежних маркера `validation/UPSTREAM-BUILD-PASS`, `validation/RUNTIME-CERTIFICATION-PASS`. При открытом gate обязан отказать; ожидаемый отказ packager — успешная проверка запрета, не готовый release. Архив сохраняет layout source/patches/tests/validation и включает шесть root объединённых документов. Перенос пути status не разрешает production.

## 3. Контрактные и API-проверки

### Рабочие harnesses

Пути ниже относятся к `PNX-Terra-stages1-36-unified-candidate/validation/`.

| Runner | Обязательные границы проверки |
|---|---|
| [run-core-tests.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-core-tests.sh) | Platform-neutral journal/scheduler/projection/finalization/bounds/recovery contracts; исторически `--release21 -Xlint:all -Werror`, актуальная Stage50 требует Core classpath и release25 |
| [run-delegate-contract-compile.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-delegate-contract-compile.sh) | Совпадение имени, Java value class и полного allowed set property; get/set/canonical serialization, несовместимая схема; ненулевые chunkX/Z; loaded BE wrapping; fail-closed update |
| [run-pnx-be-contract-compile.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-pnx-be-contract-compile.sh) | NBT/hash/coordinates/source immutability/trailing bytes, sign/spawner/container capture, replay/collision/rollback, Level dispatch и early-save failure |
| [run-entity-spawn-contract-compile.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-entity-spawn-contract-compile.sh) | Deferred publication, stable UUID ownership, opaque payload/cross-chunk refusal, rollback только newly-created entities, save-before-activation |
| [run-runtime-contract-compile.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-contract-compile.sh) | Journal runtime API, Level lifecycle, owning executor/close, durable completion/recovery. Название runtime здесь обозначает контракт, не запуск сервера |
| [run-stage36-pnx-api-patch-test.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-stage36-pnx-api-patch-test.sh) | Exact-source signature и lifecycle order Stage35/36; stubs не становятся полным upstream runtime |
| [run-adapter-main-tests.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-adapter-main-tests.sh) | Main-based adapter tests; запускать явно, поскольку Gradle discovery не превращает их в JUnit tests |
| [validate-project-inputs.py](PNX-Terra-stages1-36-unified-candidate/validation/validate-project-inputs.py) | Строгий YAML/JSON (включая duplicate keys), Python, XML/TOML, patch references и fantasy manifest consistency |
| [validate-standalone-terra-contracts.py](PNX-Terra-stages1-36-unified-candidate/validation/validate-standalone-terra-contracts.py) | Source/API shape; это статические assertions, не выполнение адаптера |

Ранний core runner намеренно исключал `TerraGenerator`, `PNXServerWorld`, PNX codecs/appliers, `PnxChunkHandle`, `PnxCrossChunkFinalizer`, runtime и staged delegates с полным Terra/PNX classpath. Их отсутствие в compile scope — ограничение, а не PASS. В state124 Stage50 перестал собирать `SpongeSnbtParserTest` без PNX NBT: runner теперь требует `pnx/build/powernukkitx.jar`, `javac>=25`, `JAVA_RELEASE=25`, `PNX_CLASSPATH` и `PNX_RUNTIME_CLASSPATH`. Первый content-only PASS до исправления wiring не был полным Stage50 PASS.

### Реальные upstream контракты, которые нужно проверять

- **BlockEntity.** На PNX `c574993…` `createBlockEntity(String,IChunk,CompoundTag,Object...)` использует `Registries.BLOCKENTITY`; base constructor читает `id/x/y/z`, `initBlockEntity/loadNBT` и сразу добавляет объект в chunk и Level. `close()` удаляет обе регистрации. `Chunk.addBlockEntity` закрывает прежний tile в координате: preflight collision обязателен. `getBlockEntityIfLoaded`/`getChunkIfLoaded` не должны подменяться общим force-load lookup.
- **NBT application.** Декодировать свежий bounded tag; проверить type/registry/world-height/chunk/coordinates/hash/collision всех intents до создания; исполнять на owner Level scheduler (`mainThreadHeartbeat` из `Level.doTick`). Снимок `chunk.getBlockEntities()` позволяет откатить регистрацию даже при exception, поглощённом factory после base constructor. Новый BE batch сохраняется durable в той же scheduler task до следующего spawner heartbeat; при early-save failure созданные BE закрываются. WAL applied digest только после успешного durable save.
- **Terra state/loot.** `BlockEntity.applyState` в API `05ddc8…` — default no-op без NBT-контракта. TerraScript `StateFunction` делает `SerialState.parse`→`getBlockEntity`→`applyState`→`update(false)`. `LootFunction` требует `Container/Inventory`, loot event и `update(false)`. Нужны специализированные `Sign`, `MobSpawner`, `Container`, а не общий read-only wrapper.
- **Поддержанные схемы.** Sign `text0..text3`→front-side NBT; back-side проверять отдельно. Spawner `type/delay/min_delay/max_delay/spawn_count/spawn_range/max_nearby/required_player_range` с registry-backed entity ID; старый Core требовал patch22 `Delay`, standalone уже содержит `TAG_DELAY` и не должен патчиться повторно без проверки. `PNXTerraIntentHash` SHA256 позволяет replay после добавления factory default fields: byte equality всего post-construction NBT неверна.
- **Контейнеры.** Признанные class-name families: chest/barrel/shulker27, dispenser/dropper/crafter9, hopper/brewing5, furnace/smoker3; неизвестная ёмкость fail-closed. Item handle обязан быть PNX `Item`, проверить metadata/enchantment fidelity; сериализация `Items` через `ItemHelper.write`. Наличие inventory serializer не доказывает non-empty loot или сохранение `LootTable/LootTableSeed`.
- **Platform/bootstrap.** Terra `Platform` включает registry packs/addons, item/world handles, config/events/profiler/data folder/threads/init/reload/loaders. `BlockType` требует default state/solid/water; `ItemStack` — amount/type/meta/damageability. `PlatformBiome` — marker Handle, не обещание Integer. STARTUP plugin enable перед `loadLevels()` допускает регистрацию `terra`; default новый Overworld всё равно выбирает `normal`, пока deployment не выберет `terra`.
- **Точность mapping.** Не AIR/biomeID1/default item при неизвестном ID. Проверять `Registries.ITEM.get(id,meta,count,tags)` (null для неизвестного) вместо permissive `Item.get`; damageable только при registered durability>0; metadata preserve non-enchantment NBT при замене enchantments. Still/flowing water оба распознаются. Alias только после schema proof: liquid `level→liquid_depth`, snow `layers→height`, `axis→pillar_axis`; точные defaults/properties должны round-trip.
- **Spawn/chunks.** ProtoWorld обязан делегировать staged ServerWorld entity path, без обычного live `Entity.createEntity` и ранней активации. Chunk delegate направляет structure writes через journal guard; protochunk direct writes допустимы только в terrain phase, с layer policy. Local block manager не может обходить межчанковый WAL.
- **ConfigPack обязательные случаи.** `mob_room.tesf`: 12 chests с `chests/simple_dungeon`; desert_well и suspicious sand/gravel: archaeology desert pyramid/well/ocean/trial tables; phantom/spider nests: `state(type=minecraft:phantom/spider)` — оба ID есть в Core registry. Исторический Core `VanillaLootTables.populate` поддерживал лишь stronghold corridor/crossing/library, Brushable loot resolution имел TODO. Отдельно доказать сохранение inline/Sponge NBT и материальную выдачу этих таблиц; strip-SNBT для mapping сам по себе теряет metadata без capture. Unknown BE/Brushable остаётся fail-closed, пока поддержка не проверена.

### Детерминизм и жизненный цикл

Placement ordinal выдаётся под lock, exhaustion проверяется до increment (`Math.incrementExact`); первые tickets0/1 различны. Commit проверяет world, anchor и **свой** `PlacementKey.placementOrdinal`; mismatch не пишет WAL frame, ticket можно abort, WAL sequence неизменна. Incomplete anchor replay начинается с ordinal0 и того же deterministic traversal. Pinned Terra feature-stage использует упорядоченные cells/ranges/subcells/features/Y loops и ordinary `forEach`; custom/async addons требуют отдельного аудита.

Stage3 prototype не вводить как второй authority. Current identity включает world/dimension, seed, anchor, feature/structure, origin, rotation, ordinal. U+001F запрещён в world/feature/structure, ordinal неотрицателен; valid historical stable IDs неизменны. Nested scopes — savepoints root, не отдельная durable identity. Current projection: lowest stable placement ID выигрывает между placements, last-write-wins внутри одного placement; archived ALLOW/PRIORITY/EXCLUSIVE/REPLACEABLE_ONLY не действуют без нового metadata/terrain snapshot contract. Live partially modified terrain как источник replaceability нарушает order independence.

Проверять accepted generation request без resubmit, retry только после освобождения PNX ownership без durable completion, отсутствие recursive self-dependency, несколько 250ms retry windows, demand worker→Level-owner handoff/dedup/re-evaluation/cancel/scheduler failure. Tests3/3 на root не закрывают state123 runtime hang.

## 4. Структуры, bounds и ConfigPack

Проверять весь enabled root inventory, nested calls, rotations/offsets, read/write AABB, budget и registry state, а не только авторский overlay. `structure-bounds-registry.csv/json` и SHA manifest — функциональные входы/артефакты, их нельзя удалить как обычный текст. Static proof, finite runtime-bounded admission и deny-all — разные классы. Неизвестный root fail-closed; runtime rejection безопасен, но структура, которая всегда отклоняется, не принята как контент.

| Снимок | Inventory и ограничения |
|---|---|
| Ранний Stage1–26 | Три static profiles waterfall/dripstone/mangrove; unknown fallback X/Z±32,Y±128, 65,536 reads/writes, entity0 |
| R15 compile-only `61e60d5…` | 287 scripts без certified bounds, 215/222 roots без accepted runtime profile, 12 dynamic states: production BLOCKED |
| R15 pre-fantasy R4 2026-11-29 | 296 scripts,28 structure YAML,342 feature YAML,231 roots (раньше228),44 static+187 runtime;0 unmatched roots/unresolved feature YAML/duplicate script IDs.489 literals,0 missing IDs/property variants,12 dynamic expressions,107 dynamic nested scripts |
| R15 post-overlay | Добавлено13 distinct fantasy roots и12 биомов;231 нельзя выдавать за новый общий итог до regenerated inventory |
| R16 `a7abb37…`, run46536034166 | 235 roots/profiles,118 static+117 runtime,24 YAML static;0 deny-all/unmatched/unresolved/duplicates/meta errors/Sponge errors;25 schematics;602 literals;0 identifier/property mismatches;206 unresolved dynamic expressions всего upstream,0 fantasy.117 runtime profiles не static proofs |
| State124 current audit | 235 roots,122 static+113 runtime,300 scripts,107 dynamic nested targets,602 literals,0 identifier/property mismatches |

R15 runtime envelope для187 roots: write X/Y/Z±256; read X/Z±257,Y±258; максимум2,000,000 writes,2,000,000 reads,128 entities. Root и nested пользуются одним guard, explicit wildcard dependency допустим только этому классу. Unloaded read/out-of-envelope/budget exhaustion отменяет transaction. Эти лимиты не доказывают успешное размещение всех roots и не равны раннему fallback.

[run-stage50-acceptance.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-stage50-acceptance.sh) требует `--candidate`, `--terra-config`, `--pnx`, `--inventory`, `--bounds-catalog`, `--bounds-summary`, `--output`; [stage50_acceptance.py](PNX-Terra-stages1-36-unified-candidate/validation/stage50_acceptance.py) проверяет inventory/catalog/content. Дополнительно runner проверяет deployment invocation, shell/Python, bounds expression tests, Sponge tests, patch parity, Core и adapter contracts. Заключение `STAGE50_ACCEPTANCE=PASS` допустимо лишь после **всех** шагов.

Bounds expression analyzer обязан fail-closed при loop-dependent coordinate/range: регрессия tokenizer исправляет over-escaped raw `\\w*` до intended identifier regex; исторический тест был добавлен, но не выполнен на дату 2026-11-30. Sponge root должен иметь conservative rotated write AABB и read halo1 horizontally/2 vertically, volume как верхний read/write budget; пустой read envelope отвергается при catalog rendering. Проверять все15 numeric fields root profile:6 write,6 read,3 budgets; read содержит write, write/read>0,entity>=0 и не выше guard caps.

### Авторский fantasy geometry audit (исторический source-level)

Это буквальные local координаты включительно, а не runtime bounds proof или terrain-fit certification.

| Структура | Block calls | X | Y | Z |
|---|---:|---|---|---|
| ancient_city |3012|-32..32|0..15|-32..32|
| ancient_sanctuary |1587|-10..10|-3..13|-10..10|
| castle_keep |4984|-16..16|0..14|-16..16|
| crystal_cluster |1183|-7..7|-7..7|-7..7|
| floating_island |6581|-17..17|-23..9|-17..17|
| homestead |591|-8..8|0..7|-8..8|
| lake |241|-7..7|-2..1|-8..8|
| ruined_watchtower |1065|-5..5|0..20|-5..5|
| underground_crypt |2288|-18..18|-6..2|-8..8|
| underground_hall |2068|-12..12|-5..5|-8..8|
| underground_catacombs |2401|-14..14|-7..0|-9..9|
| village |1591|-30..30|0..6|-30..30|
| water_bridge |1490|-18..18|-8..2|-4..4|

Снимок13 scripts:29,086 literal calls,0 non-literal coordinates/IDs,64 distinct states,34 exact PNX registry matches+30 subset-compatible,0 unmatched/missing IDs (`c574993…/src/main/resources/mappings/blocks.json`). Subset-compatible означает наличие requested pairs среди registry keys, но Java block class может не expose property: property application всё равно fail-closed. `minecraft:iron_chain[axis=y]` оставляет неподдержанный Java property `waterlogged=false` по default;7 chains исправлены, runtime default serialization ещё нужно доказать.

Изменявшиеся промежуточные totals29,099/29,103/28,548 unique относятся к добавлению roads/lanterns; финальная запись аудита после ladder correction снова29,086 calls/28,531 unique. Их нельзя суммировать. Intentional duplicate profiles:

| Script |Calls|Unique|Repeated coordinates|Conflicting IDs|Identical repeats|
|---|---:|---:|---:|---:|---:|
| ancient_city |3012|2683|313|313|0|
| lake |241|233|8|8|0|
| underground_catacombs |2401|2357|42|12|30|
| village |1591|1417|174|165|9|
| Другие9 |21841|21841|0|0|0|
| Всего13 |29086|28531|537|498|39|

Повторные записи — intentional overlays (masonry, reeds, decorations/roads), final block зависит от порядка TerraScript. Stage50 фиксирует ожидаемые overlap profiles, но не доказывает runtime order. Дополнительные независимые критерии:

- Ancient-city четыре3-wide approach roads до±32:216 required cells; village132 cells. В каждом gravel должен быть **последней** записью. Это локальные подходы, не межпоселенческий road graph.
- Catacombs: doorways X±5,Z-1..1,Y-1..-6 —18 air cells каждый; вокруг каждого divider96 solid cells. Crypt connectors X±10,Y-3..-2,Z-1..1 —12 opening cells,6 lintels приY-1.
- Four-way cave corridors: catacombs X±14/Z±9,Y-5..-3,405 air; hall X±12/Z±8,Y-3..-1,351; crypt X±18/Z±8,Y-3..-2,306. Четыре3-wide portals. `ADJACENT_PATTERN/MATCH_AIR`, `match-all:false` допускает любой cardinal neighbor с нужной natural air clearance. Terra6.6.1 зарегистрировал types; RangeLoader `{min,max}`, MatchPattern max exclusive. Проверить фактическое pack load/естественное cave connection.
- Семь surface roots (village,castle,homestead,city,sanctuary,watchtower,lake) пересекают `SURFACE` с `ADJACENT_PATTERN`, `MATCH_SOLID offset:-1`, `match-all:true` и общим search range. Это четыре соседних footing columns, не доказательство опоры всей большой footprint.
- Homestead lanterns `(-3,1,-2),(3,1,-2),(-3,1,2),(3,1,2)` должны оставаться final writes над cobblestone Y0; runtime lighting отдельно.
- Watchtower:18 supported rungs `(-4,y,1),y1..18`, backing west wall `(-5,y,1)`, stone bricksY1..17/wallY18; проход через landingsY5/11/17, прежние32 unsupported central ladders запрещены. Исторический `facing_direction=5` позже superseded R16 state `minecraft:ladder[waterlogged=false,facing=east]`; актуальный resolver/pack проверять на exact pin.
- Watchtower east entrance X5,Z0..1,Y1..2 четыреair, sillY0 дваstone-brick; clear passage Z1,X-3..4,Y1..2. Counts/AABB прежние; climb/terrain suitability проверяются runtime.

Dependency horizon source-level исправлен: reach выводится из всех admitted profiles, включая finite runtime-bounded roots; общий fallback sentinel не входит в catalog и отвергается до транзакции. Stage15 contract сверяет вычисленный максимум по полному catalog и подтверждает, что 256-block reach даёт 1,089 expected anchors. Audit pinned catalog измерил static subset maximum 46 blocks = 49 anchors; полный 256 envelope — 1,089 anchors (22.22× кандидатов для одного target). Код scheduler deduplicates overlapping source requests через общий `requestedAnchors` и `sessions`, но сохраняет отдельные barrier memberships на target. Это статический fan-out, не доказательство queue peak, heap footprint или latency. Точный biome/profile-based отбор потребует proven mapping biome → inherited feature roots → nested bounds и sampler coverage для всех возможных origins чанка; текущий scheduler получает лишь global reach. Runtime sampling, completion на loaded/unloaded chunks и target-server performance остаются открытыми; текущий WAL disk-reserve blocker не обходился и повторные runtime тесты не запускались.

Редкая структура не считается проверенной по маленькому spawn smoke. Нужны deterministic fixture placements по каждой семье, seed/region sampling, rotations, соседние чанки loaded/unloaded, bounds rejection/rollback и restart для BE.

## 5. WAL, checkpoint, compaction, индексы

Минимальный набор: append force до публикации, file lock, stable identity/digest/UUID ownership; target-specific projection; acknowledgement после sync LevelDB. Контролировать corruption, torn-tail evidence и poison/close. Stage37 проверял complete payload/CRC corruption, invalid magic, unrecognized tail, incomplete-tail recovery/evidence collision, sequence indexes/metrics/close; assertions28→36 относятся к разным snapshots.

Bounded encoder `MAX_FRAME=64MiB` должен отвергать overflow **до** backing-buffer growth; тесты exact limit/single/bulk overflow/non-growth/zero limit. Decoder проверяет frame bounds до allocation; NBT payload1MiB — другой предел. Compaction canonicalizes retained events **до** checkpoint publication, сохраняет full sequence watermark даже при gaps; in-memory compacted history устанавливается лишь после marker/truncate/directory durability. Иначе append после450,000-event checkpoint ломал следующий restart.

Исторические R16 ceilings per journal:25,000 placements/64MiB payload;100,000 anchor identities;100,000 applied chunks;100,000 UUID owners;250,000 target-index entries;450,000 events;256 targets per placement;worldKey256 UTF8 bytes и32MiB aggregate anchor/applied identity bytes. Invalid UTF8 reject,257-byte key/257-target placement reject до WAL publication. Boundary tests должны проверять append и checkpoint/WAL reopen одинаково. Event ceiling сначала пытается compaction; если authoritative state всё ещё превышает capacity, явный IOException, без TTL/LRU потери committed identity.

Поздний Stage51 вынес lookup/history на disk и добавил streaming/external compaction, но не означает бесконечную ёмкость. Актуальный source index quota320MiB заменил исторические64GiB; это не общий15GB disk budget. Recovery/compatibility snapshot limits, rebuild cost и maintenance reservation остаются самостоятельными gates. State125 выявил admission failure даже на пустом WAL. Экспортированный source уже имеет `acquireEmptyOpen` с16MiB heap reservation и повторный `hasNoRecoveryInput()` после получения lease; для WAL/checkpoint/marker с данными сохраняет полное replay reservation, lock и disk checks. Повторный constrained runtime после изменения отсутствует: требуется проверить empty initialization, гонку появления recovery input и сохранение полного бюджета при данных.

### Stage51 обязательная fault/scale матрица

WAL/checkpoint — authority; shards — rebuildable derived projection с versioned key/schema/manifest, проверенным watermark/generation. Полный контракт сохранён в ТЗ. Требуются:

1. Placements на1/256 targets до/после restart;257 отвергнут до публикации.
2. Crash после WAL force до shard updates: восстановить полный placement; multi-shard partial publication не трактовать как partial committed placement.
3. Failure после каждого temp-write/force/rename/directory-force; corrupt/truncate/remove/replace shard; rebuild только при достаточном authority; future watermark/mismatched generation reject.
4. UUID collisions между hash partitions после restart; anchor started/completed и applied digest после eviction/reload.
5. Checkpoint+marker+WAL+manifest crash windows; canonical full watermark, без renumbering. Не truncate только по filename/presence shards.
6. Concurrent same/different shard readers/writers: no lost updates и deterministic order; same-load coalescing; dirty entry durable до eviction; disk miss не force-load Minecraft chunk.
7. Disk-full/permission/checksum/schema/atomic-move/quota failure: fail-closed affected writes, actionable diagnostics, pause new generation, authority не повреждён.
8. Истории больше heap budget: bounded peak heap при open/replay/checkpoint/compaction/rebuild; не full-history list/Map и не загрузка всех placements/shards. Bounded bytes и shard count cache, external deterministic sort/merge.
9. WALv1–v4 и pre-shard checkpoint migration: restartable/idempotent, stable IDs/digests прежние, исходный WAL/checkpoint неизменён до verified new generation. Старый bounded implementation доступен до верификации.
10. Измерить cache hit/miss/resident bytes/count/load/rebuild latency/watermark lag/disk headroom; maximum shard size/count/fan-out/rebuild work и free reserve заданы.
11. Все existing regressions/contracts, exact-pin package, repeated replay/idempotency, **live** cross-chunk persistence с disk index, Stage50/default-world attachment, measured heap/disk quotas.

Дизайн от2026-12-01 называл весь Stage51 design-only; поздний код реализовал части. Наличие source/test или успешной малой fixture не закрывает эту полную матрицу и Nexuz soak.

## 6. Runtime, ресурсы, производительность и Bedrock

Цель — **Nexuz.ru**, AMD Ryzen7 5700X, CPU quota200%, RAM4096MiB total, disk15GB total,2 игрока, Pterodactyl, Java оператора, `start.sh`. Cloud/Codespace характеристики не заменяют цель. Проверять `java -version`, effective cgroup limits/usage, heap/native/metaspace/thread stacks/direct buffers/page cache; в диске учесть JDK/JAR/packs/logs/backups/WAL/temp/compaction и2–3GB reserve. Пробный профиль:1 compute worker, view6,tick-radius4,G1,512–2560MiB heap,2 visible processors; это стартовые настройки, не измеренный optimum. Исторический smoke Xmx4g/view4/maxPlayers1/триworkers без CPU quota не соответствовал Nexuz. Обсуждение100GB не меняет15GB.

[run-runtime-smoke.sh](PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-smoke.sh) принимает server/adapter JAR, ConfigPack, output и seed; runnable manifest ожидает `org.powernukkitx.JarStart`. Pack preflight проверяет13 fantasy features/scripts,12 biome definitions, distribution/cave extrusion/colors; deployment должен до boot выбрать `terra` для нужного мира. Output/workdir уникальны, failure сохраняет log/status/world. Smoke текущего кода не запущен заново ради реорганизации документации.

Порядок runtime certification:

1. Подтвердить artifact hashes, pack manifest и runtime/JDK; все addons/pack loaded, `terra` зарегистрирован **и прикреплён** к созданному world; проверить реальный terrain/biome provider.
2. Не менее **пяти разных durable target chunks за420с**. Наблюдать features, исходные anchors, target finalization, фактический LevelDB save и соответствующий WAL `ChunkApplied`; registered/prepared/apply-ready недостаточно. Контролировать demand/pending/inFlight/dependency progress и starvation.
3. Fresh-process restart того же сохранённого мира: реальные chunk records и BE/layers/entities читаются из LevelDB; WAL replay без duplicates, digest/UUID/ack согласованы. Normal shutdown/restart не заменяет crash injection.
4. Реальная Terra fixture: blocks+Sponge/inline canonical NBT+непустые inventory/loot+spawner/sign+entity intent+WAL+LevelDB+fresh process; root/nested и Mob Room через chunk edge. State108/110/111 controlled BE fixture не доказывала Terra ConfigPack capture. State119 loader conversion test и12 payloads четырёх Mob Room schematics не размещали структуру.
5. Multi-seed/multi-region sampling:биомы/terrain/rarity/distribution, surface/cave/water/floating structures, rotations/collision, borders, loaded/unloaded neighbors; lighting/heightmaps/physics/two Bedrock layers/water preservation и update ordering.
6. Failure/cancel/retry/disk-full/crash/compaction matrix; shutdown flush/drain, невозможность tick/publication entity до durable save, rollback, reload/idempotency.
7. Два игрока: отдельно обычная игра и exploration, TPS и tick p50/p95/p99/max, generation queue latency/throughput, CPU throttling, GC pauses/RSS/native/cgroup peak, disk growth/free reserve. Не менее60 минут под нагрузкой и6–24ч soak с повторными restart/replay. Размер workload/seed/area/operations фиксировать.
8. Человеческий Bedrock client проверяет внешний вид и взаимодействие:ходимость входов/лестниц/cave connections, inventory и loot, spawner delay/тип, signs/NBT, вода/layers/physics, spawn/activation, save/reload и отсутствие corruption. До такого протокола gameplay NOT ACCEPTED.

Фиксировать `level-settings.levelThread`: false — общий main-loop budget уровней/игроков/сети; true — каждый Level имеет owner thread и собственный tick. `Server#isPrimaryThread()` не является доказательством отсутствия synchronization/гонок; cross-level mutation проверять отдельно.20TPS/50ms — default, фактический budget `getNanosPerTick`, autoTickRate может замедлять Level. Сравнение производительности без режима threads/view/players/world/limits недействительно. При давлении замедлять новые заявки, сохраняя прогресс dependencies/saves/recovery, а не отбросив durability.

## 7. Датированные результаты из Markdown-аудитов

В таблице run — GitHub Actions `https://github.com/fjdjkd619-source/PNXRTP/actions/runs/<run>`; это идентификатор первичного лога, не новая проверка доступности/retention артефакта. Полные исходные отчёты доступны по immutable Git-ссылкам в разделе9, включая контекст неуспешных/pending runs.

| Дата / snapshot | Результат и граница |
|---|---|
|2026-11-28 early candidate|OpenJDK/javac21.0.12.1; independent core12 classes PASS; отдельная серия11×10=110 PASS.22 patches parse,13 ZIP CRC/readability PASS. Несогласованное число classes отражает разные серии, не110 executions каждого из12 |
|R12/R13|18 suites×10=180/180;R13×6=108/108 PASS; Stage27 WALv4 roundtrip/v3 compatibility/UUID/save-failure rollback;Stage28 physics order/dedup/scope;Stage29 aliases;Stage30 exactly-once diagnostic/original exception;Stage31 manifest duplicate/evidence;Stage32 suppressed-close failures.25 patches parse,synthetic overlay parity. Не runtime |
|R14 manifest|Archive `PNX-Terra-stages1-36-unified-candidate-2026-11-28-r14.zip`:18 Java21 core suites,BE/entity/runtime/delegate contracts PASS,27 patches parse,shell PASS. Stage36 deferred lifecycle included; Terra capture/physics тогда fail-closed; source candidate, do not deploy |
|R15 audit `a368f825a3890fde0dea13dfa8d13d29101bcbf4`|277 tree entries/230 files,50 source Java/19 tests/27 patches. Source-equivalent run46146027245 on `26f73b2c4d12a4cc425bcf7458655ea59bb275ff`:18 suites,Stage37 28 assertions PASS. F01 Stage7/18 overlap иF02 отсутствовавшая37–42-chain позже устранены; F03 full-build,F04growth,F05physics,F06water,F07spawn,F08content/bounds,F09aliases/diagnostics — отдельные gates |
|R15 `0f1d6508b57581d4825e9e4591f163512e3ef69e`|Run46146537903 SUCCESS:bounded encoder,Java21 platform-neutral+PNX contracts+Stage36fixture+shell/parse. Исправляет allocation до frame limit, не весь WAL growth |
|R15 `adc59b3a224bc4a9d3c19c752200074131d0e7a7`|Run46147409727 SUCCESS:exact PNX chain,Stage37–42 parity,contracts;Stage37 36 assertions,encoder6. Stage11/18/36 rebased; не Gradle |
|R15 follow-up|Run46150102841 Java21 job SUCCESS; clean exact Stage1–42 application позднее PASS. Первой full-Gradle попытке мешал Terra `validateAccessWidener:java.nio.file.ClosedFileSystemException`; до этого Java compilation error не было. Это не успешная full build |
|R15 `61e60d573217793d62747266e76538c9a9132f68`|Run46174452474 SUCCESS,48с,JDK21,tests excluded `-x test`; Stage1–47+48 overlay compile/package.90 JAR (3primary+87PNX deps); ConfigPack не включён, release BLOCKED |
|R16 `a7abb37aa9a39568a58854c36b543e0299aa6e53`|Core run46536034230,Stage50 run46536034166 SUCCESS.25 platform-neutral+adapter contracts;36 patches parse;Stage1–42/47/48 exact application.31 YAML,2JSON duplicate-detection,8Python,1XML,0TOML,32runnerrefs,26bash;manifest0.9.21/13features/13structures/12biomes. Historical R15 unchanged `49f97af9611b2759faa83cf43407092a4b5ae330` |
|R16 `75fcc53be24c239cbfe3263763e4e6be05a5b73d`|Run46539539222 compile/package SUCCESS до corrective compaction/UTF8 changes. Не доказательство исправленного code |
|R16 `f1a84d618f26eef9df3a5cd9aefad5b5a8e7c9fc`|Run46548574410 corrected compile/package SUCCESS;46548574332 Stage1–47 apply SUCCESS;46548574258 26platform-neutral+contracts SUCCESS. Tests separate, Gradle excludes tests; no live certification |
|R16 Stage3 `019a735d4abbb0793bc15e4c46c950e84b917d50`|46578771879 26suites/contracts SUCCESS;46578771904 compile/package SUCCESS with `-x test`;46578772085 exact Stage1–47 SUCCESS (full build applies1–48+migration+catalog+checkpoint parity). Separator/negative ordinal identity boundaries tested; archived smoke is historical |
|2026-12-02 BUILD-001 `9f4ad84f9ab374c0e83514abaaf0eef472d565b7`|`test-required`46743809628 SUCCESS exit0,13checks;`build`46743810139 **IN PROGRESS**, exit unknown at capture. Step1 BLOCKED. Нельзя дописать незафиксированный финал |
|Standalone audit source `f75d7e72fbcc4dd33e16f67355b75363b67bacef`|46915320442/job143581598451 FAILURE,5unresolved symbols/13warnings. Core test progress1420 не было final PASS. Initial63overlayJava/31tests/36patches;Core4757Java;13features/13scripts/12biomes,45packfiles. Нет пакета runnable Terra из compile-only source set |
|Standalone FINAL Stage1 `c88597059902a6896825adb7cb734fac59799e2c`|46935022196/job143654199350 FAILURE в `compileTerraIntegrationJava`:PNXPlatform twice,PNXBlockType,PNXEntity,PNXItemStack missing;13warnings. Diagnostics15636248405:Core1442tests,0fail/errors/skips. Stage1 **COMPLETE/ACCEPTED как аудит baseline**, Stage2 authorized; не integration-build PASS |
|Standalone Core `94366754702c88cdeea4a2f6316a6785c1099251`|46867200688 Java25 build/test/JAR SUCCESS;artifact15596329545 runnable;test-report15597071504=1442tests,0fail/errors. Server provenance USER-CONFIRMED exact source+Java25; independently measured installed-byte SHA отсутствует |

Дополнительные отрицательные baseline факты: original PNX `c574993…` не собирался из-за camera Protocol Beta7 API mismatch; successor `ff86b15d18e3699459c7913eb1ebec16521b7ad0` + unmodified PNX-Terra1.0.0 Java21 baseline PASS; floating `nightly-SNAPSHOT` adapter baseline получал Java25 class files и FAIL. Ни один baseline не включал candidate overlay. Terra baseline6.6.1 был PASS отдельно.

### Артефакты и контрольные суммы из Markdown

| Источник | Артефакт / size bytes | SHA256 |
|---|---|---|
|R15 run46174452474|ZIP `pnx-terra-r15-jars`,ID15275510935|`a2191f7eb0edfdd444222ec1809b707b4d9149e56d553bad38b597440f51cdc6`|
|тот же|adapter/PNX-Terra-1.0.0.jar 11,912,188|`cf7b9d4ce89ec4796aa5baffeea51e1a0803760d0cf9442a9087ef4777a5dfb8`|
|тот же|pnx/powernukkitx-nightly-SNAPSHOT.jar 9,792,794|`8d6888aa3542d91d1f21664ca9035dcf7417cc5fb169f9cf5b313cfad379ed01`|
|тот же|terra/Terra-common-6.6.1-BETA+016961c-shaded.jar 11,645,474|`67e1e48f1ead288699c493ec5c1f47c4c9c859ecf2eaa3d5fe6027359719fe6e`|
|R16 corrected46548574410|ZIP pnx-terra-r16-jars|`420307c66883483891b0037c77a38593c4ba841090e96f0303c223b0aa4d8b2e`|
|R16 Stage3 adoption46578771904|ZIP108,997,875|`e6d100b9597d5882b509d88175e6955db232a8311fa5207c038a09d75dcea460`|
|Stage1 inspected historical R16|ZIP ID15547670410,109,039,442|`fa6323f90287382ac17c16a269f716844abd62c378528e9e3f414fa07bd4897c`|
|тот же|pnx/powernukkitx.jar|`71a01e95780de72775f9b89c0a71fde28a84b08db25a09ba008f7e464e913ef2`|
|тот же|Terra-common-6.6.1-BETA+016961c-shaded.jar|`785fae10ccf38e7d3b4dedeb1801946bdd915630d6285815ff746b32af1eb555`|
|тот же|PNX-Terra-1.0.0.jar|`82981acc93956a5a4ab9ecc772efec00648ae24ee2ab5a06fabd122f7d0cd48a`|
|Standalone46867200688|artifact15596329545 runnable powernukkitx.jar|`37177ad890ff197b554c34ccdca9e41682fd5ec95171345f286306e847ae9525`|
|тот же|artifact ZIP|`12d928cc1d18eef78ac010ea11864d96f1c746d0895c5b0d859d6843be960dc3`|
|state124 Core|97,653,257|`12bd8e676db623b9865e0ad938ecf3c79213e8295260c8b4c9c3e88069da9f49`|
|state124 Terra target|11,647,305|`446d6cd3bf84af4c7a3a66ea1ab2fa8b5740286952790c35ebe1640453e92496`|
|state124 Adapter scratch|12,084,027|`aa2a60129787402435d2095ee65607ba18ef5502ac57b8b08759dbca5231eb65`|

Historical R16 manifest: nightly-SNAPSHOT,Main-Class `org.powernukkitx.JarStart`;git.properties branchR16,upstream `PowerNukkitX/PowerNukkitX`,commitc574993,dirty=true. Standalone artifact:branchpnx-core-standalone,commit9436675,dirty=false. Это provenance конкретных binaries, не installed-server equality.

### Исторические инфраструктурные ограничения и исправления аудита

BUILD-001/STEP-1-OPEN-ITEMS сохраняют: branch-protection API403; workflow сообщает ошибки, но не отвергает уже принятый push. Daily `test-full-report` schedule был deferred, поскольку default branchmain, инфраструктуру там не добавляли; были только pull_request/workflow_dispatch. Full nonblocking report не заменяет required-test gate/runtime. Tester/reviewer BUILD-001 не записаны/не назначены. Проверочная команда run46743810139:

```bash
bash candidate/PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh \
  --pnx "$GITHUB_WORKSPACE/pnx" --terra "$GITHUB_WORKSPACE/terra" \
  --adapter "$GITHUB_WORKSPACE/adapter"
```

Stage1 промежуточные HEADs `6ac13a78c6c23859ae513fe3d9401fa26d4c821e`, `a0dc24c601802d546a8da9238943ca13ba252341`, `3ea59b8f4ed0fd58f49a195996951e8bc2f3ddfd`, `56ec1e04d7e1e65e20728886c57e95c7eda7130f` сопровождались audit-only/hygiene изменениями без fresh run. На56ec1e04 API показывал0runs/checks/statuses; push-trigger наличие не доказывало фактический run. FINAL section с c885970 и46935022196 supersedes эти pending статусы.

R16 transfer audit на `b2a0b05aba07e1a467d41e6ab6782edcef14bbc0`:все437tree paths/367blobs присутствовали, oldCore не подменял standalone. Отличались `.gitignore`,TerraGenerator,PnxEntitySpawnIntentApplier,PnxGenerationJournalRuntime. Pinned adapter имел19Java,overlay63,9common/10missing:PNXPlatform,TerraPlugin,PNXBiomeDelegate,PNXBlockType,PNXEnchantmentDelegate,PNXEntity,PNXItemDelegate,PNXItemMeta,PNXItemStack,PNXItemHandle. Они существовали в upstream/историческом JAR, но отсутствовали во входах тогдашней compatibility CI. Старый live PNXEntity намеренно не возвращать вместо staged contract. Stage2 перенёс bootstrap/items/biomes/blocktype и strict resolver; первые source implementation progress записи не имели compile PASS. Последующие state124 результаты отделены выше.

Final standalone ancestry freeze:58commits ahead/0behind9436675;5,092Core paths без пропусков;9Core source/build adaptations+1lifecycle source. `.env/.env.*` ignore восстановлен,`.env.example` разрешён,no tracked secrets; ранние утверждения об отсутствии ignore superseded. Независимый installed server hash остаётся deployment gate.

R16 исправления test/tooling:Comparator import в PlacementDigest; Stage15 fixture больше не зависит от generated deny-all catalog; fully-qualified Terra BlockState в delegate stub; entity stub моделирует client publication `activateAfterGenerationCommit`; Stage50 layer/UUID assertions синхронизированы с source; дваStage36 malformed hunk counts исправлены; Stage50 workflow self-reference переведён наR16; installer newline/whitespace-only blank lines; concrete land biomes имеют discovery features; fantasy dynamic expressions=0 требуют отдельно от upstream206. Это причины конкретных PASS после FAIL, не независимые runtime proofs.

## 8. Окончательное решение о готовности

Закрытие генератора требует одновременно:

- Воспроизводимый clean exact-source build Core/Terra/Adapter+полный packaged ConfigPack с проверенными manifests/JAR/hashes и поддержанной toolchain без скрытого scratch-only допущения.
- Выполненные regression/API/contract/integration gates на тех же итоговых исходниках; отсутствие missing mapping/placeholder/default substitution и необъяснённых skips.
- Полный функциональный каталог из ТЗ (включая≥60биомов/≥150структур), доказанная достижимость/распределение и terrain/climate/season/weather/cave/water semantics. Частичные13roots/12biomes не закрывают контент.
- Реальные cross-chunk placements и все dependencies durable до sealing; deterministic replay/projection; корректные states/layers/BE/NBT/nonempty inventory/loot/entity rollback/activation/physics.
- Пять targets/420с, fresh-process save/reload/replay и fault/crash/compaction/storage matrix без lost committed data/duplicate activation.
- Измеренные2player/60min/6–24h и ресурсы Nexuz15GB/4096MiB/200%, диагностика/disk reserve/shutdown.
- Человеческая Bedrock-приёмка с сохранёнными результатами.

Сейчас открыты: state1230/5; state124 SIGTERM unknown; повторная runtime-проверка source-исправлений state125 empty-WAL admission и shutdown units; actual Terra capture→save/reload/loot/Brushable; dynamic/runtime bounds world sampling; полный контент; долгий constrained/Nexuz и Bedrock. Компиляция, контракты и static inventory эти gates не закрывают.

## 9. Происхождение и воспроизводимость

Ниже точные исходные документы на базе консолидации. Это immutable Git paths, не ссылки на удалённые файлы рабочего дерева. В них сохранён исходный полный контекст, промежуточные противоречащие статусы, команды, исключения и artifact identities для повторного расследования. Технические факты перераспределены по разделам этого документа; полный исходный текст не дублируется механически.

- [BLOCK-ENTITY-UPSTREAM-API-AUDIT-2026-11-28.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/BLOCK-ENTITY-UPSTREAM-API-AUDIT-2026-11-28.md)
- [BUILD-R15-COMPILE-ONLY-2026-11-28.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/BUILD-R15-COMPILE-ONLY-2026-11-28.md)
- [DELIVERABLE-MANIFEST-2026-11-28.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELIVERABLE-MANIFEST-2026-11-28.md)
- [FANTASY-STRUCTURE-STATIC-AUDIT-R15-2026-11-30.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/FANTASY-STRUCTURE-STATIC-AUDIT-R15-2026-11-30.md)
- [FULL-AUDIT-STAGES-1-42-R15.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/FULL-AUDIT-STAGES-1-42-R15.md)
- [INTEGRATION-GATE-2026-11-28.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/INTEGRATION-GATE-2026-11-28.md)
- [R16-AUDIT-2026-12-01.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/R16-AUDIT-2026-12-01.md)
- [R16-WAL-RETENTION-AND-COMPILE-2026-12-01.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/R16-WAL-RETENTION-AND-COMPILE-2026-12-01.md)
- [STAGE1-AUDIT-2026-12-02.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE1-AUDIT-2026-12-02.md)
- [STAGE2-API-COMPATIBILITY-2026-12-02.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE2-API-COMPATIBILITY-2026-12-02.md)
- [STAGE26-TICKET-ORDINAL-INVARIANT-2026-11-28.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE26-TICKET-ORDINAL-INVARIANT-2026-11-28.md)
- [STAGE3-ADOPTION-2026-12-01.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE3-ADOPTION-2026-12-01.md)
- [STAGE51-DISK-BACKED-INDEX-DESIGN.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE51-DISK-BACKED-INDEX-DESIGN.md)
- [STANDALONE-CORE-PORT-PLAN.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STANDALONE-CORE-PORT-PLAN.md)
- [STANDALONE_CORE_BUILD_MATRIX.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STANDALONE_CORE_BUILD_MATRIX.md)
- [STRUCTURE-COMPATIBILITY-R15-2026-11-29.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STRUCTURE-COMPATIBILITY-R15-2026-11-29.md)
- [TERRA-STRUCTURE-BLOCKENTITY-CAPTURE-AUDIT-2026-11-28.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/TERRA-STRUCTURE-BLOCKENTITY-CAPTURE-AUDIT-2026-11-28.md)
- [VALIDATION.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/VALIDATION.md)
- [build-tasks.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/build-tasks.md)
- [BUILD-001.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/validation/evidence/BUILD-001.md)
- [STEP-1-OPEN-ITEMS.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/validation/evidence/STEP-1-OPEN-ITEMS.md)

### Scheduler barrier compaction — 2026-12-19

`TargetBarrier` хранит границы прямоугольника и count вместо persistent expected `TreeSet`; completed anchors кодируются row-major `BitSet`. Геометрия/порядок сохранены, публичный `expectedAnchors()` строится из того же envelope. Повторная регистрация пропускает повторную durable lookup: начальная recovery lookup выполнена при создании barrier, live markers доставляются reverse index. Это уменьшает объектный граф и повторные чтения, но не fan-out anchors и не общий reverse index. Stage17 compare-to-reference geometry assertions прошли; WAL lifecycle не завершён из-за известного physical disk reservation gate.

Уточнение bound biome blending: pinned `WhiteNoiseSampler` выдаёт `(m·2^-51)-1`, `m∈[0,2^52−1]`; значит ненулевой raw value имеет абсолютную величину минимум `2^-51`, а абсолютный максимум ≤1. В pinned Box–Muller `s=v1²+v2²` для принятого сэмпла удовлетворяет `2^-102<=s<1`; `|v1·sqrt(-2 ln(s)/s)|<12`. Для ConfigPack blend amplitude 30 integer displacement per axis ≤359 blocks; feature origin offsets `[0,15]` дают selection coordinate chunks ±23. Это устраняет ранее записанное утверждение о бесконечном Gaussian displacement. Само по себе оно не доказывает всю biome-provider neighbourhood или route/root/nested-bounds closure, поэтому не уменьшает dependency envelope.

### Bounds-generator reach invariant — 2026-12-19

The generated `maxHorizontalReach()` must include every admitted profile, including roots carrying finite `RUNTIME_BOUNDED_FALLBACK` evidence. The runtime guard is what makes such profiles finite; filtering them from the planner horizon would permit target finalization before valid ±256 writes. Regression coverage now inspects freshly generated Java; the regenerated 236-root catalog was compiled and a runtime probe returned 256. The generator no longer differs from checked-in catalog reach semantics.
