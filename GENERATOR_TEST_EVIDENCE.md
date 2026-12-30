# PNXRTP — доказательства проверок генератора

## Климат с PNX biome registry — 2026-12-19

- Controller получает Terra biome по координате и читает `temperature`/`downfall` из PNX `Registries.BIOME` через `PlatformBiome` handle; это Bedrock biome mapping. Если mapping отсутствует, остается старый deterministic ID-based fallback. Seasonal winter precipitation теперь использует уже сдвинутую effective temperature.
- Проверки валидируют NaN/range отказ, различие влажных/засушливых mapped climates и увеличение зимних осадков при прохождении порога замерзания. JDK25 pinned adapter `testClasses shadowJar`: BUILD SUCCESSFUL; `SeasonalClimateModelTest`: PASS; adapter main suite: 13/13 PASS.
- Adapter artifact 12,105,440 bytes; SHA-256 `325d9063b6594575322a50308ab27756a5f06fb3195b5cc5e71183bf385cfd0f`. Это не доказывает реальный Bedrock packet/снег на поверхности, физику сезонных блоков, LevelDB persistence или target-server acceptance.

## Yellowstone Terra/Bedrock climate mapping — 2026-12-19

- Direct inspection of pinned PNX registry with JDK25 JShell found `minecraft:taiga` = temperature 0.25/downfall 0.8, while `minecraft:plains` = 0.8/0.4. Pinned ConfigPack Yellowstone inherits `ENVIRONMENT_LAND_CONTINENTAL_HUMID` at 0.8/0.4 but delegated to taiga. The disposable pack installer now changes that one delegate to plains and remains idempotent.
- Reapplied installer twice and ran all 13 native route checks and config-only smoke: PASS. Input validation now confirms manifest `0.9.23` (`yaml=67 json=55 python=15 toml=1 xml=286 runner_patch_refs=40`). No bedrock client or live world was used; geothermal appearance/weather remains unverified in-world.

## Native RED_DESERT_WELLS route — 2026-12-19

- Existing ConfigPack root `RED_DESERT_WELLS` is now enabled through `DRY_PALM_FOREST` inheritance and `FANTASY_CANYONLANDS`. Validator resolves it to the pinned `red_desert_well.tesf`, verifies the `TOP` surface locator, PADDED_GRID width 100/padding 45, and both unique biome links. No duplicate TESF/feature file was created.
- Installer run twice; native biome route validator, `--validate-config-only`, and input validation passed with manifest `0.9.24`. The last Stage50 global bounds inventory (236 roots, zero deny-all) still applies because only biome feature references changed. We have no measured placement frequency, generated-world view or terrain-fit result for these routes.

## Native bee-nest and honey postprocessing route — 2026-12-19

- `FANTASY_MOSS_GROTTO` now references existing ConfigPack `LARGE_UNDERGROUND_BEE_NESTS` at `landforms` and `HONEY_DRIPS` at `postprocessors`. Validation confirms feature roots point to pinned `large_bee_nest.tesf` and `honey_drip.tesf`; honey drips require an existing `minecraft:bee_nest`; nest grid remains width 85/padding 45.
- Native route/structure validator, config-only smoke and input validation passed with manifest `0.9.29`. This is dependency/configuration proof only; no generated-world frequency, transactional placement, block-entity state or Bedrock rendering was measured.

## Pinned Core/Adapter build и все 13 native biome routes — 2026-12-19

- Полный тест pinned PowerNukkitX Core под Temurin JDK 25: Gradle 9.9.3 `test`, BUILD SUCCESSFUL, 1,442 tests / 272 suites / 0 failures / 0 errors / 0 skipped. Сборка `shadowJar` успешна; 97,653,299 bytes, SHA-256 `90e000aa78674f63983ea092765940c1afd6374faa7c25bbc0ae0c189bd4ab4e`, Java class major 69.
- Pinned adapter `testClasses shadowJar`: BUILD SUCCESSFUL; 13 main-based adapter tests PASS. JAR SHA-256 `046874f2234b14b46c23dd99390bb8cd97f390d96390ef08b1a83e629f66b220`.
- Расширенный `test_native_biome_routes.py` проверил 13 профилей — климатические bucket’ы, островные `ARCHIPELAGO`/`FROZEN_ARCHIPELAGO` и редкий spot выбор `ALIEN_MARSH`/`YELLOWSTONE`. Валидируются единичность маршрута, concrete YAML/color, inheritance closure, nested feature resolution, специфичные ecology/terrain/palette и неповторяющиеся signatures. Полный список PASS и `run-runtime-smoke.sh --validate-config-only` завершился `profiles=13`, `features=14`, `structures=14`.
- `validate-project-inputs.py`: PASS (`yaml=67 json=55 python=15 toml=1 xml=286 runner_patch_refs=40 manifest=0.9.23`); seasonal wiring integration contract: 8/8 PASS при корректном candidate path.
- Это pinned компонентная сборка и конфигурационная проверка, не live Terra terrain, not frequency sampling or target server acceptance. Runtime placement/save/restart, full ≥60/≥150 R16, Bedrock QA и Nexuz 4 GiB/CPU200% остаются открытыми.

## Новое доказательство — четыре native biome route profiles (2026-12-19)

- Installer batch `MARSH`, `SWAMP`, `GALLERY_FOREST`, `RED_DRY_PALM_FOREST` использует pinned ConfigPack definitions. На disposable ConfigPack copy: два последовательных применения успешно; hashes climate-distribution и выбранных source definitions стабильны между прогонами. Проверены точный climate bucket, ID/color, distinctive terrain/features и для red-palm — наследуемый `DRY_PALM_FOREST` tree/butte profile.
- `validation/run-runtime-smoke.sh --config-pack <copy> --validate-config-only`: PASS, вывод `features=14 structures=14 native_profiles=13`. `validation/validate-project-inputs.py --repo-root /workspace/PNXRTP`: PASS (`yaml=67 json=55 python=14 toml=1 xml=286 runner_patch_refs=40`). `bash -n` для изменённых shell scripts и `git diff --check`: PASS.
- Scope: config-level link/inheritance assumptions and installer idempotency only. Не выполнялись build pinned Terra/Adapter, runtime biome distribution sampling, target resource test или Bedrock client review; результаты не закрывают R16 content/runtime gates.
- Follow-up climate-model regression: identified that newly integrated `GALLERY_FOREST` (maritime-wet) and `RED_DRY_PALM_FOREST` (inherits xeric `DRY_PALM_FOREST`) fell through to generic climate heuristics. Added explicit profiles and regression checks. ECJ 3.41.0 Java 21 isolated model/test compile and `SeasonalClimateModelTest`: PASS; `test_seasonal_climate_integration.py --candidate ...`: PASS. No real-world climate or player weather runtime was measured.
- Added and exercised `test_native_biome_routes.py`: verifies per-profile climate route, map color, acyclic inheritance closure, nested feature reference resolution, terrain/ecology/palette expectations, and unique signatures for these four profiles. Config-only smoke reports inheritance closure 7/7/7/9 and 55/65/57/60 feature refs, PASS. This targeted proof does not replace the all-content Terra runtime sample.

## Core regression continuation — Java 21 runtime boundary (2026-12-19)

- `run-core-tests.sh` source set compiled with Eclipse Compiler 3.41.0 at Java 21 against the pinned PNX build classes/dependencies, with ECJ lint incompatibilities removed. All tests executed before `SpongeSnbtParserTest` passed, including the corrupt-WAL open lease, disk-backed capacity, scheduler, finalization, recovery, water physics and bounded placement suites.
- Runner stopped with `UnsupportedClassVersionError` at pinned `org.powernukkitx.nbt.tag.CompoundTag` v69, because only Java 21 runtime is present. Recompiling the pinned NBT source group for Java 21 in tmpfs and putting those class files first on the isolated test classpath let `SpongeSnbtParserTest` pass; `Stage31BoundsCatalogValidatorTest` also passed separately. This compatibility fixture does not verify the exact Java25-built Core NBT binaries.
- Full command exit remained 1; strict JDK javac/lint, JDK25, actual server launch and native disk runtime requirements remain open. Tests were in RAM-backed tmpfs and do not model target server disk quota.

## Область и правила чтения результатов

Этот документ систематизирует все **64 TXT-источника** из `PNX-Terra-stages1-36-unified-candidate/validation/` на исходном коммите **`89ccc25272d96ada24a50cfc2eabb16c25f27ea1`**, включая машинный манифест `SHA256SUMS.txt`. Полный текст каждого исходного доказательства доступен по точному Git permalink в реестре ниже; это сохраняет воспроизводимость исходных stdout, списков путей и контрольных сумм после удаления отдельных отчётов. Манифест остаётся функциональным файлом. Ссылки на его историческую редакцию относятся именно к указанному коммиту, а не к обновлённому манифесту рабочего дерева.

Даты `2026-11-28` в именах — метки отчётов. Они не доказывают время каждого запуска: например, R15 содержит отдельный workflow и проверяемый коммит. Если SHA проверяемого кода, timestamp, число assertions или полный upstream checkout не указаны, они остаются **неизвестными**. Коммит хранения отчётов не следует выдавать за коммит тестируемой программы. Сходные отчёты могут описывать один и тот же запуск; их результаты здесь не суммируются в вымышленное общее число тестов.

Виды доказательств различаются:

- **Синтаксис:** `git apply --stat` и `bash -n`; не применение патчей и не выполнение скриптов.
- **Независимый core:** компиляция source overlay и main-based suites; не весь PowerNukkitX Core и не Gradle build всех upstream.
- **Контракт:** компиляция/поведение с узкими API fixtures; не проверка полного upstream API и не Bedrock.
- **Synthetic apply:** применение к искусственному дереву с проверенным контекстом; не чистый exact-ref checkout всех компонентов.
- **Компонентная сборка:** конкретные Gradle targets с указанным JDK, не обязательно aggregate build или release candidate.
- **Runtime:** реально запущенный сервер. Загрузка плагина, terrain, завершение features, durable target и new-process replay — разные gates. Ни один такой промежуточный результат не заменяет Bedrock gameplay и Nexuz acceptance.

Методика, команды повторения и незакрытые gates находятся в [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md); состояние проекта и приоритеты — в [CODEX_RECOVERY_STATE.md](CODEX_RECOVERY_STATE.md), [PROJECT_EXECUTION_LEDGER.md](PROJECT_EXECUTION_LEDGER.md) и [PROJECT_COMPLETION_ROADMAP.md](PROJECT_COMPLETION_ROADMAP.md). В рамках консолидации эти старые тесты, сборки и runtime не запускались повторно.

## Независимые core suites: R4–R15 и bounded fallback

### Базовый набор Stage15–25

Результат `CORE-TESTS-OUTPUT.txt` и редакций R4, R5, R6, R7, R8 побайтно одинаков: **11 suites PASS**:

| Suite | Результат / точное число assertions, если указано |
|---|---|
| Stage15AdapterGuardContractTest | PASS |
| Stage16JournalTest | PASS |
| Stage17DependencySchedulerTest | PASS |
| Stage18FinalizationTest | PASS, 16 assertions |
| Stage19RecoveryTest | PASS, 11 assertions |
| Stage20StressTest | PASS, 14 assertions |
| Stage21StateBridgeTest | PASS |
| Stage22IntentJournalTest | PASS |
| Stage23WaterPhysicsTest | PASS |
| Stage24DiagnosticsTest | PASS |
| Stage25IntentFinalizationTest | PASS |

`BOUNDED-FALLBACK-TESTS-2026-11-28.txt` и `CORE-TESTS-FINAL-2026-11-28.txt` — одна побайтная запись **ROUND 1–10**, в каждом из которых этот набор проходит полностью: **110/110 suite executions**. Строки десяти одинаковых раундов заменены здесь матрицей и диапазоном раундов; список suite и assertions сохранён выше. Это не 110 отдельных JUnit test cases и не два независимых десятикратных прогона.

`REPEAT-TESTS.txt` сообщает «11 suites × 10 rounds = 110 suite executions». Более подробный `REPEAT-TESTS-2026-11-28.txt`: OpenJDK **21.0.12.1**, команда `./validation/run-core-tests.sh`, флаги **`--release 21 -Xlint:all -Werror`**. Девять последовательных полных раундов дали 99 executions, десятый отдельный — ещё 11; всего 110/110. Дополнительная регрессия проверяет, что принятый in-flight dependency anchor не отправляется повторно retry loop, с ожиданием нескольких **250 ms** retry intervals. После **обоих исправлений Stage17** отдельно записаны 3 полных прогона / **33 PASS**. Harness исключал adapter/upstream-dependent classes; пересечения этих 110 результатов с другими логами не установлены.

### Изменения между редакциями

| Отчёт | Зафиксированный результат и отличие |
|---|---|
| CORE R9 | 11/11 PASS за запуск, 10 полных запусков = 110/110. Stage17 содержит Stage26 ordinal uniqueness assertion. Stage19 ещё 11 assertions. |
| CORE R10 | Stage1–26, OpenJDK21, strict javac; 11/11 suites × 10 runs = 110/110. Ticket/record ordinal mismatch отклоняется; rejected commit остаётся abortable; replay ordinal сбрасывается в 0 с сохранением idempotent journal identity. |
| CORE R11 | 11/11 PASS, OpenJDK21/strict javac. Дополнительно mismatch ticket/PlacementKey ordinal отклоняется **до WAL append**, sequence не меняется, ticket abortable. Число повторов не указано. |
| CORE R12 | Run01–Run10: каждый **18 suites PASS**; 180 suite executions по явно перечисленным раундам. Имена suites в этом коротком отчёте отсутствуют. |
| CORE R13 | 18 suites × 6 раундов = **108/108 PASS**, каждый раунд перечислен. Stage19 теперь **12 assertions**; Stage18 16 и Stage20 14. |
| CORE R14 | Одна перечисленная последовательность **18 PASS**, Stage19 12 assertions; число повторов не указано. |
| CORE R15 | Independent Java21 source-overlay validation **PASS** на `26f73b2c4d12a4cc425bcf7458655ea59bb275ff`, [workflow 46146027245](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46146027245). 18 перечисленных suite, strict javac. Здесь есть **Stage37WalRecoveryTest (28 assertions)** вместо Stage29PropertyAliasTest из списка R13/R14. |

Набор R13/R14 — базовые 11 выше, но Stage19=12, плюс `Stage27EntitySpawnFinalizationTest`, `Stage27EntitySpawnJournalTest`, `Stage29PropertyAliasTest`, `Stage30StageGuardTest`, `Stage32CloseSequenceTest`, `Stage28PhysicsBatchTest`, `Stage31BoundsCatalogValidatorTest`. R15 сохраняет остальные 17 и заменяет Stage29 на Stage37. Из различия нельзя делать вывод, что Stage29 не работает: его просто нет в перечне данного запуска.

R15 явно **не покрывает** полные upstream PNX/Terra/adapter Gradle builds, clean upstream application полной patch chain, live generation, crash/restart replay, Bedrock persistence и runtime certification. Позднейшие результаты не превращают этот исторический snapshot в интеграционный PASS.

## Контракты Adapter, BlockEntity, NBT и lifecycle

### Read delegates и runtime compile

В восьми побайтно одинаковых `DELEGATE-CONTRACT` отчётах (без R, R4–R8, R13, R14) зафиксированы `PNXDelegateContractTest: PASS` и Java21 contract compile block-state/chunk/block-entity read delegates: PASS. В восьми одноимённых `RUNTIME-CONTRACT` версиях зафиксирован только **`PnxGenerationJournalRuntime Java 21 contract compile: PASS (Level.isChunkGenerating API)`**. Слово Runtime в имени файла не означает запуск игрового сервера; счётчик behavioral tests там отсутствует.

### BlockEntity и NBT

| Snapshot | Точно перечисленные PASS |
|---|---|
| PNX-BE R5 | PnxBlockEntityNbtContractTest |
| PNX-BE R6, R7 (одинаковый текст) | PnxBlockEntityNbtContractTest; PnxBlockEntityIntentApplierContractTest |
| PNX-BE R8 | Предыдущие два; PnxStagedSignContractTest; PnxStagedSpawnerContainerContractTest; Java21 compile с `--release 21 -Xlint:all -Werror` |
| PNX-BE R13, R14 (одинаковый текст) | Те же четыре названных PASS, без повторения подробностей R8 |

Уникальная детализация R8: pinned little-endian NBT contract; identity/coordinate checks; **SHA-256 intent marker**; неизменность source tag; отказ при подмене payload hash и trailing bytes; отображение `text0..text3`; registry mapping spawner entity и **все Terra MobSpawner properties, включая Delay**; неизвестные entity IDs fail closed; serialization container slot/item в PNX `Items` list; replay с тем же marker идемпотентен; type collision отвергается; rollback после PNX-подобной factory, проглотившей exception конструктора подкласса после base registration. Stage25 отдельно проверяет Level-scheduler dispatch, durable save до возврата scheduler heartbeat и rollback при сбое этого early save.

Ограничение R8 прямо сохранено: **узкие API stubs**, без полной Cloudburst NBT dependency, полной PNX/Terra compile и Bedrock runtime. Успешные четыре контракта не доказывают реальный non-empty loot/container save/reload.

`PNX-SPAWNER-DELAY-PATCH-CHECK-2026-11-28-R8.txt`: проверен `PowerNukkitX/PowerNukkitX@c57499365737654eca32df008751ef6bca5af142`, `src/main/java/org/powernukkitx/blockentity/BlockEntityMobSpawner.java`; `loadNBT` exact context **line70**, `saveNBT` **line201**. `22-stage22-pnx-spawner-delay.patch`: синтаксис PASS и hunk context PASS по exact upstream excerpts; изменение читает/пишет short NBT **`Delay`** для сохранения `Terra MobSpawner.setDelay` через chunk save/load. Полной Core compile этот отчёт не содержит.

### Entity Stage35–36

`ENTITY-SPAWN-CONTRACT-2026-11-28-R13.txt` содержит `PnxEntitySpawnIntentApplierContractTest: PASS`. `STAGE35-PATCH-APPLY-2026-11-28-R13.txt` уточняет: Core rollback patch разобран и применён к synthetic `Entity.java` с exact `close()/close(boolean)` context, исследованным в PNX `c574993` и `ff86b15`; adapter patch применён к чистому **synthetic R12** дереву; `PnxChunkHandle.java` и `PnxEntitySpawnIntentApplier.java` побайтно совпали с R13 overlay; contract PASS на Java21/strict javac. Полного clean upstream checkout, Gradle build и live server не было.

`STAGE36-VALIDATION-2026-11-28-R14.txt` сохраняет отдельный lifecycle результат: до save entity отсутствует в chunk entity map; save staging добавляет только в chunk; после durable save confirmation активирует Level ticking и публикацию клиентам. Stage27 regression проверяет порядок **apply → chunk save staging → synchronous durable save → activation**. Также PASS: core 18 suites/strict Java21, BE/runtime/delegate contracts, synthetic Core API patch после Stage35 seam, synthetic adapter apply + byte compare, parse всех 27 патчей и shell syntax.

Историческое ограничение Stage36: полная Stage1–36 chain ещё не применялась к clean exact-ref PNX/Terra/adapter и не собиралась полным upstream Gradle; live server, crash/restart replay и client visibility не проверены. `Terra ServerWorld.spawnEntity`, entity-bearing Origen structures и physics callback в этом snapshot оставались **fail closed / disabled; Do not deploy**. Более поздние entity/physics реализации описаны в [архитектуре](GENERATOR_ARCHITECTURE.md), но этот R14 результат относится только к своему snapshot.

## Патчи, синтаксис runner и release refusal

### Разбор patch chain

| Snapshot | Наблюдение |
|---|---|
| PATCH-PARSE без R | 16 active patches PASS, перечислены в оригинале |
| PATCH-PARSE R9 | 22 active PASS, включая Stage22 wiring/capture и Stage26 ordinal; полный список оригинала |
| PATCH-PARSE R10 | 22/22 `git apply --stat` PASS |
| PATCH-PARSE R12 | 23/23 `git apply --stat` PASS |
| PATCH-PARSE R13 | 25 названных PASS, в том числе `27-34-stage27-34-core`, `35-pnx-entity-rollback-api`, `35-stage35-entity-spawn-adapter` |
| PATCH-PARSE R14 | 27 названных PASS, добавлены `36-pnx-deferred-entity-api`, `36-stage36-deferred-entity-lifecycle` |

Все точные имена и порядок в исходных логах доступны через реестр. Разница 16/22/23/25/27 отражает редакции кандидата, а не взаимозаменяемые подсчёты текущей chain. **Parse не равен apply**.

`PATCH-PATH-AUDIT R9`: PASS исправления Stage21–25 adapter paths на `src/main/java/org/...`, Stage26 production на тот же prefix, tests на `src/test/java/...`; активные Stage21–26 больше не вводили package-root `org/...` или `tests/...`. Stage26 patch применён к clean **synthetic Maven-root** tree; `CrossChunkDependencyScheduler.java`, `PNXServerWorld.java`, `Stage17DependencySchedulerTest.java` побайтно совпали с integrated overlay. Полной upstream chain это не проверяет.

`BOUNDED-FALLBACK-PATCH-PARSE.txt`: diffstat **11 files, 288 insertions, 51 deletions**. Изменены OrigenBoundsCatalog (+46 в stat), PNXServerWorld (25), CrossChunkDependencyScheduler (48), PnxGenerationJournalRuntime (7), PnxChunkHandle (16), Stage17DependencySchedulerTest (61), Stage25IntentFinalizationTest (21), ScriptBoundsProfile (5), Stage15AdapterGuardContractTest (31), PNXBlockStateDelegate (63), PNXChunkDelegate (16). Это diffstat; реальные additions/deletions каждого файла следует брать из исходного proof.

`STAGE27-34-PATCH-APPLY-2026-11-28.txt` содержит только **PASS**, без команды, ref и подробностей. Не повышать уровень этого однословного доказательства до full upstream integration. Более содержательные Stage35/36 synthetic apply отделены выше.

### Bash syntax

- RUNNER R10: `bash -n apply-stages1-26.sh apply-stages1-25.sh: PASS`.
- SHELL R12: только `bash -n: PASS`, перечень отсутствует.
- SHELL R13: 12 названных scripts PASS: apply1–25/26/34/35, apply27–34-overlay; package-release, run-core-tests, run-delegate-contract-compile, run-entity-spawn-contract-compile, run-pnx-be-contract-compile, run-runtime-contract-compile, verify-upstream-build.
- SHELL R14: те же 12 плюс `apply-stages1-36.sh` и `validation/run-stage36-pnx-api-patch-test.sh`, **14** PASS.

R14 release gate: **BLOCKED (expected)**. На тот момент STATUS содержал production BLOCKED, маркеры `UPSTREAM-BUILD-PASS` и `RUNTIME-CERTIFICATION-PASS` отсутствовали, и `package-release.sh` должен был отказаться от integrated production JAR. R12 фиксирует успешную проверку этого отказа («release gate refuses blocked candidate: PASS»). Это PASS fail-closed проверки, не разрешение выпуска. Текущее release status нельзя извлечь из исторической строки STATUS без проверки её даты; см. [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md).

## Контрольные суммы, архивы и целостность

`ARCHIVE-CHECK-2026-11-28.txt`: **13/13 PASS**, `original_archive_count=13`: `PNX-3.0.6-async-generation-stage-stage5.zip`; cross-chunk stage3,4,6,7,8,9,10,13,15; stage16–17,18–20,21–25. Названия и исторические SHA-256 каждого архива находятся в точных оригиналах ARCHIVE-CHECK и SHA256SUMS, приведённых в реестре. Целостность архива не доказывает работоспособность его кода.

`SHA256-CHECK-2026-11-28-R14.txt`: **217 строк `: OK`**, без failed строк. Порядок путей совпадает с 217 строками исторического `SHA256SUMS.txt`. Проверялись docs, patches, original archives, source snapshots, integrated overlay, tests, validation outputs и scripts. Это свидетельство проверки **исторического** manifest snapshot; оно не является сегодняшним `sha256sum -c` и не гарантирует совпадение более поздних изменённых файлов. Полные 217 пар hash/path и 217 per-file результатов сохранены exact Git ссылками; повторять огромный машинный манифест в повествовании не требуется. Перенос документации требует отдельно обновить действующий манифест и проверить зависимости; прежние 217 OK остаются историей. Аудит исходного checkout перед консолидацией обнаружил **146 совпадающих / 71 несовпадающий / 0 отсутствующих** файлов из этих 217 записей. Это уже существовавшее расхождение более поздних bytes с историческими checksum, **не validation PASS**. Обновление живого манифеста фиксирует текущую целостность, сохраняя прежние значения по exact permalink.

Отдельные исторические patch hashes:

| Файл | SHA-256 |
|---|---|
| patches/27-34-stage27-34-core.patch | `5342a07fb354d512b2584fa2a8ef5aa27b18f970dc08a50cec44527c56a0470a` |
| patches/36-pnx-deferred-entity-api.patch | `886bd9ad2908040dd084b58264a34a152a1c177871cf6044c3a1d57c2be76907` |
| patches/36-stage36-deferred-entity-lifecycle.patch | `808966462317c0a87a752bfa451c476ecc8d4ac02f3ca342c1a9c5b8f9c37020` |

Stage36 original checksum report использует prefix `/mnt/data/r13inspect/PNX-Terra-stages1-34-unified-candidate/`; это исторический путь, а не требование текущего layout. Bounded fallback report использует `/mnt/data/pnx_stages/work_current/PNX-Terra-stages1-25-unified-candidate/`. Его 11 уникальных checksum pairs приведены ниже с сохранением suffix относительно этого исторического корня:

| Исторический suffix | SHA-256 |
|---|---|
| `source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java` | `7fe8ed66a1a559abbdc91ceeae611c400e520572c6e8bd5500e301f58ed31d58` |
| `source/org/powernukkitx/terra/crosschunk/bounds/ScriptBoundsProfile.java` | `a49fc17758a90379bc0b074a907ac60240d2d76c2c0adcb427ed9dbc0524e105` |
| `source/org/powernukkitx/terra/delegate/PNXServerWorld.java` | `ee0ba7f31dba9dbbba2421e47f18dbde8cb58603c26d720781aab772153f47a9` |
| `source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java` | `095b1ec81d78d108366c991ca5643acdf0c6da56e4dc3b030858ecc131a5f963` |
| `source/org/powernukkitx/terra/delegate/PNXChunkDelegate.java` | `b1514f359f894b03082057bdfdfbd606114be3390e0fe51afe67c578960e876a` |
| `source/org/powernukkitx/terra/delegate/PNXBlockEntityDelegate.java` | `d97122ae8c47ec48cf6a411e7f022d66e8c8507f495939d41e4c6db8751e8912` |
| `source/org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.java` | `6ad4e7524b5679f580951d6af9819447cabe42fdacc19968564bb19ca81c2984` |
| `source/org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.java` | `46a5ba73222dbbe8c7b3ab182e819c6d3400697cfd9c41c4068eb9163f47af87` |
| `source/org/powernukkitx/terra/crosschunk/finalize/PnxChunkHandle.java` | `a5ff097df27483978091e2c98f762d147cffdf7161032074fd5e3c0263e8a9b7` |
| `tests/Stage15AdapterGuardContractTest.java` | `774b25c7856d511819f4a5652d29663232fcef1a47fb4f7738e183ce295ea2bf` |
| `tests/org/powernukkitx/terra/crosschunk/Stage17DependencySchedulerTest.java` | `0d8afdaa867f3ecc6fad17269891ef2a2e5a82e1d1bf9e97c5ccb92c22012e93` |

## Дополнительные результаты из корневых документов

Эта секция сохраняет уникальные build/CI/measurement evidence из четырёх удаляемых корневых источников. Полные исходные записи, включая промежуточные pending-статусы и ограничения, доступны на том же фиксированном коммите:

- [PNXRTP_PNX_CORE_WORKLOG.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNXRTP_PNX_CORE_WORKLOG.md).
- [CODEX_CODESPACES_INITIAL_AUDIT.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/CODEX_CODESPACES_INITIAL_AUDIT.md).
- [GRADLE_PERFORMANCE_REPORT.md](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/GRADLE_PERFORMANCE_REPORT.md).
- [PROJECT_DOSSIER_MASTER.md, §12](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_MASTER.md#12-текущая-ci-приёмка-на-2026-12-04).

### Standalone Core: отдельные Java25 CI snapshots

Imported source baseline `7e92d94b01bd75fe0e8741f73fcaf05b924e8233`, upstream tree `6e200290956a8afb9bf30491fb680b3d55555068`, ветка worklog `pnx-core-standalone`; это source-tree import, не перенос upstream Git history. Результаты этой подсистемы не являются Terra runtime acceptance.

| Actions run | Проверяемый SHA / точная граница | Результат |
|---|---|---|
| [46783032601](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46783032601) | `1e78a701b46212ff24806203d058aba2c9826a8f`, до performance changes | 1,412 tests, all PASS |
| [46855873680](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46855873680) | После исправления checked exception в test commit `f491f62db8ef9f1f166f5aa801d016d6330d3d9c`; worklog не даёт полный SHA run HEAD | Java25 clean build, full suite, runnable JAR и reports upload PASS; более поздняя секция сообщает успешный artifact с **1,430 tests, 0 failures, 0 skipped**, но не связывает явно его с run SHA. Не придумывать эту связь. |
| [46862649344](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46862649344) | `31311930fab1529f00248d4d407c84d66bde117b` | `clean build --no-daemon --stacktrace` PASS; **1,434 tests, 0 failures, 0 skipped**. RouteFindingTaskTest3/3 (throw path), WorkExecutorTest2/2, EntityVillagerV2RegressionTest5/5 (bounded willingness + legacy isTrade) |
| [46863404923](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46863404923) | documentation HEAD `eda08e69d06c84f22997c81a3429385615d047cf` | clean build/regression/artifacts PASS; последующие chunk-I/O queue changes этим run не подтверждены |
| [46864942741](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46864942741) | `166867f76870bb4e231ef9e00d3496e8f95ef0e9` | Java25 clean build PASS; **1,437 tests, 0 failures, 0 skipped**, report1m28.72s. ChunkIoExecutorConfigurationTest2/2, ChunkIoTaskTrackerTest5/5; overflow rejection без caller execution и корректный rollback accounting |
| [46865896246](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46865896246) | `2dab8622a8159b1f3caaa5affeca2f57a75c4b9c` | Java25 clean build PASS; **1,438 tests, 0 failures, 0 skipped**. EntityVillagerV2RegressionTest6/6 (canonical HOME POI), queue configuration2/2, tracker5/5 |

CI artifacts названы `powernukkitx-standalone-java25` и `pnx-core-test-reports`; для run31311930 worklog указал retention **до2026-12-16**, поэтому сегодняшнюю доступность не утверждаем. Первые Java25 CI attempts проваливались **до запуска Gradle** из-за отсутствия `gradle-wrapper.jar`; восстановленный официальный wrapper binary соответствует upstream SHA `51cbd2a6f8121b2ce12daf979b128058fb9672ee` (это Git SHA источника, не SHA-256 JAR). Публикация tests на прежнем SHA не закрывает следующий pending commit.

Уникальная регрессионная детализация worklog: bounded AsyncPool (queue256/worker, min256) отвергает overflow и не исполняет его на submitter; scheduler сохраняет one-shot, period повторяющихся задач и tick metadata, очищает cancel bookkeeping, запрещает post-close registration, вызывает cancellation один раз и не вызывает onCancel при natural completion. Route throw-test сохраняет видимость controlled IllegalStateException, finished=true, success=false, finish callback не вызывается. Farmer geometry проверяет horizontal coincidence при иной Y и normal one-block approach. Willingness fixture с 10 bread/20 carrots потребляет только 3 bread для12points, carrots сохраняются. Legacy villager canTrade-precedence/isTrade fallback реализованы в `3083d325bd77fe3a91b0b8391a2a455d934c36c7` / `bd14435ceed87bb0a692d5a7ac278a546ae4c03d`; отдельный ранний pending-статус позже дополнен перечисленными подтверждениями. Последние food-sharing corrections (potato threshold24items; food-only transfer; 3wheat→1bread с сохранением remainder) в worklog остаются **CI pending**, без runtime claim. Все эти source/automated результаты не являются BDS parity или живой villager verification.

### Codespaces, 2026-12-16: тёплые локальные измерения

Snapshot `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`, Java **Microsoft OpenJDK21.0.13.0.2**, Gradle **9.9.3**. Это Codespaces build host с упомянутыми16GB, **не целевой Nexuz**. Предшествующие `.gitignore`, `gradle.properties`, `.devcontainer/` сохранены; в первоначальном audit отсутствовали roadmap и `/tmp/PNXRTP-stage15/terra`, отличался stale recovery HEAD `f766dc3f1a71f1c6653cf96b33ca2837038fd101`. Отсутствие roadmap было историческим и позже исправлено reconstruction; это не текущее missing-file утверждение.

Cache profile: Gradle heap3GiB/metaspace768MiB/workers3; tests JVM max2GiB, fork count до половины reported CPUs; persistent `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home` **~318MiB**, default `/home/codespace/.gradle` не очищали. Shell не наследовал devcontainer containerEnv, path задавали явно. Ни clean, ни удаление cache не применялись. Не найдено dependency lockfiles/verification metadata; сетевой трафик socket-level не измерялся.

| Проверка | Задачи | Результат / время |
|---|---|---|
| Initial `./gradlew test`, default Gradle home |9:5executed/4up-to-date|PASS **3m50s**, без consolidated test count; 1 Configuration Cache problem: Test.onlyIf обращался к Project |
| Provider→Boolean fix, persistent home test |9:2executed/7up-to-date|PASS **2m32s**, clean cache store; промежуточная попытка захватить provider ещё сериализовала Project и провалилась |
| Immediate unchanged test |9/9up-to-date|PASS **1s**, config cache reused |
| No-change compileJava |2/2up-to-date|PASS **1s** |
| Temporary newline in CustomForm.java, compileJava --info |2:1executed/1up-to-date|PASS **5s**; incrementally1class за**2.474s**, build-cache entry stored |
| После byte-for-byte restore + cmp, compileJava |1cached/1up-to-date|PASS **2s**, FROM-CACHE в том же workspace, не clean-workspace cache hit |
| Warm test, audit follow-up |9/9up-to-date|PASS **888ms**, config cache reused |
| Root buildSkipChores |7:3executed/4up-to-date|PASS **30s**, config cache stored |
| Unchanged packaging repeat |7:1executed/6up-to-date|PASS **2s**, cache reused |
| Third unchanged packaging |7/7up-to-date|PASS **792ms**, cache reused |

Root artifact `build/powernukkitx.jar`: **94MiB**, ZIP integrity PASS, SHA-256 **`2665da27d546e86fa4e736b39fe0a41d62c57949139f362c866573fc40869e15`**. Candidate `validation/run-core-tests.sh` PASS, включая scheduler/cross-chunk/physics/WAL/recovery/checkpoint/compaction/retention/admission/bounds; 65,537-event `PlacementJournalCompactionTest` занял ~**2m40s**. Эти root/candidate результаты не собирают сами по себе отдельные pinned Terra/Adapter и не доказывают runtime.

`generateGitProperties` зависит от Git metadata; `copyDependencies` side-effectful и не объявлялся универсально reusable. Archive settings reproducible order/no timestamps поддерживают reproducibility, но чистая reproducible build здесь не измерялась. Lombok/JMH processors задействованы; Kotlin incremental configured без root Kotlin compile task. Gradle9.9.3 предупреждал о deprecated sourceSets.creating (`build.gradle.kts:140`) и несовместимых с Gradle10 features; это не cache failure. Измерения относятся к тогдашнему dirty checkout, а не к новой документационной редакции.

### CI на 2026-12-04: разные gates одного candidate

Source candidate **`49307d3945b3d85dfcae46a669b05f6e6b483b8e`**; после LOG0238 документ называл branch HEAD `f8276d0bf6a1ebf40040d876c8156ddd5abf84e0`. Run outcomes нельзя объединять в один success:

| Workflow / Actions run | Результат |
|---|---|
| [47346268078](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/47346268078), build and JAR artifacts |PASS Terra/Core/Adapter compile/package; STANDALONE_CORE_INTEGRATION_BUILD=PASS; artifacts uploaded |
| [47346270779](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/47346270779), required tests |PASS required regression/harness groups |
| [47346268108](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/47346268108), Core overlay CIv2 |PASS overlay application/compile |
| [47346267999](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/47346267999), Standalone Core overlay |PASS compile |
| [47346268115](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/47346268115), full upstream report |**FAIL**: compile/package прошло, Core1,442tests BUILD SUCCESSFUL; Adapter:test не обнаружил тестов при наличии test sources. Также invalid JAVA_HOME для JAVA_HOME_25_X64. Полный трёхкомпонентный gate не прошёл. |
| [47346268054](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/47346268054), independent standalone integration |**FAIL** dependency resolution: MavenCentral **HTTP429**, Kotlin2.0.21 stdlib/plugin/API/BOM/plugin deps в buildSrc configuration. Provenance/exact checkouts, R4migration, bounds inventory, Stage1–48apply PASS; compile остановлен, JAR/ConfigPack collection, bounds JAR check, deployment config test и upload **SKIPPED**. Не доказанная production Java compile error. |

Artifact основного build run: ID**15849690262**, name **pnx-terra-integration-jars**, ZIP size**112,649,808bytes**, digest **`f09eb5715f6c4e0ee1affc3b276d906b68a9e76a8b2c53557b8f04fb7b997ce7`**, expiry **2027-01-03T13:50:21Z**. Paths в build log включают PNX runnable, Terra shaded и PNX-Terra-1.0.0.jar. Это checksum ZIP artifact, не отдельного JAR; его наличие не доказывает загрузку TerraGenerator, назначение миру, генерацию или устранение failures других runs.

### Дополнительный ledger: exact artifact проверки и повторные gates

[Полный исходный micro-ledger LOG0001–0315](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_EXECUTION_LEDGER_10_STAGES.md) сохраняет для каждого LOG точные исходные/проверяемые SHAs, blobs, timestamps, workflow/job/artifact IDs, команды, stdin/output paths и промежуточные FAIL/CANCELLED/PENDING. В исходнике310фактических LOG-записей; номера0299–0302 и0313 отсутствуют, поэтому последний номер0315 не является числом записей. Эти записи не переписываются сюда в виде второго дневника. Для воспроизводимости доказательств, которые слишком велики для inline переноса, **этот exact commit/path является первичным proof**, включая ранние Stage51 A–Q CI и все отличающиеся повторные запуски. Он не является действующей инструкцией переключать ветку или запускать сервер.

| Группа исходных LOG | Тематическое доказательство и предел |
|---|---|
| 0001–0052 | Source/CI inventory, WAL ceilings, object/serialization/scratch amplification, test execution gaps; policy design certification не равна runtime calibration |
| 0053–0157 | Shard quota/preflight/publication, maintenance lock order и global storage/heap admission: отдельные source/test slices, отказ и повторные проверки; full proof и exact source IDs в первичном micro-ledger |
| 0158–0209 | Committed-disk accounting, cleanup/poison/recovery, diagnostics, full integration outcomes; FileStore physical alias key gap оставался отдельным ограничением |
| 0210–0238 | Пользовательское terrain наблюдение не независимо verified; Linux st_dev identity и mixed-JDK harness; stale fixture/FileStore API mismatch, cgroup stub failure, Gradle/Lombok/dependency429 failures и их отдельные исправления |
| 0239–0264 | Artifact integrity1241files, ConfigPack path false-positive, Stage15 dual-mode fixture corrections, adapter discovery и последующий full-report PASS; точные результаты ниже |
| 0265–0273 | Static runtime harness и manual gate; exact-source CI/artifact1242/1243checksums; **runtime SKIPPED** |
| 0274–0277 | Atomic inventory/admission12writer regression; strict87file compile и22journal suites; Stage1.4:45core main classes/36WALassertions; test-only heap overrides |
| 0278–0311 | Vineflower SIGTERM/daemon-socket/HTTP/TLS dependency диагностика, отдельный Terra build с verified mirror; full-chain gate в конце BLOCKED_EXTERNAL_DEPENDENCY |
| 0312–0315 | 21bounds tests/static235profile snapshot, stale-finalization guard ещё не compiled на своей точке; затем Dec16 Codespaces warm build/core результаты из секции выше |

Ниже сохранены наиболее значимые отличающиеся artifact/run outcomes, чтобы поздний PASS не скрывал прежний FAIL.

| LOG / source | Exact evidence |
|---|---|
| 0240–0241, `3e3e2bdc91988f5b7bc5b05ec05a50c6416933ed` | Build run47349884999 SUCCESS; artifact15849053263, **112,649,642bytes**, ZIP SHA256 `bf6226c9029a4e2d62871dd2e9cb218242a2449f202bbf222eccdc1fd175ab97`; independent1241member checks **0mismatch/0missing**, 3validJARs. Required47349884798/job145099212595 SUCCESS, log117,327chars/**64explicit PASS markers** (не JUnit count), contracts/WAL/trade. Other SUCCESS47349884921/47349884856/47349884866; full47349884827 тогда pending. |
| 0244–0248, `5214789ca205fa1bfc5185776e6029cf491f28b6` | Build47352884351/job145109742184 SUCCESS; artifact15852585245 **112,649,599bytes**, ZIP SHA256 `f84cfbadb3001ec4b22ae7d00804da419eb54a76e693be8fe0cd1546e53ebe77`, ZIP+1241checks PASS. Required47352884378/Core47352884369/standalone47352884373 SUCCESS. Integration47352884347 SUCCESS/artifact15852131308/SHA256 `708b88f1c3981fbb125604030cf43aee7da994213e1239784d1388e2b2592d9f` — **false-positive pack discovery evidence**: bytecode DATA_PATH=`./terra`, deployment fixture expected plugins/PNX-Terra/packs; no ConfigRegistry runtime load. |
| 0255, `0e7ce52954e5005dc9e2a39381a07a98e067a314` | Required47356889186/job145123751002 SUCCESS; overlay47356889966/47356889210/rebase47356889018 SUCCESS. Main47356889083/full47356889310/integration47356889938 ещё не terminal. |
| 0260, `cb2d9f67840de1151f835aeda0f8e84082cdbcfb` | Required47358397632/job145129027167 SUCCESS с dual-mode Stage15fallback; Core47358397679/standalone47358397613/rebase47358397442 SUCCESS. Full47358397574/main47358397564 тогда pending. |
| 0262, integration47358397463 | Artifact15853774010 **112,650,286bytes**, ZIP SHA256 `6cea3ec73bfbdc1a8c5f135e48709c058c1b93d8ea39d9f812c770067e418dbf`; independent1241checks PASS.235roots/profiles,118static117runtime,24YAML-static,0deny-all. Bytecode now resolves plugin data folder; only artifact/layout proof. |
| 0263–0264, workflow commit `b795d6a8cfea359b1692f9a209cd9462bce0dcb2` | Main47375570864/integration47375570854/required47375571144/Core47375570809/standalone47375570963 SUCCESS. Artifact15862148771 ZIP+1241checks PASS; isolated configure-terra-world smoke preserves seed/preset/Nether/End/unrelated config and backup, changes overworld only. Full47375570894/job145189627702 SUCCESS, report15862129537: **terra=0,pnx=0,adapter=0,pnx_baseline_pick_nbt=0**; Core**1434tests**, Adapter**12main tests**, Terra**NO-SOURCE**. Earlier `campfireFoodIsNotCopied()` ClassCastException **не воспроизведена** baseline/candidate; причина неизвестна, не объявлять confirmed upstream defect. |
| 0267, `7514403b132d42395841b174a0dd91a7083f58b2` | Integration47379349190/main47379349244/full47379349453/standalone47379349297/required47379349263/Core47379349129 SUCCESS. Artifact15864855484 **112,652,241bytes**, independent**1243checks PASS**. Full-report artifact15865255423: all4exitcodes0, Adapter12PASS/TerraNO-SOURCE. Migration0active unsupported sections,127preservedfiles/127removedblocks. Runtime explicitly **SKIPPED** on push. |
| 0270–0273, `16c60d94dec76ac9bef5418cd3b36e3c2e2830a9` | Required49140439679/**23successful steps**, Core49140439808/standalone49140439776/main49140439677 then full49140439674/integration49140439879 SUCCESS. Artifact16687094378 **112,717,495bytes**,1243files including manifest itself/**1242checks PASS**. Individual JAR bytes: Adapter12,046,251/Core97,594,211/Terra11,645,704. Catalog235/118+117/24YAML/0deny-all; manifest partial13features13structures12biomes. Runtime step18 **SKIPPED**, no server. Branch protected=false at observation; no protection change. |

LOG0151 deployment fixture **5/5 PASS**; static inventory **346 feature YAML, 300 scripts, 28 structure YAML, 25 schematics, 235 roots**; **206 unresolved dynamic block expressions**, из них fantasy0; scanner признал все300scripts UNKNOWN для статического доказательства. Эти UNKNOWN не равны отсутствию runtime guards. LOG0152 пользователь сообщал ~90%water; более ранний default.zip не загружался из-за acacia_leaves без distance. LOG0210 пользователь описывал buggy mountains/vanilla biomes/rivers~3chunks/ocean~20chunks. Это отдельные **user-reported observations без независимо проверенного runtime protocol**, не официальная количественная приёмка. LOG0261 прежний PNX run завершил1,442tests с одной `campfireFoodIsNotCopied()` ClassCastException (`Boolean`→`TickingAreaManager`); последующий LOG0264 1,434 PASS и isolated baseline exit0 оставили причину неизвестной. Различающиеся counts и результаты сохраняются с их LOG, а не «исправляются» до единого числа.

LOG0275: исходный HEAD `f766dc3f1a71f1c6653cf96b33ca2837038fd101`,87selectedfiles strict Java21 **и** Java25 PASS;22journal suites PASS, deterministic durable-delta/admission serialization и **12writers→exactly1admitted** at final byte; JournalDiskBudgetTest дополнительно5runs. Первый default-heap run отказал при320MiB reservation/available**266,957,520bytes**; успешный repeat использовал только test `-Xmx4g`, `pnxterra.journal.heap.nonJournalFloorBytes=0`, `pnxterra.journal.heap.testOnlyAllowHeapOnly=true`. Production cgroup/fail-closed не ослаблен; это не тест Nexuz memory.

LOG0277:45main-based core classes PASS; `Stage37WalRecoveryTest` **36assertions**; shard **80MiB** exact boundary, many-small growth/replacement; compaction**65,537events** bounded merge/crash cases. В fault fixture прежняя гипотеза post-WAL publication failure была неверна: `FileSystemException: Not a directory` возникал ещё preflight до append; fixture исправлен, production safety сохранена. Delegate/BE/runtime/entity/Stage36API contracts PASS, input validation**60YAML28JSON20Python1TOML7XML**, shell/patch parse/Stage37–42 exact parity PASS. Снова test-only4g/floor0 overrides; Stage1.4 source/regression CERTIFIED не означает runtime.

LOG0306: отдельный **Terra** build JDK**21.0.13.1**/Gradle**8.12**, maxworkers2, `assemble :platforms:bukkit:common:shadowJar`, exit0/**2m6s**, **240tasks47executed193up-to-date**; artifact**11,646,324bytes**, SHA256 **`d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`**, unzip PASS. Временный native mirror был проверен издательскими SHA256: jtracy **`d9f5ed87582bdd39e3f36641373d1aa60e6d097f699f759feb595abace5c76b1`**, LWJGL **`abf392487b3587da89b655250008df4a360a2fd5e1ee00abd61f7f52915205a1`**; HTTPS200/TLSverify0. Предыдущий exclusiveContent probe FAIL lwjgl-openal3.3.3 заменён узким includeModule repo; product sources не меняли для mirror. `Could not determine Mixin version for jar manifest` relevance к Bukkit shaded не установлена. Core/Adapter integration на этой точке не PASS.

LOG0312: validate inputs **60YAML28JSON13Python1TOML7XML35patchrefs**, manifest0.9.21; bounds analyzer **21tests PASS**; static235roots/**118static117runtime** (другой snapshot, чем state124122+113); STANDALONE_TERRA_CONTRACTS PASS после исправления stale exact-string expectation на applyAsync.join и comment-only false flag. Новый stale-finalization guard на этой точке **ещё не compiled/tested** из-за внешних зависимостей; static acceptance не подменяет эту проверку.

## Последующие evidence: exact pins, сборки и реальные failures

Следующие результаты взяты из Recovery/Ledger, а не из 64 TXT за ноябрь. Они не переписывают уровень старых доказательств и не были повторены при консолидации. Integration pins: **PNX Core `94366754702c88cdeea4a2f6316a6785c1099251`; Terra 6.6.1 `016961c19c41c2501737599175937ae40699beb1`; Adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`; ConfigPack `445848bc9f9f28fab1d760f01f9a552d93944681`**. Старые `c574993`/`ff86b15` API contexts нельзя подменять этим новым Core pin.

### 2026-12-17, state124: component/static PASS

| Компонент / gate | Результат и ограничение |
|---|---|
| Core Stage1–55 | Полный Gradle `test`: **1,442 tests, 0 failures, 0 errors, 0 skipped, 272 suites**, exit0, затем shadowJar PASS. `/tmp/PNXRTP-continuation/fullchain124/pnx`; class major69 / Java25. |
| Terra6.6.1 | JDK21/Gradle8.12 targeted generation-feature test + Bukkit-common shadowJar **BUILD SUCCESSFUL**, **127 actionable tasks**. Это целевой addon/platform distribution, не все Terra platforms; Allay aggregate target исключён. |
| Adapter | До исправления overlay compile падал на недостающих source methods/classes. После копирования/сравнения PnxLevelExecutor, SpongeSnbtParser и PNXBlockEntityState scratch assemble/shadowJar + compileTestJava PASS. JDK25/Lombok1.18.30 давал **`NoSuchFieldException: com.sun.tools.javac.code.TypeTag :: UNKNOWN`**; scratch-only Lombok1.18.48 устранил это. **12/12 main-based checks PASS**. Это не Gradle test discovery PASS; branch adapter build.gradle.kts не изменяли. |
| Full patch apply | На новом exact-ref наборе `fullchain126/{pnx,terra,adapter}` apply1–55 exit0, **235 bounds profiles**, 3 diff-check и 5 overlay cmp PASS. Этот второй набор **не собирался**. |
| Stage50 initial | Content/bounds PASS, затем Java compilation FAIL: нет `org.powernukkitx.nbt.tag.*` без PNX_CLASSPATH; Core major69 также несовместим с прежним default release21. Это был harness failure. |
| Stage50 retry3 | После обязательных Core classpath/Java25: **STAGE50_ACCEPTANCE=PASS**, report `/tmp/PNXRTP-continuation/state124-stage50/acceptance-retry3.json`, classes `state124-stage50-retry3/build`. **235 roots; 122 static +113 runtime-bounded; 300 scripts; 107 dynamic nested targets; 602 literal states; 0 identifier/property mismatches**. Static/contract, не фактическое размещение каждого root. |
| ForcedGenerationTest | Worker-to-Level-scheduler handoff с driveScheduled: focused root **3/3 PASS**; успешный live handoff этим не доказан. |

Сохранённые state124 artifacts:

| Артефакт | Bytes | SHA-256 |
|---|---:|---|
| Core runnable JAR | 97,653,257 | `12bd8e676db623b9865e0ad938ecf3c79213e8295260c8b4c9c3e88069da9f49` |
| Terra Bukkit-common shaded JAR | 11,647,305 | `446d6cd3bf84af4c7a3a66ea1ab2fa8b5740286952790c35ebe1640453e92496` |
| Adapter shaded JAR | 12,084,027 | `aa2a60129787402435d2095ee65607ba18ef5502ac57b8b08759dbca5231eb65` |

### Runtime failures сохраняются раздельно

| State | Наблюдение | Что не подтверждено |
|---|---|---|
| 121, seed20261218 | Полный 420s smoke **FAIL 0/5** durable target; target(0,0) prepared/apply-ready, без save/WAL ack. pending5–13, inFlight8–16 при idle workers; queue/backpressure тогда только гипотеза. Мир `/tmp/tmp.94FN8edCRk`; output `state121/runtime-smoke-demand-trace`. | durable targets/replay; гипотеза не была root cause proof. |
| 122 | **INVALID**: script изменён во время работы, syntax error/exit2. | Не считать валидным повторением, PASS или comparable failure. |
| 123, seed20261220 | Полный 420s **FAIL 0/5**. 13 feature stages, **81 durable source anchors**, target(0,0) apply-ready; нет target durable persistence. pending0/inFlight0/dirtyCenters0, очереди пусты, **45 stranded GenerationDemand**; perimeter `abs(x)=5` или `abs(z)=5` NEEDS_STRUCTURE_PP → NEEDS_POPULATION, driven0. | Пять durable targets, LevelDB+WAL ack и new-process replay. |
| 124, seed20261220 | **FAIL/incomplete**: 13 stages loaded, generator attached; 10 terrain chunks и 1,280 sampled columns (100% land). Через ~16s **server exit143**, runner_exit1/phase terra_generator_attached; нет features complete/persisted target, до 420s wait не дошёл. | Причина SIGTERM, runtime handoff fix, сопоставимый 420s PASS; RAM exceed не доказан. |
| 125 baseline, seed20261220 | Профиль CPU2 / 4GiB, Java25, cpu.max200000/100000, memory.max4294967296, swap0; hashes двух JAR совпали со state124, pack diff без .git пуст. **FAIL до первого terrain**: JournalMaintenanceGate запросил **1,111,490,560 bytes** при расчётно доступных **1,041,372,587**; rollback пустого WAL в 19:02:03. Peak cgroup **1,499,881,472 bytes**, **OOM0**. | Это отказ в резервировании, не OOM и не доказанная нехватка 4GiB при генерации. Дисковая квота не эмулирована; Nexuz/Bedrock acceptance отсутствует. |

State123 evidence: `/tmp/PNXRTP-continuation/state123/runtime-smoke-manager-counters/`, `manager-snapshots.txt`, `manager-snapshots-detailed.txt`, `demand-details.txt`; world `/tmp/tmp.FXMD0opjfK`. Runner exit1 после deadline, собственный SIGTERM после 30s stop timeout. Root cause локализован: worker-origin `driveDemand()` возвращался до `retainDriven()` или scheduling; это оставляло orphan demand. State124 output `/tmp/PNXRTP-continuation/state124/runtime-smoke-seed-20261220-posthandoff/`, world `/tmp/tmp.75GDq9fycj`. State125 read-only уточнил state124: старт **18:07:34UTC**, последняя запись **18:07:50**, server.exit143 создан **18:07:54**; branch status без cleanup_action соответствует уже завершившемуся PID, 300/420s timeout и 30s escalation не успели. Отправитель сигнала неизвестен; cgroup snapshot того момента отсутствует.

State125 evidence `/tmp/PNXRTP-continuation/state125-rPmtGa/baseline`, world `/tmp/tmp.BzYPbV4uGV`: JFR, NMT и signal/fsync trace включены. После rollback console stop в **19:02:27**, unloading начался **19:02:48**, JVM exit0 / runner1. В `stop-threads.txt` main выполняет `ServerScheduler.runTasks` из `forceShutdown`: Server передаёт milliseconds nextTick вместо tickCounter; отрицательная разность заставляет loop перебирать миллиарды int. Это отдельная диагностика shutdown, **не объяснение исторического SIGTERM**. На новой pinned Core копии `/tmp/PNXRTP-continuation/state125-rPmtGa/pnx` patch51 apply-check/application/diff-check PASS; внешний старый checkout не трогали.

Все `/tmp/...` пути выше — **исторические внешние evidence locations из Ledger**, доступность в новом Cloud не гарантирована. Сохранённые журналы и миры не следует перезаписывать или объявлять повторно проверенными. Проект остаётся **NOT COMPLETE / NOT ACCEPTED**: target durable save/WAL acknowledgement, fresh-process replay, реальный BE/container/loot/entity path, multi-seed/region sampling, target load/soak и human Bedrock gates не закрыты.

## Побайтные дубликаты и полный реестр источников

Дубликаты определены по полному SHA-256 содержимого, а не по сходству названий. Одинаковые строки вынесены в общие результаты выше; идентичность сохранена ниже. Разные R-метки остаются отдельными source entries, но не считаются доказательством независимых запусков. Остальные файлы имеют различающееся содержимое.

| Группа | Полный SHA-256 текста | Источники с одинаковыми bytes |
|---|---|---|
| D1 | `2ab9aa829d601637a90dfe935e7b9c51d9c29e1ba84afeaa4ee2be25b5ffe399` | `BOUNDED-FALLBACK-TESTS-2026-11-28.txt`, `CORE-TESTS-FINAL-2026-11-28.txt` |
| D2 | `da99663308ba2b31c8bc63f5ec30c4537ce735c1396bddb9d62dd99071e03caf` | `CORE-TESTS-2026-11-28-R4.txt`, `CORE-TESTS-2026-11-28-R5.txt`, `CORE-TESTS-2026-11-28-R6.txt`, `CORE-TESTS-2026-11-28-R7.txt`, `CORE-TESTS-2026-11-28-R8.txt`, `CORE-TESTS-OUTPUT.txt` |
| D3 | `5a88c035c3392368310216405100ceb09ab89590bf1e15a1c00e6f9c2a1afb3d` | `DELEGATE-CONTRACT-2026-11-28-R13.txt`, `DELEGATE-CONTRACT-2026-11-28-R14.txt`, `DELEGATE-CONTRACT-2026-11-28-R4.txt`, `DELEGATE-CONTRACT-2026-11-28-R5.txt`, `DELEGATE-CONTRACT-2026-11-28-R6.txt`, `DELEGATE-CONTRACT-2026-11-28-R7.txt`, `DELEGATE-CONTRACT-2026-11-28-R8.txt`, `DELEGATE-CONTRACT-2026-11-28.txt` |
| D4 | `57fc36b925c90749d4f6d9e00bbfefcc7828506b1d19dbca9178555ea8a13bc8` | `PNX-BE-CONTRACT-2026-11-28-R13.txt`, `PNX-BE-CONTRACT-2026-11-28-R14.txt` |
| D5 | `dbd7bbe7c4cf6f624885a02a8adedbd3b89e4403931d44a4de150fc4942070ed` | `PNX-BE-CONTRACT-2026-11-28-R6.txt`, `PNX-BE-CONTRACT-2026-11-28-R7.txt` |
| D6 | `9dc39ac6b9148513947fb9d26b3b0d7dbf338af9b85e71358238ca883723e0e4` | `RUNTIME-CONTRACT-2026-11-28-R13.txt`, `RUNTIME-CONTRACT-2026-11-28-R14.txt`, `RUNTIME-CONTRACT-2026-11-28-R4.txt`, `RUNTIME-CONTRACT-2026-11-28-R5.txt`, `RUNTIME-CONTRACT-2026-11-28-R6.txt`, `RUNTIME-CONTRACT-2026-11-28-R7.txt`, `RUNTIME-CONTRACT-2026-11-28-R8.txt`, `RUNTIME-CONTRACT-2026-11-28.txt` |

Ниже приведены **64/64** исходника. Exact permalink открывает полное исходное доказательство, включая диагностические строки, полные patch/shell lists, абсолютные исторические пути и контрольные суммы, не повторённые в повествовании. Это также маршрут восстановления удалённых отчётов из Git. `SHA256SUMS.txt` остаётся машинным исключением; его linked версия — исходная историческая.

| № | Исходное доказательство на фиксированном коммите | Bytes | Идентичность |
|---:|---|---:|---|
| 1 | [ARCHIVE-CHECK-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/ARCHIVE-CHECK-2026-11-28.txt) | 510 | уникальный текст |
| 2 | [BOUNDED-FALLBACK-PATCH-PARSE.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/BOUNDED-FALLBACK-PATCH-PARSE.txt) | 822 | уникальный текст |
| 3 | [BOUNDED-FALLBACK-SHA256.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/BOUNDED-FALLBACK-SHA256.txt) | 2,285 | уникальный текст |
| 4 | [BOUNDED-FALLBACK-TESTS-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/BOUNDED-FALLBACK-TESTS-2026-11-28.txt) | 3,911 | D1 |
| 5 | [CORE-TESTS-2026-11-28-R10.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R10.txt) | 337 | уникальный текст |
| 6 | [CORE-TESTS-2026-11-28-R11.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R11.txt) | 285 | уникальный текст |
| 7 | [CORE-TESTS-2026-11-28-R12.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R12.txt) | 230 | уникальный текст |
| 8 | [CORE-TESTS-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R13.txt) | 3,935 | уникальный текст |
| 9 | [CORE-TESTS-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R14.txt) | 620 | уникальный текст |
| 10 | [CORE-TESTS-2026-11-28-R15.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R15.txt) | 1,180 | уникальный текст |
| 11 | [CORE-TESTS-2026-11-28-R4.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R4.txt) | 383 | D2 |
| 12 | [CORE-TESTS-2026-11-28-R5.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R5.txt) | 383 | D2 |
| 13 | [CORE-TESTS-2026-11-28-R6.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R6.txt) | 383 | D2 |
| 14 | [CORE-TESTS-2026-11-28-R7.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R7.txt) | 383 | D2 |
| 15 | [CORE-TESTS-2026-11-28-R8.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R8.txt) | 383 | D2 |
| 16 | [CORE-TESTS-2026-11-28-R9.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R9.txt) | 518 | уникальный текст |
| 17 | [CORE-TESTS-FINAL-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-FINAL-2026-11-28.txt) | 3,911 | D1 |
| 18 | [CORE-TESTS-OUTPUT.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-OUTPUT.txt) | 383 | D2 |
| 19 | [DELEGATE-CONTRACT-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R13.txt) | 111 | D3 |
| 20 | [DELEGATE-CONTRACT-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R14.txt) | 111 | D3 |
| 21 | [DELEGATE-CONTRACT-2026-11-28-R4.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R4.txt) | 111 | D3 |
| 22 | [DELEGATE-CONTRACT-2026-11-28-R5.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R5.txt) | 111 | D3 |
| 23 | [DELEGATE-CONTRACT-2026-11-28-R6.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R6.txt) | 111 | D3 |
| 24 | [DELEGATE-CONTRACT-2026-11-28-R7.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R7.txt) | 111 | D3 |
| 25 | [DELEGATE-CONTRACT-2026-11-28-R8.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R8.txt) | 111 | D3 |
| 26 | [DELEGATE-CONTRACT-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28.txt) | 111 | D3 |
| 27 | [ENTITY-SPAWN-CONTRACT-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/ENTITY-SPAWN-CONTRACT-2026-11-28-R13.txt) | 46 | уникальный текст |
| 28 | [PATCH-PARSE-2026-11-28-R10.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R10.txt) | 53 | уникальный текст |
| 29 | [PATCH-PARSE-2026-11-28-R12.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R12.txt) | 29 | уникальный текст |
| 30 | [PATCH-PARSE-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R13.txt) | 1,178 | уникальный текст |
| 31 | [PATCH-PARSE-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R14.txt) | 1,064 | уникальный текст |
| 32 | [PATCH-PARSE-2026-11-28-R9.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R9.txt) | 886 | уникальный текст |
| 33 | [PATCH-PARSE-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28.txt) | 595 | уникальный текст |
| 34 | [PATCH-PATH-AUDIT-2026-11-28-R9.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PATH-AUDIT-2026-11-28-R9.txt) | 703 | уникальный текст |
| 35 | [PNX-BE-CONTRACT-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R13.txt) | 158 | D4 |
| 36 | [PNX-BE-CONTRACT-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R14.txt) | 158 | D4 |
| 37 | [PNX-BE-CONTRACT-2026-11-28-R5.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R5.txt) | 36 | уникальный текст |
| 38 | [PNX-BE-CONTRACT-2026-11-28-R6.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R6.txt) | 82 | D5 |
| 39 | [PNX-BE-CONTRACT-2026-11-28-R7.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R7.txt) | 82 | D5 |
| 40 | [PNX-BE-CONTRACT-2026-11-28-R8.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R8.txt) | 1,051 | уникальный текст |
| 41 | [PNX-SPAWNER-DELAY-PATCH-CHECK-2026-11-28-R8.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/PNX-SPAWNER-DELAY-PATCH-CHECK-2026-11-28-R8.txt) | 624 | уникальный текст |
| 42 | [RELEASE-GATE-2026-11-28-R12.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RELEASE-GATE-2026-11-28-R12.txt) | 45 | уникальный текст |
| 43 | [RELEASE-GATE-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RELEASE-GATE-2026-11-28-R14.txt) | 267 | уникальный текст |
| 44 | [REPEAT-TESTS-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/REPEAT-TESTS-2026-11-28.txt) | 683 | уникальный текст |
| 45 | [REPEAT-TESTS.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/REPEAT-TESTS.txt) | 51 | уникальный текст |
| 46 | [RUNNER-SYNTAX-2026-11-28-R10.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNNER-SYNTAX-2026-11-28-R10.txt) | 54 | уникальный текст |
| 47 | [RUNTIME-CONTRACT-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R13.txt) | 89 | D6 |
| 48 | [RUNTIME-CONTRACT-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R14.txt) | 89 | D6 |
| 49 | [RUNTIME-CONTRACT-2026-11-28-R4.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R4.txt) | 89 | D6 |
| 50 | [RUNTIME-CONTRACT-2026-11-28-R5.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R5.txt) | 89 | D6 |
| 51 | [RUNTIME-CONTRACT-2026-11-28-R6.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R6.txt) | 89 | D6 |
| 52 | [RUNTIME-CONTRACT-2026-11-28-R7.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R7.txt) | 89 | D6 |
| 53 | [RUNTIME-CONTRACT-2026-11-28-R8.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R8.txt) | 89 | D6 |
| 54 | [RUNTIME-CONTRACT-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28.txt) | 89 | D6 |
| 55 | [SHA256-CHECK-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/SHA256-CHECK-2026-11-28-R14.txt) | 12,900 | уникальный текст |
| 56 | [SHA256SUMS.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/SHA256SUMS.txt) | 26,354 | уникальный текст |
| 57 | [SHELL-SYNTAX-2026-11-28-R12.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/SHELL-SYNTAX-2026-11-28-R12.txt) | 14 | уникальный текст |
| 58 | [SHELL-SYNTAX-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/SHELL-SYNTAX-2026-11-28-R13.txt) | 451 | уникальный текст |
| 59 | [SHELL-SYNTAX-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/SHELL-SYNTAX-2026-11-28-R14.txt) | 516 | уникальный текст |
| 60 | [STAGE27-34-PATCH-APPLY-2026-11-28.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE27-34-PATCH-APPLY-2026-11-28.txt) | 5 | уникальный текст |
| 61 | [STAGE27-34-PATCH-SHA256.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE27-34-PATCH-SHA256.txt) | 102 | уникальный текст |
| 62 | [STAGE35-PATCH-APPLY-2026-11-28-R13.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE35-PATCH-APPLY-2026-11-28-R13.txt) | 711 | уникальный текст |
| 63 | [STAGE36-PATCH-SHA256.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE36-PATCH-SHA256.txt) | 344 | уникальный текст |
| 64 | [STAGE36-VALIDATION-2026-11-28-R14.txt](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE36-VALIDATION-2026-11-28-R14.txt) | 1,398 | уникальный текст |

Полнота переноса проверена по всем 64 файлам: 6 групп побайтных дубликатов, остальные самостоятельные тексты; исходные round counts, assertion counts, различия редакций, API limits, synthetic contexts, fail-closed refusals и checksum evidence отражены тематически или доступны по точной ссылке на полный proof. Отсутствующие результаты не реконструировались. Текущее число тестов и состав runner следует измерять на следующем обозначенном snapshot, а не вычислять из исторического каталога.


### ConfigPack native biome wiring — 2026-12-19

- Added five existing pinned ConfigPack ecosystems to reachable generation: `OAK_SAVANNA` in `temperate-hot-flat`, `SNOWY_PLAINS` in `tundra-flat`, rare `ALIEN_MARSH` in spot selection at weights volcano:mesa:marsh = 4:4:1, and wet/frozen `ARCHIPELAGO` / `FROZEN_ARCHIPELAGO` in the default and matching coast/polar island choices. The last two were concrete profiles but the pinned `add_islands` stage previously routed island land only to mushroom profiles. No YAML was duplicated and the upstream checkout was not changed. Oak savanna carries its native dry-grass/pumpkin/dark-oak set; snowy plains enables its snow/powder-snow processors beside mixed `TUNDRA`; alien marsh retains cell-marsh terrain, mineral slopes and stone-overhang landform; archipelagos retain eroded-coast terrain and matching wet/frozen climates.
- Installer validates concrete biome definitions, climate/terrain parents, characteristic features and map colors, then verifies unique registration. Runtime smoke now checks that both native definitions remain connected. Two consecutive installs passed.
- Inheritance closure resolved for all five biome trees and 19 parent nodes; required native feature definitions were present. PyYAML parsed all nine affected Terra configs and PNX maps both beach biome names. Pinned ConfigPack/PNX audit reported 0 block-ID mismatches, 0 unresolved meta references, 0 unresolved feature YAML, 0 unmatched feature roots. Bounds profiles remained complete at 235/235 with no deny-all. Input validation and checksum manifest passed.
- These are config-level integrations only: actual regional shape, spot frequency, Bedrock appearance and runtime performance remain unverified. R16 remains open, including the 60/150 independent-content minima, seasons/local weather and end-to-end multi-seed/save/restart/target resource acceptance.


### Runtime gate capacity checkpoint — 2026-12-19

- Current cloud overlay free space is 3,766,853,632 bytes (3.508 GiB). Existing `R + S` protection requires 2 GiB physical reserve + 1.5 GiB maintenance reserve = 3.5 GiB; only 8,757,248 bytes (8.35 MiB) remain above policy. A runtime smoke would first need a disposable server tree/JAR copies and LevelDB/WAL/world writes, so it cannot be safely started while maintaining the reserve. No test reserve was reduced and diagnostic worlds/WALs were kept.
- Cloud runtime cgroup reports `cpu.max=200000 100000` (200% CPU) and `memory.max=8589934592` (8 GiB). The target remains Nexuz 200% CPU / 4096 MiB; cloud RAM is not target evidence. This content integration has static/ConfigPack verification only; it has no runtime generation/save/restart acceptance.
- Continue with source/config work and targeted static checks until there is enough additional scratch capacity for a bounded run that preserves policy, then repeat real generation and WAL/LevelDB checks.


### Low-frequency charcoal kiln integration — 2026-12-19

- Added one original rural-production landmark, `fantasy_charcoal_kiln`, with a 176-write masonry dome/chimney, a two-block furnace entrance, timber feedstock and separated charcoal stacks. Its only root is `FANTASY_CHARCOAL_KILNS`, wired to the temperate `ENCHANTED_GROVE`; the PADDED_GRID cell is 768/192, avoiding global placement spam. Four-sided solid-footing and surface bounds guard mirror the established safe surface-root pattern. Static write envelope is X[-7,6], Y[0,8], Z[-5,5].
- Installer and runtime smoke asset lists now carry the new YAML and TerraScript, SHA-256 migration verification expects 14 feature/structure assets, and content manifest is 0.9.22. Bounds generation requires this custom root and Stage 50 checks exact scope, spacing, doorway, materials, non-overlapping writes and audited finite bounds. No block entities or unsupported stateful blocks were introduced.
- On a disposable copy of pinned ConfigPack `445848bc9f9f28fab1d760f01f9a552d93944681`, the installer completed twice with identical file hashes; it verified byte-identical installation of 40 feature/structure/biome files and reported grove-only kiln wiring. Generated Origen bounds profile is static, with 176 writes and exact envelope above. Stage 50 acceptance passed: 236 roots, 123 static profiles, 113 runtime-bounded profiles, zero deny-all, zero PNX mapping/property mismatches. The pinned ConfigPack/PNX audit independently reports zero block-ID mismatches, zero unresolved metadata/features, and zero unmatched feature roots. Project input validation and all 26 bounds-expression analyzer tests passed.
- Stage 50 also exposed two stale acceptance assertions: rollback cleanup was inspected in the wrong class, and commit admission expected an earlier inlined guard expression instead of the current captured guard snapshot. Updated the checks to inspect `PnxBlockEntityIntentApplier` and the current `guardState` contract.
- This is static/config acceptance only. We did not run a server or assert that the kiln appears in-world; placement fit, landscape aesthetics, Bedrock rendering and target resource cost remain runtime gates. The 60 independent biome / 150 structure R16 content minima, seasons/local weather, restart durability and target-server acceptance remain open.


### Native ConfigPack biome batch — 2026-12-19

- Restored four previously defined but unreachable pinned ecosystems, reusing upstream biome definitions and their dependency trees: `TRAVERTINE_TERRACES` in temperate warm highlands (terrace sampler + river/waterfall processors), `MANGROVE_SWAMP` in tropical rainforest lowlands (mangrove terrain, seagrass, mangrove-tree and firefly flora), `FROZEN_MARSH` in polar coast flats (frozen wetland, frozen river, snow layering/tree snow/blend), and `YELLOWSTONE` as a rare geothermal spot (multi-terrace relief, geothermal water and calcite palette). Frozen beach remains dominant at a 3:1 weighted selection over frozen marsh; Yellowstone is added to the existing rare spot choices rather than the ordinary climate list. Each profile validates a concrete source, climate/terrain parents, characteristic features and map color before route changes; registrations are idempotent and checked exactly once.
- Expanded the existing runtime-smoke script with a `--validate-config-only` preflight mode. It verifies the migrated ConfigPack, 14 fantasy structures/features, 9 native-biome routes/ecologies, climate parent mappings, bounds-related shape checks and scoped feature wiring, then exits before output/world creation. Full server smoke behavior and its acceptance criteria remain unchanged.
- On a disposable copy of pinned ConfigPack `445848bc9f9f28fab1d760f01f9a552d93944681`, the expanded installer passed twice with identical hashes across every file; the four new biome routes were unique and their concrete definitions resolved. `run-runtime-smoke.sh --validate-config-only` passed. Stage 50 passed with 236 roots (123 static, 113 runtime-bounded, zero deny-all), and input validation passed. The pinned ConfigPack/PNX audit remains at zero block identifier/property mismatches, zero unresolved metadata and feature YAML, and zero unmatched feature roots.
- The ordinary 60/150 content catalog, four dynamic seasons, localized weather effects, target-server placement/save/restart, and gameplay acceptance remain unfinished. Native ecosystem routes are configuration-level only; appearance, selection rate and performance still need runtime sampling.
## Seasonal climate foundation — 2026-12-19

- PASS: `bash -n` for the modified Stage 1–48 overlay, core-test runner and runtime smoke runner.
- PASS: `validation/validate-project-inputs.py` (`yaml=67`, `json=55`, `python=13`, `toml=1`, `xml=286`, manifest `0.9.22`, 14 features/structures, 12 fantasy biome definitions).
- PASS: all 26 tests in `validation/test_bounds_expression_analyzer.py`.
- PASS: `validation/test_seasonal_climate_integration.py` verifies four-season/window constants, base-biome selection, adapter installation/test wiring, test-runner inclusion and plugin task/journal lifecycle hooks.
- PASS: targeted Java 21 compile/run of `RuntimeBoundedPlacementGuardTest` with Eclipse Compiler 3.41.0 from `/dev/shm`: block-write and BlockEntity-intent limits are independent; envelope, forced-read and fail-closed state assertions pass. This confirms the earlier code-level fix only; live Terra feature placement remains unverified.
- PASS: updated `SeasonalClimateModelTest` after aligning two native climate overrides to pinned inheritance: `YELLOWSTONE` uses humid-continental baseline and `OAK_SAVANNA` uses temperate-oceanic baseline, despite name tokens that previously routed them cold/arid. ECJ Java 21 compile/run passed. Pinned YAML parent definitions were inspected directly; no runtime climate measurement is claimed.
- PASS: ConfigPack-only preflight verifies the `YELLOWSTONE` humid-continental parent asserted by the seasonal model, alongside the existing nine-profile/14-asset wiring. `run-runtime-smoke.sh --validate-config-only` passed; it does not start a server.
- PASS: direct `stage50_acceptance.py` content/bounds gate: 236 feature roots; 123 static and 113 bounded profiles; zero deny-all profiles and zero block identifier/property mismatches. This script does not compile Java.
- PASS: an isolated Java 21 compile/run using Eclipse Compiler 3.41.0 from `/dev/shm`: `SeasonalClimateModel`, `SeasonalClimateController`, candidate `TerraPlugin`, and `SeasonalClimateModelTest` compiled against the pinned PNX Core JAR; minimal stubs supplied only the Terra API/plugin runtime types. `SeasonalClimateModelTest: PASS`. Compiler and classes were temporary and did not consume workspace disk. This does not replace the full Terra/Adapter compile.
- NOT RUN: full core Java test runner, adapter compile and full Stage 50. This container has Java 21 runtime without `javac`; Stage 50 requires JDK 25. No server runtime, Bedrock weather, save/restart, or target-resource evidence was produced.
- Added source behavior: 4 seven-day seasonal bands, deterministic 2,400-tick regional weather windows, climate-family precipitation weighting and per-player Bedrock weather transitions every 100 ticks, scheduled only for Terra worlds. Biome classification uses Terra base biome with a vertical-biome fallback. This is visual weather only; ecological seasonal effects remain unimplemented/unverified.

- Cave ecology validation confirms that `CAVE_GLOW_LICHEN` is inherited once from pinned `BASE`, not redundantly registered by Moss Grotto or Crystal Caves. It checks the lush-cave water, spore, berry and dripleaf roots, locators/distributors, underground height range and nested dripleaf substrate dependency. Config-only smoke and R16 input validation pass at manifest `0.9.29`; no live cave placement was observed.

- Removed clay-dependent `LUSH_CAVE_WATER_POOLS` from `FANTASY_CRYSTAL_CAVES` after confirming its `ANCIENT_CAVES` palette contains no clay. Installer removes the legacy route on migrated pack copies; validator confirms pools stay in Moss Grotto, whose `LUSH_CAVES` palette provides clay and moss. Repeated installer application and config-only smoke passed.

- Pinned PNX Core registry probe showed `minecraft:snowy_plains` and `minecraft:snowy_beach` both expose temperature/downfall 0.5/0.5. Native Terra parents are polar; installed ConfigPack now maps Snowy Plains to `minecraft:snowy_slopes` (-0.3/0.9) and Frozen Archipelago to `minecraft:frozen_river` (0.0/0.5). The overlay validator and smoke reject drift. Config-only checks pass at manifest `0.9.29`; this is registry/config evidence, not a Bedrock client observation.


### Dependency fan-out static audit — after bounds catalog fix

- Reused the compiled pinned bounds catalog: 235 profiles, 122 static and 113 runtime-bounded. Static subset maximum horizontal write reach is 46 blocks (49 anchors for one target); admitted maximum remains 256 blocks (1,089 anchors). Ratio: 22.22× geometric candidates for one target.
- Source inspection: `requestedAnchors` plus `sessions` deduplicate normal overlapping submissions; rejected/failed requests can be retried. Every target still keeps its own barrier membership and reverse-index edges. No queue, memory, generation-throughput, or finalization-latency measurements are available.
- Exact biome/profile selection needs resolved inherited biome-feature-root mapping and proof covering every possible origin within each source chunk. Reducing reach without that proof would risk missed structures.
- Runtime benchmark not run because the previously established physical WAL reservation gate is unchanged. No attempts to bypass it or repeat disk diagnostics were made.

### Компактное представление target barriers — 2026-12-19

- JDK25 `javac --release 25 -Xlint:all -Werror`: candidate `CrossChunkDependencyScheduler` и обновлённый Stage17 test компилируются.
- Stage17 geometry assertions сравнили результат с независимым floor/ceil reference для 847 комбинаций coordinates/reaches, включая отрицательные координаты, reach 46 и 256. Assertions прошли; затем запуск остановился на открытии WAL (`Journal FileStore physical disk reservation denied`), до barrier/recovery lifecycle. Это geometry/compile evidence, не полный test PASS.
- Новый compact representation сохраняет count и все source anchors; существующий `barriersByAnchor` reverse index остается объектным edge map и пока является значительной частью стоимости при большом числе target chunks. Runtime heap/time savings не измерены.

- Follow-up performance check: unconditional per-target `String.format`/INFO registration diagnostic is now gated at DEBUG and only formatted when DEBUG is enabled. Modified scheduler recompiles cleanly on Java25 with `-Xlint:all -Werror`; no runtime throughput measurement is claimed.

### Bounds generator parity repair — 2026-12-19

- Fresh pinned ConfigPack audit/regeneration: 236 roots, 123 static profiles, 113 runtime-bounded profiles. Generator no longer drops the finite ±256 profiles from the dependency maximum; generated catalog also now contains the static 176-write `fantasy_charcoal_kiln` profile that was missing from the checked-in generated source.
- Full Stage50 content/bounds Python acceptance PASS on current disposable ConfigPack/inventory/catalog. 28/28 `test_bounds_expression_analyzer.py` tests PASS, including new generator regression. Java25 `--release 25 -Xlint:all -Werror` compiled the fresh generated catalog; probe returned `maxHorizontalReach=256`; Stage15AdapterGuardContractTest PASS.
- These are static/generator/component contracts; live dependency closure, WAL completion, placement, target-server performance and restart durability remain untested.

- Adapter integration follow-up: exact candidate scheduler/catalog sources were copied into the pinned Adapter overlay; `cmp` parity and direct Java25 `-Xlint:all -Werror` compilation passed. Full Gradle `testClasses shadowJar --offline` did not start because pinned wrapper distribution 8.13 was absent and its download failed with `ConnectException: Connection refused`; no wrapper version substitution was attempted.

- Corrected/checked the pinned Gaussian blend math: the 52-bit WhiteNoise mantissa quantizes raw values in `2^-51` increments; accepted Box–Muller samples therefore have `s>=2^-102`, so `|G|<12`. With amplitude30 Java's truncating cast yields at most359 blocks per axis; offsets from source tile positions `[0,15]` stay within sample-coordinate chunk indices ±23. Added numeric regression; bounds analyzer suite now 28/28 PASS. This does not model biome-provider neighborhood or root inheritance.
