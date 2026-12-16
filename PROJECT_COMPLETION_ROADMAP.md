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

**Сейчас:** Terra часть gate прошла в runs 0305c и 0307. Последующий helper run 0309 не прошёл даже Terra buildSrc Kotlin dependency resolution после трёх retry; Core run 0307 не прошёл runtimeClasspath dependency resolution. Следовательно, Core/adapter build и интеграционный gate не подтверждены. Единственный ранее проверенный shaded artifact: `Terra-common-6.6.1-BETA+016961c-shaded.jar`, 11,646,324 bytes, SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`; ZIP integrity check прошёл. Core/adapter build и integration gate ещё не запускались после этого Terra pass.

**Почему:** интеграционный граф доказывает компиляцию связанных частей и раньше показывает несовместимость API. Параллельное редактирование нескольких компонентов затруднит установление причины.

### C. Контракты Core и адаптера

**Цель:** закрыть API и поведенческие границы без подмены строгих правил регистрации и durable placement.

**Подзадачи:** завершить матрицу Core ↔ Terra ↔ adapter; проверить world/chunk/generator lifecycle; block states и aliases; items/enchantments/damageability; biome lookup; структуры; deferred entity creation и WAL intent path; threading/error propagation.

**Критерии:** каждый используемый API сверяется с pinned source; неизвестные registry IDs fail closed; нет AIR/ID 1 fallback; регрессионные тесты на позитивные и отрицательные случаи; свежие compile и test evidence.

**Источники:** Stage 2 compatibility specification и существующие validation scripts/tests. Уже внесённые Stage 1–48 изменения считаются исходной реализацией, но не сертификатом.

**Текущая проверка:** pinned source static contract runner прошёл после исправления проверки, которая ожидала уже заменённую цепочку async stages вместо фактического `stage.applyAsync(context).join()`. Зафиксирована и исправлена fail-open ветка при отказе stale-finalization cleanup. Финальная интеграционная компиляция этого изменения всё ещё заблокирована Gradle dependency TLS EOF.

### D. ConfigPack и безопасные границы размещения

**Цель:** воспроизводимо мигрировать pinned Terra ConfigPack, применить fantasy pack, проверить инвентарь и bounds.

**Критерии:** exact TerraOverworldConfig SHA; migration/audit без ошибок; catalog profile count и полный inventory зафиксированы; неизвестные roots deny-all; packaged adapter JAR содержит тот же проверенный каталог; deployment config сохраняет seed, dimensions и options.

**Почему после build baseline:** сначала ловим build/API ошибки, затем проверяем отдельные данные и упаковку. ConfigPack generation остаётся детерминированной и повторяемой.

**Текущая проверка:** static Stage 50 acceptance прошёл на pinned Terra config/inventory и isolated adapter catalog: 235 roots, 118 statically bounded, 117 finite runtime-bounded, 0 deny-all. Python bounds analyzer: 21 tests PASS. `validate-project-inputs.py`: YAML 60, JSON 28, Python 13, TOML 1, XML 7, manifest 0.9.21 — PASS. Это статические проверки, они не подтверждают фактическое размещение в мире.

### E. WAL, recovery и ресурсные гарантии

**Цель:** подтвердить Stage 1 policy и transactional placement на границах памяти, диска, чанков и отказов.

**Критерии:** пределы encoded bytes и fan-out; checkpoint/compaction/replay invariants; disk/heap admission; cleanup temp files; entity/block-entity intents; идемпотентность и сохранение данных при ошибке. Проверки должны охватывать несколько миров и filesystem/resource failure cases, предусмотренные policy и тестовыми спецификациями.

**Почему отдельным gate:** успешная генерация не доказывает устойчивость WAL, а тесты WAL не доказывают работу игрового runtime. Разделение упрощает диагностику и не смешивает корректность с производительностью.

**Текущая проверка:** существуют regression suites по replay/checkpoint/compaction/retention. Запуск независимого Java Stage 50 suite назначен после закрытия локальных harness blockers; crash/failure и long-soak acceptance остаются незавершёнными.

### F. Реальный runtime acceptance

**Цель:** проверить генератор в запущенном PNX на целевой конфигурации.

**План прогона:** установка проверенных JAR и ConfigPack; запуск сервера с Terra на default Overworld; подтвердить plugin bootstrap, загрузку pack и выбор generator; создать контролируемые чанки; проверить ожидаемые биомы/структуры; сохранить мир, перезапустить и проверить сохранность; закрыть мир и сервер с проверкой drain lifecycle.

**Критерии:** полные server logs, версия Java, SHA артефактов и seed; ошибки отсутствуют; генерация воспроизводима; save/reload и lifecycle выполняются. Runtime smoke и статические harness не выдаются за полноценный игровой acceptance.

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
