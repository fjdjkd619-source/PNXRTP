# Сравнение ИИ мобов и торговли: PowerNukkitX R16 ↔ Bedrock Dedicated Server 1.26.66.1

**Дата анализа:** 01.12.2026  
**Ветка:** R16  
**База PNX:** \`c57499365737654eca32df008751ef6bca5af142\`  
**BDS:** \`1.26.66.1\`  
**Статус:** статическое сравнение исходников PNX с извлечёнными pack/schema-данными BDS; бинарный аудит Ghidra и полная runtime-валидация выполняются отдельно.

## 1. Краткий вывод

PNX и BDS используют разные модели исполнения ИИ:

- PNX реализует ИИ в Java-коде: \`EntityIntelligent → BehaviorGroup → Sensors/Memory/Behaviors → Executors/Controllers/RouteFinding\`.
- BDS поставляет определения сущностей, поведения, навигации, памяти и торговли в behavior-pack JSON, а фактическое исполнение находится в нативном коде.
- В BDS 1.26.66.1 найдены отдельные определения legacy-жителя \`minecraft:villager\` и \`minecraft:villager_v2\`. У второй реализации присутствуют отдельные компоненты интереса к торговле, взаимодействия с игроком, работы, расписания, таблицы экономики и пополнения запасов.
- В PNX обнаружены конкретные дефекты восстановления профессии и рецептов, сериализации торгового опыта/уровней и построения двухкомпонентного рецепта.
- Сопоставление JSON-компонентов с Java-классами не означает, что PNX должен буквально копировать названия и порядок BDS. Нужна эквивалентность наблюдаемого поведения и корректный Bedrock-протокол.

## 2. Доказательная база BDS

Автоматизированная обработка точного архива BDS 1.26.66.1 завершилась успешно:

| Метрика | Результат |
|---|---:|
| Архивы behavior-pack containers | 651 |
| Извлечённые записи | 9 214 |
| Ошибки извлечения архивов | 0 |
| Пустые заглушки | 1 655 |
| MCB-документы | 312 |
| Обычные JSON до разбора | 7 625 |
| JSON после разбора | 7 625 |
| Entity definitions во всех версиях слоёв | 1 451 |
| Effective entity definitions после overlay | 267 |
| Различные ключи AI/navigation/trade | 148 |
| Effective trade documents | 33 |
| Tier containers | 121 |
| Trade groups/offers (агрегат) | 556 |
| Effective spawn-rule documents | 66 |
| POI documents | 20 |
| JSON-схемы, сгенерированные самим BDS | 2 155 |
| MCB восстановлено в JSON | 312 из 312 |

Схемы содержали один конфликтующий повторный \`$id\`; дедупликатор оставил один вариант по приоритету серверной схемы. JSON-валидность всех 2 155 исходных схем прошла проверку.

**Ограничение:** effective overlay — статическое приближение по относительным путям и максимальному номеру vanilla-слоя. Это не заменяет проверку фактического порядка загрузки pack stack в BDS runtime.

## 3. Жители BDS: различия реализаций

### minecraft:villager

Выбранный слой: \`vanilla_1.21.0\`.

Обнаруженные компоненты, важные для поведения и торговли:
- \`minecraft:behavior.look_at_trading_player\`
- \`minecraft:behavior.trade_with_player\`
- \`minecraft:trade_table\`
- \`minecraft:navigation.walk\`
- перемещение внутрь/наружу, открытие дверей, паника, сбор предметов, фермерство и размножение.

Структура выбранного определения: 31 component, 20 component groups, 14 events.

### minecraft:villager_v2

Выбранный слой: \`vanilla_1.26.20\`.

Обнаруженные компоненты:
- \`minecraft:behavior.trade_interest\`
- \`minecraft:behavior.look_at_trading_player\`
- \`minecraft:behavior.trade_with_player\`
- \`minecraft:economy_trade_table\`
- \`minecraft:trade_resupply\`
- \`minecraft:behavior.work\`
- \`minecraft:behavior.work_composter\`
- \`minecraft:behavior.sleep\`
- \`minecraft:behavior.move_indoors\` / \`move_outdoors\`
- \`minecraft:navigation.walk\`.

Структура выбранного определения: 39 component, 54 component groups, 38 events.

### minecraft:wandering_trader

Выбранный слой: \`vanilla_1.21.0\`.

Содержит \`economy_trade_table\`, \`trade_interest\`, \`trade_with_player\`, \`look_at_trading_player\` и ограничения движения относительно дома.

### Интерпретация

В BDS разделены по крайней мере два пути торговых данных:
1. legacy \`trade_table\`;
2. economy \`economy_trade_table\` с отдельным поведением обновления запасов.

Следовательно, PNX-реализация должна учитывать вариант сущности и торговую модель, а не предполагать одну общую таблицу рецептов для всех торговцев.

## 4. Сопоставление PNX и BDS

| Область | PowerNukkitX | BDS 1.26.66.1 | Что проверять в PNX |
|---|---|---|---|
| Планирование ИИ | Java \`BehaviorGroup\`, evaluators/executors | Нативный runtime + pack behavior definitions | Приоритеты, отмена, конкуренция задач, частота обновления |
| Сенсоры и память | PNX Sensors / MemoryStorage | BDS behavior/memory компоненты | Не устаревают ли цели и контекст |
| Навигация | \`RouteFindingManager\`, pathfinding tasks | Различные \`minecraft:navigation.*\` и native runtime | Неудачные пути, отмена устаревших задач, стоимость поиска |
| Торговый интерес | PNX interaction + villager AI | \`trade_interest\`, \`look_at_trading_player\` | Состояние интереса и открытие торгового окна |
| Торговое взаимодействие | \`onInteract\`, TradeInventory | \`trade_with_player\` | Полный сетевой handshake и корректный список рецептов |
| Таблицы торговли | Runtime TradeRecipe registry | \`trade_table\` / \`economy_trade_table\` | Разделение legacy/economy модели и стабильность ID |
| Обновление запасов | PNX trade tier/exp и recipe state | \`trade_resupply\` | Сохранение/восстановление restock и использований |
| Работа и POI | Java behavior и block/entity logic | Work behaviors, 20 найденных POI JSON-документов | Поиск рабочего места, привязка, расписание |
| Спавн | PNX SpawnRule/Chunk/Level | 66 effective spawn-rule documents + native runtime | Категории, density limits, группа, причины отказа |

## 5. Конкретные дефекты PNX, требующие исправления/проверки

Исходный закреплённый PNX commit содержит следующие проблемы:

1. \`canTrade\` рассчитывается до восстановления профессии из NBT.
2. Загрузка профессии через \`setProfession(..., false)\` пропускает \`applyProfession()\`, где восстанавливается регистрация рецептов.
3. Runtime recipe IDs не являются устойчивым состоянием сохранения; их нужно пересоздавать из профессии/состояния жителя.
4. \`getRecipes()\` сканирует глобальную карту stream/filter вместо адресного поиска.
5. \`setTradeExp()\` передаёт Actor Data фиксированное значение 10 и сохраняет в NBT не то поле.
6. \`setMaxTradeTier()\` использует неверное фиксированное значение/поле NBT.
7. Nitwit (profession 14) требует отдельной безопасной обработки.
8. \`TradeRecipeBuildUtils.of(buyA,buyB,output)\` дважды записывает \`buyCountA\`, не записывая \`buyCountB\`.

Торговый путь PNX для runtime-диагностики:

\`InventoryTransactionHandler → EntityVillagerV2.onInteract() → TradeInventory → UpdateTradePacket → CraftRecipeActionProcessor\`

Тестировать отдельно:
- получение interaction packet;
- проверку \`canTrade\`;
- открытие окна;
- отправку \`UpdateTradePacket\`;
- наличие recipe net IDs;
- покупку с одним и двумя входными предметами;
- обновление использований/запасов;
- сохранение, перезапуск и повторную регистрацию предложений.

## 6. Приоритетный план тестов

### A. Житель и торговля
1. Создать жителя каждого поддерживаемого типа.
2. Установить профессию и рабочее место.
3. Открыть торговлю до и после назначения профессии.
4. Проверить рецепты с одним и двумя входами.
5. Проверить использование рецепта, исчерпание и restock.
6. Сохранить мир, перезапустить сервер, открыть торговлю снова.
7. Повторить для Nitwit и жителя без профессии.
8. Проверить сетевой пакет и клиентское отображение независимо от внутренних Java-объектов.

### B. Поведение мобов
1. Проверить конкуренцию поведения: паника, следование, взгляд на игрока, атака/избегание, работа/сон.
2. Зафиксировать частоту сенсоров и evaluators.
3. Проверить поведение при выгрузке/загрузке чанка.
4. Проверить навигацию при изменении мира и отмене задачи.
5. Проверить исключения async AI и логирование.
6. Сравнить MSPT, CPU, allocations и число активных задач на одинаковых сценариях.

### C. Спавн и POI
1. Сравнить распределение популяции по категориям.
2. Зафиксировать попытки/успехи спавна и причины отказа.
3. Проверить локальные density limits и групповой спавн.
4. Проверить привязку жителя к кровати/рабочему месту.
5. Сравнить поведение в одинаковом seed и при одинаковом simulation distance.

## 7. Статус бинарного исследования

Извлечение и структурный анализ behavior packs завершены. Отдельный workflow бинарного аудита BDS выполняет:
- fingerprint и архитектуру исполняемого файла;
- извлечение PE/ELF-метаданных;
- установку Ghidra;
- поиск функций по ссылкам на AI/trade строки;
- изолированный startup/spawn smoke test.

Пока workflow не завершил все этапы, нельзя утверждать, что нативные функции торговли или ИИ уже декомпилированы и подтверждены. Ghidra-псевдокод не является исходным C++ кодом Microsoft.

## 8. Источники и связанные файлы

- PNX dossier: \`AI mobs/ДОСЬЕ_ИИ_МОБОВ.md\`
- BDS binary method: \`AI mobs/BDS_BINARY_ANALYSIS.md\`
- BDS extracted pack report: \`AI mobs/BDS_AI_TRADE_PACK_CONTENT.md\`
- Exact BDS archive: \`reference/BDS/bedrock-server-1.26.66.1.zip\`
- PNX pinned source: https://github.com/PowerNukkitX/PowerNukkitX/tree/c57499365737654eca32df008751ef6bca5af142

**Вывод:** pack/schema-данные BDS теперь разобраны по точной версии. Следующий обязательный рубеж — завершить Ghidra/native audit и затем выполнить воспроизводимые клиент-серверные тесты торговли, поведения и спавна. До этого сравнение является сильной статической базой, но не доказательством runtime-эквивалентности.
