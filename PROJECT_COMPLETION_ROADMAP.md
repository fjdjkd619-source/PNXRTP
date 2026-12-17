# PNXRTP — рабочий маршрут завершения генератора

Этот документ — единственный текущий рабочий маршрут завершения генератора. Старые планы и стадийные документы используются как технические источники требований и доказательств, но не задают последовательность текущей работы. Этот roadmap определяет порядок задач и ведёт непрерывный журнал; в нём нельзя объявлять критерии пройденными без соответствующих проверяемых результатов.

## Принципы работы

- Проверять маленький законченный результат как только он доступен. Не копить изменения «до идеала» перед первой проверкой.
- Сохранять нужные продукту критерии качества и безопасности; подтверждать каждый выполненный критерий измерением или артефактом.
- Разделять исходники, сборку, тесты, packaged artifacts и runtime acceptance. Каждый статус получает собственное доказательство.
- Исправлять первую подтверждённую причину сбоя. Не очищать полезный Gradle/Maven cache и не менять исходники из-за временной сетевой ошибки.
- Держать неизменными pinned SHA и выполнять Terra/Core/adapter только в изолированных checkout.
- Вести историю ниже в разделе «Журнал текущей работы», а доказательства и результаты дублировать в execution ledger и recovery state.

## Рабочие этапы

### A. Воспроизводимая локальная сборочная среда

**Цель:** иметь на Android ARM64 проверенные JDK, Gradle distributions и доступ к зависимости каждого закреплённого компонента.

**Критерии:** точные SHA checkout; JDK 21 для Terra; JDK 25 для Core/adapter; Gradle 8.12/9.9.3/8.13 с контрольными суммами; TLS-верифицированные репозитории; сохранённые полные логи; зафиксированная доступность памяти и диска.

**Почему первым:** сборка является главным обратным каналом по совместимости. Ошибки сети, toolchain и ресурсов надо отделить от дефектов исходников до правок продукта.

**Сейчас:** Java 21/25 установлены. Gradle 8.12/9.9.3/8.13 восстановлены ранее. Tectonic 4.2.1 успешно разрешён независимым probe с SoloStudios. Terra full assemble ранее прошёл на pinned Terra с двумя workers (run 0305c, повторно run 0307). Java 21/25 и wrapper distributions доступны. A пока BLOCKED_EXTERNAL_DEPENDENCY: отдельные Gradle 8.12/9.9.3 обращения получают TLS EOF к нескольким официальным/проектным репозиториям, хотя независимые curl/JDK GET/HEAD подтверждают отдельные endpoints; целостная dependency resolution для всех checkout не доказана. Ограниченная диагностика завершена; не повторять одинаковые сетевые запросы без нового сигнала.

### B. Интеграционный build baseline

**Цель:** получить целостные Terra shaded JAR, standalone Core runnable JAR и PNX-Terra adapter JAR на зафиксированных checkout’ах.

**Порядок:** сначала завершить Terra `assemble :platforms:bukkit:common:shadowJar`; затем выполнить закреплённый integration helper, который строит Core и adapter. Собирать последовательно с двумя workers на Android, использовать накопленный cache и отдельный лог каждого запуска.

**Критерии:** `BUILD SUCCESSFUL`; ожидаемый единственный JAR на каждый компонент; проверенные manifest/entry point; SHA-256 и размеры записаны; точные ошибки и первые failing tasks сохранены.

**Сейчас:** Terra shaded artifact остаётся подтверждённым (11,646,324 bytes; SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`). На изолированных candidate sources Core `shadowJar` прошёл (state58 JAR SHA-256 `69fdc0248a91b662314dea980e357a66fad11506d3fe3654adc2dfc400905121`) и Adapter `testClasses shadowJar` прошёл (state58 JAR SHA-256 `302545719ff178574b9d313a85b3551f655c61ebf54378cd75b7536e54702e48`); 12 executable Adapter tests прошли против сохранённого Core/Terra pins. Полный clean dependency-resolution/helper gate всё ещё не доказан, поэтому reproducibility criterion A/B остаётся частичным.

**Почему:** интеграционный граф доказывает компиляцию связанных частей и раньше показывает несовместимость API. Параллельное редактирование нескольких компонентов затруднит установление причины.

### C. Контракты Core и адаптера

**Цель:** закрыть API и поведенческие границы без подмены строгих правил регистрации и durable placement.

**Подзадачи:** завершить матрицу Core ↔ Terra ↔ adapter; проверить world/chunk/generator lifecycle; block states и aliases; items/enchantments/damageability; biome lookup; структуры; deferred entity creation и WAL intent path; threading/error propagation.

**Критерии:** каждый используемый API сверяется с pinned source; неизвестные registry IDs fail closed; нет AIR/ID 1 fallback; регрессионные тесты на позитивные и отрицательные случаи; свежие compile и test evidence.

**Источники:** Stage 2 compatibility specification и существующие validation scripts/tests. Уже внесённые Stage 1–48 изменения считаются исходной реализацией, но не сертификатом.

**Текущая проверка:** pinned source static contract runner прошёл после исправления проверки, которая ожидала уже заменённую цепочку async stages вместо фактического `stage.applyAsync(context).join()`. Зафиксирована и исправлена fail-open ветка при отказе stale-finalization cleanup. Изолированная интеграционная компиляция Core и Adapter теперь прошла; свежая чистая dependency resolution остаётся ограничением среды. Runtime интеграция не закрыта: последний сохранённый smoke log завершился при загрузке ConfigPack и не содержит acceptance evidence.

### D. ConfigPack и безопасные границы размещения

**Цель:** воспроизводимо мигрировать pinned Terra ConfigPack, применить fantasy pack, проверить инвентарь и bounds.

**Критерии:** exact TerraOverworldConfig SHA; migration/audit без ошибок; catalog profile count и полный inventory зафиксированы; неизвестные roots deny-all; packaged adapter JAR содержит тот же проверенный каталог; deployment config сохраняет seed, dimensions и options.

**Почему после build baseline:** сначала ловим build/API ошибки, затем проверяем отдельные данные и упаковку. ConfigPack generation остаётся детерминированной и повторяемой.

**Текущая проверка:** static Stage 50 acceptance прошёл на pinned Terra config/inventory и isolated adapter catalog: 235 roots, 118 statically bounded, 117 finite runtime-bounded, 0 deny-all. Python bounds analyzer: 21 tests PASS. `validate-project-inputs.py`: YAML 60, JSON 28, Python 13, TOML 1, XML 7, manifest 0.9.21 — PASS. Это статические проверки, они не подтверждают фактическое размещение в мире.

### E. WAL, recovery и ресурсные гарантии

**Цель:** подтвердить Stage 1 policy и transactional placement на границах памяти, диска, чанков и отказов.

**Критерии:** пределы encoded bytes и fan-out; checkpoint/compaction/replay invariants; disk/heap admission; cleanup temp files; entity/block-entity intents; идемпотентность и сохранение данных при ошибке. Проверки должны охватывать несколько миров и filesystem/resource failure cases, предусмотренные policy и тестовыми спецификациями.

**Почему отдельным gate:** успешная генерация не доказывает устойчивость WAL, а тесты WAL не доказывают работу игрового runtime. Разделение упрощает диагностику и не смешивает корректность с производительностью.

**Текущая проверка:** независимый Java 21 Core/WAL suite прошёл с exit 0 в `.git/integration-continuation/state59-core-tests.log`: compaction, checkpoint, reopened/rebuilt placement/anchor/applied indexes, CRC recovery, retention, disk admission и shard quotas. Новая regression реально добавила 25,001 уникальную запись (выше старого глобального лимита 25,000), проверила disk-backed lookup до и после закрытия/reopen; exit 0 в `.git/integration-continuation/state59-capacity-regression.log`. Проверки физического 320 MiB shard quota и pre-WAL failure сохранены. Gate E остаётся частично открытым до runtime save/reload/restart/recovery и дополнительных filesystem/long-soak сценариев.

**Текущая точка F:** state57 сохранил один из пяти ожидаемых durable cross-chunk targets и timed out на соседних barriers; state58 log обрывается при загрузке ConfigPack, поэтому этот запуск нельзя использовать как pass или как диагностированную причину. Следующий шаг — повторить ограниченный smoke с сохранением server work directory/world, собрать точную ошибку и per-anchor demand trace, затем исправить barrier progression и доказать несколько durable target chunks.

### F. Реальный runtime acceptance

**Цель:** проверить генератор в запущенном PNX на целевой конфигурации.

**План прогона:** установка проверенных JAR и ConfigPack; запуск сервера с Terra на default Overworld; подтвердить plugin bootstrap, загрузку pack и выбор generator; создать контролируемые чанки; проверить ожидаемые биомы/структуры; сохранить мир, перезапустить и проверить сохранность; закрыть мир и сервер с проверкой drain lifecycle.

**Критерии:** полные server logs, версия Java, SHA артефактов и seed; ошибки отсутствуют; генерация воспроизводима; save/reload и lifecycle выполняются. Runtime smoke и статические harness не выдаются за полноценный игровой acceptance.

**Дополнение 2026-12-16:** state89 подтвердил Terra/ConfigPack runtime, фактическое chunk population, пять обязательных durable cross-chunk targets, 13 feature stages, отсутствие generation diagnostics и чистый child exit 0. Сохранённый тот же world был повторно открыт в state90; WAL replay подтвердил 23,402 последовательных события, 23,148 placement records, 121/121 anchor, 12 applied chunks и ноль повреждённых tail bytes за 88,999 ms. Чистый shutdown state90 ещё идёт: после graceful stop PNX продолжил drain принятых generation tasks. Ненулевые BlockEntity intents не наблюдались; водный слой, физические fantasy landmarks, межчанковая геометрия, окончательная save/reload и игровой критерий остаются открыты.

### Runtime SIGTERM attribution — state70/71/73 and state89

Сохранённые state70/71/73 runner logs сообщают, что child уже завершился с кодом 143, а последняя строка сервера — начало чтения ConfigPack; следовательно, это не сигналы, посланные cleanup этих запусков, и Java-ошибка загрузки не зафиксирована. Отдельная state65 signal trace показывает внешний `SIGTERM` (`SI_USER`, `si_pid=0`, uid за границей PID namespace), без OOM-событий, но причинную связь с каждым старым запуском доказать нельзя. state85 получил 143 от cleanup после более поздней WAL heap-admission ошибки; state82 — cleanup после runtime PASS. Foreground managed run state89 завершился кодом 0 и не повторил ранний сигнал. Причина старых внешних сигналов остаётся неизвестной; утверждать, что их вызвал ConfigPack loader, нельзя.

### G. Поставка и закрытие проекта

**Цель:** подготовить проверяемый пакет и завершить все формальные acceptance gates.

**Критерии:** финальный build на точных pins; артефакты и checksums; plugin manifest; deployment instructions/config; required tests; runtime acceptance; перечень известных ограничений; итоговый audit. Только после этого соответствующие стадии отмечаются CERTIFIED.

## Технические источники

Старый ledger, Project Dossier, WAL policy, API compatibility specification, validation scripts и тесты остаются справочными источниками конкретных требований. Рабочая последовательность задаётся только разделами A–G выше. Результат каждого независимого gate можно проверять сразу; общий статус проекта повышается лишь после сбора всех нужных доказательств.

## Текущие блокеры

1. **BLOCKED_EXTERNAL_DEPENDENCY:** helper runs 0307/0309 выявили Gradle Apache HTTP TLS EOF при POM/JAR GET/HEAD в Maven Central, Gradle Plugin Portal, OpenCollab и других репозиториях. Curl/JDK probes смогли получить отдельные endpoints с TLS verification включённой; это указывает на нестабильность Gradle transport/среды, но точную сетевую первопричину не установили. Snapshot metadata также была устаревшей для одного OpenCollab timestamp (текущая metadata/POM/JAR проверены; Gradle refresh добавлен к retry). Диагностика ограничена; переход к независимому статическому аудиту вместо бесконечных повторов.
2. Предыдущий запуск с четырьмя workers был остановлен до итоговой строки. На телефоне четыре workers приводили к чрезмерной нагрузке. Использовать два и не запускать тяжёлые процессы параллельно.
3. Предыдущий run 0302 выполнялся 11m03s и упал на TLS для `lwjgl-openal` и `jtracy` Linux natives. Исправленная local mirror подготовка привела к run 0305c `BUILD SUCCESSFUL` за 2m06s; Terra shaded JAR проверен отдельно.
4. Runtime acceptance, final artifact/deployment/manifest/checksum audit и полное закрытие Stage 1 не доказаны.

## Журнал текущей работы

### 2026-12-15 — Создание маршрута
- **Что сделано:** создан общий маршрут A–G с критериями и зависимостями результатов. Записан результат последней Terra сборки 0302 из фактического лога.
- **Следом:** стабилизировать TLS загрузку natives без отключения проверки TLS и без чистки кэша; повторить Terra build на двух workers; при pass перейти к integration helper.
- **Что осталось:** Core/adapter full integration, package gates, reliability/regression gates, runtime acceptance, delivery audit и официальная сертификация.

### 2026-12-15 — Переход на единый рабочий маршрут и очистка посторонней папки
- **Что сделано:** этот roadmap установлен как единственный порядок текущей разработки; прежние стадийные планы оставлены только источниками технических критериев и evidence. Проверены ссылки на `AI mobs/`: каталог содержал 14 tracked-файлов отдельного BDS research track; отдельно проверен tracked BDS ZIP `reference/BDS/bedrock-server-1.26.66.1.zip` размером 98,095,547 байт. `rg` не нашёл их использования pipeline генератора. Каталог и ZIP удалены из рабочего дерева по запросу пользователя.
- **Изменения документов:** Project Dossier и source inventory помечают BDS материалы как исторический снимок, а не доступные текущие файлы. Устаревший отдельный план Stage 1.5 сохранён как историческая запись; он больше не управляет порядком работ.
- **Следом:** стабилизировать TLS загрузку natives без отключения проверки TLS, повторить Terra build на двух workers и перейти к интеграции при наличии полного успешного артефакта.
- **Проверка:** `git diff --check`; подтверждение списка удалённых путей и отсутствия файлов каталога; проверка, что Java production sources и `.github/workflows/` не менялись.

### 2026-12-15 — Terra full assemble baseline; subsequent dependency resolution externally blocked
- **Что сделано:** оба отсутствовавших native artifacts (`com.mojang:jtracy:1.0.29:natives-linux`, `org.lwjgl:lwjgl-openal:3.3.3:natives-linux-arm64`) скачаны только после проверки, что их нет в Gradle cache. TLS verify result — 0; publisher SHA-256 совпали. Cached companion JARs перенесены в отдельный локальный Maven mirror после сверки их SHA-1 с Gradle cache content-address directories. Offline native probe прошёл. Успешный actual project compileClasspath resolution подтвердил LWJGL base dependency и Terra dependencies.
- **Изменения:** никаких product-source edits. Временный mirror/init scripts и логи лежат только в `/tmp/PNXRTP-stage15/`. Terra pinned checkout остался в `/tmp/PNXRTP-stage15/terra-overlay`.
- **Проверка Terra:** Gradle 8.12, JDK 21, два workers, `assemble :platforms:bukkit:common:shadowJar`, exit 0, `BUILD SUCCESSFUL in 2m 6s`, 240 actionable (47 executed, 193 up-to-date). Лог `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c.log`; memory samples `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c-resources.log`.
- **Artifact:** ровно один `*shaded.jar`; `Terra-common-6.6.1-BETA+016961c-shaded.jar`, 11,646,324 bytes, SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`; `unzip -t` passed; `META-INF/MANIFEST.MF` содержит `Manifest-Version: 1.0` и не содержит Main-Class (для Terra shared Bukkit-common shaded library этот helper требует только JAR; Core Main-Class проверяется отдельно).
- **Предупреждения:** Gradle вывел `Could not determine Mixin version for jar manifest` для remapped mixin artifacts. Это пока не проверено как влияющее на Terra Bukkit shaded JAR; inspect packaging/integration outputs if relevant.
- **Следом:** проверить wrapper cache pins без повторной загрузки distributions и выполнить штатный integration helper с Java 21/25; Core/adapter и их manifest/artifact checks остаются открытыми.


### 2026-12-15 — Ограничение повторов TLS и переход к независимому аудиту
- **Что сделано:** два интеграционных helper цикла после Terra PASS локализовали нестабильные Gradle TLS EOF; exact Central Kotlin artifact прошёл curl GET/HEAD с TLS_VERIFY=0; OpenCollab stale snapshot build 20261026 дал 404, а metadata build 20261215 и текущие POM/JAR доступны с TLS verification. Подробные evidence/logs перечислены в LOG-0309/0310 и recovery state.
- **Изменения:** только изолированный validation helper: корректное обнаружение JAR без `/dev/fd`, канонический Maven Central URL, bounded retries только для transient transport EOF (до 6 с backoff/Gradle metadata refresh), plain console. Полный исходный stack trace сохранён. Основные Java/Kotlin исходники и workflows не затронуты.
- **Результат:** Gradle dependency resolution пока `BLOCKED_EXTERNAL_DEPENDENCY`; не объявлять Core/adapter готовыми. Повторять сеть только при новом доказательстве доступности/изменения условий.
- **Следом:** проверить git/content state pinned isolated checkouts и выполнить независимый аудит C/D/E: API/biome/structure/bounds/ConfigPack/WAL/test traceability.

### 2026-12-15 — Независимые статические gates и stale finalization guard
- **Что проверено:** `validate-project-inputs.py` PASS (60 YAML, 28 JSON, 13 Python, 1 TOML, 7 XML; 35 patch references; manifest 0.9.21); bounds analyzer 21/21 PASS; `validate-standalone-terra-contracts.py` PASS; Stage 50 static acceptance PASS с inventory pinned Terra config и каталогом isolated adapter. JSON evidence `/tmp/PNXRTP-stage15/logs/stage50-static-acceptance-0311c.json`; logs `project-input-validation-0311.log`, `bounds-analyzer-tests-0311.log`, `terra-contract-static-0311c.log`.
- **Что исправлено:** `PnxCrossChunkFinalizer.applyTarget` теперь не продолжает после неудачной попытки удалить stale prepared projection, пока эта же запись остаётся pending (например, во время durable persist/закрытия). Добавлен regression для runtime guard: stale cleanup запрещена во время persistence и разрешена для конкретного pending handle в открытом runtime. Static validator скорректирован к фактическому `Generator.runGenerationTask` контракту и игнорирует комментарии при проверке опасных entity calls. Stage 50 assertion обновлён на текущий SNBT sanitizer variable.
- **Проверка кода:** финализатор и новый regression ещё не скомпилированы; полный Java Stage 50 runner сейчас подготовлен к запуску с временным `BUILD_DIR`, поскольку четыре shell harness ранее использовали недоступный здесь Bash `/dev/fd` process substitution. Изменения runner используют временный source-list файл; production API/workflows не затронуты.
- **Следом:** проверить полный Java 21 Stage 50 runner с точным pinned PNX source и отдельными build/log paths; затем подготовить requirements traceability matrix A–G со ссылками на тесты и runtime evidence.

### 2026-12-16 — Продолжение в основном checkout: состояние сквозной интеграции
- Рабочее дерево `/workspaces/PNXRTP` обновлено fast-forward до `440827cfaa2ed1bb71883175a925451424df591b`, ветка сохранена. Каталог `PROJECT_DOCUMENT_CATALOG.md` перечисляет отслеживаемые документы, интеграционные конфигурации, сценарии и тесты; это инвентаризация, не знак полного прочтения.
- Исторические результаты сборки A/B см. в последнем `PROJECT_EXECUTION_LEDGER.md`: Terra, Core и adapter ранее собирались на закреплённых ревизиях. D: статические bounds и inventory проходили, но последний runtime провалился при загрузке Sponge palette. E: тесты существуют, но live crash/recovery не сертифицирован. F/G и Bedrock gameplay не пройдены. Stage 49 описывает частичный набор контента; полнота заявленных средневековых и древних структур остаётся открытой.
- По C/F добавлен ограниченный схемой перевод `shape` лестниц в PNX `minecraft:corner`; регрессии переводов и именованных пространств проходят на contract stubs. `waterlogged` остаётся блокирующим: PNX хранит воду во втором слое и текущий placement сохраняет ранее существовавшую жидкость при отсутствии явного признака. Молчаливое удаление свойства недопустимо; требуется передавать признак через Terra state и обе ветки placement, проверяя WAL и восстановление.
- Адаптер с этим изменением собран на точной ревизии с ранее полученным Core JAR (offline, 26 с); root test прошёл за 2m29s. Оба результата не подтверждают runtime и не закрывают водный блокер.

### 2026-12-16 — Water intent and Sponge palette diagnostics
- Explicit water state now survives Terra parsing into both layer-writing paths; tests and adapter compile pass, but readback and runtime save/replay remain open. Five preserved runtime attempts found successive palette incompatibilities and the latest fails on chest facing before pack registration. Four migrated Sponge mob rooms contain chest/spawner BlockEntities that the pinned Sponge loader does not forward; this is a distinct release blocker, not solved by TerraScript entity staging. Details and artifact locations are in the execution ledger.

### 2026-12-16 — Water readback and post-pack runtime status
- PNX layer 1 is now mapped back to Terra `waterlogged` state in both server-world and proto-chunk reads; delegate contract covers explicit wet/dry reconstruction. Both placement paths stage layer 1 based on explicit wet intent, and WAL record/checkpoint/digest code carries block layer plus canonical state. Actual restart/recovery of waterlogged world data remains unverified.
- ConfigPack now registers and TerraGenerator attaches in state29/state30 runtime. state29 confirms feature placements (including amethyst and big dripleaf) but acceptance remains blocked by zero durable cross-chunk targets, 1,089-anchor barriers, 91.55% sampled land outside the configured interval, and widespread fail-closed missing-bounds diagnostics for ordinary Terra feature wrapper structures. state30 reruns the latest artifact; see ledger for result. No gameplay or Bedrock-client evidence exists.

### 2026-12-16 — Empirical continental rebalance and current runtime gate
- Same-seed Terra provider samples show offset `0.35` yields 90.23% land (10 fantasy-biome hits), while offset `0` yields 67.19% (9 hits), each over 256 points spanning the same 32,768-block footprint. The overlay, manifest and Stage 50 invariant now use offset `0`; scale `2`, spread `1` and the existing 55–80% runtime acceptance interval are unchanged. This is a fixed-seed diagnostic result; more seeds are needed to characterize variation.
- state40/state41 confirm ConfigPack registration and TerraGenerator attachment, but the persistence barrier remains blocked: a target requires 1,089 anchors at the current conservative 256-block reach. state40 ended with zero durable target chunks; state41 was stopped after its diagnostic sample. Neither run passed runtime smoke acceptance. Water layer save/reload, BlockEntity persistence and Bedrock gameplay are still unverified.

### 2026-12-16 — Bounds proof increment and adapter checks
- The generated bounds inventory now has 122 static profiles and 113 finite runtime-bounded profiles, with four additional source roots statically bounded. Focused bounds tests (26), Stage 50 static content/bounds validation, Java 21 delegate contract, pinned Adapter `shadowJar`, `testClasses` and all 12 executable Adapter tests pass. The 256-block fallback remains active, so the complete target barrier is still 1,089 anchors and runtime acceptance is blocked.
- Continue by proving tighter bounds across the remaining active feature roots, then rerun runtime cross-chunk persistence only after the computed envelope changes. Live water-layer persistence, BlockEntity save/recovery, restart integrity and Bedrock gameplay still require direct evidence.
- Full Stage 50 runner subsequently passed, including WAL compaction and PNX lifecycle contracts. Three fixed-region biome-provider samples at offset `0` measured 67.19%, 64.45% and 63.28% land with 9, 6 and 11 fantasy hits; local block-column samples ranged from 1.72% to 100% land depending on seed and are explicitly non-representative. Runtime still completed only each target anchor and persisted zero cross-chunk targets, with the 1,089-anchor / 256-reach barrier. No world save/reload or gameplay acceptance is claimed.

### 2026-12-16 — Runtime reach correction and partial durable target

- Excluded only rejected runtime-fallback profiles from the scheduler's global verified reach. Reach is now 46 blocks (49 expected anchors), down from 256 blocks (1,089 anchors); runtime guard limits were not reduced. Full Stage50 and pinned Adapter build pass.
- Runtime state50 proved Terra attachment, ConfigPack use, 13 feature stages, a 68.75%/7-hit provider sample, 49/49 durable source anchors, and one durably persisted target chunk. The five-target runtime gate still failed at 1 persisted target because neighboring target envelopes did not complete their outer anchors. Investigate the demand/retry interaction before claiming cross-chunk stability.
- Water-layer save/reload, Sponge schematic BlockEntity capture, world restart/recovery and Bedrock gameplay remain unverified. Generator acceptance remains open.

### 2026-12-16 — state51 runtime trace: outer-ring queue stall

- Opt-in anchor request tracing and bounded runtime runner flag added. state51 again confirms ConfigPack and Terra attachment; provider sample 68.36% land / 6 fantasy hits, generated local columns 96.80% land (1,239/1,280, diagnostic only), 49 durable anchors and one durable target `(0,0)`. Five-target runtime acceptance failed.
- Trace found 72 dependency requests submitted to PNX at `NEEDS_POPULATION`, 40 corresponding stable-state futures reached, and eight requests already owned by PNX. At timeout the unresolved submitted set was the outer ring at coordinates where x or z = ±4; the central `[-3,3]²` anchors completed. Compute workers were idle in a preserved thread dump, indicating demand scheduling/requeue investigation is now first priority. Exact evidence and successful Adapter/test checks are in `PROJECT_EXECUTION_LEDGER.md`.
- A small central cross-chunk WAL target is durably persisted, but neighboring target envelopes do not finish. Do not call cross-chunk placement accepted. Next instrument internal Core demand/queue state per coordinate and add a deterministic regression before modifying queue logic. Water runtime save/reload, Sponge schematic BlockEntities, restart/recovery, broader structure integrity and Bedrock gameplay remain open.

### 2026-12-16 — state52–state57: WAL capacity and target barrier follow-up

- Stage E evidence improved: the former 25,000-placement global in-memory ceiling was obsolete after placement records moved into the disk-backed sharded index. It was removed while shard, fan-out, aggregate disk, disk-admission, CRC, and recovery protections remain. The full candidate Java suite exited 0; compaction, checkpoint, index rebuild, CRC recovery, legacy-capacity regression, and physical shard/disk quota tests passed. Stage 51 is still not closed because live persistence and broader workload/quota measurements remain incomplete.
- Core can now report the active full-completion demand separately from coarse `isChunkGenerating`; the regression verifies an intermediate demand upgraded to `COMPLETE`. Adapter now registers the target barrier again at the actual full-finalization boundary, which removes observed missing-target failures without skipping dependency barriers.
- state57 still fails the five-target live gate: Terra and ConfigPack loaded, 90 anchors completed, central target `(0,0)` persisted, but the four-neighbor run timed out at one target while adjacent barriers still had 7–15 accepted anchors in flight. No placement/WAL/registration failure occurred. The barrier lifecycle is therefore the first unfinished integration criterion; it is not accepted based on the central chunk.
- Remaining release gates stay open: live multi-target cross-chunk generation and structure integrity; water layer write/read/save/reload; Sponge chest/spawner BlockEntity preservation; full world save, restart, WAL recovery and reload; multiple-region runtime sampling; Bedrock client/gameplay. No gameplay or external client test was performed.

### 2026-12-16 — Runtime signal and smoke harness diagnosis (state76–state80)

- state77 confirms runtime pack registration, Terra attachment and real generation. Its five-target barrier ended short at one target; runtime log and thread dump are preserved under `.git/integration-continuation/state77-*`.
- The Core's default async stage boundary contradicted the intended Stage 52 inline default. It now executes regular generation stages on the existing worker while genuinely asynchronous barrier stages keep their overrides. Focused Core tests and a runnable Core package passed. The pinned Adapter binary API is unchanged; a fresh Adapter build/runtime check remains required.
- state79 generated 91 durable source anchors and two durable targets, but a concurrent edit to the active shell harness caused a parse error; its cleanup then terminated PNX. A separate earlier signal trace records an external `SI_USER` signal outside the container namespace and no OOM evidence. Do not conflate these two causes. The current smoke script passes `bash -n`; state80 runs it detached and is not being edited during execution.
- A targeted static regression fixes `MOUNTAIN_RIVER_DRIPSTONE_DEPOSITS` profile aliasing to the already-audited `DRIPSTONE_DEPOSIT` bounds. Its focused contract passes; runtime proof awaits a rebuilt adapter.
- Runtime thread dump shows time spent serializing WAL placement commits and shard-index filesystem operations. This is measured throughput contention, not yet a demonstrated deadlock. Preserve fsync, CRC, quota and replay guarantees while investigating.
- Stage 51 is not complete. Pending acceptance: stable five-target runtime, cross-chunk structures, Adapter rebuilt against the exact Core, real water-layer save/reload, BlockEntity persistence, full world restart/recovery, multi-region structure checks and human Bedrock gameplay acceptance.
- Next exact action: add bounded coordinate-level diagnostics that include active Core demand target and stable chunk/task state for each pending anchor; rerun the runtime and distinguish a slow workload from a demand that stopped progressing. Preserve verified bounds and disk quotas.
### Current continuation — Stage E durability regression and Stage F runtime gate — 2026-12-16

- WAL compaction/checkpoint regressions now verify a real cross-chunk placement survives compact → close → reopen, with its payload, target index, anchor lifecycle indexes, record count, and idempotent sequence intact. Full candidate Core test harness passes, including Stage37 CRC recovery (38 assertions), checkpoint validation, compaction, 25,001 real placement records beyond the removed old global count ceiling, and the retained shard/disk quota tests. See `PROJECT_EXECUTION_LEDGER.md` state59–state75.
- This closes the requested contract-level WAL/quota regression only. It does **not** close Stage E's end-to-end world durability criteria: no live Terra world save, server restart, recovered cross-chunk structure, or Bedrock gameplay has yet been proven.
- Stage F remains incomplete. The later state82 runtime corrected the earlier impression that SIGTERM occurred during ConfigPack loading: its smoke reached Terra generation and five-target persistence, while its runner's EXIT cleanup produced the child 143 after the acceptance gate. Follow-up state83 found a separate clean-shutdown failure (`activeTargets=9`, `pendingTargets=0`); the current verification drains adapter-owned Level scheduler work before closing the provider. Do not mark Stage 51 or F complete until the current run proves clean shutdown and world reopen.
- After a successful sustained runtime, verify both water placement paths and layer-one state across save/reload; capture and recover Sponge schematic BlockEntities; restart/reopen WAL and world storage; inspect multi-region structure bounds and integrity. Stage G Bedrock client/gameplay acceptance still needs an actual client and must remain unverified when unavailable.

### 2026-12-16 — state82 runtime PASS and recovery replay (Stage 51/F remain open)

- Correction to the preceding historical checkpoint: state82 progressed well past ConfigPack loading. Its runner exited 0 with runtime smoke `PASS`: ConfigPack `overworld` (13 stages) loaded, TerraGenerator attached, real chunks/features ran, 23,494 placement-commit log lines were observed, and seven distinct cross-chunk targets were durably persisted. The 256-point biome-provider diagnostic measured 73.05% land/6 fantasy hits; five spawn-neighborhood chunks measured 31.17% land locally, explicitly not a world-scale acceptance sample. No generation diagnostics were emitted. Rare fantasy structures, BlockEntities and gameplay were not claimed.
- SIGTERM attribution is now specific: this smoke harness calls `kill -TERM "$PID"` in its EXIT cleanup after the runner has passed its durable-target gate, then suppresses the child wait status; the harness itself returns success. Thus a child exit 143 after state82 PASS is cleanup behavior, not a ConfigPack loader timeout. state79's parse-error cleanup and the older external sender trace are separate events. Do not edit the smoke script while it is active.
- Adapter now emits a one-time recovered journal summary at world journal open; the runtime lifecycle contract compares event and projection-index counts across close/reopen. Java 21 contract compile/lifecycle test passed. Pinned Adapter `shadowJar` passed on JDK25 against the exact state82 Core JAR; artifact digests are recorded in the ledger/recovery state.
- A separate PNX reopen of the preserved state82 world recovered WAL with 23,742 events and matching last sequence, 23,496 placements, 120 started/118 completed anchors, eight applied chunks, zero torn-tail bytes, and no CRC/sequence errors; replay took 89.024 seconds dominated by sharded-index publish/fsync. Disk and heap admission failures in earlier clones were environmental guard outcomes; no limits were relaxed. The 6 GiB retry is currently being asked to stop through the server console, but at the last observation Core was still draining active generation and had not exited. This is journal recovery evidence, not yet clean stop/reload or world-save acceptance.
- Stage 51 and F remain incomplete pending clean shutdown, a final independently recovered WAL/index snapshot, cross-chunk save/reload integrity, water layer 1 on normal and structure placement paths, Sponge BlockEntity retention, and finite multi-region target generation. Stage G Bedrock gameplay still requires a real client and remains unverified. Next action is to poll preserved `state82-reopen-6g` until real exit or a documented stalled shutdown, then verify the post-close WAL and world state without weakening disk/heap/durability guards.


### 2026-12-16 — state83 runtime gate (Stage F partially verified)

The state83 smoke crossed ConfigPack registration and Terra attachment, completed feature stages, sampled generated chunks, and durably persisted five cross-chunk targets. Its server exited 0 through Level unload with no detected WAL/lifecycle shutdown errors. This improves the live runtime evidence but does not close Stage 51/F: same-world restart/recovery is still running, and water-layer roundtrip, actual BlockEntity preservation, structure integrity, multi-region sampling and Bedrock gameplay remain open. See the state83 entry in `PROJECT_EXECUTION_LEDGER.md` for exact artifacts and counts.

### state83 persisted-world replay evidence (shutdown still running)

The state83 saved world replayed its 18,164,343-byte placement WAL on restart: 50,040 events, 49,741 placements, 143 started/completed anchors, 13 applied chunks, matching sequence 50,040, and zero torn-tail bytes; no CRC/sequence error was observed. Recovery took 215,378 ms. An implementation correction now opens/replays the journal at the first terrain stage before chunk generation, avoiding a measured heap-admission failure from late recovery. This is runtime WAL replay evidence, but the diagnostic restart has accepted new generation requests and has not yet exited; final clean restart acceptance remains pending. Runtime logs show zero BlockEntity intents among the first run's 49,741 commits, so BE preservation remains an open criterion.

### 2026-12-16 — state84–state87 runtime findings (Stage F remains open)

- state84's report PASS was contradicted by shutdown ERROR traces: plugin `beforeStop` closed the dependency scheduler before Core drained accepted generation tasks. That premature hook was removed; Level lifecycle teardown remains the close boundary.
- state85 confirmed a concurrent-GC heap snapshot race caused false fail-closed journal admission (`Effective JVM maximum heap is unavailable`), then harness EXIT cleanup sent SIGTERM. This is unrelated to ConfigPack loading. Heap sampling now uses one `MemoryMXBean` usage snapshot; disk/heap floor guards remain intact.
- state86 exposed a hard integration blocker: Terra `FeatureGenerationStage` requires its `ProtoWorld` to implement `PlacementGuardHost`. The adapter wrappers did not, so actual Terra feature writes failed outside placement transactions. `PNXServerWorld` and `PNXProtoWorld` now implement/forward the contract; ProtoWorld also forwards BlockEntity reads. Focused Java tests and Adapter build pass.
- state87 runtime with the fix is in progress. Do not treat successful ConfigPack load alone as acceptance. Still require clean real placement logs, durable targets, actual water/BlockEntity roundtrip, clean same-world restart, cross-chunk integrity, multiple regions and external Bedrock gameplay. No Bedrock client verification is available in this environment.
### 2026-12-17 — Stage F durable persistence gate correction

Source audit found that the previous “durable target persisted” signal could be false: Core LevelDB storage silently skipped incomplete chunks, but the Adapter still advanced the WAL applied marker. Core now fails that call explicitly; Adapter waits until PNX reports `COMPLETE` before saving and acknowledging. Focused Core tests, Adapter build and candidate coordinator regressions pass. A JDK25 runtime run is active to establish actual chunk-key writes and same-world replay; Stage F/G remain open pending that evidence, BE/water persistence, cross-chunk structure integrity and Bedrock acceptance.
### 2026-12-17 runtime durability update (Stage F partial; acceptance open)

- A prepared cross-chunk target below PNX `COMPLETE` is now deferred during shutdown without saving or advancing its WAL applied marker; the retained placement can replay. Ready targets are still durably saved before acknowledgement. Focused lifecycle/recovery contracts pass.
- Live state94 confirms Terra ConfigPack registration and attachment, actual chunk/features, 11 durable target records, clean server shutdown, and LevelDB target keys. A same-world clone then recovered 54,251 WAL events / 53,910 placements / 165 complete anchors / 11 applied chunks with no torn tail or CRC/sequence diagnostics, generated new Terra chunks, and exited cleanly. Incomplete new targets remained unacknowledged in WAL as designed.
- Stage F remains partial: the diagnostic restart's new-area chunks were not yet PNX `COMPLETE` at close and thus correctly lack LevelDB chunk keys; post-restart WAL has not been opened a third time. Actual water-layer-one save/reload, nonzero BlockEntity intent preservation, broad structure integrity and multiple region gameplay are open. Stage G Bedrock gameplay remains externally unverified.


### 2026-12-17 — state95 current integration evidence (Stage F partial; Stage G open)

- Stage29 now has a chest default-property regression: Terra `type=single` is omitted only when it matches the PNX default; non-default chest pairing state is rejected rather than silently lost. Java 21 contract and pinned Adapter `testClasses shadowJar` against exact Core passed.
- Fresh JDK25 runtime state95 passed Terra/ConfigPack registration, TerraGenerator attachment, real chunk generation and nine durably persisted cross-chunk targets; clean server exit 0. 40,786 placements and no generation diagnostics. Provider sampling found 67.58% land/six fantasy biome hits, while the five spawn-neighborhood chunks were 100% land and explicitly non-representative. Report does not prove rare structure placement. The harness removed its temporary world; repeat with preservation enabled before inspecting LevelDB or replaying.
- A Core LevelDB test proves synthetic layer-zero block plus layer-one water survives save/reopen. This does not yet prove water on live Terra placements or cross-chunk structure persistence.
- Terra 6.6.1 pinned Sponge loader ignores Sponge `BlockEntities`; current crypt TerraScript places chests but has no loot function call. Pinned TerraScript `loot(...)` uses `WritableWorld.getBlockEntity`, `Container`, and `update(false)`, matching the adapter's staged-container implementation, but live runtime still reports zero BlockEntity intents. Stage F remains partial until a real chest/spawner intent is created, persisted and recovered. Stage G Bedrock gameplay remains unverified.

### 2026-12-17 — state96 preserved runtime and same-world recovery (Stage F partial; Stage G open)

- state96 used the same deterministic seed with preserved world files. Terra/ConfigPack and TerraGenerator were observed in the live server; real feature stages ran and nine targets were durably acknowledged. Read-only inspection on copied LevelDB data found chunk/subchunk records for all nine targets both before and after a cloned same-world restart.
- Restart recovered 41,518 WAL events, 41,179 placements, 165 completed anchors, nine applied chunks, matching sequence and zero torn-tail bytes. New diagnostic generation ran thirteen feature stages; an incomplete new target was deferred rather than falsely acknowledged. Server exited cleanly. This is runtime/recovery evidence, not proof of complete generated structures.
- Water payload scan found 857 layer-one water writes in nearby WAL coordinates but did not yet correlate them to the applied target set or decode persisted layer data. No BlockEntity intents occurred. Stage F/51 remains incomplete pending actual water-layer save/reload, BlockEntity persistence, structure integrity and broader-region checks. Stage G gameplay still requires human Bedrock client acceptance.
- Follow-up correlation on state96 WAL identifies the exact nine applied chunks and finds zero layer-one writes in them; all 857 nearby layer-one water records are on unapplied targets. Therefore waterlogged block persistence remains unproven despite successful same-world replay. A prior synthetic Core layer roundtrip test is narrower evidence only.

### 2026-12-17 — state97 runtime regression and WAL index throughput (Stage F open)

- state97 did register ConfigPack, attach TerraGenerator and run real feature stages, but failed the existing 420-second five-target gate with zero durable cross-chunk targets. Its 143 child exit followed smoke timeout cleanup and a 30-second failed graceful-stop window; it was not a ConfigPack load failure. The preserved thread dump attributes active time to PlacementJournal append serialization and per-ID regex compilation while reading target placement indexes. This invalidates any runtime acceptance claim for this run.
- Added default durable BlockEntity intents for supported holder blocks crossing from an anchor into another chunk. Anchor-local BEs remain Core BlockManager-owned. Compile/contract evidence passes, but state97 used the earlier Adapter artifact and produced no BE placements, so the change is not runtime-certified.
- Replaced repeated SHA-256 regex compilation with an equivalent strict lowercase hexadecimal check; its focused malformed/valid contract and Adapter build pass. Next runtime must use the new Adapter artifact. If the five-target gate still fails, the whole-target-index read/serialize performed for every placement needs a bounded disk-backed redesign that retains existing quota, CRC and replay semantics. Stage F/51 and Stage G remain open; water reload, physical structure/BE persistence and Bedrock acceptance remain unverified.

### 2026-12-17 — state98 runtime confirmation and remaining F/G gates

- **F partial, runtime confirmed:** state98 registered the actual Terra ConfigPack, attached TerraGenerator, ran 13 stages, committed 57,545 placements, durably acknowledged 15 cross-chunk targets, emitted no generation diagnostics, and stopped cleanly (runner/server exit 0). The fixed-grid biome sample was 69.14% land with seven fantasy hits; local generated terrain sampling is explicitly not representative.
- Replaying a copied saved-world WAL reconstructed 57,918 events / 57,545 placements / 15 applied markers / sequence 57,918. All 15 marker digests matched recovered target placements. Read-only inspection of copied LevelDB found 140 subchunk keys across all 15 acknowledged targets. This verifies chunk records and WAL index recovery for this run; there was no checkpoint to test.
- **F still blocked on content persistence:** none of the applied targets contains a layer-one write or BlockEntity key; 389 nearby water-layer writes are on unapplied targets, and the WAL contains zero BlockEntity intents. Rare medieval/ancient structures and large structure integrity were not established by this spawn-region sample.
- Target-index mutation reuse is implemented after WAL force, while WAL replay still rebuilds target indexes. Focused digest, append/reopen index, Java 21 strict compilation and WAL compaction/checkpoint tests pass; pinned Adapter `testClasses shadowJar` passes against exact Core. The rebuilt artifact needs live runtime validation.
- **Next gate:** bounded state99 smoke with Adapter SHA `dd03f0038477808a78c8c58eda96ed4eb9188b8db11099459cf0ab80378a37ba`, followed by a controlled live scenario that creates cross-chunk BlockEntity and water-layer writes and verifies LevelDB save/reopen and WAL replay. Then sample required structure classes/regions and continue to human Bedrock gameplay acceptance. Stage F/51 and G remain OPEN; do not certify the generator.

**2026-12-17 update (state99/state100; F remains partial):** state99b completed a clean Terra runtime and WAL/LevelDB replay; two chest inventories and a Trial Chamber Vault survived a cloned restart, but those were PNX built-in structures with no matching Terra placement or BE journal intents. state100 targeted `(2,-1)` and produced seven durable target chunks. A copied WAL replay verified all seven applied target digests, sequence and zero torn tail. State104 correlated 282 layer-one water writes with layer-zero placements in applied targets. On a second isolated copy, Core `LevelDBProvider` reloaded all seven chunks and read back exactly 282 layer-one waters, each paired with `minecraft:seagrass`, a PNX waterlogging-capable base block; counts matched WAL per target. This confirms persisted intrinsic-water plant layers through the cross-chunk transactional route. Explicit Java `waterlogged=true/false` states and ordinary PNXProtoChunk terrain generation remain untested. No Terra BE intents occurred. Next test both water placement paths and stale-water removal, create a controlled cross-chunk Terra BE and prove intent→save→reload, then verify actual structure integrity across chunk boundaries/regions. Stage F/51 and G remain OPEN; no Bedrock client/gameplay acceptance is available.

### 2026-12-17 — controlled BlockEntity intent persistence proof (Stage F partial)

The corrected state108 harness now loads the saved target through `Level.getChunk(1,0,true)`, exercising Core's real `initializeLoadedChunk`/`Chunk.initChunk` path. A controlled cross-chunk chest intent survived Adapter transaction capture, WAL close/reopen, target projection, PNX LevelDB serialization, and LevelDB reload as a live `BlockEntityChest` with its intent hash and inventory NBT. The initial false negative came from test code bypassing Level initialization; raw LevelDB NBT was already present. Evidence and limits are recorded in `PROJECT_EXECUTION_LEDGER.md` state107/state108.

This closes only the controlled intent-to-LevelDB reload subcheck. Real Terra fantasy/ancient structure capture, nonempty inventory/loot semantics, multi-region structure integrity, ordinary generation-path persistence, full runtime restart/recovery, and Bedrock gameplay acceptance remain OPEN. Do not mark Stage F/51 or G complete.

### 2026-12-17 — state110–state114 durability/runtime evidence (Stage F partial; Stage G open)

Controlled Adapter staged-container evidence now covers a nonempty three-diamond chest inventory through intent serialization, WAL close/reopen, projection, PNX LevelDB save, Core chunk initialization and a fresh-JVM world/WAL load. This proves the controlled Adapter/Core persistence path, but no real ConfigPack Terra structure produced a chest intent.

A preserved state112 runtime gate passed with Terra attached, 13 feature stages, seven applied cross-chunk targets, 79,825 committed placements, zero generation diagnostics and clean shutdown. It used a **diagnostic ConfigPack copy**; no crypt placement was observed. Copy-only recovery validated all seven applied digests, 80,720 WAL events, zero torn tail. A separate PNX LevelDB readback found five layer-one water entries across applied chunks and two vanilla SporeBlossom BEs. Four water entries were under `minecraft:water` base blocks and two BEs have no verified Terra intent correlation; neither is accepted as evidence of correct waterlogged-solid or Terra BE placement.

A fresh JVM opened another clone of the same world, loaded Terra/ConfigPack, attached TerraGenerator, recovered the same seven applied WAL targets (80,720 events, zero tail), and started a terrain chunk before graceful Level/thread shutdown. The process log did not record a numeric child exit code. This is same-world restart/recovery evidence, not gameplay acceptance.

Still OPEN: deterministic real Terra chest/sign/spawner feature→intent→cross-chunk apply→LevelDB→fresh-process reload; explicit wet/dry solid-block layer roundtrip in both ordinary and structure paths; physical fantasy/ancient structure integrity over multiple regions; full unchanged-production-pack runtime sampling; Bedrock client/gameplay acceptance. Do not mark Stage F/51 or G complete.

### 2026-12-17 — state115 acceptance boundary

Focused adapter contracts and the Core water-layer LevelDB round-trip pass, but neither proves the missing live adapter write paths. Pinned TerraScript bytecode confirms `loot()` uses `WritableWorld.getBlockEntity`/`Container`; production crypt scripts do not call it. The production mob-room’s inline chest loot NBT is stripped when converting its string to Terra `BlockState`, and pinned Sponge loading ignores schematic `BlockEntities`. No Terra structure, staged inventory intent, or fantasy structure was identified in state112 applied targets. Stage F/51 remains OPEN for a real feature → intent → LevelDB → fresh-process fixture, explicit wet/dry adapter writes through both placement paths, multiple-region structure integrity, and unchanged production-pack runtime sampling. Bedrock gameplay is unavailable here; Stage G remains OPEN.

### 2026-12-17 update — BlockEntity pipeline investigation (state116; incomplete)

The BlockEntity acceptance gate remains **OPEN**. Source inspection at the exact pinned Terra SHA found that the Sponge schematic addon does not consume its `BlockEntities` list, and its structure writer only places palette-derived block states. The TerraScript inline-NBT path is also severed in adapter `PNXWorldHandle.createBlockState`, which previously removed inline SNBT without preserving it. PNX chest loot metadata can be persisted, but the Core loot resolver found in source only supports three stronghold tables; `simple_dungeon` is not implemented there.

Partial uncompiled candidate changes now split inline SNBT from the block-state key, parse it to PNX tags, carry it in a wrapper, and attempt to record it as a transaction BlockEntity intent. These changes do not constitute a passing check. The ordinary `PNXProtoChunk` path currently unwraps and drops the payload; it needs a correct BlockEntity materialization route or an explicit fail-closed behavior before the path can be considered supported. The pinned Sponge loader remains unpatched. The next gate is compilation and regression coverage for chest/loot and Mob Room container/spawner payloads across normal and cross-chunk writes, then a tested Sponge loader patch, followed by WAL→LevelDB→fresh-process runtime readback.

No new runtime proof exists for state116. Earlier controlled persistence evidence (states107–111) does not show production ConfigPack structures generate BlockEntity intents. The state112 runtime contains no Terra BlockEntity intents or identified fantasy structure placements. Continue to require saved-data inspection and fresh-process reload; do not infer acceptance from the existing contracts. Stage F/51 and Stage G remain OPEN, including real fantasy structure placement, multi-region structure integrity, and Bedrock gameplay acceptance.
