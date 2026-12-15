# PNXRTP / PowerNukkitX–Terra — мастер-досье проекта

**Версия:** 1.0  
**Дата:** 2026-12-04  
**Репозиторий:** fjdjkd619-source/PNXRTP  
**Рабочая ветка:** pnx-terra-standalone-integration  
**Ревизия, по которой проведена инвентаризация:** f8276d0bf6a1ebf40040d876c8156ddd5abf84e0

> Сводное архитектурно-исполнительное досье по состоянию на 2026-12-04. Текущий порядок разработки ведётся в [PROJECT_COMPLETION_ROADMAP.md](PROJECT_COMPLETION_ROADMAP.md). BDS research track, описанный в этом историческом документе, удалён из активного рабочего дерева 2026-12-15 как не относящийся к генератору; упоминания `AI mobs/` ниже — снимок состава на указанной ревизии, а не доступные текущие файлы.

## 1. Краткое резюме

Репозиторий содержит четыре самостоятельных направления, связанных общей историей, но не являющихся одним deliverable:

1. **Основной продукт генерации:** интеграция Terra 6.6.1 с standalone PowerNukkitX Core через PNX-Terra adapter. Цель — детерминированная, безопасная, транзакционная генерация чанков и структур в непрерывном мире с корректным сохранением блоков, block entities и сущностей.
2. **PNX Core:** изменения ядра сервера — API асинхронной генерации, жизненный цикл чанков/сущностей, pathfinding и AI мобов, торговля жителей, управление спавном и производительностью.
3. **BDS Research:** исследование Minecraft Bedrock Dedicated Server 1.26.66.1, включая behavior packs, JSON schemas, native binary и сравнение наблюдаемого поведения с PNX. Исследовательские выводы сами по себе не доказывают runtime-паритет.
4. **PNXRTP plugin:** независимый плагин безопасной случайной телепортации и постепенной/ограниченной генерации чанков. Он использует PNX API 3.0.6 и не является Terra adapter.

Для основного направления генерации технический фокус — не просто вызвать генератор, а гарантировать, что размещение структуры, затрагивающее несколько чанков, либо полностью и последовательно фиксируется, либо безопасно откатывается/повторяется. Для этого предусмотрены placement scopes, cross-chunk scheduler, журнал намерений, долговременная фиксация WAL, checkpoint/compaction, лимиты памяти/диска, проверки границ структур и отложенное сохранение/активация сущностей.

**Состояние на дату досье:** формальная десятиэтапная Стадия 1 остаётся **IN PROGRESS**, активна мини-стадия 1.3. Главная сборка и обязательный регрессионный workflow на commit 49307d3945b3d85dfcae46a669b05f6e6b483b8e прошли. Full upstream report и отдельная standalone Core + Terra интеграционная проверка завершились неуспешно по разным причинам. Ни один результат не является runtime-сертификацией работающего PNX-сервера. Производственный деплой не разрешён.

## 2. Карта репозитория

### 2.1 Главный кандидат Terra / PNX

Основная рабочая область:
- PNX-Terra-stages1-36-unified-candidate/
- PROJECT_EXECUTION_LEDGER_10_STAGES.md
- STAGE_1_1_SOURCE_INVENTORY.md
- STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md
- docs/R16_WORLD_GENERATION_REQUIREMENTS.md
- docs/STAGE37-WAL-REVIEW.md

Внутри кандидата:
- source/ — Java overlay для adapter/Core seams и генерации;
- tests/ — Java regression и contract tests;
- patches/ — упорядоченная история изменяемых исходников и интеграционных патчей;
- apply-stages*.sh — проверка базовых ревизий и применение overlay;
- validation/ — статические аудиты, test harness, build helpers, acceptance checks;
- content-pack/fantasy/ — fantasy biomes, features, TerraScript structure scripts и manifest;
- deployment/ — конфигурирование папки плагина и генератора мира;
- history/ — исходные архивы, старые патчи и исторические отчёты.

### 2.2 Самостоятельный PowerNukkitX Core

Фактический Core baseline, используемый текущими сборочными workflow, — standalone Core ref:
94366754702c88cdeea4a2f6316a6785c1099251.

Это не тот же исходный baseline, что старый PNX 3.0.6 pin c57499365737654eca32df008751ef6bca5af142. Последний остаётся в старых материалах, legacy PNXRTP и некоторых старых проверках. В декабрьском исправлении CI основной build/report были переведены на standalone Core baseline: адаптер ожидал generation API, которого не было в JAR старого Core.

### 2.3 Независимый PNXRTP plugin

Папка PNXRTP/ содержит собственный plugin metadata и README. Это отдельная поставка для random teleport и постепенной генерации. Его версия/контракт API не должны использоваться как идентификатор Terra generator adapter.

### 2.4 BDS Research — исторический, исключён из активного дерева

На ревизии инвентаризации каталог `AI mobs/` содержал отдельные аналитические документы и Python tooling по BDS 1.26.66.1. Он не был зависимостью генератора и удалён из активного дерева 2026-12-15 по запросу пользователя.

## 3. Целевой продукт и критерии качества

Проектная цель из docs/R16_WORLD_GENERATION_REQUIREMENTS.md — крупный непрерывный medieval/fantasy мир с разнообразными климатами, ландшафтами, пещерами, водными системами, поселениями и открытиями. В требованиях зафиксированы ориентиры более 60 биомов (не менее 30 базовых и 30 редких), более 150 отличающихся структур, сезонные изменения и насыщенный исследовательский контент.

Это целевой каталог проекта, а не текущее количество реализованных fantasy-элементов. На текущем проверенном fantasy overlay числятся 12 custom biomes, 13 custom feature roots и 13 связанных TerraScript structures. Данный срез полезен как доказательство рабочего content pipeline, но он не равен полной мастер-библиотеке мира.

Для приёмки важно раздельно доказывать:
- корректность исходного кода и patch chain;
- API/contract совместимость;
- корректность миграции и структуры ConfigPack;
- статическую валидность определения биома/feature/structure;
- наличие bounds профиля и runtime guard;
- фактическое создание чанков и размещение блоков;
- сохранение, выгрузку, повторную загрузку и восстановление после сбоя;
- поведение сущностей, block entities, physics, lighting, water layers;
- длительную нагрузку и ограниченность ресурсов.

Успешная компиляция, синтетический harness или static acceptance не равны проверке живого сервера.

## 4. Архитектура Terra ↔ PNX: транзакционное размещение

### 4.1 Placement scope и транзакция

Terra feature/structure генерация организована через scope размещения. Terra-side API предоставляет контекст, descriptor/provider и правила вложенных scope. Записи в пределах вложенного scope могут быть объединены с родителем; abort должен отбрасывать локальные намерения, а верхнеуровневая фиксация — передавать упорядоченный набор операций в PNX boundary.

На стороне PNX нужен read-your-writes слой: чтение внутри текущего placement должно видеть собственные неприменённые записи, а не только состояние чанка до транзакции. При этом состояние блока хранится и сравнивается полноценно, а не только по строке block ID.

Идентичность размещения детерминирована. В состав ключа входят стабильные идентификаторы мира/feature/structure и координатная/ordinal часть. Повторный запуск тех же намерений не должен создавать дубли. Разделитель ключей фиксирован; неоднозначная сериализация идентичности запрещена. Stage 26 добавляет устойчивый ordinal для нескольких корневых размещений в одной anchor session.

### 4.2 Cross-chunk scheduler и закрытие anchor

Структура может писать в соседние чанки. Поэтому scheduler отслеживает зависимость между source anchor и target chunk, дедуплицирует операции и не разрешает преждевременно запечатать target chunk, пока источники ещё могут привнести записи.

Финализация должна быть детерминированной по координатам/порядку. Важны:
- bounded fan-out одной placement операции;
- запрет force-load чанков из небезопасного контекста;
- проверка, что target chunk доступен по требуемому контракту;
- защита от повторного commit;
- сохранение digest/идентификаторов для recovery;
- явное поведение при отказе в середине batch.

Источник истины — WAL и durable records; materialized indexes считаются производными и должны восстанавливаться из надёжных данных.

### 4.3 WAL, фиксация, checkpoint и compaction

Журнал размещения содержит записи о блоках, block entities, physics и entity spawn intents, а также данные о состоянии target chunks и идемпотентности. Append должен иметь явную границу durability. В patch chain предусмотрена синхронизация файла перед признанием намерения устойчивым; обычная LevelDB запись чанка и отдельный placement journal не должны смешиваться по уровню гарантий.

Stages 37–42 усиливают recovery:
- полный кадр с неверным header/CRC/payload/sequence — fail closed;
- только доказуемо неполный хвост последнего кадра допускает truncate;
- исходный повреждённый хвост сохраняется как evidence;
- неопределённый исход записи poison-ит журнал, чтобы не продолжать работу с сомнительным состоянием;
- индексы append/replay обеспечивают быстрые lookup и идемпотентность.

Stage 43 добавляет versioned checkpoint snapshot с integrity metadata. Stage 44 — crash-aware compaction: snapshot, watermark, marker и порядок обновления WAL должны быть восстановимы после отказа в любой точке. Checkpoint/compaction не означают, что retention для произвольно долгой истории уже решён окончательно.

### 4.4 Block entities, entities и physics

Block entities нельзя безусловно создавать сразу при вызове Terra placement. Предусмотрен путь staged intents: сериализация ограниченного и валидируемого NBT, подготовка applier, применение при финализации и идемпотентная обработка replay. Для sign/spawner/container предусмотрены отдельные delegates/codec и контрактные тесты; для spawner важна сохранность Delay, для inventory — корректная сериализация содержимого.

Entity lifecycle должен отделять конструирование/валидацию от публикации в Level и клиентам:
1. создать/проверить сущность в изолированном контексте;
2. зарегистрировать её намерение с устойчивым UUID;
3. добавить сущность только в набор данных чанка для durable save;
4. записать чанк и дождаться успешной durability границы;
5. только затем активировать Level ticking и сетевую видимость;
6. при ошибке откатить только сущности текущего batch, не затрагивая существующие.

Stages 35–36 формируют PNX lifecycle seam; Stage 47 добавляет Terra-side transactional entity capture. Однако наличие патчей и contract tests не заменяет тест на реальном server runtime.

Physics намерения группируются и отправляются в PNX Level executor в детерминированном порядке; если нет доказанной реализации подходящего executor/callback, нельзя незаметно исполнять физику неподходящим способом. Water Stage 46 отдельно учитывает Bedrock two-layer water representation и доступ к layer state.

### 4.5 Bounds и fail-closed размещение

Структуры могут выполнять циклы, вычислять координаты и делать вложенные TerraScript вызовы. Инструмент tools/generate_bounds_profiles.py использует AST/интервальную оценку, YAML inheritance и Sponge schematic dimensions, чтобы доказать конечный envelope. Если статическое доказательство невозможно, такой профиль нельзя выдавать за доказанный static bound.

OrigenBoundsCatalog содержит профили, а PlacementRuntimeGuard должен блокировать операции, выходящие за разрешённые границы. Неизвестный structure ID или неподтверждённое bounds выражение не должны молча получать неограниченный допуск. Runtime fallback — ограничение операций на границе adapter, но не математическое доказательство, что скрипт никогда не попросит выйти дальше.

R16 audit исторически сообщал о 235 feature roots, 118 статически bounded и 117 finite runtime-bounded profiles. Это данные конкретного pinned ConfigPack и того audit commit; не переносить их на любую более новую версию без повторного запуска inventory.

## 5. WAL capacity и storage policy

STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md — большой проектный документ по пределам памяти/диска, retention, recovery и compaction. Мини-стадия 1.2 закрыта как source audit + design/policy, но это не означает, что все лимиты измерены под реальной нагрузкой или существует единый process-wide coordinator для всех миров/журналов.

В документе описаны finite ceilings:
- 25,000 размещений на журнал;
- до 64 MiB суммарного encoded placement payload;
- до 100,000 anchor identity entries;
- до 100,000 applied-chunk entries;
- до 100,000 UUID owner entries;
- до 250,000 target index entries;
- до 450,000 retained events;
- максимум 256 target chunks на одну placement;
- 4,096 journal shards;
- ориентир 4,096 entries / 80 MiB на shard и 64 GiB на index storage;
- ограниченный compaction run и fan-in;
- предел frame WAL 64 MiB.

В design-документе есть расчётные, а не универсально измеренные, оценки резервов heap и disk. Например, 1,060 MiB на maintenance/recovery и 320 MiB на shard materialization/publication представлены как проектные admission budgets; им требуются нагрузочная калибровка и согласование с реальным размером heap, cgroup и количеством миров. Per-journal limits не доказывают отсутствие aggregate exhaustion на уровне всего процесса или filesystem.

JournalHeapBudget читает cgroup v1/v2, а затем JVM heap только при явно разрешённом test-only режиме. Если cgroup интерфейс отсутствует, production path остаётся fail closed. Свойство pnxterra.journal.heap.testOnlyAllowHeapOnly используется только отдельным тестовым JVM вызовом harness; его нельзя включать в server JVM args.

Незакрытые storage вопросы:
- суммарные disk quotas для нескольких миров/журналов;
- физически свободное место filesystem и безопасная реакция на ENOSPC;
- временные файлы и cleanup компактора после crash;
- временный heap spike при сериализации shard до проверки бюджета;
- retention/GC старых identity indexes;
- проверка устойчивого поведения при большом числе активных журналов.

Stage 51 disk-backed index design и patch files 51/52 — технические дополнительные направления, а не замена формальной десятиэтапной нумерации Ledger.

## 6. Fantasy ConfigPack: фактический состав

Папка content-pack/fantasy/ содержит кандидатный overlay для Terra 6.6.1. manifest.json имеет версию 0.9.21. В нём перечислено 12 custom biomes, 13 feature IDs и 13 связанных structure scripts.

### 6.1 Биомы

1. CRYSTAL_HIGHLANDS — океанический умеренный климат, горный профиль.
2. CRYSTAL_HIGHLANDS_MEDITERRANEAN — средиземноморский вариант гор.
3. ANCIENT_HIGHLANDS — умеренный океанический rocky highland.
4. ANCIENT_HIGHLANDS_MEDITERRANEAN — средиземноморский древний highland.
5. ENCHANTED_GROVE — многоуровневый террасный ландшафт.
6. ENCHANTED_GROVE_SUBTROPICAL — влажный субтропический вариант.
7. FANTASY_CANYONLANDS — rocky buttes, аридная палитра и canyon terrain.
8. FANTASY_WHISPERING_PLAINS — равнинный/волнистый профиль.
9. FANTASY_WHISPERING_VALLEYS — эрозионные горы/долины.
10. FANTASY_CRYSTAL_CAVES — подземная кристаллическая зона.
11. FANTASY_MOSS_GROTTO — lush cave / moss variant.
12. FANTASY_DEEPSLATE_ABYSS — глубокая подземная область.

Поверхностные варианты наследуют стандартные Terra климатические/рельефные определения, carving, base hydrology, cave distribution и river mapping, а не заменяют всю базовую систему. Fantasy feature hooks в основном привязаны к конкретным биомам; их нельзя без причины глобализировать через BASE.

### 6.2 Feature и structure roots

Manifest содержит 13 feature IDs:
- FANTASY_FLOATING_ISLANDS
- FANTASY_CRYSTAL_CLUSTERS
- FANTASY_RUINED_WATCHTOWERS
- FANTASY_CASTLE_KEEPS
- FANTASY_HOMESTEADS
- FANTASY_UNDERGROUND_CRYPTS
- FANTASY_ANCIENT_SANCTUARIES
- FANTASY_WATER_BRIDGES
- FANTASY_UNDERGROUND_HALLS
- FANTASY_UNDERGROUND_CATACOMBS
- FANTASY_VILLAGES
- FANTASY_ANCIENT_CITIES
- FANTASY_LAKES

Имеются 13 .tesf структур: ancient city, ancient sanctuary, castle keep, crystal cluster, floating island, homestead, lake, ruined watchtower, underground catacombs, underground crypt, underground hall, village, water bridge.

Surface structures используют PADDED_GRID/AND/RANDOM distributions и соответствующие поверхности/воду. Underground landmarks ищут сочетание solid ceiling anchor и air clearance под потолком, чтобы размещение происходило внутри пещерного пространства, а не в плотном массиве породы.

### 6.3 Миграция и validation

migrate-terra-661-configpack.py воспроизводит R4 migration на exact TerraOverworldConfig checkout. apply-fantasy-pack.sh устанавливает R5 terrain/biome/feature overlays, применяет continental rebalance (offset 0.35), проверяет cave hydrology, river stages, biome wiring, underground locators и отсутствие глобализации fantasy features. audit-terra-pack.py формирует inventory структур, references и PNX block registry. Bounds generator создаёт каталог, затем JAR probe проверяет, что catalog действительно присутствует в adapter artifact.

Статическая приёмка ConfigPack не доказывает, что Terra runtime на PNX выбирает эти биомы, завершает stages и реально размещает structures. В этой ветке нет подтверждения live-world runtime acceptance.

## 7. PNX Core: AI, pathfinding, villagers и chunk generation

PNXRTP_PNX_CORE_WORKLOG.md отражает самостоятельный Core track. Среди описанных изменений:
- исправление конкурентного завершения pathfinding и запрет публикации устаревшего route после неудачного поиска;
- повтор path search после transient failure;
- корректировка workstation movement target вблизи job site, чтобы не создавать неfinite vectors;
- восстановление profession до применения profession-dependent state;
- пересоздание trade offers после восстановления профессии, seed и одежды из NBT;
- сброс устаревших recipe IDs при смене профессии;
- синхронизация tradeExp/tradeTier/maxTradeTier между actor data и NBT;
- исправление второго входного количества в двухингредиентном trade recipe;
- ограничение willing-villager pairing одной деревней и радиусом;
- управление естественным spawn cap, herd size и AI diagnostics;
- ограничение async queues/backpressure и диагностика failed paths.

Эти решения подтверждаются исходниками/тестами соответствующих commit и workflow, но не означают полной совместимости поведения мобов с официальным Bedrock runtime. Производительность должна подтверждаться повторяемым profiling на целевой конфигурации и серверным runtime.

## 8. BDS Research: Minecraft Bedrock Dedicated Server 1.26.66.1 — историческая справка

Раздел ниже описывает research package, который присутствовал на ревизии инвентаризации. Его 14 файлов удалены из активного дерева 2026-12-15: этот отдельный анализ BDS не относится к генератору и не участвует в его сборке.

### 8.1 Идентификация и доказательства

Документы фиксируют BDS ZIP и Linux ELF SHA-256, Build ID и идентификаторы символов. BDS-отчёты отличают GNU Build ID ELF от внутреннего runtime Build ID; это разные значения и они не взаимозаменяемы. Архив и бинарник необходимо идентифицировать по checksum; чужой PDB или несовпадающий GUID/Age не может считаться точной debug symbol базой для этого бинаря.

### 8.2 Behavior packs / schemas

Аналитические результаты в dossier:
- 7,625 JSON-документов извлечено;
- 312 MCB-документов восстановлено;
- 2,155 JSON schemas экспортировано;
- 267 effective entity definitions;
- 148 различных AI/navigation/trade keys;
- 33 effective trade documents;
- 121 tier containers;
- 556 агрегированных trade groups/offers;
- 66 effective spawn-rule documents;
- 0 ошибок извлечения архивов в отчёте.

Effective overlay рассчитан как статическое приближение по относительным путям и максимальному номеру vanilla layer. Он не гарантирует, что именно так BDS runtime выбирает/объединяет content layers. Реальный порядок и приоритеты требуют отдельного runtime evidence.

### 8.3 Villager AI / trade

Различаются legacy minecraft:villager и minecraft:villager_v2:
- legacy использует minecraft:trade_table;
- modern villager v2 имеет economy_trade_table, trade_interest, trade_with_player, trade_resupply, работу/сон/другие behavior компоненты;
- wandering trader использует economy trade и отдельный набор movement/trade interest поведения;
- zombie villagers не являются обычным торговым вариантом.

Статический анализ помогает понять контракты данных, но не выводит точную native scheduling priority, cooldowns или поведение runtime. В BDS dossier отмечен изолированный runtime smoke, который запустил сервер, создал мир и подтвердил существование двух жителей командой testfor; UI торговли и завершение фактической сделки этот smoke не проверял.

### 8.4 Native binary analysis

analyze_bds_binary.py, extractor и Ghidra utilities формируют inventory, hashes, symbols/strings и machine-code evidence. Ghidra pseudocode — декомпиляционная интерпретация, не восстановленный исходный C++ код. Разные ранние отчёты содержат несовпадающие счётчики функций/кандидатов, поэтому точный исторический function count не фиксируется как один подтверждённый итог без привязки к конкретному output revision.

## 9. Независимый PNXRTP plugin

Plugin metadata: PNXRTP/src/main/resources/plugin.yml:
- name: PNXRTP;
- main: ru.leshaxarisha.pnxrtp.PNXRTP;
- version: 1.1.0;
- PNX API: 3.0.6;
- load: POSTWORLD;
- команды: /rtp, /rtpgen;
- permission groups: pnxrtp.use, pnxrtp.admin.

README описывает:
- per-world index из LevelDB VERSION records, собираемый асинхронно;
- RTP выбирает только индексированные chunks и использует loadChunk(x,z,false), чтобы не создавать чанки намеренно;
- startup index — snapshot: новые чанки после прохода не появятся в выборке без повторного индексирования/restart;
- генератор выдаёт запросы с безопасным интервалом и проверяет isChunkGenerating до/после; API на этом пути не сообщает надёжный completion callback, поэтому counters обозначают attempts/queue acceptance, а не подтверждённое число готовых chunks;
- memory throttling: slow около 65%, pause около 75%, stop около 85%, с cgroup v1/v2 и JVM fallback;
- world target текущей версии — default world.

PNXRTP plugin не следует устанавливать вместо PNX-Terra adapter. Его API 3.0.6 и старая ветка не являются аргументом в пользу замены Core baseline для текущей Terra integration pipeline.

## 10. Источники и закреплённые версии

| Компонент | Опорная ревизия | Значение |
|---|---|---|
| Рабочая ветка PNXRTP | pnx-terra-standalone-integration | Контрольная ветка документации и integration workflow |
| Standalone PowerNukkitX Core | 94366754702c88cdeea4a2f6316a6785c1099251 | Core API, под который адаптер компилируется в текущем pipeline |
| Terra 6.6.1 | 016961c19c41c2501737599175937ae40699beb1 | Terra engine |
| PNX-Terra adapter | 74318b4a1eae95322550f12d5eb8a76d92a93731 | Upstream adapter baseline до project overlays |
| TerraOverworldConfig | 445848bc9f9f28fab1d760f01f9a552d93944681 | ConfigPack baseline для миграции и аудита |
| Origen 2.2.0 reference | 228426bb192a8d6029952aae1a77008dea5f3cda | Справочный upstream structure bounds source |
| Legacy PNX 3.0.6 pin | c57499365737654eca32df008751ef6bca5af142 | Исторический/отдельный API baseline; не подменять им текущий standalone Core |

Toolchain текущего standalone helper: Terra строится на Java 21; standalone Core и adapter — на Java 25. Adapter использует Lombok 1.18.48 в helper. Build scripts добавляют bounded retries для transient 429/502/503/504 и network errors; retry не превращает продолжающийся upstream throttling в гарантированный build pass.

## 11. Формальная десятиэтапная дорожная карта

Авторитетная нумерация проекта — только десять основных стадий и пять mini-stages на каждую, зафиксированные в PROJECT_EXECUTION_LEDGER_10_STAGES.md. Внутренние Stage 1–52 внутри исторического PNX-Terra candidate не заменяют эту нумерацию.

| Основная стадия | Название | Текущий статус |
|---:|---|---|
| 1 | Аудит и стабилизация исходного состояния | IN PROGRESS |
| 2 | Совместимость API Core | NOT STARTED |
| 3 | Стабилизация адаптера | NOT STARTED |
| 4 | Интеграция Terra с жизненным циклом PNX | NOT STARTED |
| 5 | Fantasy ConfigPack и контент генерации | NOT STARTED |
| 6 | Надёжность генерации и сохранения | NOT STARTED |
| 7 | Автоматические тесты и регрессии | NOT STARTED |
| 8 | Полная сборка и поставка | NOT STARTED |
| 9 | Подготовка реального сервера | NOT STARTED |
| 10 | Runtime-испытания и сертификация | NOT STARTED |

Внутри стадии 1:
- 1.1 Inventory/source audit — CERTIFIED.
- 1.2 WAL risk and bounded policy design — CERTIFIED в ограниченном scope source audit + design; это не утверждение о live resource calibration или полностью внедрённом process-wide coordinator.
- 1.3 Source stabilization — IN PROGRESS.
- 1.4 Regression verification of stage-1 critical changes — NOT STARTED.
- 1.5 Complete integration build and final audit — NOT STARTED.

Запреты из Ledger:
- Не начинать формальную стадию 2, пока не закрыта стадия 1.
- Не объявлять тест или runtime pass по одному только факту наличия кода/успешной компиляции.
- Не запускать настоящий PNX server без отдельного разрешения.
- Отдельно различать IMPLEMENTED, BUILD PASSED, TESTS PASSED, RUNTIME VERIFIED и CERTIFIED.
- Перед каждой серией правок проверять branch/HEAD и фиксировать изменения/доказательства в Ledger.
- Стадия 1 завершена только после принятия всех пяти мини-стадий.

## 12. Текущая CI приёмка на 2026-12-04

CI source candidate: 49307d3945b3d85dfcae46a669b05f6e6b483b8e.  
После записи LOG-0238 текущий branch HEAD на момент подготовки досье: f8276d0bf6a1ebf40040d876c8156ddd5abf84e0.

| Workflow | Run | Итог | Что доказано |
|---|---:|---|---|
| PNXRTP build and JAR artifacts | 47346268078 | PASS | Terra, standalone Core и adapter compiled/packaged; artifacts uploaded |
| PNXRTP required tests | 47346270779 | PASS | Обязательные harness/regression groups на exact candidate прошли |
| PNX Core overlay CI v2 | 47346268108 | PASS | Core overlay application/compile job прошёл |
| Standalone Core overlay compile | 47346267999 | PASS | Standalone Core overlay compile job прошёл |
| PNXRTP full upstream test report | 47346268115 | FAIL | Build/package шаг прошёл; full test step завершился ошибкой |
| Standalone Core + Terra integration build | 47346268054 | FAIL | Pack migration, Stage 1–48 apply прошли; build helper остановился на зависимостях |

### 12.1 Build artifact

Run 47346268078 загрузил artifact:
- artifact ID: 15849690262;
- name: pnx-terra-integration-jars;
- размер: 112,649,808 bytes;
- ZIP digest: sha256:f09eb5715f6c4e0ee1affc3b276d906b68a9e76a8b2c53557b8f04fb7b997ce7;
- artifact expiry: 2027-01-03T13:50:21Z.

Build log сообщает STANDALONE_CORE_INTEGRATION_BUILD=PASS и выдаёт paths для PNX runnable JAR, Terra shaded JAR и PNX-Terra-1.0.0.jar. Это подтверждает artifact build в основном workflow, но не подтверждает, что сервер поднялся, TerraGenerator был реально назначен миру или генерация прошла в игре.

### 12.2 Full report — причина FAIL

Run 47346268115 завершил compile/package stage успешно. Terra/Core Gradle tests в job log дошли до завершения; PNX run показывает 1,442 завершённых tests и BUILD SUCCESSFUL. Adapter :test завершился ошибкой Gradle: test sources присутствуют, но test task не обнаружила ни одного теста. В log также есть invalid JAVA_HOME message для JAVA_HOME_25_X64. Следовательно:
- full-report job result — FAIL;
- полный трёхкомпонентный test gate — не прошёл;
- нельзя объявлять полный upstream tests PASSED;
- нужен анализ того, как adapter Gradle test source sets/discovery настроены и какой Java home реально экспортирован setup-java action.

### 12.3 Standalone integration — причина FAIL

Run 47346268054:
- provenance check, exact standalone Core checkout, Terra/adapter/ConfigPack checkout — PASS;
- R4 ConfigPack migration и bounds inventory generation — PASS;
- Stage 1–48 apply against standalone Core — PASS;
- Terra/Core/adapter compile step — FAIL;
- сбор JAR/ConfigPack, bounds JAR validation, deployment config test и artifact upload были пропущены.

Лог показывает HTTP 429 от Maven Central при разрешении Kotlin 2.0.21 artifacts (kotlin-stdlib, kotlin-gradle-plugin, kotlin-gradle-plugin-api, BOM и plugin dependencies) во время Gradle buildSrc configuration. Это repository throttling, а не доказанная ошибка компиляции Java production source. Однако из-за этой ошибки именно этот workflow не выпустил свой артефакт и не выполнил downstream validations.

### 12.4 Итог CI

Результат не бинарный «всё зелёное»:
- Main packaged build — PASS.
- Required regression/contract gates — PASS.
- Core overlay checks — PASS.
- Dedicated full upstream test suite — FAIL на adapter test discovery/config.
- Independent standalone integration workflow — FAIL из-за Maven Central 429.

Досье намеренно сохраняет обе проблемы раздельно. Их нельзя скрывать одним общим статусом success или считать решёнными наличием JAR из основного workflow.

## 13. Незакрытые риски / блокеры

1. **Adapter full Gradle test discovery:** adapter содержит test sources, но Gradle :test не обнаружил тесты. Проверить plugin/test framework, source set, JUnit engine, naming/annotations и настройки failOnNoDiscoveredTests. Не отключать проверку обнаружения просто для получения зелёного workflow.
2. **Java environment in full-report:** после запуска test commands зафиксирован invalid JAVA_HOME_25_X64. Проверить реальные env vars, которые экспортирует actions/setup-java@v4; использовать точный env alias или текущий установленный JAVA_HOME, не строковый placeholder.
3. **Standalone build dependency throttling:** workflow standalone-terra-compat.yml должен обеспечить то же надёжное нормализованное dependency setup, что и прошедший основной build path: CodeMC host normalization, Google Maven Central mirror в нужных settings/buildSrc repositories и retries. После исправления повторить exact SHA и проверить все downstream steps.
4. **Branch protection:** на момент dossier branch API показывает protected=false; это риск accidental direct push. Не считать QA Phase 0 / governance passed.
5. **No live runtime:** не подтверждены реальные default-world attach, Terra population, biome/terrain sample, размещение structures, chunk unload/reload, save/restart/replay, BlockEntity/entity behavior, water layers, physics, lighting, crash recovery и long soak.
6. **Bounds completeness:** часть inherited roots relies on finite runtime-bound profiles, not static proof. Runtime Guard must be present at every required read/write boundary.
7. **Resource aggregation:** local journal/shard caps не доказывают process-wide/global disk caps across all worlds and journals.
8. **Content coverage:** 12 custom biomes and 13 structure roots are a partial slice against 60+ biome / 150+ structure target.
9. **Entity capture:** contract and overlay exist, but real server-side save/activation/replay is unverified.
10. **Physics and block property coverage:** runtime integration must demonstrate Level executor and verified aliases, not merely generic dispatcher tests.

### 13.1 Обязательная последовательность дальнейших действий

1. Исправить adapter Gradle test discovery и JDK env wiring в full-report; exact-head rerun должен показать все три subproject test commands с реальным результатом.
2. Выравнять dependency resolution в standalone integration workflow с основным build workflow и повторить R4 migration + Stage 1–48 + Terra/Core/adapter compile/package + bounds + deployment config + artifact upload.
3. После этого проверить provenance, contents, manifest and SHA-256 всех опубликованных JAR/ConfigPack artifacts.
4. Дополнить Ledger новыми микроизменениями и CI evidence по каждому исправлению.
5. Завершить оставшиеся Stage 1.3 source-stabilization вопросы; только после этого перейти к 1.4, затем 1.5.
6. Не начинать формальную стадию 2 до CERTIFIED всей стадии 1.
7. Реальный PNX server не запускать без отдельного разрешения. Runtime smoke script в кандидате — проверочный инструмент, а не уже полученное свидетельство.

## 14. Конфликты, устаревшие материалы и правила интерпретации

У репозитория длинная история R4–R16, R15 snapshots, standalone Core и десятиэтапный plan. Встречаются одинаковые номера Stage в разных системах. Для правильного чтения использовать следующую иерархию:

1. Формальный порядок/статус основной работы: текущий PROJECT_EXECUTION_LEDGER_10_STAGES.md.
2. Текущая source/API/config status: актуальные status/validation docs и exact-HEAD workflow logs; старые R15/R16 reports — исторический snapshot.
3. Точный базовый код для main build: standalone Core baseline 943667... + pinned Terra/adapter/ConfigPack refs из таблицы версий и workflow.
4. Активный overlay: только патчи, подключённые скриптами apply-stages1-48.sh / соответствующим standalone path. Наличие патча в history/ не означает, что его нужно применять.
5. Content catalog: актуальные YAML/manifest и generated inventory, не старый history/reports/structure-bounds-registry.json без проверки его исходного pack HEAD.
6. Tests: source harness output — контрактное доказательство своего scope. Узкие synthetic API stubs нельзя выдавать за полную компиляцию или runtime PNX.
7. BDS evidence: behavior-pack data/schema inventory, ELF/Ghidra outputs и server runtime smoke — три разных вида доказательств. Статические определения не являются полным runtime reconstruction.

Примеры исторических расхождений:
- Legacy pin c574993... встречается в старых PNXRTP и PNX 3.0.6 reports; текущий Main Build использует standalone Core 943667....
- Старые R14/R15 entity notes могут утверждать, что Terra spawn capture отсутствует; поздние Stage47 patches добавляют capture path. Но поздний patch всё равно требует runtime validation.
- Stage 14 bounded fallback / old structure catalog и новые generated profiles имеют разные count/status.
- R16 Stage 50 static acceptance и старая компиляция не означают завершения formal main Stage 1 or runtime certification.
- Stage 51/52 patch names — технические внутренние stages, не формальные stages 51/52 в десятиэтапном плане.
- BDS docs contain different generation dates and metrics; the binary audit result is a later produced report than the earlier methodology note. Never merge their numbers into one statistic without source-run provenance.
- UPSTREAM_BASELINE.txt records the original PowerNukkitX import baseline; it is not the final standalone Core integration pin.

## 15. Glossary

| Термин | Значение в проекте |
|---|---|
| PNX | PowerNukkitX Bedrock server Core |
| Terra | Procedural world generation engine |
| PNX-Terra | Adapter/plugin binding Terra APIs to PNX |
| ConfigPack | Terra YAML/feature/biome/structure content |
| Placement scope | Изолированный контекст операций одной генерации feature/structure |
| Placement journal / WAL | Durable event/intention log для воспроизводимости и recovery |
| Anchor | Source placement identity/session that may affect one or more chunks |
| Target chunk | Chunk, которому адресованы операции размещения |
| Checkpoint | Versioned snapshot of journal state for recovery |
| Compaction | Сведение WAL/event history в canonical retained state |
| Bounds profile | Ограниченный X/Y/Z envelope структуры |
| Runtime guard | Runtime проверка, что чтения/записи не выходят за разрешённый envelope |
| Contract test | Проверка конкретного API/behavior contract; возможно через synthetic stubs |
| Runtime verified | Поведение проверено на реально запущенном сервере, не только при compile/test |
| BDS | Official Bedrock Dedicated Server |
| Effective pack overlay | Статическое приближение объединённых версий behavior-pack definitions |

# Приложение A. Реестр файлов, описывающих работу

Следующие списки сгенерированы из Git tree на ревизии f8276d0bf6a1ebf40040d876c8156ddd5abf84e0 и являются историческим снимком. Позиции `AI mobs/` из них удалены из текущего дерева 2026-12-15; остальные перечисленные пути относятся к историческому состоянию этой ревизии.

**Правило чтения больших документов:** большие append-only ledgers, BDS machine output и historical audit snapshots не переписываются в досье целиком. В сводке использованы их заголовки, ключевые разделы/записи, статусные таблицы и последние relevant entries. Полный текст и первичная evidence остаются по перечисленным путям.

### A1. Все Markdown/text/log документы (128)

- .github/PULL_REQUEST_TEMPLATE.md
- AGENTS.md
- AI mobs/BDS_AI_TRADE_PACK_CONTENT.md
- AI mobs/BDS_BINARY_ANALYSIS.md
- AI mobs/BDS_BINARY_AUDIT_RESULTS.md
- AI mobs/BDS_PNX_AI_COMPARISON.md
- AI mobs/ДОСЬЕ_BDS_1.26.66.1.md
- AI mobs/ДОСЬЕ_ИИ_МОБОВ.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- CONTRIBUTORS.md
- PNX-Terra-stages1-36-unified-candidate/README.md
- PNX-Terra-stages1-36-unified-candidate/STAGE35.md
- PNX-Terra-stages1-36-unified-candidate/STAGE36.md
- PNX-Terra-stages1-36-unified-candidate/STAGES27-34.md
- PNX-Terra-stages1-36-unified-candidate/STAGES38-42.md
- PNX-Terra-stages1-36-unified-candidate/STAGES43-50.md
- PNX-Terra-stages1-36-unified-candidate/STATUS.md
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/README.md
- PNX-Terra-stages1-36-unified-candidate/deployment/README.md
- PNX-Terra-stages1-36-unified-candidate/history/reports/PNX-Terra-placement-transactions-stage2-report-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/history/reports/STAGE13-REPORT.md
- PNX-Terra-stages1-36-unified-candidate/history/reports/STAGE14-REPORT.md
- PNX-Terra-stages1-36-unified-candidate/history/reports/STAGE48-BOUNDS-COVERAGE-R15.md
- PNX-Terra-stages1-36-unified-candidate/history/reports/Terra-placement-scope-stage1-notes-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/history/reports/UPSTREAM-SOURCE-AUDIT-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/ARCHIVE-CHECK-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/BLOCK-ENTITY-UPSTREAM-API-AUDIT-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/BOUNDED-FALLBACK-PATCH-PARSE.txt
- PNX-Terra-stages1-36-unified-candidate/validation/BOUNDED-FALLBACK-SHA256.txt
- PNX-Terra-stages1-36-unified-candidate/validation/BOUNDED-FALLBACK-TESTS-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/BUILD-R15-COMPILE-ONLY-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R10.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R11.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R12.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R15.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R4.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R5.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R6.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R7.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R8.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-2026-11-28-R9.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-FINAL-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/CORE-TESTS-OUTPUT.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R4.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R5.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R6.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R7.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28-R8.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELEGATE-CONTRACT-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/DELIVERABLE-MANIFEST-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/ENTITY-SPAWN-CONTRACT-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/FANTASY-STRUCTURE-STATIC-AUDIT-R15-2026-11-30.md
- PNX-Terra-stages1-36-unified-candidate/validation/FULL-AUDIT-STAGES-1-42-R15.md
- PNX-Terra-stages1-36-unified-candidate/validation/INTEGRATION-GATE-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R10.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R12.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28-R9.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PARSE-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PATCH-PATH-AUDIT-2026-11-28-R9.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R5.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R6.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R7.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-BE-CONTRACT-2026-11-28-R8.txt
- PNX-Terra-stages1-36-unified-candidate/validation/PNX-SPAWNER-DELAY-PATCH-CHECK-2026-11-28-R8.txt
- PNX-Terra-stages1-36-unified-candidate/validation/R16-AUDIT-2026-12-01.md
- PNX-Terra-stages1-36-unified-candidate/validation/R16-WAL-RETENTION-AND-COMPILE-2026-12-01.md
- PNX-Terra-stages1-36-unified-candidate/validation/RELEASE-GATE-2026-11-28-R12.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RELEASE-GATE-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/REPEAT-TESTS-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/REPEAT-TESTS.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNNER-SYNTAX-2026-11-28-R10.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R4.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R5.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R6.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R7.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28-R8.txt
- PNX-Terra-stages1-36-unified-candidate/validation/RUNTIME-CONTRACT-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/SHA256-CHECK-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/SHA256SUMS.txt
- PNX-Terra-stages1-36-unified-candidate/validation/SHELL-SYNTAX-2026-11-28-R12.txt
- PNX-Terra-stages1-36-unified-candidate/validation/SHELL-SYNTAX-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/SHELL-SYNTAX-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE1-AUDIT-2026-12-02.md
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE2-API-COMPATIBILITY-2026-12-02.md
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE26-TICKET-ORDINAL-INVARIANT-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE27-34-PATCH-APPLY-2026-11-28.txt
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE27-34-PATCH-SHA256.txt
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE3-ADOPTION-2026-12-01.md
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE35-PATCH-APPLY-2026-11-28-R13.txt
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE36-PATCH-SHA256.txt
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE36-VALIDATION-2026-11-28-R14.txt
- PNX-Terra-stages1-36-unified-candidate/validation/STAGE51-DISK-BACKED-INDEX-DESIGN.md
- PNX-Terra-stages1-36-unified-candidate/validation/STANDALONE-CORE-PORT-PLAN.md
- PNX-Terra-stages1-36-unified-candidate/validation/STANDALONE_CORE_BUILD_MATRIX.md
- PNX-Terra-stages1-36-unified-candidate/validation/STRUCTURE-COMPATIBILITY-R15-2026-11-29.md
- PNX-Terra-stages1-36-unified-candidate/validation/TERRA-STRUCTURE-BLOCKENTITY-CAPTURE-AUDIT-2026-11-28.md
- PNX-Terra-stages1-36-unified-candidate/validation/VALIDATION.md
- PNX-Terra-stages1-36-unified-candidate/validation/build-tasks.md
- PNXRTP/README.txt
- PNXRTP_PNX_CORE_WORKLOG.md
- PROJECT_DOSSIER_R15.txt
- PROJECT_DOSSIER_R16.txt
- PROJECT_EXECUTION_LEDGER_10_STAGES.md
- R16_CONTEXT_REVIEW_2026-12-01.md
- README.md
- SECURITY.md
- STAGE_1_1_SOURCE_INVENTORY.md
- STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md
- UPSTREAM_BASELINE.txt
- changelogs/3.0.4.md
- changelogs/3.0.5.md
- changelogs/3.0.6.md
- docs/R16_WORLD_GENERATION_REQUIREMENTS.md
- docs/STAGE37-WAL-REVIEW.md
- src/main/resources/language/README.md
- validation/evidence/BUILD-001.md
- validation/evidence/STEP-1-OPEN-ITEMS.md

### A2. GitHub Actions workflow и сохранённые upstream workflow (23)

- .github/workflows/bds-binary-audit.yml
- .github/workflows/bds-pack-analysis.yml
- .github/workflows/build.yml
- .github/workflows/pnx-core-overlay-ci-v2.yml
- .github/workflows/pnx-core-rebase-check.yml
- .github/workflows/pnx-core-standalone-ci.yml
- .github/workflows/pnx-core-standalone-overlay-ci.yml
- .github/workflows/r16-core-validation.yml
- .github/workflows/r16-stage47-patch-check.yml
- .github/workflows/r16-stage48-patch-check.yml
- .github/workflows/r16-stage50-acceptance.yml
- .github/workflows/standalone-terra-compat.yml
- .github/workflows/test-full-report.yml
- .github/workflows/test-required.yml
- upstream-ci/workflows/agentscan.yml
- upstream-ci/workflows/branch-sync.yml
- upstream-ci/workflows/build.yml
- upstream-ci/workflows/docker-image-ci.yml
- upstream-ci/workflows/docker-image-publish.yml
- upstream-ci/workflows/javadoc.yml
- upstream-ci/workflows/pr-title-check.yml
- upstream-ci/workflows/pr-yolo-approve.yml
- upstream-ci/workflows/publish.yml

### A3. Python и shell инструменты (50)

- AI mobs/tools/analyze_bds_binary.py
- AI mobs/tools/analyze_bds_packs.py
- AI mobs/tools/dedupe_bds_schemas.py
- AI mobs/tools/extract_bds_brarchives.py
- AI mobs/tools/sanitize_ghidra_output.py
- AI mobs/tools/summarize_bds_ai_trade.py
- AI mobs/tools/summarize_mcb_restore.py
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-25.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-26.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-34.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-35.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-36.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-42.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-43.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-44.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-45.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-46.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-47.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh
- PNX-Terra-stages1-36-unified-candidate/apply-stages27-34-overlay.sh
- PNX-Terra-stages1-36-unified-candidate/content-pack/apply-fantasy-pack.sh
- PNX-Terra-stages1-36-unified-candidate/deployment/configure-terra-world.sh
- PNX-Terra-stages1-36-unified-candidate/tools/apply-standalone-core-entity-api.py
- PNX-Terra-stages1-36-unified-candidate/tools/generate_bounds_profiles.py
- PNX-Terra-stages1-36-unified-candidate/validation/apply-mob-optimization.py
- PNX-Terra-stages1-36-unified-candidate/validation/audit-terra-pack.py
- PNX-Terra-stages1-36-unified-candidate/validation/check-bounds-catalog-jar.sh
- PNX-Terra-stages1-36-unified-candidate/validation/check-stage37-42-patch.sh
- PNX-Terra-stages1-36-unified-candidate/validation/migrate-terra-661-configpack.py
- PNX-Terra-stages1-36-unified-candidate/validation/package-release.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-block-property-alias-contract.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-core-tests.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-delegate-contract-compile.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-entity-spawn-contract-compile.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-pnx-be-contract-compile.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-contract-compile.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-smoke.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-stage36-pnx-api-patch-test.sh
- PNX-Terra-stages1-36-unified-candidate/validation/run-stage50-acceptance.sh
- PNX-Terra-stages1-36-unified-candidate/validation/sponge_schematic.py
- PNX-Terra-stages1-36-unified-candidate/validation/stage50_acceptance.py
- PNX-Terra-stages1-36-unified-candidate/validation/test-mob-optimization.py
- PNX-Terra-stages1-36-unified-candidate/validation/test_bounds_expression_analyzer.py
- PNX-Terra-stages1-36-unified-candidate/validation/test_sponge_schematic.py
- PNX-Terra-stages1-36-unified-candidate/validation/validate-project-inputs.py
- PNX-Terra-stages1-36-unified-candidate/validation/validate-standalone-terra-contracts.py
- PNX-Terra-stages1-36-unified-candidate/validation/verify-standalone-core-build.sh
- PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh
- scripts/kaooot-fetch-all.sh
- scripts/package-rename.py

### A4. Patch files: active, auxiliary, experimental and duplicate (55)

- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/LevelDBStorage-stage11.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/PNX-Terra-cross-chunk-stage10.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/PNX-Terra-cross-chunk-stage11.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/PNX-Terra-cross-chunk-stage7-core.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/PNX-Terra-cross-chunk-stage8.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/PNX-Terra-placement-transactions-stage2.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/PNX-Terra-stage21-25-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/history/duplicate-patches/stage15-new-files-only.patch
- PNX-Terra-stages1-36-unified-candidate/history/experimental-stage26/26-stage26-durable-save-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/history/experimental-stage26/26-stage26-placement-ordinal.patch
- PNX-Terra-stages1-36-unified-candidate/history/experimental-stage26/26-stage26-tests.patch
- PNX-Terra-stages1-36-unified-candidate/history/experimental-stage26/stage26-durable-save.patch
- PNX-Terra-stages1-36-unified-candidate/history/experimental-stage26/stage26-placement-ordinal.patch
- PNX-Terra-stages1-36-unified-candidate/history/experimental-stage26/stage26-tests.patch
- PNX-Terra-stages1-36-unified-candidate/patches/01-stage1-terra-placement-scope.patch
- PNX-Terra-stages1-36-unified-candidate/patches/02-stage2-placement-transactions.patch
- PNX-Terra-stages1-36-unified-candidate/patches/07-stage7-core.patch
- PNX-Terra-stages1-36-unified-candidate/patches/08-stage8-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/09-stage9-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/10-stage10-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/11-stage11-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/11-stage11-pnx-durable-storage.patch
- PNX-Terra-stages1-36-unified-candidate/patches/11-standalone-core-durable-chunk-write.patch
- PNX-Terra-stages1-36-unified-candidate/patches/15-stage15-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/15-stage15-terra-core.patch
- PNX-Terra-stages1-36-unified-candidate/patches/16-17-stage16-17-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/16-17-stage16-17-terra-generator.patch
- PNX-Terra-stages1-36-unified-candidate/patches/18-20-stage18-20-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/18-stage18-pnx-core.patch
- PNX-Terra-stages1-36-unified-candidate/patches/21-25-stage21-25-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/22-stage22-be-finalizer-wiring.patch
- PNX-Terra-stages1-36-unified-candidate/patches/22-stage22-be-intent-applier-integration.patch
- PNX-Terra-stages1-36-unified-candidate/patches/22-stage22-be-nbt-codec-and-level-executor.patch
- PNX-Terra-stages1-36-unified-candidate/patches/22-stage22-pnx-spawner-delay.patch
- PNX-Terra-stages1-36-unified-candidate/patches/22-stage22-terra-block-entity-capture.patch
- PNX-Terra-stages1-36-unified-candidate/patches/22-standalone-core-spawner-delay.patch
- PNX-Terra-stages1-36-unified-candidate/patches/26-stage26-deterministic-placement-ordinal.patch
- PNX-Terra-stages1-36-unified-candidate/patches/27-34-stage27-34-core.patch
- PNX-Terra-stages1-36-unified-candidate/patches/35-pnx-entity-rollback-api.patch
- PNX-Terra-stages1-36-unified-candidate/patches/35-stage35-entity-spawn-adapter.patch
- PNX-Terra-stages1-36-unified-candidate/patches/36-pnx-deferred-entity-api.patch
- PNX-Terra-stages1-36-unified-candidate/patches/36-stage36-deferred-entity-lifecycle.patch
- PNX-Terra-stages1-36-unified-candidate/patches/36-standalone-core-deferred-entity-api.patch
- PNX-Terra-stages1-36-unified-candidate/patches/37-42-wal-hardening.patch
- PNX-Terra-stages1-36-unified-candidate/patches/43-journal-checkpoint-snapshot.patch
- PNX-Terra-stages1-36-unified-candidate/patches/44-wal-compaction.patch
- PNX-Terra-stages1-36-unified-candidate/patches/45-pnx-level-physics-executor.patch
- PNX-Terra-stages1-36-unified-candidate/patches/46-bedrock-two-layer-water-policy.patch
- PNX-Terra-stages1-36-unified-candidate/patches/46-bedrock-water-layer-policy.patch
- PNX-Terra-stages1-36-unified-candidate/patches/46-pnx-blockmanager-layer-state-access.patch
- PNX-Terra-stages1-36-unified-candidate/patches/47-pnx-entity-generation-state-query.patch
- PNX-Terra-stages1-36-unified-candidate/patches/47-transactional-terra-entity-capture.patch
- PNX-Terra-stages1-36-unified-candidate/patches/51-core-generation-target-state-api.patch
- PNX-Terra-stages1-36-unified-candidate/patches/52-core-async-generation-task-api.patch
- PNX-Terra-stages1-36-unified-candidate/patches/supplemental-stages15-25-runtime-hardening.patch

### A5. Fantasy ConfigPack YAML/manifest/TerraScript structure files (39)

- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/ancient_highlands.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/ancient_highlands_mediterranean.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/crystal_highlands.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/crystal_highlands_mediterranean.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/enchanted_grove.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/enchanted_grove_subtropical.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/fantasy_canyonlands.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/fantasy_crystal_caves.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/fantasy_deepslate_abyss.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/fantasy_moss_grotto.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/whispering_plains.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/biomes/whispering_valleys.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/ancient_cities.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/ancient_sanctuaries.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/castle_keeps.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/crystal_clusters.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/floating_islands.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/homesteads.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/lakes.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/ruined_watchtowers.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/underground_catacombs.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/underground_crypts.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/underground_halls.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/villages.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/features/fantasy/water_bridges.yml
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/manifest.json
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_ancient_city.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_ancient_sanctuary.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_castle_keep.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_crystal_cluster.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_floating_island.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_homestead.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_lake.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_ruined_watchtower.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_underground_catacombs.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_underground_crypt.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_underground_hall.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_village.tesf
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/fantasy_water_bridge.tesf

### A6. Java implementation overlay inventory

Количество Java overlay source files: **79**  
Количество Java candidate tests: **47**

Source files:
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/level/LevelLifecycleHooks.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/PNXAdapter.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/PNXPlatform.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraGenerator.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/TerraPlugin.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/Bounds3i.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/BoundsViolationException.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/HorizontalFootprintProjection.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/PlacementGuardContext.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/PlacementRuntimeGuard.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/ScriptBoundsProfile.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/bounds/StructureFootprint.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/diagnostics/DiagnosticSink.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/diagnostics/GenerationDiagnostic.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/diagnostics/GenerationStageGuard.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/ChunkFinalizationCoordinator.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/PnxChunkHandle.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/finalize/PnxCrossChunkFinalizer.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/BlockEntityIntent.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/BlockWrite.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/ChunkPos.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/EntitySpawnIntent.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalCheckpoint.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsage.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalCompactionMarker.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEvent.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalFileSystem.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudget.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardGate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PhysicsIntent.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementDigest.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementKey.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementProjection.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementRecord.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityIntentApplier.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockEntityNbtCodec.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxBlockStateCodec.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxEntitySpawnIntentApplier.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxPlacementCommitter.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/pnx/PnxPlacementRecordFactory.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/lifecycle/RuntimeCloseSequence.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/physics/PhysicsIntentBatch.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntime.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/runtime/PnxLevelExecutor.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/scheduler/CrossChunkDependencyScheduler.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/state/BlockStatePropertyBridge.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/state/CanonicalBlockState.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/state/SpongeBlockStateSanitizer.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/validation/BoundsCatalogValidator.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/water/WaterLayerPolicy.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBiomeDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockEntityDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockStateDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXBlockType.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXChunkDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXDamageableItemMeta.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXEnchantmentDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXEntityType.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXItemDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXItemMeta.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXItemStack.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXProtoChunk.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXProtoWorld.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXServerWorld.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXStagedBlockEntityDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXStagedContainerDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXStagedEntityDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXStagedInventory.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXStagedMobSpawnerDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/delegate/PNXStagedSignDelegate.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/handles/PNXItemHandle.java
- PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/handles/PNXWorldHandle.java

Test files:
- PNX-Terra-stages1-36-unified-candidate/tests/Stage15AdapterGuardContractTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/level/LevelLifecycleHooksTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage16JournalTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage17DependencySchedulerTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage18FinalizationTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage19RecoveryTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage20StressTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage21StateBridgeTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage22IntentJournalTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage23WaterPhysicsTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage24DiagnosticsTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage25IntentFinalizationTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage27EntitySpawnFinalizationTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage27EntitySpawnJournalTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage29PropertyAliasTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage33ProjectionDeterminismTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage37WalRecoveryTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage51SchedulerShutdownTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/bounds/RuntimeBoundedPlacementGuardTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/diagnostics/Stage30StageGuardTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalCheckpointTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsageTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorCleanupTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorDiskAdmissionTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventSpoolCloseFailureTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventSpoolDiskAdmissionTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalFileSystemTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalHeapBudgetTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGateTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexPublicationCleanupTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexStartupSafetyTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementDigestStreamingTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalCloseFailureTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalCompactionTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalEncodingLimitTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalFailedOpenCleanupTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalOwnedDirectoryCleanupTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalPoisonedFailClosedTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalRetentionLimitTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalShardQuotaPreflightTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/lifecycle/Stage32CloseSequenceTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/physics/Stage28PhysicsBatchTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/runtime/PnxGenerationJournalRuntimeLifecycleTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/state/SpongeBlockStateSanitizerTest.java
- PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/validation/Stage31BoundsCatalogValidatorTest.java

Эти списки фиксируют весь candidate source/test inventory Stage 1–48. Их существование не является самостоятельным доказательством того, что каждый класс был выполнен в live PNX runtime.

### A7. Прочие ключевые manifests и конфигурации

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/ISSUE_TEMPLATE/feature_request.yml
- .github/PULL_REQUEST_TEMPLATE.md
- .github/dependabot.yml
- PNX-Terra-stages1-36-unified-candidate/validation/required-tests.yml
- PNXRTP/README.txt
- PNXRTP/src/main/resources/plugin.yml
- UPSTREAM_BASELINE.txt
- codecov.yml
- crowdin.yml
- gradle.properties
- gradle/libs.versions.toml
- lombok.config

### A8. Бинарные/генерируемые данные, не являющиеся документацией

В дереве также присутствуют оригинальные ZIP archives, NBT/MCStructure/Sponge assets, .tesf structures, JAR, block mappings, language/resource JSON, архивные manifest/checksum файлы и отчётные generated registries. Они являются входными данными/артефактами, а не отдельными текстовыми пояснениями архитектуры. Их содержимое проверяется профильными tools (ZIP CRC, SHA256, NBT/Sponge reader, pack audit, JAR probes) и первичные bytes не дублируются в этом досье.

Примеры:
- PNX-Terra-stages1-36-unified-candidate/history/original-archives/ — исходные/ранние snapshots;
- PNX-Terra-stages1-36-unified-candidate/history/reports/structure-bounds-registry.json — старый generated registry, требует проверки provenance;
- PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/structures/fantasy/ — 13 TerraScript structure files;
- `reference/BDS/bedrock-server-1.26.66.1.zip` — BDS research input, removed from active tree 2026-12-15 (98,095,547 bytes);
- src/main/resources/mappings/ — PNX mappings, включая большой block registry;
- src/test/resources/ — fixture resources.

## 16. Итог

Главная ценность репозитория — попытка построить не просто Terra plugin, а контролируемый и устойчивый chunk/structure generation pipeline с transactional cross-chunk writes, WAL durability, replay, bounds enforcement и безопасной entity/block-entity lifecycle. Параллельные Core, BDS Research и PNXRTP tracks полезны, но не являются одним и тем же deliverable.

На последнем exact-source CI main build и required tests прошли, а package artifact сформирован. При этом full-report и independent standalone integration всё ещё имеют конкретные неуспешные gates. Live runtime, сохранение/перезапуск/replay и полнота fantasy master catalogue остаются неподтверждёнными. Формальная работа не вышла из Stage 1.3, и этот статус нельзя повышать только на основании собранного JAR.

**Не считать проект готовым к production deployment без полного набора build, artifact, integrity и runtime evidence. Текущий порядок работы см. в PROJECT_COMPLETION_ROADMAP.md.**
