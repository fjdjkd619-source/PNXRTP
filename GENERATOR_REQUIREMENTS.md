# Техническое задание на генератор PNXRTP

## 1. Назначение, нормативный статус и чтение

Итоговый продукт — бесконечный процедурный мир средневекового фэнтези для Minecraft Bedrock, создаваемый Terra через PNX-Terra Adapter в PowerNukkitX. Мир должен сочетать максимальное разнообразие климата, природы, архитектуры, подземелий и редких открытий с детерминированностью, сохранностью данных и устойчивой работой на целевом сервере. Несколько тысяч пройденных блоков не должны восприниматься как повторение одинаковых пейзажей и построек.

Этот документ объединяет действующие функциональные требования R16 и технические контракты надёжности. «Должен» обозначает критерий итогового продукта, а не подтверждение реализации. Проект **NOT COMPLETE / NOT ACCEPTED**. Частичный Fantasy overlay из 12 биомов и 13 roots не заменяет итоговые каталоги. Старое «реализация не начиналась» в спецификации R16 относится к полному проектному наполнению/сезонной системе на дату её составления; оно не отменяет существующий код интеграции и поздние компонентные проверки.

[PROJECT_MASTER.md](PROJECT_MASTER.md) задаёт контекст и версии; [GENERATOR_ARCHITECTURE.md](GENERATOR_ARCHITECTURE.md) описывает код и его ограничения; [GENERATOR_TECHNICAL_HISTORY.md](GENERATOR_TECHNICAL_HISTORY.md) объясняет эволюцию; [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md) задаёт методику приёмки; [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md) хранит результаты. Текущие незакрытые действия и состояние — в [CODEX_RECOVERY_STATE.md](CODEX_RECOVERY_STATE.md), [PROJECT_EXECUTION_LEDGER.md](PROJECT_EXECUTION_LEDGER.md) и [PROJECT_COMPLETION_ROADMAP.md](PROJECT_COMPLETION_ROADMAP.md). При расхождении статуса применяются датированные подтверждения для точных исходников, затем актуальный код для утверждений о реализации; ни код, ни старая успешная сборка не подтверждают runtime.

## 2. Целевая среда и приоритеты

| Параметр | Обязательное ограничение |
|---|---|
| Хостинг | Nexuz.ru, контейнер Pterodactyl |
| CPU | AMD Ryzen 7 5700X; CPU quota 300% (эквивалент трёх ядер), без предположения о выделенных ядрах |
| Память | 6144 МБ; измерять фактический cgroup limit, heap, native/direct memory, stacks и page cache |
| Диск | Всего 25 ГБ, включая Java, мир, WAL, индексы, логи, backups и temporaries |
| Игроки | Два игрока, включая одновременное исследование |
| Запуск | Собственная Java оператора, через `start.sh`; проверять реальную версию |
| Toolchain | Java 21 source contract/Terra; текущий standalone Core artifact требует Java 25 runtime; точные toolchain каждого компонента проверяются отдельно |

Характеристики Codex Cloud, Codespaces и прежнего Android ARM64 устройства — характеристики среды разработки, они не заменяют этот профиль. Историческое обсуждение расширения диска до 100 GB не является доступным ресурсом. Старый лимит индекса 64 GiB не является допустимым серверным бюджетом: актуальный source sub-limit — 320 MiB на root, а общий лимит должен учитывать весь физический filesystem.

Приоритет: целостность мира → соблюдение ресурсов → стабильная игра → вся функциональность R16 → скорость. При давлении на ресурсы замедлять новые запросы, оставляя возможность завершить зависимости, сохранение и восстановление. Новые pools, queues, caches, индексы или сервисы требуют измеренной необходимости; замена транзакционного механизма — доказательства эквивалентной durability/replay. Не удалять прежние миры и доказательства ради ускорения.

Начальный **пробный**, подлежащий измерению профиль: один compute worker, view distance 6, tick radius 4, G1, heap 512–2560 MiB, два видимых процессора, 2–3 GB свободного дискового резерва. Это не подтверждённая оптимальная конфигурация и не отмена более строгого физического admission. Профиль `Xmx4g`, один игрок и три compute workers из старых smoke не сертифицирует Nexuz.

## 3. Масштаб и организация мира

Минимум **60 самостоятельных биомов: 30+ постоянных и 30+ редких**; минимум **150 самостоятельных разновидностей структур**. Эти минимумы не заменяются количеством YAML, вариациями одной постройки, feature attempts или upstream roots. Дополнительные варианты допустимы и желательны. Мир бесконечный процедурный, с чередованием огромных и небольших территорий, редкими уникальными областями, сбалансированными природой и архитектурой и максимально низкой повторяемостью.

Биом — конкретная природная/климатическая зона. Регион — большая территория с несколькими биомами. Уникальная область — редкая территория со своей атмосферой, природой и архитектурой. Комплекс открытий связывает несколько объектов. Последние три уровня — предложенная организация реализации обязательного регионального разнообразия; отдельные количественные пороги для них не утверждены.

Распределение биомов и переходы могут быть плавными либо контрастными в зависимости от типа. Нужны переходные зоны и необычные сочетания соседей. Редкость каждого редкого биома настраивается отдельно; равная частота для всех не требуется. Распределение, пригодность, редкость и отсутствие чрезмерных скоплений должны подтверждаться на нескольких seeds и удалённых регионах реальной генерацией.

## 4. Биомы, климат, погода и сезоны

### 4.1. Состав и индивидуальность биомов

Основа постоянных биомов должна включать направления: леса и густые массивы, хвойные леса, равнины и луга, холмы, горы и хребты, долины, каньоны, болота, пустынные области, холодные/снежные территории, побережья, речные/озёрные территории и различные подземные биомы. Это направления проектирования, а не готовый перечень из 30 объектов.

Редкие направления: кристаллические ландшафты, зачарованные леса, мистические болота, огромные ущелья, парящие островные территории, необычные горы, светящиеся подземные области, древние природные зоны, необычные водные территории и фантастические климатические области. Конкретный каталог должен удовлетворять минимуму 30 редких биомов.

У каждого биома — собственная комбинация рельефа, поверхности/материалов и блоков, растений/деревьев, погоды, температуры и влажности, водоёмов, визуальной атмосферы, экосистемы и подходящих структур/достопримечательностей. Редкие биомы должны иметь полностью собственные экосистемы, отличающиеся сочетанием растительности, природных материалов, погоды, воды, живых существ и рельефа.

### 4.2. Четыре полноценных сезона

| Сезон | Обязательное направление изменений |
|---|---|
| Весна | Изменения растительности и погодных условий |
| Лето | Тёплая погода и активная растительность |
| Осень | Изменения внешнего вида деревьев и природы |
| Зима | Снег, лёд и изменения состояния растительности |

Сезоны должны менять состояние окружающего мира, а не только визуальный эффект. Ограничения Bedrock/PNX учитывать явно; отдельная логика поверх Terra допустима и может потребоваться. Детальный состав сезонной растительности остаётся выбором разработчика, но не может отменять обязательное сезонное воздействие на среду.

### 4.3. Локальная погода и влияние температуры

Погода не едина для всего мира: биомы имеют климатические характеристики и подходящие явления. Поддержать дождь, снегопад, грозы, сильные грозы с дополнительными эффектами, туман, густой мистический туман, засухи, снежные бури и метели. Для каждого редкого биома определить собственные необычные погодные явления: атмосферные эффекты, особые осадки/грозы, мистический туман или локальные климатические аномалии; примеры не задают единственную реализацию.

Температура влияет на появление/сохранение снега, образование льда, состояние водоёмов, растительности и сезонного ландшафта. Засуха должна реально менять природу. Температура, погода и сезоны согласованы между собой. Визуальные ограничения протокола не дают оснований silently исключать требование: неподдержанное поведение остаётся незакрытым проектным вопросом.

## 5. Ландшафты, вода, растения и экосистемы

| Группа | Обязательное разнообразие |
|---|---|
| Горы | Обычные горы, высокие пики, цепи, скальные хребты, отдельные массивные горы, фантастические образования |
| Долины и низменности | Речные/зелёные долины, глубокие ущелья, каньоны, холмистые равнины, необычные впадины |
| Вода | Реки, озёра, водопады, подземные озёра/реки, уникальные водные зоны, болота, затопленные природные области |
| Фантастическая природа | Парящие острова разных размеров, кристаллические ландшафты, необычные скалы, мистические зоны, природные аномалии, редкие уникальные достопримечательности |
| Деревья | Обычные деревья разных климатов, высокие, широкие, с необычными кронами, гигантские достопримечательности, фантастические деревья редких биомов |
| Растения | Цветы, кустарники, трава, грибы, папоротники, водные растения, фантастическая растительность, светящиеся растения в редких местах |

Природные аномалии и острова должны быть частью связного мира, а не случайным набором декоративных построек. Гидрология согласована с рельефом: источники, текущая вода, водные блоки, frozen surfaces и границы чанков корректны в Bedrock. Глобальную долю суши/океана и континентальность измерять по реальным блоковым колонкам на representative seeds/регионах; biome-provider sample не равен сгенерированной поверхности. Локальная land-выборка около spawn не доказывает глобальную долю.

Для исторического контрольного Fantasy среза параметры continental sampler `offset=0.35, scale=2, spread=1` и PADDED_GRID width/padding проверяются как параметры этого среза, а не как утверждённая универсальная доля суши. При изменении контента заново сверять migration, manifest, installer, biome wiring, bounds catalog и acceptance expectations.

## 6. Структуры, комплексы и открытия

### 6.1. Архитектурный каталог

Минимум 150 самостоятельных типов должен сочетать средневековье и фэнтези и покрывать все следующие категории.

| Категория | Обязательные направления |
|---|---|
| Замки и оборона | Небольшие/большие замки, огромные замковые комплексы, горные/равнинные/лесные/заброшенные замки, крепости, цитадели, стены и оборонительные комплексы; полноценные башни, ворота и укрепления |
| Башни | Сторожевые, военные, магические, башни магов, разрушенные, на вершинах гор, изолированные |
| Поселения | Небольшие поселения, деревни и большие деревни, посёлки, города и крупные города, столицы, заброшенные и древние города |
| Дороги и мосты | Дороги между поселениями, горные/лесные дороги, каменные/большие арочные/фэнтезийные мосты, древние транспортные сооружения |
| Храмы | Древние/средневековые храмы, фэнтезийные святилища, горные храмы, лесные святилища, заброшенные религиозные и большие храмовые комплексы |
| Подводная архитектура | Затонувшие города, подводные руины, древние комплексы, подводные храмы и затопленные сооружения |

Малые локальные gravel approaches в hamlet/city не заменяют региональную сеть дорог между поселениями. Пак должен иметь варианты архитектуры и состояния разрушения, пригодность к биому/рельефу, корректные входы, опоры, проходы, освещение и игровое содержимое.

### 6.2. Подземный мир и данжи

Поддержать отдельные пещеры и огромные взаимосвязанные системы: многоуровневые пещеры, подземные озёра и реки, кристаллические зоны, залы, природные тоннели и огромные пространства; архитектуру крепостей, захоронений, склепов, катакомб, древних подземных городов, храмов, заброшенных комплексов и залов.

Данжи двух масштабов: небольшие с отдельными комнатами/испытаниями и крупные многоуровневые с множеством помещений. Предусмотреть несколько общих тематических направлений. Испытания включают головоломки, поиск секретов, механизмы, прохождение комнат, боевые арены и сочетания этих типов. Данж — отдельная игровая локация, а не только красивое здание с сундуками. Нужны особо редкие очень крупные уникальные комплексы, отличающиеся масштабом, архитектурой и содержанием. Конкретные секретные комнаты, награды и подземные водные зоны оставлены разработчику.

### 6.3. Редкость, размещение и связанные области

Система поддерживает обычные, необычные, редкие, очень редкие и уникальные структуры. Точные частоты выбирает разработчик. Некоторые постройки допустимы в разных природных зонах, другие привязаны к подходящему биому. Обязательны расстояния между крупными структурами, предотвращение чрезмерного скопления, проверка пересечений и terrain suitability, размещение через несколько чанков и разные степени разрушения.

Большие комплексы состоят из связанных построек: замок с поселением; крепость с башнями/стенами; древний город с храмами/кварталами; подземная крепость с катакомбами; крупное поселение с дорожной сетью. Уникальные регионы должны иметь узнаваемые природные особенности, архитектуру и тематику; могут объединять собственные биомы, погоду, природные объекты, редкие структуры и подземные комплексы.

Мир вознаграждает исследование цепочками открытий. Пример: заброшенная башня → сведения о древнем поселении → вход в подземный комплекс → древний храм → редкая область. Это направление дизайна, не обязательный сценарий каждого комплекса. Количество уникальных объектов на территории, точная частота, число вариантов и дополнительные климатические границы не фиксированы численно.

## 7. Каталогизация и порядок реализации

Предлагается единый паспорт биома: ID, название, постоянный/редкий, редкость/условия, температура/влажность, погодные явления, сезоны, рельеф, растения, водоёмы, экосистема/живые существа и допустимые структуры. Паспорт структуры: ID, название, категория, размер, частота, биомы, terrain requirements, варианты, степень разрушения, связанные комплексы, испытания/механизмы/награды. Это организационная рекомендация, а не новый функциональный минимум.

Согласованный порядок: (1) техническая интеграция и тестовые биомы/структуры, чанки/вода/BlockEntity/save/recovery; (2) климат, погода, температура и сезонные изменения; (3) ≥30 постоянных + ≥30 редких биомов; (4) ≥150 структур с вариантами/комплексами; (5) крупный подземный мир/данжи; (6) регионы, дороги, связанные комплексы/открытия; (7) полная проверка разнообразия, частот, совместимости, производительности и стабильности на больших расстояниях. Этот порядок содержательного наполнения не заменяет формальные десять стадий из Roadmap.

Свобода разработчика: точное распределение постоянных биомов, соседства/переходы, число вариантов, дополнительные климатические особенности, конкретная сезонная растительность, уникальные ресурсы, секретные комнаты, награды, подземные водные зоны, точные частоты крупных/уникальных структур и их количество на территории. Выбор не должен сокращать обязательные сезоны, воду, экосистемы или количественные минимумы.

## 8. Интеграционный и транзакционный контракт

1. Именно Terra должна управлять генерацией новых чанков выбранного мира через adapter с нужным мигрированным ConfigPack. Загрузка Terra core/addons, регистрация имени генератора, успешная YAML-проверка или запуск PNX отдельно этого не доказывают. Проверяются metadata/load order, фактический attach и startup logs, содержимое итогового JAR/pack и выбор мира. Standalone Terra-common JAR не устанавливается как обычный plugin вместо shaded adapter.
2. Все API-вызовы проверять по точным pinned исходникам; не подменять standalone Core старым PNX 3.0.6. Необработанные блоки/properties/aliases, отсутствующие callbacks и несовместимые пакеты не маскировать fallback-ом. Формирование default state, применение properties и serialization проверять на реальном PNX, включая dynamic expressions; static subset compatibility недостаточно.
3. Root placement — транзакция с read-your-writes и полным canonical block state (ID, properties, layer), а не только строкой ID. Nested scope — savepoint, успешные intents объединяются с root; abort отбрасывает локальное состояние. Ошибка создания scope, commit или частичного nested merge очищает guards/tickets/intents; необратимый частичный commit не допускается.
4. Placement identity стабильна между повторами: world/feature/structure, origin/anchor и неотрицательный per-anchor ordinal. U+001F в строковых identity-полях запрещён; сериализация недвусмысленна. Не менять валидные stable IDs/digests при миграции. Nested calls не получают вторую независимую durable authority.
5. Порядок конфликтов должен быть детерминированным: текущий контракт — lowest stable placement key wins между placements, last-write-wins внутри placement. Исторические priority/ALLOW/EXCLUSIVE/REPLACEABLE_ONLY не подразумеваются действующими. Для добавления replaceable policy нужны явные metadata и неизменяемый pre-placement terrain snapshot; чтение уже изменённого target не обеспечивает независимость от порядка.
6. Блоки/BlockEntity/physics/entities одной placement учитываются при канонической проекции и digest. Duplicate BE positions и entity UUID внутри placement, несовместимые повторные identities и конфликтующее UUID ownership отклоняются до публикации.
7. Compute не должен мутировать world/chunk/entity/player async вне подтверждённого контракта. Учитывать и shared main-loop, и dedicated Level threads. Finalization/physics/lifecycle выполняются на владельце Level; main-loop thread check сам по себе не доказывает межуровневую синхронизацию.

## 9. Межчанковые зависимости, bounds и финализация

Каждый разрешённый root должен иметь доказанный статический либо явно **конечный runtime-bounded** профиль: read/write envelopes по X/Y/Z, halo для schematic reads, rotations, nested calls/depth, operation/intent/entity budgets. Outward rounding не должно уменьшать envelope. Неизвестные/unprofiled IDs получают deny-all с нулевыми бюджетами и отклоняются до транзакции. Finite runtime fallback не называется статическим доказательством. BoundsCatalogValidator должен проверять активный inventory на startup, guard — все требуемые read/write/delegate boundaries.

После изменения pack заново получить inventory всех roots/scripts/YAML/inheritance/meta/nested targets; profile IDs совпадают с активными roots без дублей, unmatched и unresolved references. Старые floors 228 или каталоги 222/231/235 — snapshots/gates, а не вечное количество. Авторские fantasy scripts требуют нулевых unresolved dynamic identifiers; inherited известные dynamic properties проверяются отдельно на runtime и не превращаются в «static PASS». Analyzer должен различать код и quoted literals/escapes, fail closed на неизвестных reassignment/loops/coordinates и не принимать слабый source-pattern gate за семантическое доказательство.

Scheduler должен детерминированно получить все source anchors, способные писать в target, дедуплицировать shared dependency leases, завершать barrier только после durable completion источников и не запечатывать target раньше. Проверять fan-out до аллокации и overflow при обходе; текущие defensive ceilings: **8192 expected anchors** и **256 target chunks на placement**. Режим отказа/отмены/requester rejection/close не должен терять reevaluation, очередь, lease или оставлять незавершённый future. Async ожидание dependency не должно занимать всю compute capacity.

Приёмка полноты dependencies сопоставляет все admitted catalog profiles с вычислением scheduler reach. Исправлено: `OrigenBoundsCatalog.maxHorizontalReach()` учитывает все конечные catalog profiles, включая `RUNTIME_BOUNDED_FALLBACK`; общий sentinel отсутствует в catalog и отвергается `PNXServerWorld.beginPlacement()` до транзакции. Контракт проверяет равенство reach к максимуму по admitted profiles и геометрию 256-block envelope (1,089 source anchors). Статический performance audit pinned catalog (235 профилей: 122 static, 113 runtime-bounded) показал 46-block maximum у static subset и 49 anchors против 1,089 при полном admitted envelope для одного target (22.22×); это сравнение геометрических кандидатов, не замер времени/памяти. Scheduler глобально дедуплицирует повторные requester submissions для пересекающихся targets через `requestedAnchors` и активные sessions, но сама регистрация всё ещё может запросить до 1,089 unique source anchors и создаёт отдельный barrier fan-out на target. Runtime queue, heap и финализация пока не измерены. Точный source-anchor selection потребует proof-маршрута biome → inherited feature roots → nested bounds с полным покрытием origin positions. Runtime sampling зависимостей и проверка на реальном мире остаются отдельными gates.

Не force-load соседние чанки из workers и не ждать синхронно их генерации. Read-only locator scans и staged writes имеют разные контракты: отсутствие terrain не даёт права угадывать полный state или открывать обход guard. Консервативный sentinel не подтверждает пригодность площадки; runtime должен доказать отсутствие пограничных дыр/исчезнувших features. Размеры мира включают допустимый maximum Y; floor для отрицательных координат и rotations/border transitions проверяются явно.

Target finalization — single-flight, retry-safe: подготовленное состояние удерживается при persistence failure. Сначала завершены все зависимости, затем детерминированно применены blocks/intents и подготовлены BE/entities, затем durable chunk save, затем разрешённые activation/physics/ack этапы; WAL `ChunkApplied` связан с правильным projection digest. Crash между chunk save и WAL acknowledgement должен replay-иться без потери, дубликатов или повторной публикации. Доказать фактическую LevelDB durability и consistency с WAL, а не только completion future.

## 10. BlockEntity, NBT, контейнеры, лут, сущности и физика

BE передаются как ограниченные, валидируемые staged NBT intents. Сохранять тип, абсолютные координаты, canonical nested payload и inventory/loot semantics; проверить Sponge и inline NBT, signs, spawners (включая `Delay`), непустые контейнеры и Mob Room. Корректная loader conversion сама по себе не доказывает размещение и save/reload. Ошибка factory или rollback закрывает только staged объекты текущей операции, включая частично зарегистрированные; существующие BE/entities не удалять.

Entity lifecycle: (1) изолированное создание/валидация без Level ticking/client visibility, (2) stable deterministic UUID и ownership, (3) staging в chunk save set, (4) durable save, (5) activation/Level registration и сетевое publish. Retry/replay/cancel/factory/save failures не создают дублей и не повреждают ранее существующие объекты. Повторная activation не публикует сущность снова. Сохранение после durable save до ack — отдельный crash case.

Pinned Terra spawn API исторически предоставляет type/position без orientation/NBT; default yaw/pitch/empty NBT не равны полному payload capture. Текущий `delegate/PNXServerWorld.spawnEntity` содержит staged capture, требует активную guarded transaction, durable journal и canonical entity identifier; без них fail closed. Recovery содержит более широкое старое утверждение «capture всё ещё fail-closed». Это **зафиксированное расхождение описания и исходника**, а не доказательство runtime; entity-bearing structures не считаются сертифицированными до полного end-to-end результата.

Physics intents группируются и исполняются детерминированно через проверенный Level executor; loaded target/neighbors проверяются без force-load. Отказ callback/executor, unload и retry имеют явную безопасную семантику. Проверить физику, освещение и heightmap после structures и светящихся блоков.

Двухслойный Bedrock state сохраняет независимые layer 0 и layer 1, source/flowing water, waterlogging, kelp/seagrass и другие water plants; stale layer-one water очищается только по обоснованной policy, независимый второй слой не теряется. Нельзя угадывать fluid state незагруженного target. Требуются border/unloaded-neighbor и save/reload round-trips; корректные block IDs без этих сценариев не закрывают воду.

## 11. WAL, checkpoint, recovery и durable authority

WAL/checkpoint — единственная durable authority для placement/lifecycle facts. Shards — проверяемые derived indexes, перестраиваемые только при достаточной authoritative истории. Не создавать параллельный независимый placement journal. Durable append force выполняется до успешной публикации. Неопределённый rollback append либо сбой derived/history publication после WAL force poison-ит journal; после этого запрещены read/write/checkpoint/compaction до безопасного reopen/recovery.

Обязательный recovery contract Stage37:

- Различать доказанно физически неполный final write и полностью записанный, но повреждённый frame. Только matching partial magic/header либо sane header с заявленным frame за EOF допускает torn-tail recovery.
- Полный bad CRC (payload или checksum), bad/invalid complete magic/header/length, malformed/unsupported event version, sequence gap, некорректный UTF-8 и неизвестные complete trailing bytes — fail closed без изменения исходного WAL даже в конце файла. Положение у EOF не доказывает interrupted write.
- До truncate сохранить точные torn bytes отдельным collision-safe `CREATE_NEW` evidence, force файла и каталога; отказ reserve/copy/force запрещает truncate. Не перезаписывать предыдущее evidence.
- Ограничить candidate work при поиске valid frame после corruption, не сканировать adversarial magic без бюджета и не выделять максимальный payload на каждый кандидат; превышение бюджета — консервативный fail closed.
- Строго проверять counts/lengths/order/checksums/schema и лимиты до дорогой аллокации; поддерживать WAL v1–v4. Закрытие идемпотентно, append после close запрещён, process lock и его ownership сохранены.

PXCP checkpoint version/schema и SHA-256 защищают полное логическое содержимое; корректная checksum не разрешает extra payload/trailing bytes. Snapshot без compaction не обрезает WAL. Compaction сначала формирует canonical deduplicated history с полным lastSequence watermark, затем atomic checkpoint publication → matching marker → WAL truncate/force → marker deletion/directory force. Только после подтверждённой публикации заменяется текущее состояние. Sequence gaps после dedup допустимы; перенумерация запрещена, новый event начинается с watermark+1. Restart до marker пропускает уже checkpoint-covered prefix, после marker завершает только подтверждённую ротацию. Проверить каждое crash window.

Нельзя вытеснять committed placement/anchor/applied-digest/UUID ownership по TTL/LRU ради квоты; compaction удаляет повторную историю, сохраняя logical identities. Retirement/archive допускается только по отдельно доказанному транзакционному правилу, сохраняющему replay/idempotency и защиту UUID. Disk/full/quota/permission/schema/checksum/atomic-move failures дают actionable diagnostic и останавливают affected generation fail closed.

## 12. Дисковые индексы, streaming и миграция

Целевой Stage51 контракт, частично реализованный поздними подстадиями, требует:

1. Дисковые lookup families для placement ID → canonical record/reference; target chunk → sorted unique stable IDs; world+anchor → started/completed и sequences; world+target → applied digest/sequence; entity UUID → placement owner. Partition keys versioned и недвусмысленные (length-prefixed/canonical), signed coordinates сохраняются. Не сканировать все target shards для UUID/placement lookup.
2. Validate records/quotas/ownership/fan-out до WAL force; derived updates идентифицируют точный WAL prefix/generation. Temporary/checksummed files публикуются atomic same-directory replacement и directory force. Cross-shard failure не выдаётся за partial logical placement commit; reopen восстанавливает полный placement из authority.
3. При restart проверять manifest/schema/generation/watermark; stale/missing derived state перестраивать, impossible future watermark/conflicting generation/malformed metadata отклонять. Не truncate WAL по одному имени/наличию shard. Действующая rebuild-on-open реализация и проектный manifest protocol — разные уровни, полное соответствие target design ещё требует доказательства.
4. Обычные open/replay/checkpoint/compaction не материализуют всю историю или все shards в heap. Streaming bounded-buffer encoder/decoder/external sort/merge сохраняют watermark и deterministic output; crash-safe multi-file/page/section checkpoint generation публикует checksummed manifest последним перед продвижением WAL boundary. Текущий single-file streaming PXCP не следует называть уже реализованным paged manifest.
5. Bounded cache по числу shards и decoded bytes; eviction удаляет только clean memory copies после publication, не дисковые/authoritative records. Concurrent loads coalesced/serialized; updates не теряют newer sequence. Cache miss/read error не вызывает force-load игрового чанка.
6. Migration существующего checkpoint/WAL v1–v4 restartable/idempotent, streaming; исходная authority не меняется до проверки новой generation. Без manifest — controlled bootstrap до разрешения writes. Не переключать production по одному наличию файлов; прежняя bounded модель остаётся до подтверждения замены.
7. Явные пределы shard bytes/count, fan-out, cache, rebuild work/time, disk quota и reserve; диагностировать cache hits/misses, resident bytes/shards, load/rebuild latency, watermark lag, disk bytes/headroom. Histories больше heap должны проходить open/replay/checkpoint/compaction/rebuild с измеренным ограниченным resident peak.

Compatibility APIs `events()`, `checkpointSnapshot()`, `JournalCheckpoint.read()`, большие `incompleteAnchors()`/`placementsFor()` могут материализовать списки; они не должны попадать в production hot path как неограниченная операция. Не выдавать перенос maps на диск за бесконечную ёмкость или доказанную bounded Java object memory.

## 13. Ресурсные квоты и учёт отказов

### 13.1. Жёсткие логические пределы

Историческая bounded-memory policy R16 требовала fail-closed ceilings до доказанной эквивалентной замены. В текущем коде размещения уже перенесены в disk-backed shards: прежние 25 000 placements и 64 MiB aggregate placement payload **не являются действующими source checks**. Они сохранены ниже как историческая safety baseline; приёмка замены должна доказать bounded heap/disk и отсутствие потери identities. Наличие дискового индекса само по себе не закрывает эту приёмку. Остальные перечисленные source guards относятся к одному journal/операции, не обещают бесконечного хранения и не являются performance target.

| Ресурс | Предел/контракт |
|---|---|
| Placements — историческая R16 baseline | 25 000 и aggregate encoded payload 64 MiB относились к прежней resident-map модели. Текущий `ensurePlacementCapacity()` этих двух проверок не содержит: сохранены guards UUID owners/target links, а placement retention ограничивается disk-shard quota, в том числе 320 MiB root. Эквивалентность safety baseline требует отдельного capacity/recovery доказательства |
| Anchors | До 100 000 started и до 100 000 completed |
| Applied chunks / UUID owners | По 100 000 |
| Target links | 250 000; одна placement ≤256 target chunks |
| Retained events | 450 000; compaction прежде отказа, если помогает только dedup history |
| World key | ≤256 UTF-8 bytes; строгий UTF-8; aggregate anchor/applied identity bytes ≤32 MiB |
| WAL frame | Payload bounded 64 MiB |
| Shards | 4096 partitions; ≤4096 entries и ≤80 MiB shard; текущий root ≤320 MiB |
| Scratch spool | Source guards 5 000 000 events, 16 GiB spool, 64 MiB event; это не разрешение занять 16 GiB на сервере 25 ГБ |
| External sort | ≤16 384 records и ≤64 MiB estimated encoded bytes на run, merge fan-in 2; ограничивать одновременно records и bytes |
| Checkpoint | Source guards 5 000 000 events и encoded payload 256 MiB; считать обе temporaries и старый destination |

Если authoritative state заполнен, compaction не разрешает его забыть: append/recovery отклоняется до частичной публикации. Per-journal counts/encoded bytes не ограничивают суммарный процесс и object graph автоматически.

### 13.2. Общий дисковый admission

По физическому FileStore, включая aliases и все миры/измерения, считать WAL, checkpoint, все index families, torn evidence, abandoned temporaries и recovery artifacts. Учитывать и **закрытые** журналы. Не считать список только открытых WAL полным глобальным inventory. Неизвестная physical identity/quota/path ownership/reconciliation → fail closed.

Проектная baseline policy: `C` — фактическая доступная серверу capacity/quota, `F` — usable free, `Jc` — все уже committed journal-owned bytes; `R=max(2 GiB,20%×C)` — non-journal reserve; `S=1.5 GiB` — один maintenance/publication envelope. Исправленная total quota:

```text
Jmax = min(20% × C, max(0, F + Jc − R − S))
projectedCommitted = Jc + activeCommittedReservations + requestedCommittedBytes
admit only if projectedCommitted <= Jmax
```

Старое `F−R−S` без `Jc` было incremental/free-space выражением, не стабильной total quota. Отдельно проверить physical free space для active transient/maintenance reservations и текущей записи, не расходуя `R`. `S` не committed класс и не должен учитываться дважды. При номинальных 25 GB 20% ceiling ≤5 GB (в старом профиле 15 GB было ≤3 GB); это верхняя policy оценка, фактический admission может быть ниже и GB/GiB требуют согласованных единиц.

`R` и `S` — независимые части baseline, их нельзя снижать ради прохождения тестов или особенностей Cloud. Целевую фактическую FileStore quota и свободное место нужно измерить на Pterodactyl mount: при capacity 15,000,000,000 bytes `R=3,000,000,000 bytes`, плюс `S=1,610,612,736 bytes` (≈4.61 GB суммарной защищённой области); при 15 GiB это 4.5 GiB. Это не означает, что сервер гарантированно имеет столько свободного пространства: admission также учитывает уже занятый объём и journals.

Maintenance `S` должен быть временным process-wide lease и освобождаться на каждом пути close/failure. Не удерживать весь `S` после повреждённого WAL: неопределённые файлы резервируются отдельно, scoped к конкретному path и сохраняются до подтверждённого удаления или reconciliation. Startup cleanup может снять такой charge только под recovery lock после verified deletion; authoritative WAL/checkpoint leases — после успешной recovery и inventory reconciliation. Checkpoint publication предварительно резервирует exact encoded final growth и пик одновременно существующих payload/final temporary files; максимальный форматный предел 256 MiB не является размером каждого checkpoint.

До начала операции резервируется полный peak: старый+новый shard/encoded copy; old WAL/checkpoint+две checkpoint temporaries; compaction identity/sequence runs, dedup/output/history spool и publication. Изначально максимум одна крупная recovery/compaction/rebuild и одна heavy shard operation process-wide; вторая ждёт либо отклоняется до scratch allocation. 320 MiB root sub-limit не заменяет Jmax. Проектные бюджеты и расчётные peaks требуют проверки на target filesystem, не считаются автоматически измеренными.

Cleanup пытается обработать все принадлежащие операции пути, агрегируя ошибки/suppressed exceptions; освобождать charge только после проверенного удаления или atomic transfer в counted committed class. Неудалённые files остаются charged cleanup debt до startup reconciliation/verified removal. Не удалять чужие/неподтверждённые paths; stale owned atomic-index temp cleanup не превращать в общий delete unknown files.

Torn evidence — retained authoritative bytes, с диагностикой count/bytes/oldest age; не auto-prune. Удаление возможно после проверенной внешней архивной копии и явного согласия оператора. Если evidence не помещается, recovery не truncates исходный WAL.

### 13.3. Heap admission и доступность

Читать JVM max/current heap и cgroup v2 `memory.max/memory.current` либо v1 `memory.limit_in_bytes/memory.usage_in_bytes`. Missing/partial/malformed интерфейс — fail closed; explicitly unlimited cgroup не отменяет JVM heap limit. Non-journal floor включает PNX/Terra/plugins live-set, native/direct/stacks/page cache/GC headroom. Source provisional default `max(256 MiB,maxHeap/3)`, configurable `pnxterra.journal.heap.nonJournalFloorBytes`, требует калибровки.

Weighted reservation получается **до** allocate/decode/serialize: учитывать encoded bytes, intent counts, object/array graph expansion, decoded maps и одновременные copies. Source starting envelopes: maintenance/recovery 1060 MiB; heavy shard 320 MiB; placement serialization/preflight/WAL `3×64 MiB+64 KiB`; spool serialization `3×exact counted encoded size+64 KiB`, перед counting bounded estimate guard 2 MiB. Это консервативные source envelopes, не измеренные target-JDK object sizes. Stream/count encode должен быть ограничен и до конечного byte-array copy.

`pnxterra.journal.heap.testOnlyAllowHeapOnly=true` допускается только отдельному test harness JVM без cgroup, **никогда server args**. При нехватке reservation — defer/fail до guarded allocation; unweighted fallback запрещён. Для пустого WAL без checkpoint/marker требуется обоснованно отделить дешёвую initialization от full replay reservation, сохранив lock/disk checks и полный recovery admission при наличии данных: state125 показал блокирование до terrain, а не OOM. В текущем source `acquireEmptyOpen()` уже резервирует 16 MiB после получения process lock и повторно проверяет отсутствие recovery inputs после ожидания admission; успешный runtime повтор после этой правки не подтверждён. Нельзя ради progress отключать durability или ресурсный gate.

## 14. Производительность, диагностика и воспроизводимость

Измерять на указанном Nexuz-профиле и двух игроках, отдельно обычную игру и исследование/новые чанки: TPS, tick p50/p95/p99 и stalls, queue/dependency latency, generation throughput/targets, heap/GC, RSS/cgroup/native/direct/page cache, disk/WAL/index/spool growth, fsync/recovery/compaction latency и quota headroom. При `levelThread=false` tick budget общий для миров; при `true` Level ticks раздельны. Базовые 20 TPS/50 ms не hardcoded constant: учитывать `Server#getNanosPerTick()` и autoTickRate. Нельзя смешивать режимы в одном performance выводе.

Для runtime smoke неизменный минимум — **пять разных durably saved cross-chunk targets за 420 секунд**, подтверждённые LevelDB save и WAL acknowledgement. Затем fresh JVM reload/replay того же сохранённого мира без повторов. Новый запуск использует новый unique output/world; старые failure worlds/logs неизменны. Диагностика должна различать source-anchor completion, prepared target, durable target, особенности FIFO/runner phase, signal sender, normal stop/timeout/OOM и shutdown errors. Не повышать timeout и не уменьшать target count для формального PASS.

Проверить два игрока, минимум **60 минут под нагрузкой** и **6–24 часа soak**, большие расстояния и несколько регионов/seeds; failure/cancel/retry и restart/crash matrix. Эти длительности — требования, не уже выполненные тесты. Не выдумывать отсутствующие численные performance tolerances: окончательные допустимые tick/latency значения требуют согласованного целевого профиля и измерений.

Каждый результат сохраняет source commit/patch chain, toolchain/JDK/Gradle, exact artifact SHA-256, ConfigPack/manifest/inventory, seed/world/options, ограничения CPU/memory/disk, commands/exit status, dates, logs/reports и preserved world. Сохранять неуспешные/invalid запуски отдельно. `WalAudit`/`WalScale` — диагностика open time/retained heap/idempotent append, а не доказательство production scale; измерять actual integrated source с размером файла, event count, heap и elapsed time. BDS parity доказывается отдельно воспроизводимым black-box сравнением одинаковых условий, не переносом Java Edition чисел или наличием BDS schema.

## 15. Полные критерии готовности

Генератор принимается только при выполнении **всех** следующих gates с точными provenance и сохранёнными доказательствами.

| Gate | Требуемое подтверждение |
|---|---|
| Source/API | Аудит активных source/tests/patches/scripts/config/workflows, реальные pinned API signatures; последовательное clean apply и cmp overlay без скрытых omissions |
| Build/package | Воспроизводимая сборка целевых Core/Terra/Adapter; рабочие JAR/ConfigPack, согласованный toolchain, manifest и SHA-256 именно протестированного commit; compilation и tests отдельны |
| Static/contracts | Syntax/input checks, полный inventory/bounds/block-state/Sponge audit, meaningful contract/regression suites; ни строковые gates, ни stubs не подменяют upstream build/runtime |
| Runtime attachment | Реальный запуск PNX с Terra выбранным генератором нового мира, загруженным exact pack; наблюдаемая terrain/feature generation |
| R16 content | ≥60 (≥30 постоянных+≥30 редких) биомов, ≥150 самостоятельных структур; 4 сезона/локальная погода/экосистемы; все природные/архитектурные/подземные/водные категории, регионы и открытия реально достижимы и разнообразны |
| Placement | Все enabled root families появляются на representative seeds; bounds/rotation/collision/terrain suitability/rare distribution, border/interior/negative/max-Y cases; no partial writes или premature sealing |
| Data | Full states и оба слоя, BE/NBT/sign/spawner/container/nonempty loot/entity UUID сохраняются; корректны rollback/factory/save/cancel/replay/activation/client publication |
| Durability | LevelDB + WAL согласованы при save/restart, torn tail/complete corruption, checkpoint/compaction/shard failure; fresh-process idempotency, no lost committed facts, no duplicates |
| Capacity/faults | Count/byte/fan-out limits, every owned-temp publication/force/rename/delete boundary, ENOSPC/permission/quota/cgroup отказ, multi-world physical budget и bounded heap/rebuild с histories больше heap |
| Performance/stability | CPU300%/6144МБ/25ГБ, два игрока, play/exploration metrics, 5 targets/420s, 60min load, 6–24h soak, стабильный save/recovery и actionable backpressure; измерить стоимость dependency fan-out ±256, repeated enqueue, peak queue, barrier memory и target-finalization latency |
| Human Bedrock | Человек проверил appearance/interaction, terrain/biome/structures/BE/loot/entities/water/physics/lighting, chunk edges, save/reload и отсутствие corruption; headless server не заменяет client gameplay |

Полный test/fault план находится в [GENERATOR_VALIDATION.md](GENERATOR_VALIDATION.md); actual successes/failures — в [GENERATOR_TEST_EVIDENCE.md](GENERATOR_TEST_EVIDENCE.md). Исторические R15 правила «75% перед сборкой», первая compile/package `-x test` и старые branch restrictions отражают прошлые задачи; они не отменяют текущий отдельный build/test/runtime gates и не разрешают менять ветку вне текущего задания. No-tests Gradle packaging может закрыть только compilation/package.

На исходном срезе документации state123 остаётся полноценным **FAIL 0/5 за 420s**; state124 — ранний exit143 до feature/durable completion, причина сигнала не установлена; более поздний state125 — constrained **FAIL до первого terrain** при empty-WAL memory reservation (не OOM). Ни один не закрывает runtime readiness. Component/static PASS сохраняют собственный scope. Предстоят устранение воспроизводимых blockers, fresh-process recovery, полный контент, целевые ресурсные/долгие и человеческие Bedrock проверки.

## 16. Происхождение и контроль полноты

Консолидация опирается на Git snapshot **`89ccc25272d96ada24a50cfc2eabb16c25f27ea1`**. Полные исходные тексты доступны по точному commit и пути; это исторические первоисточники, не ссылки на требуемые текущие файлы:

- [R16 world requirements, все 14 разделов и 60 ответов](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/docs/R16_WORLD_GENERATION_REQUIREMENTS.md).
- [Stage37 WAL review, исходный дефект/обязательная коррекция и R15 follow-up](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/docs/STAGE37-WAL-REVIEW.md).
- [R15 dossier](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_R15.txt) и [R16 dossier, включая дополнения 1–18](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_R16.txt).
- [Master dossier](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PROJECT_DOSSIER_MASTER.md), [storage policy §§40–40.8](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md) и [Stage51 target design](https://github.com/fjdjkd619-source/PNXRTP/blob/89ccc25272d96ada24a50cfc2eabb16c25f27ea1/PNX-Terra-stages1-36-unified-candidate/validation/STAGE51-DISK-BACKED-INDEX-DESIGN.md).
- Сохранённые AGENTS/Recovery/Ledger/Roadmap уточняют ресурсы, toolchain, состояние и последовательность дальнейшей работы; их исторические статусы не превращаются в normative сокращение R16.

| Исходная группа R16 | Где сохранена |
|---|---|
| 1. Концепция/региональная модель | §§1, 3, 6.3 |
| 2. Биомы/индивидуальность/сезоны | §§3–4 |
| 3. Погода/температура | §4.3 |
| 4. Горы/долины/вода/фантастическая природа | §5 |
| 5. Деревья/растения/экосистемы | §§4.1, 5 |
| 6. Все категории архитектуры | §6.1 |
| 7. Подземные системы/данжи/испытания | §6.2 |
| 8. Редкость/совместимость/комплексы/размещение | §6.3 |
| 9. Уникальные регионы/открытия | §§3, 6.3 |
| 10. Terra+PNX, сохранение и техническая надёжность | §§8–15 |
| 11. Паспорта каталогов | §7 |
| 12. Приоритеты реализации | §7 |
| 13. Жёсткие решения/свобода | §§3–7 |
| 14. Минимумы/исследовательское качество | §§1, 3, 15 |

Исторические числа inventory и результаты тестов, исправления AI/торговли/естественного спавна Core, BDS research и отдельный PNXRTP random-teleport plugin не добавляют новых функциональных минимумов генератора; их уникальная история относится к PROJECT_MASTER/TECHNICAL_HISTORY/TEST_EVIDENCE. Нерешённые расхождения source↔recovery по entity capture и design↔implementation по Stage51 сохранены в §§10, 12; старые 64 GiB/100 GB, Java21-only runtime и blanket «runtime не запускался» не подменяют актуальные ограничения/проверки.
