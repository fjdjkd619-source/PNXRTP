# Актуализация документации — 2026-12-18

Эта точка относится к консолидации дерева `89ccc25272d96ada24a50cfc2eabb16c25f27ea1`
в ветке **`codespace-special-engine-x9p9577r6jpf9vwr`**. Работать только в ней.
`pnx-terra-standalone-integration` запрещено изменять, сливать, rebаse или
перезаписывать; её исходный remote SHA — `f34890a372fb2225bb73894228899dc529d3f93d`.
Старые branch/HEAD/workdir/dirty сведения ниже — исторические checkpoints.
Текущий фактический commit всегда проверять через Git, не подставлять старый HEAD.

Вход: [PROJECT_MASTER.md](PROJECT_MASTER.md); [ТЗ](GENERATOR_REQUIREMENTS.md),
[архитектура](GENERATOR_ARCHITECTURE.md), [техническая история](GENERATOR_TECHNICAL_HISTORY.md),
[методика](GENERATOR_VALIDATION.md), [результаты](GENERATOR_TEST_EVIDENCE.md).
Четыре обязательных документа остаются отдельными. Старые отчёты доступны по
точным исходным Git permalinks в тематических документах; архивных копий не создавалось.

**Генератор NOT COMPLETE / NOT ACCEPTED.** Последний Ledger state125 новее
верхнего state124 checkpoint ниже. На CPU quota200%/4GiB/swap0 (дисковый лимит
не эмулирован) state125 отказал до первого terrain: maintenance reservation
1111490560 > available1041372587 bytes, cgroup peak1499881472, OOM0.
Сохранены `/tmp/PNXRTP-continuation/state125-rPmtGa/baseline` и мир
`/tmp/tmp.BzYPbV4uGV` в прежней среде; их наличие в новом Cloud не подтверждено.
State123 остаётся FAIL0/5 за420s. State124 exit143 около16s — отдельный неполный
запуск, отправитель SIGTERM не установлен. Не объяснять его поздним shutdown bug.

В экспортированном source уже есть отдельный16MiB empty-WAL open и исправление
`Server.forceShutdown` на `getTick()` вместо milliseconds. После них успешного
runtime recheck в исходных документах нет. Source наличие staged entity capture
и physics wiring заменяет раннюю фразу «spawnEntity всегда disabled» только на
уровне реализации; durable activation/save/reload/gameplay остаются не приняты.

Следующая разработка: read-only сверить сохранённые state125 diagnostics и exact
exported source; затем на новом уникальном мире и проверенных артефактах подтвердить
empty-WAL admission, корректный stop, исходный критерий5durable targets/420s,
LevelDB+WAL ack и fresh-process reload/replay. Не перезаписывать прежние миры/логи.
Продолжить BE/NBT/container/loot/entity fixtures, multi-region content, fault/soak
и ручную Bedrock-приёмку по дорожной карте. В рамках консолидации сборки и сервер
не запускались. Действующий target — Nexuz.ru/Ryzen5700X/CPU200%/4096МБ/15ГБ/
два игрока/Pterodactyl/собственная Java/`start.sh`.

---

# PNXRTP — точка восстановления


Обновлено: 2026-12-17, после commit/push `8546618d`. Генератор НЕ ЗАВЕРШЁН / NOT ACCEPTED.

## Актуальный авторитетный checkpoint

### Git и сохранность

- Директория: /workspaces/PNXRTP; branch: pnx-terra-standalone-integration.
- HEAD: `8546618d` (`fix: hand off forced generation demands to level scheduler`); commit pushed to `origin/pnx-terra-standalone-integration`.
- Ветка и upstream: `pnx-terra-standalone-integration`; push завершился успешно (`a9df449b..8546618d`).
- Все согласованные source, patch, validation и documentation changes закоммичены в `8546618d`; staged index пуст. `git diff --check` прошёл перед commit.
- В рабочем дереве остались только два untracked test-world LevelDB resource directories: `src/test/resources/intermediate_generation_88503_16892303717311/` и `src/test/resources/upgraded_generation_87575_16604002711391/`. Это сохранённые результаты тестов, не включались в commit и не удалялись.
- Не выполнять reset/clean/stash/force checkout и не удалять эти resource dirs или сохранённые runtime evidence.
- Нет активных Gradle build/test/runtime команд или ожидающих command sessions. Resident GradleDaemon JVM оставлены без вмешательства.

### Текущая архитектура и выполненный handoff fix

Pinned integration refs: PNX Core 94366754702c88cdeea4a2f6316a6785c1099251; Terra 6.6.1 016961c19c41c2501737599175937ae40699beb1; Adapter 74318b4a1eae95322550f12d5eb8a76d92a93731; ConfigPack 445848bc9f9f28fab1d760f01f9a552d93944681. Stage1–55 apply workflow connects PNX scheduler/lifecycle, adapter transaction/WAL/finalization, Terra/ConfigPack feature and structure pipeline.

Worker-origin GenerationDemand handoff in ChunkGenerationManager now queues to Level scheduler with driveScheduled deduplication. Level-owner callback retains the current target, re-evaluates its center to close a reproduced lost-reevaluation race, and completes exceptionally on cancellation/closing/scheduler error. GenerationDiagnostic exposes driven chunks and driveScheduled. Root ForcedGenerationTest passes 3/3.

### Последние проверки и точные ограничения

- Full Stage1–55 PNX Gradle test on /tmp/PNXRTP-continuation/fullchain124/pnx: 1,442 tests, 0 failures/errors/skips, 272 suites; exit 0. Core shadowJar succeeded; 97,653,257 bytes, SHA-256 12bd8e676db623b9865e0ad938ecf3c79213e8295260c8b4c9c3e88069da9f49; class major 69 / Java25.
- Terra pinned JDK21 targeted generation-feature test + Bukkit-common shadowJar: BUILD SUCCESSFUL, 127 actionable tasks; artifact 11,647,305 bytes, SHA-256 446d6cd3bf84af4c7a3a66ea1ab2fa8b5740286952790c35ebe1640453e92496.
- Adapter exact-source scratch assemble/shadowJar and compileTestJava PASS after using scratch Lombok 1.18.48 for Java25 compatibility; 12 main-based adapter tests PASS. Artifact 12,084,027 bytes, SHA-256 aa2a60129787402435d2095ee65607ba18ef5502ac57b8b08759dbca5231eb65. Branch adapter build.gradle.kts unchanged.
- apply-stages1-55.sh on fresh exact refs /tmp/PNXRTP-continuation/fullchain126/{pnx,terra,adapter}: PASS; 235 bounds profiles; all three diff checks and five overlay cmp checks passed. This second copy was not built.
- Stage50 full runner: PASS after runner wiring now requires PNX JAR classpath and Java25 release. Report /tmp/PNXRTP-continuation/state124-stage50/acceptance-retry3.json. Static inventory: 235 roots, 122 static +113 runtime-bounded, 300 scripts, 107 dynamic nested targets, 602 literal states, zero identifier/property mismatches. Contract/static pass is not live placement acceptance.
- State123 remains latest complete 420-second smoke: FAILED 0/5 durable cross-chunk targets; snapshots had 45 stranded GenerationDemand with quiescent queues/workers. Evidence/world remain under /tmp/PNXRTP-continuation/state123/ and /tmp/tmp.FXMD0opjfK; do not modify.
- New state124 smoke output /tmp/PNXRTP-continuation/state124/runtime-smoke-seed-20261220-posthandoff/: FAILED/incomplete, runner_exit=1 phase=terra_generator_attached, server exit 143 about 16 seconds after start. Terra addons and ConfigPack loaded (13 generation stages), generator attached, neighborhood target (0,0) was requested, terrain chunks generated; no feature-stage completion or persisted target. It did NOT reach the 420-second/five-target wait. Captured log does not establish why SIGTERM happened. Preserved work/world is /tmp/tmp.75GDq9fycj; do not modify/delete/reuse as a new smoke world.

### Текущий блокер и точный следующий шаг

1. Read only the state124 server.log, runner-status.txt and preserved workdir to establish why the PNX PID ended with status 143 after attachment/terrain and whether the signal came from server lifecycle, harness, or environment. Existing log: /tmp/PNXRTP-continuation/state124/runtime-smoke-seed-20261220-posthandoff/server.log. Do not start a smoke in that world.
2. Verify the repaired patch51 applies cleanly to a fresh exact pinned Core checkout; root `git diff --check` passed before commit. Keep the existing external dirty Core checkout untouched.
3. Only after explaining early exit, run same seed 20261220 in a new unique output/workdir with preserved data and unchanged 420-second/five durable-target criteria. Then verify LevelDB + WAL acknowledgement and fresh-process reload/replay.
4. Continue remaining BE/NBT/container/loot/entity, multi-region structure/biome, fault/soak, target-memory and Bedrock gameplay acceptance gates. Do not report the generator complete.

Подробная последовательность событий находится в PROJECT_EXECUTION_LEDGER.md; статусы gates и критерии — в PROJECT_COMPLETION_ROADMAP.md. Исторический state123 recovery snapshot и ранний следующий шаг ниже superseded этим checkpoint.

Исторический checkpoint ниже отражает состояние до commit `8546618d`; текущие Git facts и следующие шаги приведены в актуальном checkpoint выше. Генератор не завершён и не принят.

## Репозиторий и Git

- Рабочая директория: `/workspaces/PNXRTP`.
- Ветка: `pnx-terra-standalone-integration`.
- HEAD: `a9df449bdff145bfdbfb8eab3c5c05d0169d5ecd` (`Preserve Sponge block entity payloads through Terra`, 2026-12-17 12:04:28 UTC).
- Upstream: `origin/pnx-terra-standalone-integration`, на момент проверки указывает на тот же HEAD.
- Remote URL: `https://github.com/fjdjkd619-source/PNXRTP`.
- Index/staged: пусто. Коммиты не создавались.
- Состояние дерева: dirty; сохранены все предшествующие пользовательские изменения. В этом цикле дополнительно изменены `ChunkGenerationManager.java`, `ForcedGenerationTest.java`, patch51 и три главных документа. Индекс до отдельной проверки/фиксации пуст.
- Предварительно существовавшие modified/untracked файлы по `git status --short`:

```text
 M CONTRIBUTORS.md
 M PNX-Terra-stages1-36-unified-candidate/README.md
 M PNX-Terra-stages1-36-unified-candidate/patches/51-core-generation-target-state-api.patch
 M PNX-Terra-stages1-36-unified-candidate/patches/55-terra-placement-guard-wiring.patch
 M PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java
 M PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.java
 M PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java
 M PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage27EntitySpawnFinalizationTest.java
 M PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorDiskAdmissionTest.java
 M PNX-Terra-stages1-36-unified-candidate/tools/generate_bounds_profiles.py
 M PNX-Terra-stages1-36-unified-candidate/validation/run-core-tests.sh
 M PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-contract-compile.sh
 M PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-smoke.sh
 M PNX-Terra-stages1-36-unified-candidate/validation/stage50_acceptance.py
 M PNX-Terra-stages1-36-unified-candidate/validation/validate-standalone-terra-contracts.py
 M PROJECT_COMPLETION_ROADMAP.md
 M PROJECT_EXECUTION_LEDGER.md
 M CODEX_RECOVERY_STATE.md
?? PNX-Terra-stages1-36-unified-candidate/apply-stages1-55.sh
```

`CONTRIBUTORS.md` already had one newly appended fork disclosure line before this consolidation; it was not edited in this task. Root `i-didnt-check-my-work.md` already contains the required exact fork checkpoint and was not changed. Do not remove/rewrite either file. No source/patch/config/test/script change from this session should be interpreted as clean or committed.

## Процессы и сохранённые доказательства

- Root `ForcedGenerationTest` завершён PASS (3 tests); patch51-only и patch51–53 pinned Core suites завершены PASS (по 1,442 tests); Core chain 51–53 `shadowJar` завершён PASS, JAR проверен через `unzip -t`. Полная Stage1–55 apply chain завершена на clean scratch refs; полный PNX test suite для неё сейчас выполняется. Нового runtime smoke ещё не запускали.
- State123 output exists: `/tmp/PNXRTP-continuation/state123/runtime-smoke-manager-counters/`.
- State123 world exists: `/tmp/tmp.FXMD0opjfK`.
- Earlier state118 compressed failure log: `/tmp/PNXRTP-continuation/state118/runtime-output-fixed-core2/server.log.gz`; uncompressed SHA-256 `0c50055dac2f0d84811197cd877b07d0ddc79ad12734be8082be095fe5d52c64`, related tmpfs log SHA-256 `02cab874b51d95e4869b21c214a019b3311f83bc9d34c80ed02ff8c2d4843fe0`.
- Related snapshots: `/tmp/PNXRTP-continuation/state123/manager-snapshots.txt`, `manager-snapshots-detailed.txt`, `demand-details.txt`; runner status is alongside smoke logs.
- Эти логи, мир, WAL/LevelDB и все предыдущие state outputs нужно считать сохранёнными доказательствами. Не перезаписывать, не удалять и не запускать новую проверку поверх них.

## Текущая архитектура и сделанные механизмы

- Terra 6.6.1 (`016961c19c41c2501737599175937ae40699beb1`) + ConfigPack (`445848bc9f9f28fab1d760f01f9a552d93944681`) соединяются с standalone PNX Core base (`94366754702c88cdeea4a2f6316a6785c1099251`) через PNX-Terra adapter (`74318b4a1eae95322550f12d5eb8a76d92a93731`). Старые baseline refs `c574993...`, `ff86b15...`, `7e92d94...` имеют отдельную историческую роль; не подменять ими active integration baseline.
- Candidate overlay строит root/nested placement scopes, deterministic placement keys/ordinal, cross-chunk dependency scheduler, WAL/checkpoint/compaction, derived sharded index, bounds validation, finalizer, block-state bridge, two-layer water policy и PNX lifecycle hooks.
- Stage54 добавляет Sponge BlockEntity payload capture; Stage55 — root/nested placement guard. Focused loader/guard tests и некоторые component builds ранее проходили на обозначенных snapshot, но это не доказывает текущую полную сборку или live acceptance.
- Stage35–36 описывают отсроченную PNX entity lifecycle: до durable save entity не входит в Level ticking/client visibility; replay использует UUID. Terra `spawnEntity` capture path всё ещё fail-closed, поэтому entity-bearing structures не считаются включёнными.
- Ранее записанные hashes в состоянии до этой ревизии: Core `dae58550a70dc4209027ba4c0311b414fd8409b212a225dfa6b20cd1f6d5af81`, Terra shaded `528a0887e0cc20cc72e401977b1cbf21f4cdf9bae7f437fd632810ccb0d9eba0`, Adapter `58f736ac357caeaaf13479ac6dc949fa38a62cad3bb151aa81ebaa0c08215160`. Это исторические artifact identities, не подтверждение текущей working tree сборки.
- Stage51 журнала в R16 отдельно включает streaming checkpoint/event history/external compaction; authoritative identities/indexes имеют finite fail-closed quotas. Patch filename `51-core-generation-target-state-api.patch` — отдельная Core API интеграция, не эта Stage51.
- Fantasy pack — частичный срез 13 feature roots/13 scripts/12 biomes. Требование проекта: ≥60 biomes/≥150 structures; сезонность/погода/полная региональная система также не приняты.

## Последние подтверждённые проверки

Все пункты ниже привязаны к историческому указанному source snapshot, не к текущему dirty checkout автоматически:

- Root `./gradlew test --tests org.powernukkitx.level.generator.ForcedGenerationTest` после финального тестового изменения: 3 теста PASS (worker handoff доступен в scheduler до heartbeat; intermediate dependencies завершаются; target upgrade виден). Предыдущий прогон выявил race в upgrade test; тест исправлен ожиданием завершения worker setup до запуска full demand.
- Patch51 применён в отдельном чистом checkout точной базы Core `94366754702c88cdeea4a2f6316a6785c1099251`: финальный diff прошёл `git apply --check`, `git apply`, `git diff --check`; `./gradlew test` завершён PASS, 1,442 tests. На второй чистой копии также последовательно применены patch52 и patch53, apply/diff checks прошли; полная Gradle suite 51–53 завершена exit 0, 1,442 tests. Затем `shadowJar` завершился PASS (artifact указан ниже).
- Patch51–53 `shadowJar`: `build/powernukkitx.jar`, 97,648,356 bytes, SHA-256 `83ba9c7b692749b8d8b5ddb9ceece415c2f7ecaa74d55af74f68fc1d43a0331f`; `unzip -t` reported no errors. Standalone Core artifact only.
- Полная `apply-stages1-55.sh --standalone-core` успешно завершилась на изолированных clone: `/tmp/PNXRTP-continuation/fullchain124/{pnx,terra,adapter}`. Stage48 catalog preflight — 235 profiles; patch/apply/overlay и diff checks завершились PASS. На PNX clone выполняется полный `./gradlew test`.
- Отдельный внешний Core checkout `/tmp/PNXRTP-continuation/pnx` остаётся dirty и не тронут; его прежняя trial реализация сама по себе всё ещё не является проверкой текущего патча.
- Stage50 constituent checks/core suites и runtime-contract compile прошли после исправления harness; монолитный `run-stage50-acceptance.sh` после последних исправлений не запускался. Не обозначать как полный Stage50 rerun.
- Adapter system Gradle9.8.2/JDK25 + Lombok1.18.48: compile/shadowJar PASS, JAR 12,085,079 bytes; двенадцать main-based adapter contracts PASS отдельно. Его Gradle `test` упал на JUnit discovery; это не test PASS.
- Terra Bukkit shaded build/focused tests прошли на отдельных более ранних кандидатах; полный Terra aggregate зависел от Allay `org.allaymc:stateupdater:master-SNAPSHOT`.
- Sponge schematic converter test прошёл на JDK21/Gradle8.12 (11 tasks, 2 executed), в том числе nested BlockEntity/loot/spawner/sign payload coordinate conversion. Это loader test, не генерация/сохранение в PNX мире.
- State123 диагностические snapshots были собраны read-only и являются подтверждённым evidence причины, описанной ниже.

## Последние проваленные / недействительные проверки

- **State123 runtime smoke — FAIL.** Seed `20261220`, исходный критерий 420 секунд и пять durable cross-chunk targets: `0/5`. Terra/ConfigPack booted, 13 feature stages executed, 81 source anchors became durable, target `(0,0)` достиг prepared/apply-ready, durable target save/WAL acknowledgement не появился.
- **45 зависших `GenerationDemand`.** Quiescence snapshot: `pending=0`, `inFlight=0`, `dirtyCenters=0`, очереди пусты; 45 perimeter demands на `NEEDS_STRUCTURE_PP` с target `NEEDS_POPULATION`, `driven=0`, без запланированного request owner.
- **Причина state123 локализована и исправление внесено в текущую рабочую копию:** worker-origin `driveDemand()` теперь дедуплицирует передачу на Level scheduler (`driveScheduled`); scheduler вызывает `retainDriven()` на Level owner thread. Отмена, закрытие Level и ошибка постановки завершают demand exceptionally. Intermediate target использует актуальный `targetNativeId`. Runtime smoke после исправления отсутствует.
- `GenerationDiagnostic` дополнен числом удерживаемых dependency chunks и флагом ожидающей handoff задачи. Root focused test проверяет pending handoff до heartbeat; это не доказывает durable target save.
- **Patch 51 восстановлен:** unified diff структурно корректен, применён к отдельной чистой копии pinned Core и скомпилирован. Полные Core tests, полный patch chain и fixed runtime smoke не подтверждены.
- State122 — INVALID: script менялся пока smoke был запущен, runner завершился shell syntax/exit2. Не считать воспроизведением или pass.
- State120/121: 0/5 durable targets. Их queue-state гипотеза уточнена/заменена state123 snapshots; ошибки отмены futures и shutdown после timeout — последствия остановки, не первопричина.

## Блокеры и незакрытые задачи

1. Дождаться результата full-chain PNX `./gradlew test`; затем провести Terra и Adapter exact-ref builds/tests последовательно и выполнить полный Stage50 runner.
2. Усилить проверки handoff для duplicate demand и scheduler cancellation/rejection, если тестовый API позволяет изолировать эти сценарии без ослабления контрактов.
3. Выполнить полный Stage50 runner после завершения всех его зависимостей и текущих harness corrections.
4. Только после этого запустить новый smoke в новом output/world с исходным критерием 420s/5 targets. Подтвердить durable LevelDB write + WAL `ChunkApplied` и повторную загрузку в новой JVM. Существующие state120–123 миры и логи не использовать как output и не изменять.
5. Сквозная Terra feature → BlockState + full BE/NBT/container/loot → WAL → LevelDB → fresh process, включая Mob Room, nested/cross-chunk, rollback and replay.
6. Проверить biome/terrain/structures по регионам/seeds, bounds/rotation/collision, water layers, physics, lighting; расширить pack до требований. Затем capacity/fault/soak и целевая память/диск.
7. Bedrock/gameplay client acceptance отсутствует; генератор нельзя объявлять завершённым без неё.

## Точный следующий инженерный шаг

Следующий шаг: дождаться полного Core test процесса в `/tmp/PNXRTP-continuation/fullchain124/pnx`. Если он проходит — собрать/test Terra и Adapter в этих же scratch checkout последовательно, затем выполнить Stage50 monolithic runner. Если падает — сохранить failure report и исправить воспроизводимую несовместимость в нужном source/patch. Существующие dirty checkout и state123 evidence не трогать. Runtime smoke не запускать до сборки Core/Terra/Adapter и обязательных контрактов.
