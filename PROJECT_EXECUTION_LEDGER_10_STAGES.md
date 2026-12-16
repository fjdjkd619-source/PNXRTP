# PNXRTP — Master Execution Plan & Micro-Change Ledger

> Единый рабочий журнал проекта. Главный план состоит ровно из 10 последовательных стадий; каждая стадия разделена на 5 мини-стадий. Технические Stage 1–51, патчи, PR и отдельные задачи являются внутренними работами и не заменяют нумерацию этого плана.

## 1. Обязательные правила исполнения

1. Работа ведётся строго последовательно: одновременно активна только одна основная стадия.
2. Запрещено начинать выполнение задач следующей основной стадии до полного закрытия текущей.
3. Каждая мини-стадия получает собственный статус и доказательства.
4. Изменения кода, конфигурации, документации, тестов, CI, сборок и исправления ошибок заносятся в раздел «Журнал микроизменений». Запись делается после каждого логически завершённого микроизменения, до следующей независимой задачи.
5. Для каждой записи указываются дата/время UTC, стадия/мини-стадия, затронутые пути, суть изменения, причина, проверка и её результат, commit SHA (если изменение закоммичено), оставшиеся риски.
6. Нельзя объявлять работу выполненной по намерению, наличию кода или успешной компиляции без требуемой проверки.
7. Статусы доказательств не взаимозаменяемы:
   - `NOT STARTED` — работа не начиналась.
   - `IN PROGRESS` — выполняется.
   - `IMPLEMENTED` — изменение внесено, но проверки могут быть не завершены.
   - `BUILD PASSED` — соответствующая сборка успешно завершилась.
   - `TESTS PASSED` — указанный набор тестов прошёл.
   - `RUNTIME VERIFIED` — поведение проверено на реально запущенном сервере.
   - `CERTIFIED` — все критерии стадии выполнены и подтверждены итоговым отчётом.
8. Основная стадия считается завершённой на 100% только после закрытия всех пяти мини-стадий и проверки всех критериев её приёмки.
9. До отдельного разрешения не запускать настоящий PNX сервер. Статический анализ, компиляция и тестовые harness не выдавать за runtime-проверку.
10. Рабочая ветка: `pnx-terra-standalone-integration`. Не менять ветки `pnx-core-standalone` и `R16`. Перед каждой серией изменений проверять текущий HEAD и целевую ветку.

## 2. Общая таблица состояния

| Основная стадия | Название | Статус |
|---:|---|---|
| 1 | Аудит и стабилизация исходного состояния | IN PROGRESS — mini-stage 1.1 CERTIFIED; 1.2 CERTIFIED; 1.3 CERTIFIED; 1.4 CERTIFIED; 1.5 IN PROGRESS |
| 2 | Совместимость API Core | NOT STARTED — заблокирована до завершения 1 |
| 3 | Стабилизация адаптера | NOT STARTED |
| 4 | Интеграция Terra с жизненным циклом PNX | NOT STARTED |
| 5 | Fantasy ConfigPack и контент генерации | NOT STARTED |
| 6 | Надёжность генерации и сохранения | NOT STARTED |
| 7 | Автоматические тесты и регрессии | NOT STARTED |
| 8 | Полная сборка и поставка | NOT STARTED |
| 9 | Подготовка реального сервера | NOT STARTED |
| 10 | Runtime-испытания и сертификация | NOT STARTED |

**Правило:** пока стадия 1 не получила CERTIFIED, любые работы, которые относятся к стадиям 2–10, не начинаются. Уже существующие в репозитории материалы более поздних направлений сохраняются как унаследованное состояние; их наличие не означает, что соответствующая стадия начата или принята в рамках этого плана.

## 3. Декомпозиция на 50 мини-стадий

### Стадия 1 — Аудит и стабилизация исходного состояния
Цель: получить проверенное, воспроизводимое и безопасное исходное состояние Core/Terra/adapter, устранить первичные блокеры и доказать интеграционную компиляцию.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 1.1 | Инвентаризация исходников, ветки, HEAD, зависимостей, патчей и текущих дефектов | Зафиксированы точные ревизии компонентов, дерево изменений, зависимости, блокеры и воспроизводимый baseline |
| 1.2 | Анализ неограниченного роста WAL in-memory индексов и проектирование безопасной политики хранения | Найдены все растущие структуры; определены bounded policy, checkpoint/compaction/retention, восстановление и пределы памяти; политика обоснована кодом и тестами |
| 1.3 | Стабилизация исходников с учётом WAL-рисков и выявленных дефектов | Исправления внесены; нет известных незакрытых блокирующих дефектов в охваченном объёме; каждое изменение отражено в журнале |
| 1.4 | Регрессионные проверки критичных изменений стадии 1 | Добавлены и пройдены адресные тесты на границы, рост индексов, checkpoint/recovery и соответствующие регрессии |
| 1.5 | Полная интеграционная сборка изменённых PNX Core, Terra и PNX-Terra adapter и итоговый аудит стадии | Сборка всех целевых компонентов прошла на зафиксированных ревизиях; артефакты и контрольные суммы проверены; отчёт содержит доказательства и открытые ограничения |

**Текущий статус мини-стадий:** 1.1 CERTIFIED; 1.2 CERTIFIED; 1.3 CERTIFIED; 1.4 CERTIFIED; 1.5 IN PROGRESS. Mini-stage 1.2 закрыта как source-audit + bounded-policy design; её сертификация не означает, что policy coordinator внедрён, тесты запущены или runtime измерен. Stage 1 в целом остаётся IN PROGRESS до закрытия 1.5.

### Стадия 2 — Совместимость API Core
Цель: подтвердить, что необходимые API и контракты ядра действительно доступны и согласованы с Terra и адаптером.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 2.1 | Составление матрицы API Core ↔ Terra ↔ adapter | Для каждого используемого API указаны сигнатура, версия, владелец, поток выполнения и статус совместимости |
| 2.2 | Проверка world/chunk/generator lifecycle контрактов | Контракты создания мира, регистрации генератора, чанков и стадий генерации подтверждены исходниками и тестами |
| 2.3 | Проверка block, biome, feature и structure API | Сопоставления типов и ограничений документированы; неподдерживаемые возможности явно обозначены |
| 2.4 | Проверка scheduler, async, threading и error propagation контрактов | Нет неразрешённых несовместимостей потоков, блокировок и обработки ошибок; проверки подтверждены тестами |
| 2.5 | Фиксация совместимого API baseline | Матрица и проверки утверждены; API-блокеры закрыты; создан отчёт стадии |

### Стадия 3 — Стабилизация адаптера
Цель: сделать PNX-Terra корректным, устойчивым и диагностируемым адаптером между PNX и Terra.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 3.1 | Аудит bootstrap, plugin metadata и dependency shading | Точка входа, версия API, загрузка и состав JAR корректны и проверены |
| 3.2 | Стабилизация Terra platform binding и конфигурации | Platform implementation корректно предоставляет пути, logger, registry и настройки |
| 3.3 | Стабилизация chunk/block/biome адаптации | Преобразования типов корректны, неизвестные значения безопасно обрабатываются |
| 3.4 | Стабилизация async generation и cross-chunk операций | Контракты выполнения и границы чанков проверены; нет неподтверждённых предположений о потокобезопасности |
| 3.5 | Adapter acceptance tests и отчёт | Набор adapter-level проверок пройден; ограничения документированы |

### Стадия 4 — Интеграция Terra с жизненным циклом PNX
Цель: доказать, что Terra загружается и реально назначается генератором целевого мира в правильный момент жизненного цикла.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 4.1 | Проверка plugin startup и Terra bootstrap lifecycle | Последовательность инициализации подтверждена кодом и harness |
| 4.2 | Проверка поиска и загрузки ConfigPack из plugin data folder | Pack обнаруживается по фактическому пути, ошибки загрузки диагностируются |
| 4.3 | Проверка регистрации TerraGenerator в PNX | Генератор зарегистрирован и назначен правильному миру, а не только присутствует в JAR |
| 4.4 | Проверка world config, seed и dimension routing | Конфигурация мира сохраняет нужные параметры и выбирает правильные генераторы для измерений |
| 4.5 | Integration lifecycle acceptance | Все lifecycle критерии доказаны; runtime-критерии отмечены отдельно и не подменены статическим анализом |

### Стадия 5 — Fantasy ConfigPack и контент генерации
Цель: обеспечить целостный и корректно упакованный фэнтези-контент без ложных заявлений о готовности.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 5.1 | Миграция и валидация ConfigPack | Все исходные pack-файлы перенесены; YAML/JSON и ссылки валидны |
| 5.2 | Биомы и природные формы | Биомы, рельеф, водные системы и переходы имеют проверенные определения и покрытие |
| 5.3 | Структуры и bounds profiles | Требуемый каталог структур собран; минимум 228 профилей подтверждён в итоговом JAR; статически verified и runtime-bounded профили разделены |
| 5.4 | Fantasy features и редкие открытия | Парящие острова, кристаллические зоны, руины, города, крепости и прочие заявленные элементы присутствуют в паке и проходят проверки |
| 5.5 | Контентная приёмка и полнота пакета | Полный inventory, schema validation, ссылки и package-level acceptance пройдены; partial content не выдаётся за полный |

### Стадия 6 — Надёжность генерации и сохранения
Цель: обеспечить предсказуемую генерацию на границах чанков и безопасное сохранение мира.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 6.1 | Chunk boundary и cross-chunk consistency | Нет пропусков/дублирования операций на границах; проверки соседних чанков пройдены |
| 6.2 | WAL, checkpoint, compaction и recovery под нагрузкой | Ограничения памяти и диска доказаны; аварийное восстановление и повторное открытие проверены |
| 6.3 | Determinism, seed и повторяемость генерации | Для заявленных условий генерация воспроизводима; исключения задокументированы |
| 6.4 | Ошибки, отмена задач и частичная генерация | Сбой/отмена не оставляют неконсистентные данные; повторный запуск безопасен |
| 6.5 | Reliability acceptance | Длительные и граничные тесты пройдены; остаточные риски и лимиты зафиксированы |

### Стадия 7 — Автоматические тесты и регрессии
Цель: создать воспроизводимую систему проверки ключевых контрактов и дефектов проекта.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 7.1 | Unit tests для Core/adapter contracts | Критичные контракты имеют адресные тесты, тесты проходят |
| 7.2 | Terra pack/catalog validation suite | Проверки каталога, pack schema, ссылок и JAR packaging проходят |
| 7.3 | Integration harness для world/chunk lifecycle | Harness воспроизводит критичные сценарии без подмены реального runtime-статуса |
| 7.4 | Regression, stress и fault-injection tests | Зафиксированные дефекты имеют регрессии; нагрузочные и отказные проверки имеют измеримые пределы |
| 7.5 | CI gate и тестовый отчёт | Обязательные проверки включены в CI; отчёт содержит версии, результаты и артефакты |

### Стадия 8 — Полная сборка и поставка
Цель: получить воспроизводимый комплект артефактов, готовый к развёртыванию.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 8.1 | Фиксация версий, зависимостей и toolchain | Зафиксированы commit SHA, Java/Gradle и версии всех компонентов |
| 8.2 | Чистая сборка всех компонентов | Core, Terra и adapter собираются из чистого checkout без ручных локальных файлов |
| 8.3 | Проверка JAR, ConfigPack и manifests | Содержимое, plugin metadata, каталоги, pack и контрольные суммы проверены |
| 8.4 | Подготовка install/deploy layout и rollback | Комплект установки, конфигурации, backup и rollback проверены на fixture |
| 8.5 | Release candidate acceptance | Выпущен версионированный комплект с manifest, checksums, инструкцией и отчётом |

### Стадия 9 — Подготовка реального сервера
Цель: подготовить целевое серверное окружение, не объявляя его работоспособным до runtime испытаний.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 9.1 | Проверка хостинга, Java, памяти, CPU и диска | Ресурсы и совместимость целевого окружения документированы |
| 9.2 | Подготовка чистого server layout | Ядро, плагины, packs, конфиги и каталоги разложены по проверенной схеме |
| 9.3 | Настройка world config, seed и измерений | Конфигурация сверена с acceptance планом и сохранена |
| 9.4 | Backup, rollback, логирование и мониторинг | Есть проверенная процедура резервирования, отката и сбора диагностик |
| 9.5 | Server readiness review | Чек-лист готовности пройден; запуск разрешается только по отдельному согласованному шагу |

### Стадия 10 — Runtime-испытания и сертификация
Цель: подтвердить поведение системы на реально запущенном сервере и закрыть проект по измеримым критериям.

| ID | Мини-стадия | Критерий закрытия |
|---|---|---|
| 10.1 | Контролируемый первый запуск и plugin load | Сервер стартует; Terra и adapter загружаются без критических ошибок; логи сохранены |
| 10.2 | Проверка назначения генератора и создания мира | Наблюдается фактическое назначение TerraGenerator и создание мира через Terra |
| 10.3 | Проверка игрового контента и чанков | В мире фактически появляются ожидаемые биомы, рельеф, структуры и другие заявленные элементы |
| 10.4 | Длительные, граничные и recovery испытания | Проверены длительная работа, соседние чанки, перезапуск, сохранение и восстановление |
| 10.5 | Финальная сертификация | Все обязательные критерии выполнены; приложены логи, версии, артефакты и известные ограничения; статус CERTIFIED |

## 4. Текущий подтверждённый снимок состояния

**Дата записи:** 2026-12-03 (UTC).  
**Репозиторий:** `fjdjkd619-source/PNXRTP`.  
**Рабочая ветка:** `pnx-terra-standalone-integration`.  
**HEAD перед финальной записью Stage 1.2:** `942b30f14d1b83df5e359f153197d42ab3164050`.

### Подтверждено
- Mini-stage 1.1 CERTIFIED.
- Mini-stage 1.2 CERTIFIED в пределах её критерия: source inventory, bounded resource-policy design, checkpoint/compaction/retention/recovery model и сопоставление имеющихся тестов с рисками. Итоговый документ: `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, Section 40.
- Зафиксирована глобальная storage admission модель R/S/J, единый FileStore-aware budget, 1.5 GiB maintenance reservation, 320 MiB defensive per-root index cap, fail-closed behavior, torn-tail evidence retention и weighted heap admission design.
- Точная граница доказательств сохранена: policy пока не внедрена; target heap/disk peaks не измерены; WAL tests не запускались; BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не заявляются.
- Ветки `pnx-core-standalone` и `R16` не изменялись.

### Остаётся открытым
- Mini-stage 1.3 — внедрение и стабилизация source-level fixes по утверждённой Stage 1.2 policy.
- Mini-stage 1.4 — запуск и расширение адресных regression/fault-injection tests.
- Mini-stage 1.5 — полная интеграционная сборка Core + Terra + adapter и итоговый аудит стадии 1.
- Основная стадия 1 остаётся IN PROGRESS; стадии 2–10 заблокированы до её завершения.

**Вывод:** завершена только мини-стадия 1.2. Никакая следующая мини-стадия не начата.
 
## 5. Журнал микроизменений

Все последующие изменения добавляются в начало этого раздела в обратном хронологическом порядке. Не переписывать и не удалять историю; ошибочную запись исправлять отдельной пометкой с ссылкой на исходную запись.

### 2026-12-03 — LOG-0053 — Streamed shard publication and bounded per-root index quota
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-A).
- **Тип:** SOURCE-FIX | ENCODED-BYTE-ADMISSION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0052 был опубликован до изменения исходника. Исходный HEAD `23cb627a3ec832b7c171b17dc1f0599cf891cab7`; исходный blob `JournalShardedIndex.java` `b3c08541e19036070a79efebf0d217b4097a164a`.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Что исправлено:** удалена полная сериализация shard в `ByteArrayOutputStream` с последующим вторым полным `byte[]`; encoded payload size теперь рассчитывается до создания temp-файла с overflow-safe арифметикой и проверкой лимита; header, lengths, keys и values записываются напрямую в `FileChannel` потоково; CRC32C вычисляется инкрементально по тем же байтам; сохранены same-directory temporary file, force, atomic replace и directory force; проверяется фактический размер записанного файла; operational per-root quota снижена с 64 GiB до 320 MiB, как предусмотрено Section 40 Stage 1.2.
- **Проверка после изменения:** source refetched с ветки; HEAD `81b7447b807ee8c6227029c522157170852aed13`; новый source blob `e99c13184fa4eeb1a7d83e334e5e2e3439db107e`. Проверено, что streaming path присутствует, а прежний `ByteArrayOutputStream payloadBytes` удалён.
- **Ограничения и риски:** это локальная per-root quota, не process-wide FileStore coordinator; временная копия при atomic replacement пока не резервируется в общем scratch budget; heap admission и multi-world concurrency ещё не внедрены. Regression tests для точной границы 80 MiB и 1 byte over ещё не добавлены/не выполнены. Сборка и тесты не запускались; BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не заявляются.
- **Итог микроизменения:** streamed bounded shard publication IMPLEMENTED; mini-stage 1.3 остаётся IN PROGRESS.
 
### 2026-12-03 — LOG-0054 — Shard admission regression cases added; stabilization slice 1.3-A closed
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-A).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Pre-change source record:** LOG-0052; source implementation recorded in LOG-0053. Branch HEAD перед тестовым изменением был `81b7447b807ee8c6227029c522157170852aed13`.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexTest.java`.
- **Добавленные regression cases:** shard ровно 80 MiB должен публиковаться; следующая запись, увеличивающая shard на 1 byte сверх лимита, должна отклоняться без изменения ранее опубликованного файла и без оставшегося `.tmp`; 128 малых записей в одном shard должны сохраняться и полностью обходиться через `entryCount` / `forEach`.
- **Проверка после изменения:** source и test файлы refetched с активной ветки; подтверждены streaming writer, отсутствие прежнего whole-payload buffer, 320 MiB per-root cap, оба regression case и assertion об отсутствии temp residue. Текущий HEAD `ed3824c7568ad3ab0a0049cdea08bf0422cbd21d`; test blob `529e03652d8fe6c1f9e13d4818e5cfb65ffee25e`; source blob `e99c13184fa4eeb1a7d83e334e5e2e3439db107e`.
- **Результат:** stabilization slice 1.3-A закрыт на уровне IMPLEMENTED + source-refetch verification. Mini-stage 1.3 остаётся IN PROGRESS; следующие задачи — process-wide FileStore-aware disk admission, maintenance/scratch reservation, weighted heap admission и интеграция lifecycle в runtime/journal.
- **Ограничения:** regression tests добавлены, но не запускались; следовательно TESTS PASSED не заявляется. Сборка не запускалась; BUILD PASSED не заявляется. Настоящий сервер не запускался; RUNTIME VERIFIED не заявляется. 320 MiB — локальная quota root, не замена глобальному координатору. Возможность атомарной замены и directory force всё ещё зависит от файловой системы.
 
### 2026-12-03 — LOG-0055 — Pre-change audit: shard replacement peak and over-quota reconciliation
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-B).
- **Тип:** PRE-CHANGE-AUDIT | QUOTA-CORRECTNESS | FAILURE-MODE-REVIEW.
- **Проверено до изменения:** active branch `pnx-terra-standalone-integration`; HEAD `d6d5d9fe17b2eb339e9913dfd7dd2a4d3eaf3ad6`; Ledger blob `edf37c1a49344ade4c293c5930659a20010f28bb`; source blob `e99c13184fa4eeb1a7d83e334e5e2e3439db107e`; regression-test blob `529e03652d8fe6c1f9e13d4818e5cfb65ffee25e`.
- **Новые дефекты в slice 1.3-A:** проверка total index quota вычитает старый shard до учёта нового, поэтому не учитывает одновременное существование старого файла и temp-файла во время atomic replacement; временный пик диска может превысить 320 MiB. Кроме того, при startup `measureBytes(root)` выше cap сбрасывает `totalBytes` в ноль вместо отказа; последующие writes получают фиктивно свободную квоту. Оба поведения противоречат fail-closed storage policy Section 40.
- **План исправления:** preflight должен резервировать полный временный размер нового shard поверх всех текущих файлов до atomic move. Проверить reject без повреждения предыдущего shard и отсутствие temp residue. Startup fail-closed уже реализован и будет только повторно source-verified.
- **Ограничения:** это per-root local quota correctness, не общий FileStore-aware budget и не heap coordinator. Не запускать сервер. Тесты/сборка не объявляются пройденными без выполнения.
- **Статус:** mini-stage 1.3 остаётся IN PROGRESS; slice 1.3-B начат после записи pre-change audit.
 
### 2026-12-03 — LOG-0056 — Replacement temporary bytes included in root quota
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-B).
- **Тип:** SOURCE-FIX | PEAK-DISK-ADMISSION | POST-CHANGE-SOURCE-VERIFY.
- **Pre-change record:** LOG-0055; после дополнительной проверки уточнено, что startup fail-closed уже присутствовал, ложный пункт удалён до изменения. Исходный source blob `e99c13184fa4eeb1a7d83e334e5e2e3439db107e`.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Исправление:** quota preflight больше не вычитает старый shard из расчёта до учёта temp. Условие теперь требует, чтобы `totalBytes + newSize` помещалось в 320 MiB, то есть одновременно учитывает существующий root и полный временный новый shard до atomic replacement. Проверка `oldSize > totalBytes` оставлена для обнаружения рассинхронизации учёта.
- **Проверка после изменения:** branch HEAD `b4b02d4405aff2e510d1812700c1eaf86aab89b6`; source refetched; подтверждено новое условие `newSize > MAX_TOTAL_BYTES - totalBytes`. Новый blob `064a5f628ec81850bc5465e81860458602e66edc`.
- **Оставшиеся риски:** quota пока process-local и относится только к одному index root; она не учитывает одновременно temp-файлы WAL/checkpoint/compaction и другие миры. Проверка основана на snapshot `totalBytes`, который обновляется под локальным lock.
- **Статус:** source fix IMPLEMENTED; regression test ещё не добавлен/не выполнен; slice 1.3-B IN PROGRESS.
 
### 2026-12-03 — LOG-0057 — Replacement peak quota regression coverage and slice 1.3-B close
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-B).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0055; correction to audit documented in LOG-0055 itself before implementation. Source fix recorded in LOG-0056.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexTest.java`.
- **Добавленный regression case:** искусственно устанавливает учётный totalBytes на 320 MiB при наличии существующего shard, затем пытается заменить shard; операция обязана завершиться IOException до создания temp-файла, исходный shard и его байты должны остаться неизменными, временные файлы не должны остаться. Это изолированная проверка ветки admission, а не физическое заполнение диска.
- **Проверка после изменения:** branch HEAD `fd2c98d78f7f35647088852e3d9e3fb6dd75a3cf`; source и test refetched. Подтверждены: full temp-size входит в quota check; startup constructor уже fail-closed при over-quota root; regression method вызывается из test runner; проверяются сохранность исходных байтов и отсутствие temp residue. Source blob `064a5f628ec81850bc5465e81860458602e66edc`; test blob `779483d75475fdadc9f380571305ac71b42dd447`.
- **Результат:** slice 1.3-B закрыт на уровне IMPLEMENTED + source-refetch verification. Вместе с 1.3-A это завершает локальное усиление bounded shard publication: streamed writes, pre-serialization bound, exact shard limit, per-root 320 MiB final/peak admission, startup fail-closed, cleanup regression coverage.
- **Не выполнено:** тесты не запускались, сборка не выполнялась; TESTS PASSED / BUILD PASSED не заявляются. Не выполнены global FileStore budget, cross-world reservation, scratch/maintenance gate и weighted heap admission. Mini-stage 1.3 остаётся IN PROGRESS.
 
### 2026-12-03 — LOG-0058 — Pre-change audit: cross-world maintenance concurrency
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-C).
- **Тип:** PRE-CHANGE-AUDIT | CONCURRENCY-BOUNDARY | LIFECYCLE-REVIEW.
- **Проверено до изменения:** active branch `pnx-terra-standalone-integration`; HEAD `6447cc70df438d2bea7fb41ec8db7b19a379605d`; Ledger blob `2a908ae40d6aab4eb4e5c1a019ae26a806e7301a`. Re-fetched source baselines: `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `PnxGenerationJournalRuntime.java` blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`; `JournalEventExternalCompactor.java` blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`.
- **Выяснено:** каждый world runtime открывает отдельный `PlacementJournal`; в каждом WAL есть свой instance `ReentrantLock`; `compact()` под этим локальным lock запускает внешнюю сортировку, временные run/merge/dedup/output spool и checkpoint publication. Между разными worlds нет общего process-wide maintenance permit. Следовательно параллельные compactions могут одновременно занимать scratch budget, который Section 40 проектировался как один тяжёлый maintenance reservation.
- **Scope slice 1.3-C:** добавить process-wide fair maintenance gate для `PlacementJournal.compact()`, который сериализует тяжёлые compaction pipelines между всеми journal instances в одном JVM. Gate должен приобретаться до instance lock (чтобы не удерживать world lock в ожидании), освобождаться гарантированно через AutoCloseable lease, interruption преобразуется в IOException с восстановлением interrupt flag.
- **Не решается этой мини-стадией:** cross-process coordination, FileStore-aware byte accounting, startup recovery gating, heap reservation, отдельные direct checkpoint calls. Не заявлять, что это уже общий disk budget.
- **План проверки:** unit regression с двумя потоками подтверждает, что одновременно внутри gate находится максимум один поток; проверка interrupted waiter; source refetch. Без запуска тестов нельзя заявлять TESTS PASSED.
- **Статус:** mini-stage 1.3 IN PROGRESS; slice 1.3-C начат после pre-change записи.
 
### 2026-12-03 — LOG-0059 — Lock-order correction audit for nested compaction
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-C correction).
- **Тип:** PRE-CHANGE-AUDIT | DEADLOCK-REVIEW.
- **Проверено до изменения:** active branch HEAD `d452c421275f86b229d6a37ac1b91d1aba27eec8`; Ledger state fetched immediately before this record. New gate and `PlacementJournal.compact()` source refetched after initial implementation.
- **Выявленный риск:** `ensureEventCapacity()` вызывает `compact()` из append-path уже удерживая per-journal `ReentrantLock`. Первоначальная реализация gate-acquire-before-lock корректна для direct compact, но не для reentrant internal compact: append может удерживать world lock и ждать global gate, пока другой direct compaction держит gate и ждёт этот world lock. Это создаёт lock-order inversion/deadlock.
- **Корректировка:** если текущий поток уже держит journal lock, compaction должен использовать только non-blocking gate acquisition; при занятом global gate — fail closed IOException до scratch creation. Для direct compact сохраняется blocking interruptible gate acquisition до journal lock. Это устраняет ожидание gate при удерживаемом world lock.
- **Проверка:** добавить отдельный regression test на non-blocking admission и проверить оба пути source-level. Никаких build/test execution claims.
- **Статус:** slice 1.3-C остаётся IN PROGRESS до коррекции и финальной проверки.
 
### 2026-12-03 — LOG-0060 — Process-wide compaction gate implemented; slice 1.3-C closed
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-C).
- **Тип:** SOURCE-FIX | CROSS-WORLD-MAINTENANCE-ADMISSION | REGRESSION-SOURCE | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0058; lock-order correction pre-change record LOG-0059. Branch HEAD перед исправлением lock order `d452c421275f86b229d6a37ac1b91d1aba27eec8`.
- **Изменённые пути:**
  - `source/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.java` — новый process-wide fair `ReentrantLock`, interruptible blocking admission, interrupt restoration и non-blocking `tryAcquire()`.
  - `source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java` — `compact()` получает maintenance lease до instance lock при direct invocation; lease гарантированно освобождается в finally. Если вызов происходит reentrantly при уже удерживаемом journal lock (append capacity path), используется non-blocking admission; при занятом gate compaction завершается IOException до создания scratch spool.
  - `tests/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGateTest.java` — тесты сериализации двух потоков, interrupted waiter и non-blocking nested admission.
- **Обнаруженный и исправленный риск:** первоначальная реализация gate создавала lock-order inversion, потому что `ensureEventCapacity()` вызывает `compact()` при уже удерживаемом per-journal lock. LOG-0059 фиксирует аудит; текущая реализация не ожидает global gate при удерживаемом world lock и fail-closed откладывает compaction, устраняя описанный deadlock cycle.
- **Проверка после изменения:** branch HEAD до Ledger close `5269ce252e056735f6701c4b83bc3ff22175ccd6`; source/test files refetched. Подтверждены fair gate, interrupt restoration, tryAcquire, lock-aware admission, отказ до scratch creation, release в finally, все три regression methods. `validation/run-core-tests.sh` source-reviewed: он компилирует все Java-файлы source/tests и запускает все `*Test.java`, следовательно новый test автоматически входит в generic runner.
- **Результат:** slice 1.3-C закрыт на уровне IMPLEMENTED + source-refetch verification. В одном JVM compaction pipelines всех открытых journal instances сериализуются; direct callers могут ждать с interruptible lock, nested append-triggered compaction fail-closed отклоняется без ожидания.
- **Ограничения:** gate JVM-local и охватывает только `PlacementJournal.compact()`; он не является FileStore-aware disk budget, не ограничивает direct `writeCheckpoint()`, recovery на открытии, torn-tail evidence, другие процессы или независимые scratch writers. Не резервирует байты и не измеряет heap. Для этих целей нужны следующие slices 1.3.
- **Статус проверки:** тесты добавлены, но не запускались; BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не заявляются. Mini-stage 1.3 остаётся IN PROGRESS.
 
### 2026-12-03 — LOG-0052 — Stage 1.3 stabilization start (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.3.
- **Тип:** PRE-CHANGE-AUDIT | SOURCE-BASELINE | STABILIZATION-PLAN.
- **Проверка до изменения:** active branch `pnx-terra-standalone-integration`; HEAD `23cb627a3ec832b7c171b17dc1f0599cf891cab7`; Ledger blob `afdf1155230668cb585ace02cfe34ea740a61f79`; Stage 1.2 report blob `c578b5b5e60d1d1200e3ddf68da2cf815217c515`. Branch API и commit diff проверены: HEAD содержит LOG-0051 и подтверждает Stage 1.2 CERTIFIED; ранее считавшееся отсутствие LOG-0051 было следствием усечённого вывода, не состояния репозитория.
- **Критерий 1.3:** стабилизировать исходники с учётом WAL-рисков и выявленных дефектов; не переносить сюда Stage 1.4 test-acceptance и Stage 1.5 full integration build.
- **Исходный source baseline:** `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a`; `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`; `PnxGenerationJournalRuntime.java` blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`; `JournalShardedIndexTest.java` blob `7431a0ef849a77d3fa86f327f5704ba1857a0de6`.
- **Первый выбранный stabilization slice:** проверить и исправить bounded encoded-byte admission при публикации shard index: текущий дизайн Stage 1.2 требует incremental accounting до записи, streaming в same-directory temporary file, сохранение CRC/atomic move, жёсткий cap и cleanup при reject/failure. Затем определить реальные точки интеграции process-wide FileStore/heap admission в journal/runtime без выдумывания API.
- **Ограничения:** не менять ветки `R16` и `pnx-core-standalone`; не запускать настоящий PNX server; не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED без выполнения. Любые изменения source/test будут записаны отдельными LOG-записями до следующей независимой задачи.
- **Статус до изменения:** mini-stage 1.3 NOT STARTED; после этой pre-change записи — IN PROGRESS. Mini-stage 1.2 CERTIFIED в scope source-audit + policy design; Stage 1 остаётся IN PROGRESS.
 
### 2026-12-03 — LOG-0051 — Stage 1.2 certified: bounded WAL storage and memory policy designed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** FINAL-POLICY | SOURCE-AUDIT | ACCEPTANCE | DOCS | MINI-STAGE-CLOSE.
- **Pre-change record:** LOG-0050 записан до финальной консолидации. Начальный HEAD `942b30f14d1b83df5e359f153197d42ab3164050`.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 40; обновлён верхний статус документа на CERTIFIED.
- **Что завершено:** единый inventory WAL/history/index/checkpoint/compactor/torn-evidence/transient heap/concurrent worlds/cleanup residue; утверждён проектный storage budget R/S/J; определены FileStore identity, committed-vs-scratch accounting, 1.5 GiB maintenance reservation, 320 MiB per-root index cap, torn-evidence archival/retention, weighted heap admission, fail-closed lifecycle и commit/release rules; сопоставлены источники и тесты с acceptance criteria.
- **Обоснование:** критерий 1.2 требует обнаружить растущие структуры и спроектировать bounded policy, а не внедрить production coordinator. Реализация относится к 1.3, executable regression/fault tests — к 1.4, полная сборка — к 1.5. Неподтверждённые runtime числа не придуманы.
- **Проверки:** report refetched; Section 40 и финальная матрица acceptance подтверждены. Report commit `770c606d983543830696b1ed580d10c5f322d2cc`; report blob `c578b5b5e60d1d1200e3ddf68da2cf815217c515`. Ledger current-state section and mini-stage status updated in this record.
- **Что не заявляется:** production coordinator/heap gate не внедрены; tests source-reviewed but not executed; no build, disk/heap profiling, disk-full fault injection or server runtime in this mini-stage. BUILD PASSED, TESTS PASSED and RUNTIME VERIFIED are not awarded.
- **Результат:** **mini-stage 1.2 CERTIFIED** for source audit + bounded policy design. Mini-stage 1.3 remains NOT STARTED. Main Stage 1 remains IN PROGRESS because 1.3–1.5 are open.
- **Риски / дальнейшее действие:** implement this policy in 1.3 without raising local ceilings independently; run and extend regression/fault tests in 1.4; complete integration build/package in 1.5. Do not start Stage 2.


### 2026-12-03 — LOG-0002 — Завершение инвентаризации Stage 1.1
- **Стадия:** 1.1 — инвентаризация исходников, ветки, HEAD, зависимостей, патчей и дефектов.
- **Тип:** AUDIT | DOCS.
- **Изменённые пути:** `STAGE_1_1_SOURCE_INVENTORY.md`.
- **Что изменено:** зафиксированы рабочая ветка и HEAD, неизменяемые ветки R16/Core, upstream и CI baselines, дерево репозитория (6,050 entries / 5,547 files), PNX source/test inventory, отдельный PNXRTP plugin, Terra/adapter overlay, patch/test/script/content counts, Gradle/toolchain/dependency map, WAL/journal file map, текущие ограничения и расхождения документации.
- **Почему:** завершить проверяемую инвентаризацию перед отдельным анализом WAL и дальнейшими исправлениями.
- **Проверки:** GitHub recursive tree без truncation; branch HEADs перечитаны; exact pinned refs сопоставлены с workflow/build script; текущие workflow runs проверены. На HEAD `0bf1e95...` standalone Core overlay compile и PNX Core overlay CI v2 — SUCCESS; integration build run `46993869949` на момент отчёта был IN PROGRESS после успешных checkout, provenance, migration/catalog generation и Stage 1–48 patch application.
- **Результат:** mini-stage 1.1 CERTIFIED. Подробный отчёт: `STAGE_1_1_SOURCE_INVENTORY.md`. Main Stage 1 остаётся IN PROGRESS.
- **Commit SHA:** `45c294412786708c27f963296fb4583ea6ccf82e` (создание отчёта); `07e4ffd2ebbc5b1e2fd69d49c7e54b7f28501ade` (точная корректировка JMH file count); `0a3afee93186ce47dd2aa7456091e410468e796a` (обновление актуального HEAD и автоматических CI-состояний).
- **Риски / дальнейшее действие:** в Stage 1.2 отдельно исследовать WAL quotas, transient shard materialization, spool limits, restart rebuild и fail-closed behaviour. Не начинать Stage 2.

### 2026-12-03 — LOG-0001 — Создание основного журнала
- **Стадия:** управление проектом / все стадии.
- **Изменение:** создан этот файл как единая точка истины для 10-стадийного плана, 50 мини-стадий, статусов, критериев приёмки и журнала микроизменений.
- **Причина:** обеспечить полную трассируемость работ и не допускать перехода к следующей стадии до 100% закрытия текущей.
- **Проверка:** проверена рабочая ветка и HEAD через GitHub; зафиксирован HEAD `6382510474ea49f6d7387a03770f31983916eb41`.
- **Результат:** документ создан; начальные статусы отражают только подтверждённые сведения. Эта запись сама по себе не закрывает ни одну техническую мини-стадию.
- **Commit:** будет указан в следующей записи после создания файла.
- **Открытые вопросы:** завершить текущую интеграционную CI на HEAD и продолжить только задачи стадии 1.

### Шаблон следующей записи
```text
### YYYY-MM-DD — LOG-NNNN — Краткое название
- Стадия / мини-стадия:
- Тип: CODE | CONFIG | TEST | CI | BUILD | DOCS | FIX | AUDIT
- Изменённые пути:
- Что изменено:
- Почему:
- Проверки и точные результаты:
- Commit SHA:
- Риски / дальнейшее действие:
```


### 2026-12-03 — LOG-0003 — Stage 1.2 WAL capacity and storage-policy audit (interim)
- **Стадия / мини-стадия:** 1 / 1.2 — анализ WAL in-memory индексов и проектирование безопасной политики хранения.
- **Тип:** AUDIT | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Проверенная рабочая ревизия до записи:** pnx-terra-standalone-integration @ 77f30b001bda7022b3d95619e050f78795979f67. Защитные refs повторно проверены: pnx-core-standalone @ 94366754702c88cdeea4a2f6316a6785c1099251, R16 @ b2a0b05aba07e1a467d41e6ab6782edcef14bbc0; не изменялись.
- **Что выяснено:** authoritative WAL/checkpoint не опирается на единую неограниченную heap HashMap; placement/anchor/applied projections вынесены в disk-backed JournalShardedIndex, история — в disk-backed JournalEventSpool, compactor использует bounded runs и fan-in 2. Зафиксированы точные лимиты: placements 25,000 / 64 MiB; started/completed anchors по 100,000; applied chunks 100,000; entity UUID owners 100,000; target links 250,000; events 450,000; identity bytes 32 MiB; world key 256 bytes; 4,096 shards × 4,096 entries, 80 MiB/shard, 64 GiB/index root; spool 5,000,000 events / 16 GiB / 64 MiB per event; compactor run 16,384 records / 64 MiB, fan-in 2; checkpoint 5,000,000 events / 256 MiB.
- **Ключевые риски:** per-journal bounds не дают process-wide budget — каждый world/dimension имеет отдельный journal; checkpointSnapshot(), events(), JournalCheckpoint.read() и некоторые query APIs материализуют крупные коллекции; shard I/O держит одновременно bytes/map/serialized copy, поэтому 80 MiB file cap не является 80 MiB heap cap; derived index удаляется и перестраивается при открытии, причём каждый put переписывает и fsync-ит весь shard; compaction создаёт несколько поколений scratch runs/spools/checkpoint temps без единого aggregate scratch/free-space reservation. Неограниченная world scale и измеренная производительность не доказаны.
- **Рекомендованная политика:** сохранить WAL/checkpoint authoritative и запретить TTL/LRU eviction committed identities; оставить per-journal hard caps как внутренние guardrails; добавить process-wide admission/resource budgets, disk reserve и preflight до WAL append; streaming/page-based shard/query APIs; batch rebuild per shard; глобально ограничить параллельные compaction/rebuild; fail closed до durable partial progress; заявлять только измеренный operational envelope.
- **Проверки:** exact branch refs прочитаны; recursive Git tree на HEAD 77f30b... — 6,051 entries, не truncated; изучены source blobs перечисленных journal-компонентов, тестовые классы и предыдущие WAL review notes. Статический анализ завершён только в объёме interim report; heap/disk benchmark, fault injection и нагрузочные тесты ещё не запускались. Сервер не запускался.
- **Результат:** interim findings и обязательный checklist записаны в STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md. Mini-stage 1.2 остаётся **IN PROGRESS**, не CERTIFIED. Mini-stage 1.3 не начата.
- **Commit SHA:** report commit — 808dddc89a1354eef69027f4078adfe308cd1a65; ledger commit будет зафиксирован последующим коммитом.
- **Риски / дальнейшее действие:** завершить трассировку pre-WAL/post-WAL failure paths, доказать верхнюю границу checkpoint size, измерить shard heap/rebuild/compaction disk peaks и определить тестируемый operational envelope. Затем обновить этот отчёт и журнал до отдельного решения о закрытии 1.2.


### 2026-12-03 — LOG-0004 — WAL mutation-order and shard-quota audit
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что дополнительно проверено:** повторно подтверждён HEAD перед изменением: рабочая ветка была c8bc79590c2cfcd4e061318face545adeeea1161; pnx-core-standalone осталась на 94366754702c88cdeea4a2f6316a6785c1099251; R16 осталась на b2a0b05aba07e1a467d41e6ab6782edcef14bbc0.
- **Новые выводы:** физические shard quotas (entries/shard, bytes/shard, total index-root bytes) проверяются в JournalShardedIndex.publishShard() после того, как PlacementJournal уже записал и force-нул WAL frame. При постоянном превышении reopen очищает derived index и повторяет rebuild, который может снова упасть на том же quota; данные WAL остаются authoritative, но journal может оказаться недоступным до миграции/изменения лимита. Также MAX_SHARD_BYTES проверяется после полной сериализации TreeMap в ByteArrayOutputStream и toByteArray(), поэтому oversized payload может выделить heap значительно выше 80 MiB до отказа. Это два конкретных high-priority дефекта политики/реализации.
- **Тесты изучены:** JournalShardedIndexTest — round-trip 6,000 entries, reopen, temp cleanup, CRC corruption; PlacementJournalRetentionLimitTest — world-key/identity-byte preflight; PlacementJournalCompactionTest — compaction, rebuild после временного index publish failure, merge fan-in/cleanup, recovery; PlacementJournalPoisonedFailClosedTest — poison guard; PlacementJournalEncodingLimitTest — bounded WAL encoding. Ни один из этих наборов в рамках этого аудита не запускался. Нет проверки устойчивого quota failure при reopen, pre-WAL shard quota rejection или allocation bound на aggregate shard serialization.
- **Проверки:** исходники и тесты прочитаны по exact branch ref; findings добавлены в report. Это static audit, не TESTS PASSED и не BUILD PASSED.
- **Результат:** mini-stage 1.2 остаётся IN PROGRESS. Новые пункты добавлены в follow-up checklist. Mini-stage 1.3 не начата.
- **Commit SHA:** report update — 673623de5e51a4a847cafa357a9c112771a33e6e; ledger commit будет зафиксирован следующим коммитом.
- **Дальнейшее действие:** завершить трассировку всех post-WAL write paths, вывести безопасные верхние границы checkpoint/scratch, определить минимальные корректировки политики и критерии измерения; не переходить к коду до закрытия mini-stage 1.2.


### 2026-12-03 — LOG-0005 — Checkpoint and spool capacity upper-bound derivation
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что выяснено:** для действующего формата вычислена консервативная верхняя граница checkpoint payload: aggregate placement payload 64 MiB + 450,000 × 345 bytes для максимально крупных non-placement событий + 12 bytes префикса = 222,358,876 bytes ≈ 212.06 MiB. Лимит checkpoint — 256 MiB, расчётный запас ≈43.94 MiB. Файловые header и SHA-256 trailer добавляют 44 bytes. Поскольку placement события также входят в event count, отдельное сложение 64 MiB с 450,000 non-placement events намеренно завышает оценку.
- **Дополнительно:** spool framing добавляет 8 bytes/event, поэтому соответствующая верхняя оценка spool ≈215.5 MiB против настроенного лимита 16 GiB. Лимиты 5,000,000 events в spool/compactor/checkpoint слабее внешнего лимита PlacementJournal 450,000 events. Это внутренние защитные лимиты, не фактическая пропускная способность журнала.
- **Основание:** JournalCheckpoint.writeEvent() serializes event type/sequence/world key/coordinates/digest; world key ограничен 256 UTF-8 bytes, applied digest проверяется как 64 hex chars; retained placement payload ограничен 64 MiB; PlacementJournal history ограничена 450,000 events. Расчёт зафиксирован в разделе 9 отчёта.
- **Проверки:** арифметика верхней границы перепроверена; source-derived static bound, не runtime fixture и не TESTS PASSED. Рабочая ветка перед записью была 1dcd7a34a234f0726011d91d2df56ec6aaa6ac10; pnx-core-standalone и R16 повторно проверены и не менялись.
- **Результат:** один follow-up пункт mini-stage 1.2 закрыт статическим доказательством; сама mini-stage остаётся IN PROGRESS из-за shard preflight/allocation, global resource budget, rebuild/heap/disk measurement и fault-injection gaps.
- **Commit SHA:** report update — 26d6d4ae48cfae5f5e1e3255522ea03565e1c49a; ledger commit будет зафиксирован следующим коммитом.
- **Дальнейшее действие:** проверить допустимые размеры/числа identity keys против фактических index projections, затем определить проверяемые target-host budgets и измерения. Не переходить к mini-stage 1.3.


### 2026-12-03 — LOG-0006 — Обновление активного статуса мини-стадии 1.2
- **Стадия / мини-стадия:** управление Stage 1 / 1.2.
- **Тип:** DOCS | PROJECT-STATE.
- **Изменённый путь:** PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что изменено:** общий статус Stage 1 и строка текущих мини-стадий обновлены: 1.2 теперь IN PROGRESS; 1.3–1.5 остаются NOT STARTED. Это устраняет устаревшее значение NOT STARTED после начала WAL-аудита.
- **Проверки:** перед обновлением проверены refs всех трёх веток; после обновления exact HEAD рабочей ветки — f59bf81058293df01bd22f74c6c7471eb83de263. Запрос workflow runs и combined status для этого документационного HEAD вернул пустые наборы; это не является ни успехом, ни провалом сборки/тестов и не засчитывается в 1.5.
- **Результат:** статус в главном ledger синхронизирован с фактическим ходом работ. Mini-stage 1.2 остаётся IN PROGRESS.
- **Commit SHA:** f59bf81058293df01bd22f74c6c7471eb83de263.
- **Дальнейшее действие:** продолжить mini-stage 1.2; не начинать mini-stage 1.3 до полного закрытия критериев 1.2.


### 2026-12-03 — LOG-0007 — Compaction scratch-space and transient-heap audit
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | CAPACITY-DERIVATION | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Проверенная ревизия до записи:** pnx-terra-standalone-integration @ f037414d3eac89c402087bf24a416002203eba52; защитные refs повторно проверены ранее в этой сессии и остаются pnx-core-standalone @ 94366754702c88cdeea4a2f6316a6785c1099251 и R16 @ b2a0b05aba07e1a467d41e6ab6782edcef14bbc0.
- **Что дополнительно прослежено:** полный JournalEventExternalCompactor lifecycle: source history spool → identity runs → bounded fan-in collapse → deduplicated spool → sequence runs → sequence collapse → compacted output spool; далее JournalCheckpoint пишет payload temp и final checkpoint temp до atomic replacement. Проверены WAL frame append, checkpoint publication и marker/truncate order.
- **Исправление предыдущей оценки:** interim 0.85 GiB не включала исходный history spool и transient merge output. Исправленная консервативная source-derived оценка scratch peak во время sequence-run collapse составляет около 1,087 MiB (≈1.06 GiB): source history spool ≈215.5 MiB + identity runs ≈218.9 MiB + deduplicated spool ≈215.5 MiB + sequence run set ≈218.9 MiB + текущий merge output до ≈218.9 MiB. Это не измерение; оценка основана на Section 9 event bound и run/spool framing. При checkpoint publication оценка временных файлов — около 855 MiB (source spool + compacted spool + checkpoint payload temp + final checkpoint temp), при этом старые WAL/checkpoint всё ещё могут занимать тот же volume.
- **Дополнительно:** WAL pre-compaction upper envelope ≈217.2 MiB с 12-byte frame overhead × 450,000. Подтверждён порядок durability: checkpoint → marker → WAL truncate/force → marker deletion. Это положительная гарантия, но требует headroom для coexistence старого WAL/checkpoint и временных файлов.
- **Новые heap findings:** event/spool encoding создаёт byte[] до записи; compactor encodedLength() создаёт временный encoded array и flushRun повторно кодирует event; shard read/write одновременно держит file bytes, decoded TreeMap/value copies и output serialization. Ни один лимит на encoded bytes сам по себе не является измеренной heap bound.
- **Проверки:** исходники на exact HEAD f037414d... прочитаны; арифметика derived upper envelope выполнена по current format/count limits. Не запускались benchmark, filesystem trace, fault injection, build или runtime. Сервер не запускался.
- **Результат:** полный scratch lifecycle и corrected capacity estimate записаны в Section 10. Mini-stage 1.2 остаётся IN PROGRESS; mini-stage 1.3 не начата.
- **Commit SHA:** report update — b16cf85f8fbb9fd1d4945237e9a0457745e8cfe1; ledger commit будет зафиксирован последующим коммитом.
- **Дальнейшее действие:** измерить scratch peak/heap и fault-inject disk-full на ключевых переходах; затем определить process-wide admission policy. Не переходить к source stabilization до закрытия 1.2.


### 2026-12-03 — LOG-0008 — Event identity and compacted-history envelope
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | CAPACITY-DERIVATION | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что проверено:** identityKey() во всех ветках JournalEventExternalCompactor и appendChunkApplied()/retained count limits в PlacementJournal.
- **Что выяснено:** compactor сохраняет отдельные identities для placement (P), anchor-start (S), anchor-complete (C), applied-chunk (A). Applied-chunk updates одной и той же пары world/chunk имеют один identity и при компактации сводятся к последнему событию/digest. Поэтому pre-compaction live history ограничена 450,000 events, но консервативная post-compaction event count при текущих уникальных ceilings не выше 325,000 = 25,000 placements + 100,000 started anchors + 100,000 completed anchors + 100,000 applied chunks. S/C намеренно остаются разными retained facts.
- **Интерпретация лимитов:** 450k — защитный потолок истории до compaction; 325k — верхняя граница compacted identity history; 64 MiB placement payload и 32 MiB world identity bytes могут быть более ранними ограничениями в зависимости от состава данных. 5M events / 16GiB spool и 5M checkpoint/compactor limits — внутренние component guards, не фактическая вместимость PlacementJournal.
- **Новый heap nuance:** compactor ограничивает run buffer по сериализованным байтам и числу объектов, но не измеряет Java object-graph overhead; encodedLength() сериализует событие для подсчёта, а flushRun() повторно сериализует его для записи. Recovery также декодирует PlacementRecord, затем кодирует его для derived index, что может временно создавать несколько копий одного крупного payload.
- **Политическое решение:** не повышать отдельные count/byte quotas изолированно. Изменение capacity должно быть согласованным профилем, учитывающим WAL, checkpoint publication, compaction scratch, shard distribution, total index, transient heap и process-wide concurrency.
- **Проверки:** exact source methods прочитаны; числовой предел 325k выведен из действующих identity ceilings. Это static derivation, не runtime measurement и не TESTS PASSED. Build/server не запускались.
- **Результат:** раздел 11 добавлен в WAL report. Mini-stage 1.2 остаётся IN PROGRESS; mini-stage 1.3 не начата.
- **Commit SHA:** report update — e30f7c709ff69cd552bffdd34ae17ff675c27dbc; ledger commit будет зафиксирован последующим коммитом.
- **Дальнейшее действие:** завершить оценку multi-journal budget, измерить shard distribution/heap/disk, затем зафиксировать operational envelope и критерии preflight/fail-closed. Не начинать mini-stage 1.3.


### 2026-12-03 — LOG-0009 — Failure-order and transient index-quota audit
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | FAILURE-MODE-ANALYSIS | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что прослежено:** appendPlacement, appendAnchorStarted, appendAnchorCompleted, appendChunkApplied, appendFrame, appendToHistory, index publication, recovery acceptRecovered, compact/checkpoint/marker/truncate и torn-tail preservation.
- **Подтверждённая модель:** logical count/identity checks выполняются до WAL append; WAL frame force происходит до history spool и derived-index writes. Любой post-WAL history/index failure переводит активный journal в poisoned state, а WAL остаётся authoritative для rebuild. Физические shard entry/byte/total quotas не проверяются до WAL force; при persistent capacity failure повторный rebuild может упасть на той же причине.
- **Новое disk quota finding:** 64 GiB MAX_TOTAL_BYTES считает committed shard destination files. Во время atomic replacement old shard и новый .tmp файл сосуществуют; временный файл не учитывается в totalBytes. Значит 64GiB — предел committed index, не физического peak usage. При замене требуется дополнительное место до размера нового shard (до 80 MiB); для нового shard временная запись также дублирует его размер. Аналогичная coexistence уже отмечена для checkpoint payload/final temporary files и старого WAL/checkpoint.
- **Положительные гарантии:** appendFrame пытается truncate+force rollback при write/force failure; poison при неудачном rollback; atomic shard/checkpoint replacement без non-atomic fallback; compaction truncates WAL только после checkpoint+marker publication; torn tail сохраняется в evidence file с directory force перед truncate.
- **Пробелы:** disk-full/fault-injection не запускались; aggregate free-space reservation отсутствует; нет глобального сериализатора compaction/rebuild между независимыми journal instances; физические shard quota не входят в pre-WAL admission.
- **Политическое уточнение:** различать committed quota, atomic-replacement headroom и maintenance headroom. Admission должен резервировать их сумму на конкретном filesystem volume до потенциально durable partial progress.
- **Проверки:** exact source methods прочитаны; только static failure-mode audit. Build/tests/runtime не запускались; сервер не запускался.
- **Результат:** раздел 12 добавлен в WAL report. Mini-stage 1.2 остаётся IN PROGRESS; mini-stage 1.3 не начата.
- **Commit SHA:** report update — 1b7b446ca8582cd0b5cfb837e938ff2600876ae1; ledger commit будет зафиксирован последующим коммитом.
- **Дальнейшее действие:** завершить оценку допустимого multi-world concurrency и записать окончательный policy baseline; определить необходимые evidence gates для закрытия 1.2. Не менять source code до начала 1.3.


### 2026-12-03 — LOG-0010 — Active-branch CI and WAL-test coverage audit
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | CI-COVERAGE | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что проверено:** workflow definitions standalone-terra-compat.yml, pnx-core-standalone-overlay-ci.yml, pnx-core-overlay-ci-v2.yml, pnx-core-rebase-check.yml, test-required.yml и test-full-report.yml; verify-standalone-core-build.sh и run scripts.
- **Вывод:** активная integration pipeline компилирует/пакует Terra, standalone Core и adapter и проверяет ConfigPack/catalog/deployment, но не вызывает явно Gradle test для WAL suites. Два overlay workflows вызывают compileJava. test-required.yml и test-full-report.yml привязаны к R16, а не к pnx-terra-standalone-integration. Следовательно, активная ветка не имеет dedicated blocking WAL-test workflow; это gap для мини-стадий 1.4/1.5.
- **CI snapshot:** на HEAD 5543fe8caa71832e41ed8294a299d41a9f160496 push runs 46996930093 (PNX Core overlay CI v2), 46996930017 (Standalone Core + Terra integration build), 46996929934 (Standalone Core overlay compile) были IN PROGRESS в момент чтения jobs. Их eventual outcomes нужно проверить отдельно; они не являются тестовым доказательством и не закрывают 1.5.
- **Результат:** CI coverage gap записан в Section 13. Source code и workflows не менялись; dedicated workflow не создавался, чтобы не перескакивать на 1.4/1.5.
- **Проверки:** exact workflow YAML и build script прочитаны на exact HEAD; это анализ конфигурации, не BUILD PASSED/TESTS PASSED.
- **Commit SHA:** report update — 579334329b4ec90b16e7aa7aa6e3c16e00923943; ledger commit будет зафиксирован последующим коммитом.
- **Дальнейшее действие:** проверить финальные outcomes текущих compile/integration runs; затем продолжить capacity analysis и определить требуемые evidence gates. Не переходить к 1.3.


### 2026-12-03 — LOG-0011 — Host-envelope and provisional global admission policy
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** CAPACITY-POLICY | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Контекст хоста:** последний сообщённый пользователем профиль на 2026-12-02 — Ryzen 7 5700X, 2 выделенных CPU cores, 4 GiB RAM, Pterodactyl/Docker. Текущие disk capacity/free space и JVM -Xmx не установлены.
- **Вывод:** 1.06 GiB scratch estimate существенен относительно reported host envelope; 4 GiB container RAM нельзя считать WAL heap budget, так как память разделяется PNX/Terra/plugins/native/direct buffers/thread stacks/cache/OS overhead. Без Xmx/direct memory и heap baseline нельзя назначить numeric safe heap cap; без свободного диска и размера volume нельзя назначить supported world count или reserve.
- **Предварительная политика (не реализована):** один крупный compaction/rebuild maintenance task на процесс до измерений; обычные shard ops отдельно ограничивать измеренным working set; disk reserve на уровне filesystem должен включать scratch, checkpoint/WAL coexistence, atomic-replacement temp и safety margin; admission должен отказывать в открытии/maintenance, если ресурс не зарезервирован, без eviction committed identities.
- **Проверки:** пользовательский ресурсный профиль взят из последнего известного сообщения 2026-12-02; source-derived scratch envelope из Section 10. Числовые глобальные лимиты не назначались без Xmx/disk evidence. Code не менялся.
- **Результат:** Section 14 фиксирует host envelope и provisional policy; mini-stage 1.2 остаётся IN PROGRESS.
- **Commit SHA:** report update — ad86d798d8376a073ed3cabcd55469a652635d9b; ledger commit будет зафиксирован последующим коммитом.
- **Дальнейшее действие:** проверить финальные текущие CI runs; получить/зафиксировать фактические host Xmx и disk free/capacity в server-readiness этапе; измерить heap/disk peaks и fault injection до закрытия 1.2. Не переходить к 1.3.


### 2026-12-03 — LOG-0012 — WAL regression inventory and execution gap
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** AUDIT | TEST-COVERAGE | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Что проверено:** validation/run-core-tests.sh и 10 основных WAL/journal test classes, включая Stage37WalRecoveryTest.
- **Вывод о наличии тестов:** test harness компилирует candidate sources/tests через javac --release 21 -Xlint:all -Werror и запускает *Test.java main classes, за исключением PNX runtime lifecycle test и PNX-specific source dependencies. Существующее покрытие включает corrupt complete frame, torn tail, sequence gap, checkpoint checksum/truncation/trailing bytes, streaming checkpoint replay, spool CRC, external merge fan-in/cleanup, rebuild после временного index publish failure и logical identity/world-key quotas.
- **Не покрыто:** persistent physical shard quota failure/reopen; pre-WAL physical shard admission; incremental 80MiB serialization bound; disk-full injection на spool/run/merge/checkpoint/marker/truncate; max-size placement/checkpoint fixtures; peak heap; multi-world working set; aggregate scratch peak; process-wide admission.
- **Execution gap:** run-core-tests.sh не вызывается workflows активной ветки. test-required.yml запускается только для R16. Следовательно, тестовые классы существуют, но нет доказательства их запуска на pnx-terra-standalone-integration.
- **CI snapshot:** предыдущие runs 46997157249 / 46997157235 / 46997157290 оставались IN PROGRESS при последней проверке; ни один не засчитан как passed. Новые документальные изменения могут вызвать заменяющие push runs; статусы проверять по exact HEAD.
- **Результат:** подробная матрица существующего покрытия и отсутствующих WAL capacity tests внесена в Section 13.1. Mini-stage 1.2 остаётся IN PROGRESS.
- **Проверки:** test harness и source/test inventories прочитаны; тесты не запускались в локальном контейнере (GitHub clone blocked by DNS resolution) и не считаются passed.
- **Commit SHA:** report update — 2accf1726f4b928b5f2c2538eb6b8df2d2442b9c; ledger commit будет зафиксирован последующим коммитом.
- **Дальнейшее действие:** завершить оценку capacity-policy baseline и получить финальный статус CI. Тестовые изменения и workflow gating оставить на мини-стадии 1.4/1.5; mini-stage 1.3 ещё не начата.


### 2026-12-03 — LOG-0013 — Operator storage envelope and global quota implications
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** CAPACITY-POLICY | OPERATOR-CONSTRAINT | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Подтверждённое оператором ограничение:** на сервере сейчас доступно 15 GB storage; оператор может увеличить объём, но абсолютный финансово приемлемый потолок — 100 GB. В контексте WAL/disk policy трактуется как дисковое пространство, не как JVM RAM; RAM/Xmx остаются отдельными неизвестными.
- **Анализ:** текущий JournalShardedIndex MAX_TOTAL_BYTES=64 GiB — локальная квота одного index root, а не глобальный серверный бюджет. Это около 64% максимального 100 GB envelope ещё до WAL/checkpoint/scratch/world data/plugins/logs/backups. Нельзя позволять этому локальному лимиту задавать реальный серверный предел.
- **Расчёт контекста:** оценка compaction scratch ~1.06 GiB составляет примерно 7.1% от текущих 15 GB или 1.1% от предельных 100 GB. Это source-derived estimate, не измеренный physical peak и не подтверждение наличия свободного места.
- **Новая policy direction:** 15 GB — начальный allocation envelope, а не навсегда жёсткий cap; 100 GB — абсолютный server ceiling, не цель расходования. Будущий process/server-wide journal quota должен быть ниже него и учитывать все world/dimension roots, committed index, WAL/checkpoint, scratch, atomic replacement headroom и non-journal server data. Большие maintenance операции — глобально сериализовать до измерений; admission по live filesystem free bytes + reserve; никакого TTL/LRU удаления committed identities.
- **Остаются неизвестными:** точные allocated/free bytes у server data volume, текущая занятость world/plugins/logs/backups, JVM -Xmx/direct memory/baseline heap, per-world journal growth, instrumented compaction peak, multi-world soak. Поэтому world-count и точный journal-only quota не назначались.
- **Дополнительная source-проверка:** runtime open() создаёт отдельный PlacementJournal на hash(world name + seed + dimension); runtime-класс не показывает process-wide registry/admission controller. JournalShardedIndex хранит per-root 64 GiB quota и atomic temp shard publication.
- **CI snapshot на HEAD 11f4fab7b8413a653aa8910a929a42cdb445d9c0:** PNX Core overlay CI v2 run 46997381710 — SUCCESS; Standalone Core overlay compile run 46997381194 — SUCCESS; Standalone Core + Terra integration build run 46997381227 — IN_PROGRESS (compile/package step). Успешные overlay compile runs не являются WAL tests и не закрывают 1.2/1.5.
- **Изменения:** добавлен Section 15 в capacity report; обновлён audited HEAD на exact branch HEAD. Ledger update фиксирует новое пользовательское ограничение. Source code, workflows, server config и другие branches не менялись.
- **Статус:** mini-stage 1.2 остаётся IN PROGRESS. Mini-stage 1.3 NOT STARTED.
- **Дальнейшие действия:** продолжить source-level capacity analysis и определить тестируемую глобальную storage admission model; собрать оставшиеся host/runtime measurements в соответствующих acceptance этапах. Не переходить к 1.3.


### 2026-12-03 — LOG-0014 — Proved retained-history checkpoint payload bound
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-BOUND | CAPACITY-ANALYSIS | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Проверенные исходники:** JournalCheckpoint.java, PlacementJournal.java, JournalEvent.java, PlacementRecord.java; точные source blob SHAs зафиксированы в GitHub tree для audited branch HEAD.
- **Доказательство:** retained history ≤450,000 events; placements ≤25,000 и aggregate encoded placement payload ≤64 MiB. В checkpoint non-placement event максимален для ChunkApplied: type 1 + sequence 8 + world-key length 4 + world key 256 + chunk coordinates 8 + digest length 4 + digest 64 =345 bytes. Остальные anchor events ≤277 bytes. Следовательно non-placement events ≤425,000.
- **Консервативная верхняя оценка:** 64 MiB placement payload +425,000×345 bytes +12 bytes checkpoint payload prefix =213,733,876 bytes =203.83 MiB. Checkpoint payload cap=256 MiB; запас=54,701,580 bytes =52.17 MiB. Оценка игнорирует более строгие ограничения identity bytes и per-kind identity counts, поэтому остаётся консервативной.
- **Вывод:** текущие retained-event/placement ceilings source-level гарантируют, что валидная retained history сама по себе не должна превысить 256 MiB checkpoint payload. Это SOURCE-BOUNDED, не runtime measurement. Heap peaks у Snapshot/read compatibility APIs и disk coexistence двух checkpoint temp files остаются отдельными рисками.
- **Проверки:** исходники и кодировки событий прочитаны; арифметика проверена; тесты не запускались, runtime не запускался.
- **Результат:** Section 16 добавлен в отчёт. Mini-stage 1.2 остаётся IN PROGRESS; мини-стадия 1.3 NOT STARTED.
- **Дальнейшие действия:** продолжить аудит transient heap и shard serialization, global admission, disk-failure/recovery evidence. Не начинать 1.3.


### 2026-12-03 — LOG-0015 — Shard read/write transient heap amplification
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | HEAP-AMPLIFICATION | RISK-PRIORITY | DOCS.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md; PROJECT_EXECUTION_LEDGER_10_STAGES.md.
- **Проверенный исходник:** JournalShardedIndex.java на active integration branch; функции readShard(), get(), put(), putIfAbsent(), forEach(), publishShard().
- **Read path:** readShard() использует Files.readAllBytes() до 80 MiB, затем создаёт отдельные byte[] для значений и TreeMap. Encoded file и decoded value arrays coexist во время parsing. get() дополнительно клонирует результат (до64MiB), put/putIfAbsent клонируют входное значение, forEach клонирует передаваемые значения.
- **Conservative byte-array illustration:** до ~80MiB encoded file +~80MiB decoded value bytes +~64MiB get() clone = ~224MiB до TreeMap/key/object overhead. Это не measured heap peak.
- **Write path:** publishShard() сериализует все entries в ByteArrayOutputStream, вызывает toByteArray(), и только после этого проверяет MAX_SHARD_BYTES=80MiB. Локальные caps 4,096 entries и 64MiB/value не обеспечивают incremental aggregate cap; их формальный суммарный предел значений 256GiB до key/framing overhead. Это component-level envelope, не утверждение о достижимом валидном PlacementJournal state: caller logical quotas ограничивают нормальные данные.
- **Риск:** при oversize output возможны allocation pressure/OOM до intended IOException. Во время сериализации TreeMap values остаются live, ByteArrayOutputStream и его toByteArray copy сосуществуют.
- **Требование к 1.3:** incremental encoded-byte admission до записи каждого entry, предпочтительно bounded streaming в temp FileChannel, сохраняя CRC/atomic move; boundary/cleanup tests ровно на 80MiB и 1 byte over, large-value и many-small-values cases.
- **Результат:** Section 17 добавлен. Source code не менялся, тесты и heap profile не запускались. Mini-stage 1.2 остаётся IN PROGRESS; mini-stage 1.3 NOT STARTED.
- **Дальнейшие действия:** продолжить аудит global budget/recovery failure ordering и определить полный measurable acceptance envelope; не начинать 1.3.


### 2026-12-03 — LOG-0016 — Per-world index/WAL source bounds; process-wide maintenance gap; torn-tail evidence accumulation
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-BOUND | MULTI-WORLD-CONCURRENCY | RECOVERY-EVIDENCE-RETENTION | DOCS.
- **Проверенные исходники:** PlacementJournal.java, JournalShardedIndex.java, PnxGenerationJournalRuntime.java, JournalEventSpool.java, JournalEventExternalCompactor.java; active source baseline HEAD 11f4fab7b8413a653aa8910a929a42cdb445d9c0 (документальные коммиты после него исходники не меняли).
- **Полный inventory index families:** placements, entity-owners, targets, started-anchors, completed-anchors, applied-chunks (6 семейств).
- **Индексная верхняя граница:** с учётом всех retained count/byte limits, кодирования ключей Base64URL, 8-byte entry framing и 20-byte shard header/trailer получено ≤211,228,870 bytes ≈201.44 MiB на один валидный world journal root. Состав расчёта записан в Section 18. Это source-bound, не измерение. Не включены FS metadata, allocation rounding, torn evidence и временные файлы.
- **Сопоставление:** текущий MAX_TOTAL_BYTES=64 GiB на один index root примерно в 325 раз больше логического верхнего предела валидного состояния. Это defensive quota, не полезный sizing target. MAX_SHARD_BYTES=80 MiB остаётся отдельным локальным ограничением; hash skew/крупные colliding records могут вызвать ранний fail-closed до aggregate bound. Атомарная замена может добавить временный shard до80MiB поверх committed index.
- **WAL upper bound:** max25k placement frames с aggregate payload≤64MiB и 12-byte frame overhead; ещё≤425k non-placement events, каждый до346-byte payload +12-byte framing. Получено 219,558,864 bytes ≈209.39 MiB на WAL до compaction. Checkpoint/WAL coexistence ~413.22 MiB до прочих временных файлов.
- **Multi-world concurrency:** runtime строит отдельный WAL path на hash(world name+seed+dimension); per-WAL OS FileLock и per-instance locks исключают одновременное владение одним WAL, но нет process-wide maintenance semaphore/global disk quota manager. Разные миры могут одновременно выполнять recovery/compaction; ~1.06GiB scratch estimate поэтому мультиплицируется числом одновременных maintenance tasks.
- **Новый recovery storage risk:** preserveTornTail() создаёт sibling <wal>.torn-<offset> с suffix collision retries до10,000, force-ит evidence и затем WAL truncates. Эти файлы находятся вне scratch directory и не удаляются startup cleanup; cumulative bytes/count не ограничены. Один файл ≤примерно maximum WAL frame; много interruption offsets могут дать unbounded cumulative evidence footprint. Автоматическое удаление недопустимо без verified archival/retention policy.
- **Политика:** разделить authoritative WAL/checkpoint/evidence, derived shards, publication headroom, maintenance scratch и non-journal server data. Добавить process-wide maintenance admission (initially one large recovery/compaction/rebuild at a time), global disk budget/reservation, torn-evidence inventory and archive-before-prune workflow. Не назначать supported world count до measurement/soak.
- **CI snapshot:** на HEAD ad8bd2ea21be79c752d59b22b77c5919592ba4e2 Core overlay compile и Core overlay CI v2 завершились SUCCESS; Standalone Core + Terra integration build оставался IN_PROGRESS на шаге Compile Terra/Core/adapter. Ни один из этих runs не исполняет candidate WAL test suite, поэтому 1.2 не закрывается.
- **Проверки:** source inspection + арифметика; no tests, no heap/disk profile, no server runtime. Branch HEAD перед документальными изменениями проверен и равнялся ad8bd2ea21be79c752d59b22b77c5919592ba4e2; protected refs не менялись.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md (Sections 18–19); PROJECT_EXECUTION_LEDGER_10_STAGES.md (LOG-0016).
- **Статус:** mini-stage 1.2 IN PROGRESS; mini-stage 1.3 NOT STARTED.
- **Дальнейшие действия:** продолжить acceptance review по recovery evidence lifecycle, проверить итог CI, зафиксировать полный global admission design и остающиеся обязательные измерения/fault-injection. Не переходить к 1.3.


### 2026-12-03 — LOG-0017 — Corrected per-world index bound and proved per-family shard ceilings
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** ARITHMETIC-CORRECTION | SOURCE-BOUND | SHARD-CAPACITY.
- **Причина уточнения:** при первом расчёте weighted anchor-key term была учтена только одна копия identity key, хотя каждый уникальный anchor хранится и в started-anchors, и в completed-anchors. Повторный аудит формулы исправил это на worst-case weight 2× для anchor identities.
- **Исправленный общий index bound:** key term ≤(8/3 ×32MiB)+17×(2×100,000+100,000)=94,578,486 bytes; с остальными семействами общий предел ≤211,228,870 bytes ≈201.44 MiB. Следовательно 64GiB quota ≈325.3× выше source-derived valid-state bound. В предыдущем сообщении пользователю предварительная оценка ~159MiB была занижена; она заменена в отчёте/журнале корректным значением.
- **Уточнение 80MiB shard cap:** доказано по каждому из шести index families, что полный семейный payload+framing+максимальные shard headers/trailers остаётся ниже80MiB даже если все family entries окажутся в одном shard. Поэтому прежнее предположение, что hash skew сам по себе может превысить 80MiB при валидном состоянии, снято. Максимум — placements 68,990,784 bytes≈65.79MiB. Таблица/доказательство в Section20.
- **Остающийся heap risk:** publishShard() удерживает decoded TreeMap, сериализует family shard в ByteArrayOutputStream и затем копирует toByteArray(); для максимального placements family два сериализованных буфера могут кратковременно занимать около131.5MiB, не считая map/record/PNX heap. Это source-derived allocation illustration, не measured live heap.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md (corrected Section18, added Section20); PROJECT_EXECUTION_LEDGER_10_STAGES.md (LOG-0017).
- **Проверки:** арифметика пересчитана независимо; исходные count/byte caps и все шесть family encodings сверены с source. Тесты/heap profile не запускались.
- **Статус:** mini-stage 1.2 IN PROGRESS; mini-stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0018 — Placement intent object-graph and serialization amplification
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | HEAP-AMPLIFICATION | MEMORY-ADMISSION.
- **Проверенные исходники:** PlacementRecord.java, BlockWrite.java, BlockEntityIntent.java, EntitySpawnIntent.java, PhysicsIntent.java, PlacementJournal.java, JournalEventSpool.java, JournalShardedIndex.java.
- **Установлено:** BlockWrite, BlockEntityIntent и EntitySpawnIntent клонируют payload в constructor и повторно клонируют через accessors при сериализации. PlacementRecord делает List.copyOf для intent lists и допускает до2,000,000 BlockWrite, 2,000,000 PhysicsIntent, 65,536 BlockEntityIntent и 65,536 EntitySpawnIntent при общем encoded placement ceiling 64MiB. Encoded byte count не включает object headers, per-intent byte[] headers, list reference arrays и alignment.
- **Append copy path:** encodePlacement -> WAL payload array -> повторная serialization в JournalEventSpool.append() (ByteArrayOutputStream + toByteArray) -> clone в JournalShardedIndex TreeMap -> shard serialization (ByteArrayOutputStream + toByteArray). appendFrame() payload пишет напрямую без дополнительного full-frame copy. Несколько стадий удерживают PlacementRecord/input arrays, WAL payload, cloned index values и serialization buffers в overlapping lifetimes.
- **Вывод:** 64MiB encoded payload ceiling не является heap ceiling. Два placement с похожим encoded размером могут иметь существенно разный heap footprint при миллионах мелких intents против нескольких крупных. Нельзя вывести безопасный -Xmx или точный peak heap из текущих serialized limits.
- **Требования к measurement:** целевой JVM/version, -Xmx, MaxDirectMemorySize, container memory limit; heap/allocation profiles для millions of tiny writes, mixed block+physics, entities и near64MiB payload; concurrent multi-world append + GC/native memory. Рассмотреть aggregate intent-count/estimated-object-memory admission.
- **Изменённые пути:** STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md (Section21); PROJECT_EXECUTION_LEDGER_10_STAGES.md (LOG-0018).
- **Проверки:** static source inspection; no heap profile, no tests, no runtime. Source code unchanged.
- **Статус:** mini-stage 1.2 IN PROGRESS; mini-stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0019 — External compactor serialization churn and run heap-bound gap
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | ALLOCATION-AMPLIFICATION | HEAP-BOUND-GAP | DOCS.
- **Проверенные исходники:** `JournalEventExternalCompactor.java` (blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`), `JournalEventSpool.java` (blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`), `JournalCheckpoint.java` на active integration branch.
- **Установлено:** `encodedLength(event)` вызывает полную сериализацию в `ByteArrayOutputStream` и `toByteArray()`, хотя нужен только размер. При последующем flush `writeRecord()` повторно кодирует тот же event и создаёт ещё один полный encoded byte array. Аналогичный measure-then-encode pattern используется при построении identity и sequence runs; merge levels повторяют encoding.
- **Важное уточнение:** два массива не обязательно одновременно live: первый после возврата length measurement уже не удерживается вызывающим кодом. Риск — лишний allocation/GC churn при живом decoded event object graph, а не доказанный одновременный 128 MiB пик.
- **Run bound:** 16,384 records и ~64 MiB encoded bytes ограничивают сериализованный объём run buffer, но не Java heap: buffer держит decoded JournalEvent objects; encoded size не учитывает intent object graphs, arrays, headers/alignment. Одиночный event может достигать 64 MiB. Fan-in=2 ограничивает число активных readers, но не размер decoded PlacementRecord каждого reader.
- **Read path:** `RunReader.next()` сначала читает целиком encoded payload byte array, затем декодирует event; при placement decode encoded bytes временно сосуществуют с decoded object graph/payload arrays.
- **Рекомендации к последующей стабилизации:** counting output stream вместо encode-for-length; bounded streaming run writer с incremental CRC; heap-aware event admission (intent counts + payload bytes + calibrated object overhead); tests for length equivalence, 64 MiB boundary, cleanup and allocation profile.
- **Изменённые пути:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` (Section 22); `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0019).
- **Проверки:** static source audit; no source changes, no tests, no heap/disk profile, no server runtime.
- **CI snapshot:** on HEAD `302122c36041a9d405f2fe58ab9755d27551da0e`, Core overlay CI v2 run `46999283699` SUCCESS; standalone Core overlay compile run `46999283696` SUCCESS; full Core+Terra integration run `46999283757` still IN_PROGRESS. Its source checkout/provenance, dependency checkouts, Java setup and ConfigPack migration/catalog generation steps completed; Terra/Core/adapter compile step remained in progress. These jobs do not execute the candidate WAL regression suite.
- **Статус:** mini-stage 1.2 IN PROGRESS; mini-stage 1.3 NOT STARTED.
- **Следующий шаг:** продолжить acceptance review global storage/memory admission and failure recovery; получить завершённый CI result and required measured/fault-injection evidence. Не переходить к 1.3.


### 2026-12-03 — LOG-0020 — Exact-HEAD CI outcomes and acceptance boundary
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** CI-EVIDENCE | ACCEPTANCE-BOUNDARY | DOCS.
- **Проверенный HEAD до записи:** 11f4fab7b8413a653aa8910a929a42cdb445d9c0 на `pnx-terra-standalone-integration`.
- **Повторная проверка workflow runs для exact HEAD:**
  - Run 46997381227, Standalone Core + Terra integration build: **CANCELLED**. Проверки provenance, checkout pinned Core/Terra/adapter/Config, setup Java, ConfigPack migration/catalog generation и применение Stage 1–48 прошли. Ключевой шаг `Compile Terra, standalone Core and PNX-Terra adapter` был отменён. Следовательно, интеграционная сборка не имеет результата PASS или FAIL; она CANCELLED.
  - Run 46997381710, PNX Core overlay CI v2: **SUCCESS**; это compile-only gate, WAL regression suite не запускается.
  - Run 46997381194, Standalone Core overlay compile: **SUCCESS**; это compile-only gate, WAL regression suite не запускается.
- **Что это меняет:** две узкие Core overlay компиляции подтверждены успешно. Полная совместная компиляция Terra + standalone Core + adapter остаётся НЕПОДТВЕРЖДЁННОЙ из-за отмены decisive compile step. Отменённый run не трактуется как compile failure и не трактуется как успех.
- **Тестовая граница:** ни один из трёх runs не исполнял `validation/run-core-tests.sh`, focused WAL mains, disk-full/fault-injection, heap profiling или multi-world soak. R16-only `test-required.yml` не является доказательством для active branch.
- **Изменённые пути:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` (Section 23); `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0020).
- **Проверки:** exact-head workflow runs и job steps прочитаны из GitHub Actions. Production source не менялся; сервер не запускался.
- **Статус:** mini-stage 1.2 IN PROGRESS; mini-stage 1.3 NOT STARTED. CI review уточнён, но acceptance evidence недостаточно для закрытия 1.2.
- **Следующие обязательные доказательства:** измерить target JVM Xmx/direct memory и actual filesystem free/used; провести heap/disk profiling для append, shard IO, recovery и compaction; fault-inject disk-full/publication/recovery; доказать global maintenance/disk admission; получить full integration compile/package и запустить focused WAL regression suite на этой ветке.


### 2026-12-03 — LOG-0021 — Compactor, spool, cleanup and runtime lifecycle audit; provisional global storage policy
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | CAPACITY-POLICY | FAILURE-PATH | DOCS.
- **Проверка перед изменениями:** рабочая ветка `pnx-terra-standalone-integration` имела HEAD `e2a7365645e2f7d3208fa732d89e86fb053e99a1`; проверены Git refs. Защищённые ветки остались `pnx-core-standalone` @ `94366754702c88cdeea4a2f6316a6785c1099251` и `R16` @ `b2a0b05aba07e1a467d41e6ab6782edcef14bbc0`. Обе не изменялись.
- **Проверенные исходники и blob SHA:** `JournalEventExternalCompactor.java` — `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`; `JournalEventSpool.java` — `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalShardedIndex.java` — `b3c08541e19036070a79efebf0d217b4097a164a`; `PlacementJournal.java` — `4f515a66a63ef7eb93ed038491ed271472614b2d`; `PnxGenerationJournalRuntime.java` — `15070c978e087cfbd54812c9fce787f1cf1c6daf`.
- **Что выяснено:**
  1. `JournalEventExternalCompactor.encodedLength()` полностью кодирует событие в `ByteArrayOutputStream`, делает `toByteArray()` и использует только длину; `flushRun()/writeRecord()` затем кодируют то же событие повторно. Это создаёт ненужную полную аллокацию и GC churn; 16,384 records /64 MiB encoded run не ограничивают heap object graph.
  2. `JournalEventSpool` имеет собственный guard 5,000,000 событий /16 GiB /64 MiB на событие, но сериализует каждую запись через BAOS + `toByteArray()` и не резервирует место на реальном filesystem. 16 GiB — не защита для диска 15 GB.
  3. `JournalEventExternalCompactor` cleanup `finally` выполняет `deleteRuns(identityRuns)`, `deleteRuns(sequenceRuns)` и удаление dedup spool последовательно; исключение первого удаления прерывает последующие попытки очистки. Требуется независимая best-effort cleanup с aggregation suppressed failures и учётом оставшихся файлов.
  4. `JournalShardedIndex.MAX_TOTAL_BYTES=64 GiB` — quota только одного root. `totalBytes` измеряется локально; несколько world roots не координируются. `readShard()` делает `Files.readAllBytes()`, а `publishShard()` удерживает TreeMap и сериализационные копии одновременно.
  5. `PnxGenerationJournalRuntime.close()` ждёт до 60 секунд активные finalization/persist операции. При timeout/interruption WAL close не происходит; runtime остаётся CLOSING, lock остаётся удержан до последующего успешного close или завершения процесса. Это fail-closed, но может блокировать повторное открытие того же world/dimension.
- **Предложенная политика:** в Section 25 документа определены global filesystem reserve `R=max(2 GiB,20% volume)`, одна крупная maintenance operation одновременно, scratch/publication reservation `S=1.5 GiB` (provisional: source-derived ~1.06 GiB + margin), global committed journal ceiling `J=min(20% volume,max(0,usableFreeBytes-R-S))`, учёт WAL/checkpoint/torn evidence/shards в J, per-root index cap около320 MiB, запрет тихого удаления torn-tail evidence и удержание reservation при cleanup failure. Это policy proposal, не реализованный механизм и не runtime guarantee; world-count не заявляется.
- **Изменённые пути:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` (Sections 24–26); `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0021).
- **Причина:** закрыть source-level пробелы по фактической аллокации компактора, spool disk accounting, cleanup failure, multi-root quota и lifecycle lock retention; сформулировать единый policy envelope под 15 GB начального /100 GB максимального volume.
- **Проверка:** exact Git refs и source blobs прочитаны; findings привязаны к текущим реализациям. Никакой production source не изменён. Тесты, heap/disk profile и fault injection не запускались; сервер не запускался.
- **Статус:** mini-stage 1.2 остаётся IN PROGRESS. Причина незакрытия: нет target-host heap profile, disk-pressure/fault-injection evidence, реализованного и проверенного process-wide admission, а последний полный integration run был CANCELLED на compile step. Mini-stage 1.3 остаётся NOT STARTED.
- **Следующие обязательные доказательства:** измерить фактические JVM flags/heap/native memory и filesystem occupancy; реализовать/проверить global quota/admission на отдельной стадии стабилизации; добавить/выполнить cleanup, timeout/retry и disk-full tests в соответствующих тестовых мини-стадиях; добиться полного integration build и focused WAL suite.


### 2026-12-03 — LOG-0022 — End-of-pass Stage 1.2 acceptance gate
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** ACCEPTANCE-REVIEW | DOCS | BLOCKER-REGISTER.
- **Перед записью:** active branch HEAD был `d7057c20031cadb0a72de236c7e012bbbe3cf023`; refs `pnx-core-standalone` и `R16` оставались на подтверждённых SHA и не менялись.
- **Что завершено в этом заходе:** повторная проверка refs; углублённый аудит compactor/spool/shard/index/runtime close; документирование новых failure paths; формирование provisional global disk policy для 15–100 GB; end-of-pass acceptance matrix в Section 27 отчёта.
- **Проверка CI:** запрос workflow runs для документационного HEAD `d7057c20031cadb0a72de236c7e012bbbe3cf023` вернул пустой список. Следовательно, этот HEAD не имеет нового push-CI evidence. Последняя проверенная полная integration run `46997381227` была CANCELLED на compile step; два прежних overlay compile runs были SUCCESS, но WAL suite не запускали.
- **Результат по критериям:** logical limits / major in-memory growth paths / checkpoint-compaction-retention-recovery source-audited; global storage policy designed but NOT IMPLEMENTED; heap peak NOT MEASURED; disk peak/disk-full fault injection NOT RUN; process-wide multi-world admission NOT IMPLEMENTED/TESTED; active-branch WAL regression suite NOT RUN; full Terra+Core+adapter build NOT VERIFIED.
- **Изменённые пути:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` (Section 27); `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0022).
- **Статус мини-стадии:** **1.2 IN PROGRESS — NOT CERTIFIED.** Статический аудит и проектирование политики существенно завершены, но нельзя закрыть мини-стадию без target JVM/heap measurements, filesystem/disk-pressure evidence, fault-injection, global admission proof, WAL tests and full integration compile/package. Не выдавать source audit за TESTS PASSED или BUILD PASSED.
- **Последовательность:** mini-stage 1.3 NOT STARTED; никакие изменения production source не вносились, поскольку это уже работа следующей мини-стадии. Сервер не запускался.
- **Что требуется для реального закрытия:** доступ к целевому runtime для фиксации Java version, `-Xmx`, MaxDirectMemorySize, cgroup memory and filesystem occupancy; контролируемый profiler/disk-pressure/fault-injection harness; реализация global admission в разрешённой мини-стадии; запуск WAL tests и повтор полной интеграционной сборки на active branch.


### 2026-12-03 — LOG-0023 — Audit metadata reconciliation
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** DOCS-CORRECTION | TRACEABILITY.
- **Проверка перед изменением:** HEAD `5599d2268a7ba5b7906f6c1b3e1686c93411be1c`; protected refs unchanged.
- **Что исправлено:** заголовок WAL report уточнён: `11f4fab...` обозначен как исходный baseline предыдущего аудита, `e2a736...` — как follow-up source audit, `5599d...` — как documentation HEAD на момент end-of-pass review. Это устраняет впечатление, что Section 24–27 проверялись на старом source HEAD.
- **Изменённые пути:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` header; `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0023).
- **Проверка:** проверено наличие всех трёх SHA в документе и соответствие журналу; никаких source changes, tests or server runs.
- **Статус:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0024 — Documentation snapshot label clarification
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** DOCS-CORRECTION | TRACEABILITY.
- **Проверка перед изменением:** active branch HEAD `19bafcb10bc75554ce13003e00fb4f632563361f`; protected refs unchanged.
- **Изменение:** в WAL report label `Latest documentation HEAD` заменён на `Documentation HEAD at acceptance-gate snapshot`, поскольку последующий commit LOG-0023 менял только traceability metadata/ledger. SHA `5599d...` остаётся корректным для указанного исторического snapshot, но не заявляется как текущий branch HEAD.
- **Изменённые пути:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` header; `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0024).
- **Проверка:** exact text replacement applied; no source changes/tests/server.
- **Статус:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0025 — Stage 1.2 resumed: current HEAD/source revalidation and host facts
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-REVALIDATION | HOST-CONSTRAINTS | DOCS.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration` находится на HEAD `f101ef9c396f3d995e76374d52e4024a9dfd70ef`. Рабочая ветка подтверждена через GitHub branch API. Защищённые ветки `R16` и `pnx-core-standalone` не изменялись.
- **Повторно проверенные исходники на текущем HEAD:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java` (blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`), `JournalEventSpool.java` (blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`), `JournalShardedIndex.java` (blob `b3c08541e19036070a79efebf0d217b4097a164a`) и `PlacementJournal.java`.
- **Подтверждено:** ранее найденные проблемы остаются в текущем source tree: compactor вычисляет encoded length через полную сериализацию в byte array; затем повторно кодирует event для записи; scratch cleanup выполняется последовательными вызовами из finally и может остановиться после первой ошибки удаления. Указанные исходные файлы имеют те же blob SHA, что и в предыдущем source audit; это не новые исправления и не свидетельство их устранения.
- **Пользовательские сведения о целевом хосте (не считались независимым runtime-измерением):** заявлена Java 25; диск заявлен как 100 GB total и менее 500 MB used. Значения `-Xmx`, `MaxDirectMemorySize`, cgroup/container memory limit не известны. Пользователь сообщил, что не может выполнить диагностические команды; поэтому эти параметры остаются UNKNOWN/BLOCKED, а не предполагаются по выделенному тарифу или объёму диска.
- **Важная граница:** сведения о диске не подтверждают filesystem mount, реально доступный контейнеру, usable free bytes, quota или свободное место во время compaction. Java 25 не подтверждает фактические JVM flags процесса PNX. Ни один сервер или диагностический процесс не запускался.
- **Изменённые пути:** `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0025).
- **Проверка:** exact branch HEAD, ledger blob и текущие source blobs прочитаны через GitHub. Производственный код не менялся; тесты, heap/disk profile, fault injection и full integration build не запускались.
- **Статус:** mini-stage 1.2 IN PROGRESS — NOT CERTIFIED; mini-stage 1.3 NOT STARTED. Следующий безопасный шаг — уточнить и документировать ограничения измерений, продолжить source-level acceptance review без фиктивных значений и не переходить к production fixes до мини-стадии 1.3.


### 2026-12-03 — LOG-0026 — Target-host constraints added to Stage 1.2 report
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** DOCS-UPDATE | HOST-MEASUREMENT-BOUNDARY.
- **Проверка перед изменением:** после LOG-0025 активная ветка продолжила работу на `pnx-terra-standalone-integration`; изменение отчёта выполнено отдельным последовательным commit.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 28.
- **Содержание:** записаны сообщённые пользователем Java 25 и диск 100 GB total / менее 500 MB used; неизвестные `-Xmx`, `MaxDirectMemorySize`, cgroup/container memory limit оставлены UNKNOWN. Явно отмечено, что сведения пользователя не являются независимым runtime-измерением и не доказывают доступность всего диска контейнеру, отсутствие quota или реальный free-space во время compaction. Зафиксировано, что пользователь не может выполнить диагностические команды.
- **Причина:** сохранить фактические исходные данные для sizing, не вынуждая пользователя выполнять недоступные действия и не выводя heap/disk guarantees из неполных сведений.
- **Проверка:** Section 28 повторно прочитан из GitHub и проверен на наличие всех ключевых ограничений; report commit `03094fc6ffc422fcaaeb70a4acd4ee2ea562ce94`. Никаких production source/config/test/CI изменений не было; сервер и профилировщики не запускались.
- **Риски / блокеры:** JVM memory envelope, container limit, filesystem mount/quota, usable free space, heap peak, scratch peak и disk-full behavior по-прежнему не измерены. Глобальный admission не реализован и не проверен. Full integration build и focused WAL tests не подтверждены.
- **Статус:** mini-stage 1.2 IN PROGRESS — NOT CERTIFIED; mini-stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0027 — Checkpoint publication scratch peak re-audit
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | DISK-PEAK | CHECKPOINT-PUBLICATION.
- **Проверенные исходники на active HEAD:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalCheckpoint.java` (blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`), совместно с ранее проверенными `JournalEventExternalCompactor.java` и `JournalEventSpool.java`.
- **Новое уточнение:** checkpoint payload ограничен 256 MiB и пишется сначала в отдельный `payloadTemporary`. Затем код копирует весь payload в отдельный same-directory `temporary` publication file, добавляя 12-byte header и 32-byte SHA-256; только после этого выполняется atomic replace destination. Следовательно, до rename одновременно существуют payloadTemporary и publication temporary: checkpoint publication требует до примерно 512 MiB scratch-файлов (плюс малые буферы/метаданные). Старый destination checkpoint сохраняется до atomic replace и одновременно занимает committed storage. Это не 256 MiB scratch, а два полных encoded payload экземпляра на filesystem.
- **Ограничение вывода:** это верхняя граница только для пары checkpoint temporaries по их собственному file-size guard. Она не включает concurrent compactor run files, deduplicated spool, sequence runs, WAL, index temporary shard, старый checkpoint, другие world roots или unrelated server data. Нельзя считать 512 MiB полной общей scratch peak.
- **Проверка реализации:** `MAX_CHECKPOINT_BYTES=256*1024*1024`; `writeAtomically()` создаёт payloadTemporary, затем temporary, копирует payload через 64 KiB buffer и публикует atomic move. Путь `readEach()` остаётся streaming/two-pass; публичный `read()` материализует ArrayList и затем Snapshot/List.copyOf, поэтому read() имеет отдельный transient heap риск.
- **Изменённые пути:** только `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0027); report update следует отдельным commit.
- **Проверки:** static source inspection на exact branch HEAD; никаких тестов, disk profiling, fault injection или server runtime. Source unchanged.
- **Статус:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0028 — Checkpoint scratch-peak finding added to WAL report
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** DOCS-UPDATE | DISK-PEAK-ACCOUNTING.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 29.
- **Изменение:** задокументирован точный двухфайловый путь checkpoint publication: payloadTemporary до 256 MiB плюс отдельный publication temporary до 256 MiB с header/hash; до atomic rename они сосуществуют и требуют примерно 512 MiB scratch. Старый checkpoint destination также остаётся на диске до rename и учитывается как committed storage. Разделены streaming `readEach()` и materializing `read()` с transient list-copy риск.
- **Причина:** уточнить компонентную верхнюю границу scratch usage и не недооценить дисковую потребность checkpoint publication при глобальном admission planning.
- **Проверка:** Section 29 повторно прочитан из GitHub; проверены ключевые утверждения о 512 MiB и readEach. Report commit `6a53a34e71c4982663ad6fa6b960cfb67d894ada`. Production source не изменён; тесты, disk profile, fault injection и сервер не запускались.
- **Оставшиеся риски:** общая compaction scratch peak по всем классам файлов не измерена; provisional 1.5 GiB scratch envelope не подтверждён; target filesystem/quota и JVM heap envelope неизвестны; global admission отсутствует; WAL regression suite и full integration build не подтверждены.
- **Статус:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0029 — WAL regression-test inventory and exact-HEAD audit kickoff
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | TEST-INVENTORY | SCOPE-CHECK.
- **Проверка:** активная ветка подтверждена как `pnx-terra-standalone-integration`, HEAD до записи `06a87dbf511a9f19afd215527aa7cd0abcd2c183`. Получен recursive Git tree этого exact commit.
- **Найденные тестовые исходники:** `JournalCheckpointTest.java`, `JournalShardedIndexTest.java`, `PlacementJournalCompactionTest.java`, `PlacementJournalEncodingLimitTest.java`, `PlacementJournalPoisonedFailClosedTest.java`, `PlacementJournalRetentionLimitTest.java`, `PnxGenerationJournalRuntimeLifecycleTest.java`, а также более ранние Stage16/22/27 tests.
- **Наблюдение:** наличие test files в дереве не доказывает, что они подключены к текущему CI source set, выполняются на active branch или покрывают failure-injection/global admission. Это предстоит проверить чтением тестов и workflow, а не считать тесты пройденными.
- **Изменённые пути:** только `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0029), предварительная фиксация проверки до последующих изменений.
- **Результат:** source/test inventory получен; test execution status остаётся NOT VERIFIED. Production code не менялся, сборка/сервер не запускались.
- **Статус:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0030 — WAL test coverage and CI wiring audit
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** TEST-SOURCE-AUDIT | CI-WIRING | PRE-DOC-CHANGE.
- **Проверенные файлы и blob SHA:** `JournalCheckpointTest.java` (`1c4192ff06e4023360d2466d9189dbd1197b151a`), `JournalShardedIndexTest.java` (`7431a0ef849a77d3fa86f327f5704ba1857a0de6`), `PlacementJournalCompactionTest.java` (`4f9a18c4bf3cd26a622c0db87f831c2b93967f27`), `PlacementJournalRetentionLimitTest.java` (`55df73370042be8c3792c9fe28d4d98b892b60d4`), `PlacementJournalEncodingLimitTest.java` (`c5ee74bd69810975324053064dbed10caffca2c7`), `PnxGenerationJournalRuntimeLifecycleTest.java` (`d6702c6d67143732d6dacbee1051a341e076cd4f`), `validation/run-core-tests.sh` (`da738b1e26cbaa51e60f1ad6d1d3a441eaaed860`), `.github/workflows/standalone-terra-compat.yml` (`cb943260147dcd91ddddc0981f661bc7c02d61a7`).
- **Подтверждённое покрытие в исходниках тестов:** checkpoint roundtrip/tamper/truncation/atomic replacement/streaming/trailing bytes; spool CRC corruption and append-after-replay; external compactor duplicate collapse, sequence ordering and bounded multi-pass merge; sharded index recovery/corruption/stale temp cleanup; compaction checkpoint/WAL-tail/crash marker recovery; selected WAL-index publish fault; retained-event/identity/encoding bounds; runtime lifecycle test exercises failed save retention, concurrent target rejection and graceful close drain.
- **Критическое ограничение test runner:** `run-core-tests.sh` compiles source+tests with `javac --release 21 -Xlint:all -Werror`, but explicitly excludes `PnxGenerationJournalRuntime.java` and `PnxGenerationJournalRuntimeLifecycleTest.java`, along with PNX adapter classes. It then executes discovered `*Test.java` main classes except lifecycle and Level lifecycle tests. Therefore this runner cannot validate runtime close timeout or PNX-bound integration. Its existence is not evidence that it has been run on this HEAD.
- **CI wiring:** `standalone-terra-compat.yml` performs full Terra/Core/adapter compile and packaging, but the inspected workflow contains no invocation of `validation/run-core-tests.sh` and no separate WAL-test step. The R16 `build.yml` is branch-scoped to R16 and is not the active branch's test evidence.
- **Missing acceptance evidence/coverage:** no test was found for cleanup deletion failure preserving a global reservation/visible leak record; no global multi-world admission coordinator/concurrency test; no actual filesystem free-space/quota/disk-full fault injection; no measured heap/direct/native peak; and no CI evidence that the WAL main-based test classes execute on active branch. The current tests cover local component failure paths but not the complete resource policy.
- **Изменённые пути:** только `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0030), запись аудита до обновления аналитического отчёта.
- **Проверка:** exact-HEAD tree and file blobs inspected; no workflow dispatched, no build/test/server execution. Production sources unchanged.
- **Статус:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0031 — WAL test/CI coverage findings committed to Stage 1.2 report
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** DOCS-UPDATE | POST-CHANGE-VERIFICATION | ACCEPTANCE-GAP.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 30.
- **Содержание:** оформлена матрица реального source-level покрытия WAL tests; зафиксировано, что generic runner исключает PNX runtime lifecycle source/test и adapter-bound classes; active `standalone-terra-compat.yml` не запускает этот runner; R16 workflow не является evidence для активной ветки; перечислены отсутствующие global admission, cleanup failure reservation, filesystem-full, heap profiling и executed CI proofs.
- **Проверка после изменения:** повторно прочитаны Section 30, execution ledger и active branch ref. Подтверждены report blob `71c4be37c8cef5caddd98701fb3b205a353e79ec`, report commit `a9524c1b972d70aa6e7f5c0d5176ba4b2323fe67`; проверены упоминания runner, global admission и LOG-0030. Следующий ledger update фиксирует завершение этого документального прохода.
- **Что реально выполнено:** source/test/CI static audit и документация. Не запускались build, tests, CI workflow, PNX server, disk-full injection или JVM profiler. Production code/workflows не менялись.
- **Итог мини-прохода:** аудит тестов и CI wiring задокументирован, но acceptance gaps остаются. Mini-stage 1.2 **IN PROGRESS — NOT CERTIFIED**; 1.3 **NOT STARTED**. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Блокеры:** global multi-world admission отсутствует/не доказан; host JVM/container limits неизвестны; filesystem quota/free-space не измерены; disk-full/cleanup-failure injection отсутствует; WAL test runner и full integration build не выполнены на этом HEAD.


### 2026-12-03 — LOG-0032 — Global WAL admission source audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | GLOBAL-ADMISSION | PER-WORLD-BOUNDARY.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `fdb6ebace6df3ab3aa270c8991f311fbbcd39b4a`. Проверены blob SHA runtime `15070c978e087cfbd54812c9fce787f1cf1c6daf`, PlacementJournal `4f515a66a63ef7eb93ed038491ed271472614b2d`, ShardedIndex `b3c08541e19036070a79efebf0d217b4097a164a`, Spool `b6ac039f084c1854dd48a3b23d188b1e9142f780`.
- **Предварительные наблюдения:** `PnxGenerationJournalRuntime.open(directory, level, dimensionId)` строит уникальный WAL путь из SHA-256 worldKey и создаёт независимый `PlacementJournal`; в runtime source нет static process-wide registry/admission coordinator. `PlacementJournal` держит собственные per-instance counters и создаёт свой `.indexes` / `.scratch`; `JournalShardedIndex.MAX_TOTAL_BYTES=64 GiB` проверяется на один root; `JournalEventSpool.MAX_SPOOL_BYTES=16 GiB` применяется на один spool. Следовательно, source-level ceilings умножаются при нескольких worlds/instances и не образуют process-wide ceiling.
- **Границы проверки:** надо отдельно проверить caller, который выбирает directory и управляет жизненным циклом runtime, прежде чем утверждать, что все runtime instances вообще используют один common filesystem root. Само отсутствие coordinator в перечисленных классах ещё не исключает coordinator выше по стеку.
- **Изменённые пути:** только `PROJECT_EXECUTION_LEDGER_10_STAGES.md` (LOG-0032), предварительная запись до расширения call-site аудита и отчёта.
- **Статус проверки:** preliminary finding; no code/config/workflow/test modifications, no build/test/server execution.
- **Статус мини-стадии:** 1.2 IN PROGRESS — NOT CERTIFIED; 1.3 NOT STARTED.


### 2026-12-03 — LOG-0033 — Multi-world WAL admission audit documented and verified
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | DOCS-UPDATE | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Проверка до изменения:** active branch `pnx-terra-standalone-integration`; предварительный результат записан в LOG-0032. Проверены caller `TerraGenerator.java` (blob `cd1fa9ae2ddf34a797c68d8a86c21553868739a0`), runtime (blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`), PlacementJournal (blob `4f515a66a63ef7eb93ed038491ed271472614b2d`), ShardedIndex (blob `b3c08541e19036070a79efebf0d217b4097a164a`), Spool (blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`) и LevelLifecycleHooks (blob `b780217c69609fcc166806c9991bb2b92bd40585`).
- **Подтверждённое заключение:** `TerraGenerator` имеет один runtime field на экземпляр генератора, а journal directory берётся из `cross-chunk-journal-dir` с default `plugins/PNX-Terra/journal`. Каждый runtime создаёт WAL с хешированным world key и отдельным file lock. В inspected call path нет process-wide reservation registry, cross-world maintenance semaphore или aggregate filesystem quota. 64 GiB index cap, 16 GiB spool cap и retained counters локальны для index/spool/journal instance. Разные миры могут одновременно расходовать место и запускать maintenance независимо. `LevelLifecycleHooks` — lifecycle registry, не resource admission controller.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 31 с call-site выводом и требованиями к global admission: file-store identity, atomic peak scratch reservation, committed-vs-scratch accounting, leaked reservation on cleanup failure, startup reconciliation, fail-closed behavior, multi-world concurrency/fault tests.
- **Проверка после изменения:** Section 31 повторно получен из GitHub; проверены ключевые выводы и значения. Report blob SHA `85265ce18eeb898ec025914f9f7e312c56faa40a`; report commit `6ce25b5014acf0c91cdad5028f2d271eb93b7ad6`. Текущая ledger revision перед этой записью получена с active branch.
- **Что изменялось:** только аналитический report и этот ledger. Production Java sources, configuration, CI workflows и tests не изменялись. Build, tests, PNX server, disk-full injection и profiler не запускались.
- **Итог данного мини-прохода:** multi-world/global admission audit завершён и задокументирован. Это закрывает только данный audit pass, НЕ всю мини-стадию 1.2.
- **Оставшиеся блокеры 1.2:** неизвестны фактические JVM heap/direct/native и container memory limits; не измерены file-store/quota/usable free space; нет global admission implementation и failure tests; WAL test runner и full integration build не выполнены на active HEAD; нет измерений heap/disk peaks и disk-full injection.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0034 — Compaction/checkpoint scratch lifecycle audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | SCRATCH-PEAK | CLEANUP-FAILURE.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `d964265afcb32e568cde0917072aabf2581ee213`. Проверены исходники `JournalEventExternalCompactor` (blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`), `JournalCheckpoint` (`23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`), `JournalEventSpool` (`b6ac039f084c1854dd48a3b23d188b1e9142f780`), `JournalShardedIndex` (`b3c08541e19036070a79efebf0d217b4097a164a`) и `PlacementJournal` (`4f515a66a63ef7eb93ed038491ed271472614b2d`).
- **Предварительные выводы:** один `PlacementJournal.compact()` может одновременно удерживать прежний history spool, deduplicated spool, сортировочные run-файлы, промежуточные merge-файлы и результирующий spool; при checkpoint publication дополнительно сосуществуют payload temp и publication temp, а старый checkpoint остаётся до atomic replace. После установки нового history старый spool удаляется отдельно. Значит, оценка 512 MiB для checkpoint pair не включает весь scratch footprint compaction и не может считаться общим peak.
- **Предварительный cleanup-риск:** в `JournalEventExternalCompactor.compact()` finally выполняет `deleteRuns(identityRuns)`, затем `deleteRuns(sequenceRuns)`, затем удаляет deduplicated spool. Если первый вызов бросает IOException, последующие cleanup операции не выполняются. В `collapseRuns()` старые run-файлы удаляются по одному после merge; ошибка удаления прерывает проход. Требуется документировать этот путь как потенциальный остаточный scratch и проверить последствия на уровне caller/recovery; код пока не менялся.
- **Границы проверки:** это статический анализ исходников. Нет измерений реального числа/размера runs, файловой системы, quota/free space, JVM heap/direct/native peak; fault injection и runtime не выполнялись.
- **Изменённый путь на этом шаге:** только `PROJECT_EXECUTION_LEDGER_10_STAGES.md` — предварительная запись до изменения аналитического отчёта.
- **Статус:** предварительный audit finding; Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0035 — Compaction scratch peak audit documented and mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | DOCS-UPDATE | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Проверка до изменения:** активная ветка `pnx-terra-standalone-integration`; HEAD перед изменением отчёта `60672d4848f715713fa02dc1c031e027fd421190`. Предварительные выводы и ссылки на точные source blob SHA записаны в LOG-0034. Проверены цепочки `PlacementJournal.compact()` → `JournalEventExternalCompactor.compact()` → `JournalCheckpoint.writeAtomically()`, spool close/delete и shard atomic publication.
- **Подтверждённые выводы:** compaction peak включает old history + dedup spool + identity/sequence sort runs + merge intermediates + candidate history; checkpoint publication добавляет payload temp и publication temp, сохраняя прежний checkpoint до atomic replace. Таким образом, ~512 MiB checkpoint pair — лишь одна составляющая, а не полный compaction peak. Shard replacement также временно удерживает старый shard и sibling .tmp. Cleanup compactor обрабатывает все элементы одной run-list, но IOException в первом `deleteRuns(identityRuns)` прерывает finally до очистки sequence runs и dedup spool; удаление старых run в merge-pass тоже может прервать проход. Ошибка удаления old history после успешной установки candidate history приводит к poisoned journal, но persistent leak accounting/operator registry не обнаружен.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 32: фазовый scratch peak, cleanup failure paths, shard temp publication и требования к глобальному peak accounting.
- **Проверка после изменения:** report повторно загружен из GitHub; подтверждены Section 32 и описание cleanup failure. Report blob SHA `60d26f9259baad4778dd0532c963a96bf96893bc`; report commit `2f7e2f789d061d256a205f7e6d0306691fa15627`.
- **Что изменялось:** только аналитический report и ledger. Production Java sources, конфигурация, workflows и tests не изменялись. Build, tests, runtime, disk-full/deletion fault injection и profiling не выполнялись.
- **Итог мини-прохода:** source audit scratch peak/cleanup lifecycle завершён и задокументирован. Предварительная запись LOG-0034 и итоговая запись LOG-0035 фиксируют порядок работы. Это закрывает только данный мини-проход, НЕ всю мини-стадию 1.2.
- **Оставшиеся блокеры 1.2:** глобальный multi-world/file-store admission и persistent failed-cleanup accounting не реализованы/не доказаны; JVM heap/direct/native и container limits неизвестны; filesystem quota/usable free space не измерены; отсутствуют deterministic deletion/disk-full/multi-world fault tests; WAL test runner и полный integration build не выполнены на этом HEAD; реальные disk/heap peaks не измерены.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0036 — Startup recovery and stale-artifact cleanup audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | STARTUP-RECOVERY | RESOURCE-RETENTION.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `23ebd9fe1043d392f0ebca7a5774a825978370db`. Проверены `PlacementJournal` (blob `4f515a66a63ef7eb93ed038491ed271472614b2d`), `JournalShardedIndex` (`b3c08541e19036070a79efebf0d217b4097a164a`), `PnxGenerationJournalRuntime` (`15070c978e087cfbd54812c9fce787f1cf1c6daf`), `LevelLifecycleHooks` (`b780217c69609fcc166806c9991bb2b92bd40585`), compaction marker (`bf1c92593e4ab9516eaa9dc5e5f9ab66f7ce1fac`) и соответствующие recovery/lifecycle tests.
- **Предварительные выводы:** после получения exclusive WAL lock конструктор `PlacementJournal` очищает весь journal scratch directory и весь derived-index directory, затем создаёт новый index/history spool и восстанавливает состояние из checkpoint/WAL. Это означает, что перезапуск очищает scratch и rebuildable indexes, но не WAL/checkpoint/compaction marker. Если marker существует, checkpoint обязателен и его watermark должен совпасть; иначе recovery завершается fail-closed. Sharded index имеет собственную очистку abandoned .tmp на open, но обычный PlacementJournal до этого очищает весь index root, так что этот cleanup — самостоятельная защита для отдельного использования index, а не второй глобальный cleanup manager.
- **Предварительный lifecycle вывод:** runtime shutdown ограничен 60 секундами на drain; при timeout/interruption WAL close не достигается и lifecycle hook остаётся зарегистрированным для retry через следующий Level.close. При успешном закрытии journal WAL lock освобождается. Это удерживает ресурс fail-closed, но не является disk quota/leak accounting.
- **Границы проверки:** статический анализ исходников и чтение тестов; тесты не запускались. Не выполнялись restart/crash simulation, filesystem permission/deletion failure injection, heap profiling и runtime проверки.
- **Изменённый путь на этом шаге:** только ledger, предварительная запись до изменения аналитического отчёта.
- **Статус:** предварительный audit finding; Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0037 — Startup recovery audit documented and mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | RECOVERY-ORDER | CLEANUP-RETRY | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Проверка до изменения:** active branch `pnx-terra-standalone-integration`; HEAD перед обновлением отчёта `8f9a3c21986aee57ea8d89900aaf9128a39e6843`. Предварительные выводы и blob SHA исходников зафиксированы в LOG-0036.
- **Подтверждённый recovery order:** после получения exclusive WAL lock `PlacementJournal` очищает весь journal scratch, очищает derived index directory, создаёт новый index/history spool, валидирует/replays checkpoint, проверяет compaction marker/checkpoint watermark и затем replay WAL. WAL/checkpoint/marker не удаляются обычной очисткой scratch. Marker без checkpoint или с несовпадающим watermark приводит к fail-closed.
- **Подтверждённые cleanup/lifecycle выводы:** cleanup директорий fail-fast: ошибка удаления останавливает startup; следующая попытка open может повторить cleanup, но persistent cleanup-debt registry/global reservation accounting не обнаружены. В обычном PlacementJournal index root предварительно полностью очищается, поэтому собственный stale .tmp scan JournalShardedIndex — отдельная защита при самостоятельном использовании. Runtime close ждёт drain максимум 60 секунд; timeout/interruption оставляет journal/WAL lock открытым и hook зарегистрированным для retry. Это fail-closed ownership, а не disk quota/cleanup accounting.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 33: порядок startup recovery, частичный cleanup failure, lifecycle retry, тестовые границы и требования к global policy.
- **Проверка после изменения:** report повторно загружен из GitHub; подтверждены Section 33 и его recovery/cleanup выводы. Report blob SHA `3129e43eed2613b42a31fb98285c7fb8423387fb`; report commit `67f731a5849140e82dd906a5af5e06e0e4dc465b`.
- **Что изменялось:** только аналитический report и ledger. Production sources, конфигурация, workflows и tests не изменялись. Тесты, сборка, runtime, restart simulation, deletion/disk-full fault injection и profiling не выполнялись.
- **Итог мини-прохода:** startup recovery/stale artifact lifecycle source audit завершён и задокументирован. LOG-0036 записан до изменения отчёта; LOG-0037 закрывает мини-проход. Это НЕ означает завершение всей мини-стадии 1.2.
- **Оставшиеся блокеры 1.2:** глобальный multi-world/file-store admission и persistent cleanup-debt accounting не реализованы/не доказаны; JVM heap/direct/native и container limits неизвестны; filesystem quota/usable free space не измерены; отсутствуют deterministic partial-delete/disk-full/multi-world fault tests; WAL test runner и полный integration build не выполнены на этом HEAD; реальные disk/heap peaks не измерены.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0038 — WAL recovery and memory-peak audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | MEMORY-PEAK | SOURCE-TRACE.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `9226642ec356c917798e8161175cf5a47e3ec127`. Проверено дерево WAL-исходников; выбраны точные файлы для анализа: `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`, `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`, `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a`, `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`.
- **План проверки:** проследить decode/read/replay и transient allocations, включая одновременное существование byte arrays, maps/lists и файловых буферов; сопоставить ограничения размера с фактическим пиком памяти; отдельно отметить, что статическая верхняя оценка не заменяет heap/native profiling и multi-world runtime измерения.
- **Предварительная граница:** до записи этой строки код и аналитический отчёт не изменялись. В этой мини-стадии допускается только audit/design documentation; production Java, конфигурация и тесты не изменяются.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0039 — WAL transient heap amplification audit documented and mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | MEMORY-PEAK | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Проверка до изменения:** active branch `pnx-terra-standalone-integration`; HEAD до изменения аналитического отчёта `01e2ee10986b3bfe83ac9101adf9ea490b93a5ca`. Предварительный план и выбранные точные source blob SHA записаны в LOG-0038.
- **Подтверждённые выводы:** production recovery использует двухпроходный `JournalCheckpoint.readEach()` и не материализует весь checkpoint как список. Отдельный `JournalCheckpoint.read()` допускает до 5,000,000 событий, строит `ArrayList`, затем `Snapshot(List.copyOf())`; encoded limit 256 MiB не является heap limit для object graph, а при копировании могут сосуществовать два backing arrays. WAL replay удерживает frame byte[] одновременно с decoded event graph; event spool replay аналогично держит payload до завершения consumer. Spool append сериализует в `ByteArrayOutputStream`, затем создаёт второй массив через `toByteArray()`, и только после этого проверяет 64 MiB limit. Shard read ограничен 80 MiB на файл, но использует `Files.readAllBytes()` и одновременно строит `TreeMap` с отдельными key/value allocations; shard publication сохраняет map во время полной сериализации в BAOS и второй копии payload. Все эти лимиты локальны для файла/операции; общий multi-world memory admission не обнаружен.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 34: streaming vs Snapshot checkpoint path, WAL/spool buffers, shard read/publication heap amplification и требования к weighted process-wide memory admission.
- **Проверка после изменения:** отчёт повторно загружен из GitHub; Section 34 подтверждён. Report blob SHA `69d8c4a7fd3ba2ef9f4b531bb5b3315977baa895`; report commit `6775ef472c72a15a9ed23a61b1cbff980f6e25c3`.
- **Что изменялось:** только аналитический report и ledger. Production Java sources, tests, configuration и workflows не изменялись. Build, tests, runtime, fault injection, heap/native profiling не выполнялись.
- **Итог мини-прохода:** аудит transient heap amplification завершён и задокументирован. LOG-0038 записан до изменения отчёта; LOG-0039 фиксирует результаты, изменение и границы доказательств. Это закрывает только данный мини-проход, НЕ всю мини-стадию 1.2.
- **Оставшиеся блокеры 1.2:** process-wide weighted memory admission и multi-world operation limits не реализованы/не доказаны; heap object-graph amplification и GC peaks не измерены; JVM `-Xmx`, direct-memory и cgroup/container limits неизвестны; filesystem quota/usable free space и global multi-world disk admission остаются неподтверждёнными; persistent cleanup-debt accounting и deterministic disk-full/deletion/concurrency fault tests отсутствуют; WAL test runner и полный integration build не выполнены на этом HEAD.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0040 — WAL filesystem identity and global disk-admission audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | FILESYSTEM-IDENTITY | DISK-RESERVATION.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `48b91b1408dc0bf2428d172870cc2a6c180c8b79`. Подтверждены текущие ledger/report; дерево содержит WAL source package и tests. Для этого прохода анализируется политика определения файловой системы и глобального бюджета: нормализация WAL paths, создание/учёт scratch roots, фактическое использование `FileStore`, `getUsableSpace()`, quotas, cross-world coordination и места создания journal instances.
- **План проверки:** проследить от runtime/world lifecycle до journal construction и всех disk quota checks; проверить, являются ли ограничения общими для процесса/файловой системы либо локальными для одного journal/index; найти защиту от разных путей к одному mount, hard links/symlinks, quota и гонок резервирования; отделить source evidence от неизвестных runtime facts.
- **Граница:** до этой записи report и production code не изменялись. Разрешены только аудит и документирование. Не запускать сервер, сборки, тесты или fault injection.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0041 — Filesystem identity and global disk-admission audit documented; mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | FILESYSTEM-IDENTITY | DISK-RESERVATION | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Проверка до изменения:** active branch `pnx-terra-standalone-integration`; HEAD перед изменением отчёта `e51f0a17613350838abb6c91f21e038f39961e1f`. Проверены runtime/journal/index/compactor источники; их точные blob SHA указаны ниже. Предварительный план записан в LOG-0040 до анализа/изменения отчёта.
- **Подтверждённые выводы:** `PnxGenerationJournalRuntime.open()` получает directory извне и создаёт WAL на основе hash world name/seed/dimension. В проверенном open path нет process-wide disk coordinator или общей FileStore reservation. `PlacementJournal` создаёт sibling checkpoint/marker/scratch/index paths; WAL path не canonicalized через `toRealPath()`, FileStore identity не фиксируется. `JournalShardedIndex` делает absolute lexical normalize и измеряет один index root; 64 GiB limit относится к этому root, не ко всем worlds/файлам на mount. Cached `totalBytes` не резервирует физическое свободное место и не координирует другие instances. В проверенных WAL/runtime/index/compactor/checkpoint/marker исходниках не найдено вызовов `Files.getFileStore()` или FileStore space methods. WAL/checkpoint/compaction/scratch aggregate не имеют единого byte ceiling/admission reservation. Compactor создаёт несколько поколений runs, dedup spool, sequence runs и output spool без общей scratch-byte reservation. Разные world roots могут независимо проходить локальные проверки, расходуя один физический storage budget.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 35: path/filesystem identity, локальная природа 64 GiB index quota, отсутствие FileStore/free-space admission, требуемые design gates.
- **Проверка после изменения:** повторно загружен report; Section 35 подтверждён. Report blob SHA `6ccddffc35b3095fcfc43a4a8503817c35a55098`; report commit `aa63840dc949d0fc3dd59ee06dacd385bfbc4b2f`.
- **Проверенные исходники:** `PnxGenerationJournalRuntime.java` blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`; `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalShardedIndex.java` blob `b3c08541e19036070a79efebf0d217b4097a164a`; `JournalEventExternalCompactor.java` blob `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`.
- **Что изменялось:** только аналитический report и ledger. Production Java sources, tests, configuration и workflows не изменялись. Build, tests, runtime, fault injection и filesystem quota/free-space measurement не выполнялись.
- **Итог мини-прохода:** аудит filesystem identity/global disk admission завершён и задокументирован. LOG-0040 записан до изменения отчёта; LOG-0041 фиксирует findings, изменённый документ, post-write verification и границы доказательств. Закрыт только этот мини-проход, НЕ вся мини-стадия 1.2.
- **Оставшиеся блокеры 1.2:** отсутствует реализованный process-wide FileStore-aware reservation/admission и startup reconciliation; неизвестны реальные mount/quota/usable-space limits и world concurrency; не доказаны пиковые disk scratch overlap и cleanup-debt handling; memory weighted admission и heap/native/cgroup measurements остаются открытыми; deterministic multi-world, disk-full, partial-delete, alias-path и quota-change fault tests не выполнены; WAL test runner и полный integration build на текущем HEAD не запускались.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0042 — CI/test evidence audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | CI-TRACEABILITY | TEST-COVERAGE-BOUNDARY.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `076d78b4c6f188d775a9f398198fdfeb50ab313a`. Проверены workflow tree, точные workflow/test-runner blobs и GitHub Actions runs по текущему HEAD. Текущие runs: `47081963310` (PNX Core overlay CI v2), `47081963236` (Standalone Core + Terra integration build), `47081963208` (Standalone Core overlay compile); все были IN_PROGRESS при проверке.
- **План проверки:** определить, какие компиляционные/тестовые gates реально исполняются workflow на активной ветке, вызывается ли WAL test runner, охватываются ли исключённые runtime/lifecycle классы, как concurrency cancellation влияет на достоверность CI, и зафиксировать точное состояние runs без объявления PASS до завершения.
- **Предварительная граница:** до этой записи report и production code не изменялись. Разрешены только аудит и документирование. Не запускать сервер, сборки, тесты или fault injection вручную; использовать только фактические GitHub Actions статусы.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0043 — CI execution and WAL test-evidence audit documented; mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** CI-TRACEABILITY | TEST-COVERAGE-BOUNDARY | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Проверка до изменения:** active branch `pnx-terra-standalone-integration`; HEAD до изменения отчёта `076d78b4c6f188d775a9f398198fdfeb50ab313a`. Workflow source и test runner blobs проверены. LOG-0042 содержит pre-change audit plan и IDs трёх запусков, которые тогда выполнялись.
- **Подтверждённые выводы:** на проверенном HEAD три GitHub Actions workflow были запущены. Integration workflow завершил подготовку R4 ConfigPack, генерацию bounds catalog (minimum 228) и применение Stage 1–48, но compile Core/Terra/adapter ещё выполнялся; PNX overlay compile и Core overlay compile также находились на compile шагах. После последующих push эти три запуска были отменены concurrency/cancel-in-progress или более новым push; ни один не даёт BUILD PASSED для конечного HEAD. Integration workflow проверяет сборку/упаковку/каталог/deployment config, но не вызывает `run-core-tests.sh`. Core overlay workflow запускает `compileJava`, а не WAL tests. Отдельный `run-core-tests.sh` исключает `LevelLifecycleHooks`, `PnxGenerationJournalRuntime`, его lifecycle test и PNX-specific journal/delegate/finalizer integration paths; наличие скрипта не доказывает его выполнение. Следовательно, build evidence, WAL unit-test evidence и runtime evidence должны учитываться отдельно.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 36: реальные workflow gates, point-in-time run statuses, test-runner exclusions и правила присвоения BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Проверка после изменения:** report повторно загружен; Section 36 подтверждён. Report blob SHA `cda669d6ef9b3a816058e7eb0bae829b7ba26198`; report commit `429964d1f3d5d0ee529841419c53cf0f7c890046`. Branch HEAD на момент post-write check: `429964d1f3d5d0ee529841419c53cf0f7c890046`. Последний просмотр Actions после report update ещё не показывал завершённый успешный run на этом exact HEAD; более ранние runs были IN_PROGRESS либо CANCELLED.
- **Проверенные файлы:** `.github/workflows/standalone-terra-compat.yml` blob `cb943260147dcd91ddddc0987c9e21e8a015d6bd`; `.github/workflows/pnx-core-overlay-ci-v2.yml` blob `7743d82c076e629cec73d7687c9e21e8a015d6bd`; `validation/run-core-tests.sh` blob `da738b1e26cbaa51e60f1ad6d1d3a441eaaed860`.
- **Что изменялось:** только аналитический report и ledger. Workflow, production Java, tests и configuration не изменялись. Ручные build/test/runtime/fault-injection операции не выполнялись; наблюдались только GitHub Actions.
- **Итог мини-прохода:** CI/test evidence audit завершён. LOG-0042 записан до изменения отчёта; LOG-0043 фиксирует выводы, документ, проверку и границы доказательств. Закрыт только этот мини-проход, НЕ вся мини-стадия 1.2.
- **Оставшиеся блокеры 1.2:** требуется успешный завершённый integration build на финальном exact HEAD; явное выполнение полного WAL test suite с устранением/обоснованием исключённых runtime и PNX integration tests; global disk/memory admission ещё не реализован и не проверен; filesystem quotas, heap/native/cgroup limits и multi-world peaks не измерены; fault tests для disk-full, cleanup failures, alias paths, concurrent worlds отсутствуют; runtime verification не проводилась.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0044 — WAL growth and retention path audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | WAL-GROWTH | RETENTION-BOUNDARY.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `eeef0ac354d09944d858749a66776f411651a537`. Сверены ledger/report SHA и актуальный tree. Выбраны точные source/test blobs: `PlacementJournal` `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalEvent` `dbd38d8ba1064d953821b01d92fda722f0a93203`; `JournalEventSpool` `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalEventExternalCompactor` `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`; `JournalCheckpoint` `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`; `JournalCompactionMarker` `bf1c92593e4ab9516eaa9dc5e5f9ab66f7ce1fac`; retention/encoding/compaction tests enumerated.
- **План:** проследить от публичного append до WAL write, определить реальные byte/count/event limits, checkpoint/compaction triggers, что ограничено только счётчиком/размером одной записи, и может ли один world бесконечно накапливать WAL/retained events при отсутствии успешной компактации.
- **Ограничение:** только аудит и документация; не менять production Java, не запускать сборки/тесты/сервер и не объявлять runtime-поведение проверенным без выполнения.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0045 — Single-world WAL growth audit (mini-pass close)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-AUDIT | APPEND-ADMISSION | COMPACTION-BOUND | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0044 записан до изменения отчёта. Ветка и HEAD перед аудитом: `pnx-terra-standalone-integration` / `eeef0ac354d09944d858749a66776f411651a537`.
- **Проверенные исходники и точные blob SHA:** `PlacementJournal.java` `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalEventSpool.java` `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalEventExternalCompactor.java` `28469c8ac13b7c0f33bbc07a54d6ec83a7a9b956`; `JournalCompactionMarker.java` `bf1c92593e4ab9516eaa9dc5e5f9ab66f7ce1fac`; `PlacementJournalCompactionTest.java` `4f9a18c4bf3cd26a622c0db87f831c2b93967d4`; `PlacementJournalRetentionLimitTest.java` `55df73370042be8c3792c9fe28d4d98b892b60d4`; `PlacementJournalEncodingLimitTest.java` `c5ee74bd69810975324053064dbed10caffca2c7`.
- **Выяснено:** обычные append-пути проверяют retained event count до записи; при 450,000 events вызывают synchronous `compact()` под journal lock; если compaction не уменьшила retained count ниже лимита, append завершается fail-closed. Каждый WAL frame максимум 64 MiB, но суммарного byte quota для WAL нет. Категорийные ограничения: 25k placements / 64 MiB placement payload; 100k started anchors; 100k completed anchors; 100k applied chunks; 100k entity UUIDs; 250k target index entries; 32 MiB retained identity bytes; 450k retained events. Compactor хранит latest event по раздельному identity key и восстанавливает sequence order. Из этих counters следует source-derived верхняя оценка 325k distinct retained event identities после успешной compaction (25k + 100k + 100k + 100k); это не runtime measurement. History spool имеет собственные 64 MiB/event, 5m events и 16 GiB/file caps, но эти limits не являются WAL/global quota. External compactor run buffer 64 MiB/4096 records и fan-in 2 ограничивают буфер/merge concurrency, не aggregate scratch peak. Standalone checkpoint не truncates WAL; только marker-based `compact()` выполняет rotation/truncate.
- **Тестовые доказательства по коду:** `PlacementJournalCompactionTest` проверяет event-cap trigger, latest digest retention, новый append и reopen/recovery. Retention и encoding tests проверяют отдельные границы. Тесты не запускались; присутствие тестов не равно TESTS PASSED.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 37 с раздельными лимитами WAL/history spool/compactor, append/compaction semantics, recovery/failure behavior и test-evidence caveat.
- **Проверка после изменения отчёта:** report commit `e3c647bfc720d252ed14c15897e07025c529d127`; report blob `fd80e80bace055c075fd2c649520e83fc3ab6add`.
- **Ограничения:** direct WAL byte ceiling и physical free-space reservation отсутствуют в проверенном append path; compaction peak aggregate не зарезервирован глобально; несколько миров не координируют общий FileStore; runtime/fault-injection and tests not run. Не менять production code в рамках этого audit pass.
- **Итог:** source audit завершён и внесён в Section 37. Этот вывод исключает формулировку «WAL бесконечно растёт по числу событий» для штатного append API, но не закрывает проблему global disk admission и scratch peak.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не присваивать.


### 2026-12-03 — LOG-0046 — WAL byte-accounting and compaction publication audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | BYTE-ACCOUNTING | PUBLICATION-PEAK.
- **Проверка:** active branch `pnx-terra-standalone-integration`, HEAD `7f2240cf912fd24181a85dcdea3b94cca3c6701c`; текущие report и ledger SHA сверены. Source inventory подтвердил journal classes и PNX-specific adapters/tests.
- **План:** проследить точные байты WAL frame/header/CRC, spool framing, checkpoint и marker публикацию, WAL rotation/truncation, оценить какие одновременно существующие файлы учитываются и какие лимиты отсутствуют; отдельно проверить влияние сбоя публикации/удаления на повторный расход.
- **Ограничение:** аудит и документация; не менять production sources и конфигурацию, не запускать сборки/тесты/сервер.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0047 — Derived WAL byte ceiling documented; mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** SOURCE-DERIVED-CAPACITY-BOUND | BYTE-ACCOUNTING | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Pre-change record:** LOG-0046 был записан до изменения отчёта. На старте активная ветка `pnx-terra-standalone-integration`, HEAD `7f2240cf912fd24181a85dcdea3b94cca3c6701c`.
- **Проверенные исходники:** `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `JournalEvent.java` blob `dbd38d8ba1064d953821b01d92fda722f0a93203`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`; `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalCompactionMarker.java` blob `bf1c92593e4ab9516eaa9dc5e5f9ab66f7ce1fac`.
- **Вывод:** fixed WAL frame overhead = 12 bytes. Public append invariants constrain AnchorStarted/Completed frame to max 290 bytes and ChunkApplied to max 358 bytes (world key ≤256 UTF-8 bytes; digest exactly 64 lowercase hex chars). Placement payload aggregate ≤64 MiB across ≤25k placements. Event admission attempts compaction at 450k retained events and rejects append if count remains at limit. Conservative source-derived pre-compaction WAL bound for one healthy journal: `64 MiB + 25,000×12 + 200,000×290 + 225,000×358 = 205,958,864 bytes ≈196.42 MiB`. This is not a runtime measurement, explicit quota, or global capacity guarantee. It excludes torn-tail evidence, checkpoint and compaction scratch, indexes, allocation metadata, cleanup residue, other worlds/processes and filesystem/container quotas.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, добавлен Section 38 with exact frame arithmetic, conservative per-journal bound, crash overlap and policy implications.
- **Post-write verification:** report refetched; Section 38 present. Report commit `7fead55694ed69fd95f891e1851c7f5cb56c469d`; report blob `87a2b041d8d6784ce26f8ab9a1aec91d140fdf8a`. Ledger fetched after report publication and this closing record appended.
- **Что не делалось:** production source/config/workflows/tests не изменялись; build, test, server runtime, disk fault injection не запускались. Capacity bound derived from source constraints only.
- **Итог мини-прохода:** byte accounting and single-world WAL ceiling audit documented. This refines earlier risk statement: normal single-world WAL event data has a conservative source-derived ceiling; unresolved capacity risk is global multi-world FileStore admission and overlapping temporary/recovery files.
- **Оставшиеся задачи Stage 1.2:** establish actual deployment mount/quota/usable-space and JVM/cgroup limits; design/implement global admission across WAL/checkpoint/scratch/index/evidence; verify multi-world concurrency and crash/cleanup/disk-full fault paths; execute full WAL regression and integration build/test gates; do not infer runtime certification from source-derived arithmetic.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. Do not assign BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.


### 2026-12-03 — LOG-0048 — Torn-tail recovery and WAL replay peak audit (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | RECOVERY-PEAK | TORN-TAIL-EVIDENCE.
- **Проверка:** active branch `pnx-terra-standalone-integration`, HEAD `758213591e2254a061b20b98bef480ba2d823f2f`; ledger/report current blobs fetched.
- **План:** trace WAL recovery from frame read through decode/index reconstruction, exact torn-tail preservation and truncation ordering, and compaction-marker recovery; identify simultaneous on-disk and heap copies and failure semantics. Check targeted tests for truncation and recovery.
- **Ограничение:** source/test audit and documentation only; no production code/config changes, build, test execution or server runtime.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED.


### 2026-12-03 — LOG-0049 — Recovery and torn-tail storage audit documented; mini-pass closed
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** RECOVERY-ORDERING | TORN-TAIL-PEAK | FAILURE-SEMANTICS | POST-CHANGE-VERIFICATION | MINI-PASS-CLOSE.
- **Pre-change record:** LOG-0048 опубликован до анализа/изменения отчёта. Активная ветка `pnx-terra-standalone-integration`, стартовый HEAD `758213591e2254a061b20b98bef480ba2d823f2f`.
- **Проверенные исходники и тесты:** `PlacementJournal.java` blob `4f515a66a63ef7eb93ed038491ed271472614b2d`; `Stage37WalRecoveryTest.java` blob `e56164c6b3f0168780b15fc7f2f1605483addd96`; `PlacementJournalPoisonedFailClosedTest.java` blob `8f602856fcbcc300c678ba96884569034653c735`; `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`.
- **Выводы:** constructor obtains exclusive WAL lock, clears scratch + derived indexes, replays checkpoint in two streaming passes, validates marker/checkpoint watermark before truncating WAL, then scans WAL. A provably incomplete final frame is copied to collision-safe sibling evidence file and forced (including directory entry) before WAL truncation; max preserved suffix for declared 64-MiB frame is 67,108,875 bytes. Evidence files are outside scratch cleanup and no retention quota was found. Torn-tail copy uses fixed 64-KiB buffer. Complete-frame replay allocates up to 64-MiB payload array and then decodes; placement recovery re-encodes the record into a second bounded serialized representation, so decoded object graph + serialized copies may coexist; no numeric heap peak certified. Complete corruption fails closed without altering WAL. Existing tests cover many corruption/torn-tail/evidence-collision cases but not disk-full evidence creation, directory-force failure, evidence quota or cross-world FileStore concurrency.
- **Изменённый путь:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, Section 39 added with recovery order, disk/heap peaks, failure behavior, test scope and coordinator requirements.
- **Post-write verification:** report refetched and Section 39 confirmed. Report commit `8f5525ab23e2d95a3965aad0324f25ba1c1dd46f`; report blob `497b7e9175996363fb9ae04d8e6d957a81ff54ea`. Ledger fetched after report publication and this closing record appended.
- **Что не делалось:** no production sources/config/tests changed; no build/test/server execution, disk-full fault injection, or runtime memory measurement.
- **Итог мини-прохода:** startup recovery's torn-tail disk duplicate and complete-frame heap overlap are now documented. Storage policy must reserve evidence before copy and retain it in committed usage until explicit verified deletion; memory admission is separate from disk admission.
- **Оставшиеся задачи Stage 1.2:** establish real deployment mount/quota/usable-space and JVM/cgroup limits; define global FileStore-aware disk reservations across worlds, WAL/checkpoint/scratch/index/torn evidence; define process-wide memory admission; add disk-full/directory-force/cleanup/concurrent-world fault tests; execute WAL regression + integration build/test gates.
- **Статус:** Stage 1.2 IN PROGRESS — NOT CERTIFIED; Stage 1.3 NOT STARTED. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не присваивать.


### 2026-12-03 — LOG-0050 — Stage 1.2 final policy consolidation (pre-change record)
- **Стадия / мини-стадия:** 1 / 1.2.
- **Тип:** PRE-CHANGE-AUDIT | FINAL-ACCEPTANCE | POLICY-CONSOLIDATION.
- **Проверка:** active branch `pnx-terra-standalone-integration`, HEAD `942b30f14d1b83df5e359f153197d42ab3164050`; current Ledger blob `65be87654facf1f08c833406405d3ad23e6626fd`; current report blob `497b7e9175996363fb9ae04d8e6d957a81ff54ea`.
- **Задача:** свести source-derived WAL/index/checkpoint/spool/compactor/recovery/retention/memory findings в единый обязательный bounded policy; сопоставить критерий 1.2 с конкретными source и test evidence; разделить завершение design/audit mini-stage 1.2 от implementation/measurement/test-execution задач следующих мини-стадий.
- **Границы:** не изменять production sources, config, workflows; не запускать сервер и не присваивать BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED без выполнения соответствующих проверок.
- **Статус до прохода:** Stage 1.2 IN PROGRESS; Stage 1.3 NOT STARTED.

### 2026-12-03 — LOG-0061 — Pre-change audit: extend maintenance admission to checkpoint and recovery
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-D).
- **Тип:** PRE-CHANGE-AUDIT | MAINTENANCE-LIFECYCLE | CHECKPOINT-RECOVERY-CONCURRENCY.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `c3b7ebb205e3afa2a65f11ce8dbd97b495d3698f`; current ledger blob `707eeef73738791adf50c231a15469840bbbc075`. Re-fetched source blobs: `JournalMaintenanceGate.java` `90130880f9717cd98407a3836a9410017c0a4bca`; `PlacementJournal.java` `cd8c39840d91b20e99ceabbeb379b981ab0dd647`; `JournalShardedIndex.java` `064a5f628ec81850bc5465e81860458602e66edc`; `JournalMaintenanceGateTest.java` `fa7935a564b7e7f09cd5989eeea496fbe7ee1e28`; policy report `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` blob `c578b5b5e60d1d1200e3ddf68da2cf815217c515`.
- **Подтверждённое состояние:** `JournalMaintenanceGate` currently serializes only callers of `PlacementJournal.compact()`. The constructor acquires the per-WAL OS file lock, clears scratch/derived indexes, opens the history spool, replays checkpoint, completes interrupted marker-based compaction and replays WAL via `recover()` without process-wide maintenance admission. Public `writeCheckpoint(Path)` takes only the instance `ReentrantLock` and publishes an atomic checkpoint without the shared gate. Thus independent world instances can overlap startup recovery or direct checkpoint temporary/final publication with another world's compaction; the current gate does not enforce the Section 40 policy that recovery/checkpoint/compaction share a single heavy maintenance permit.
- **Lock-order constraint:** admission must be acquired before taking the instance `ReentrantLock`; when a public method is re-entered while the current thread already owns the journal lock, it must use non-blocking `tryAcquire()` and fail closed before creating temporary files. Constructor recovery must acquire the gate before calling recovery paths that take the instance lock. The existing OS WAL file lock is acquired first; if admission is interrupted/fails, constructor cleanup must release file lock and channel.
- **Scope proposed for slice 1.3-D:** use the existing JVM-wide fair maintenance gate for constructor startup recovery and standalone `writeCheckpoint(Path)`, retaining the existing compaction protocol. Add operation-level regressions proving a checkpoint writer and a journal opener cannot enter their maintenance sections while another lease is held, and proceed after release. This is serialization only, not FileStore byte reservation or weighted heap admission.
- **Evidence boundary:** source inspection only. No tests/build/server/runtime/fault-injection executed. Do not assign BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-D pre-change audit recorded, implementation not started.

### 2026-12-03 — LOG-0062 — Shared maintenance admission applied to checkpoint publication and startup recovery
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-D).
- **Тип:** SOURCE-FIX | CHECKPOINT-ADMISSION | RECOVERY-ADMISSION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0061. Source commit based on HEAD `f098563981088477e45104e380290873afeade7f`.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
- **Изменения:** constructor now acquires the process-wide maintenance lease before scratch/index cleanup, checkpoint replay, interrupted-compaction completion and WAL recovery; the lease is released in a finally block on success or failure. Public `writeCheckpoint(Path)` now acquires the same lease before the per-journal lock; a reentrant call while the current thread already owns the journal lock uses non-blocking admission and fails with IOException before checkpoint temporary publication if the gate is busy. Existing `compact()` behavior remains unchanged.
- **Post-change verification:** active branch HEAD `7753a3e3a667a3fa857c0a07b98b65400bab76c7`; source refetched, blob SHA `840c9d72dd3a0e53de39ca17f249c96cda8afb20`. Verified both constructor recovery admission and standalone checkpoint admission are present in the committed source. Source commit: `7753a3e3a667a3fa857c0a07b98b65400bab76c7`.
- **Behavioral boundary:** the existing fair JVM-local gate now serializes startup recovery, standalone checkpoint publication and compaction across journal instances in this process. This does not reserve bytes, identify physical FileStores, coordinate other JVMs, or provide weighted heap admission.
- **Validation:** source refetch only. No tests/build/server/runtime/fault-injection executed; do not assign BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Status:** slice 1.3-D remains IN PROGRESS pending operation-level regression coverage.

### 2026-12-03 — LOG-0063 — Checkpoint/recovery admission regressions added; slice 1.3-D closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-D).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0061; implementation record LOG-0062.
- **Изменённые пути:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGateTest.java`.
- **Тестовые сценарии:** сохранены три ранее существовавших сценария (межпоточная сериализация, interrupted waiter с восстановлением interrupt flag, non-blocking nested admission); добавлены `checkpointPublicationWaitsForGlobalMaintenanceAdmission()` и `startupRecoveryWaitsForGlobalMaintenanceAdmission()`. Оба сценария удерживают общий gate, подтверждают, что операция не завершилась до освобождения lease, затем подтверждают завершение операции и проверяют ошибки/завершение потоков. Добавлена очистка временных каталогов в finally.
- **Post-change verification:** active branch HEAD `5c5889dfe651aa93590ce94233199cf28391244b`; `PlacementJournal.java` refetched, blob `840c9d72dd3a0e53de39ca17f249c96cda8afb20`; `JournalMaintenanceGateTest.java` refetched, blob `fe02fe4599a4d83ce7f99befc70ed706afc8236d`. Подтверждены constructor admission, standalone checkpoint admission, оба новых тестовых метода и сохранение трёх прежних методов.
- **Коммиты реализации:** source `7753a3e3a667a3fa857c0a07b98b65400bab76c7`; test `1821c49e7f78caf8fc0bc8893b262c454bcd29c8`; test cleanup `5c5889dfe651aa93590ce94233199cf28391244b`.
- **Итог slice 1.3-D:** IMPLEMENTED + source-refetch verified. В пределах одного JVM startup recovery, direct checkpoint publication и compaction теперь используют один fair maintenance gate; nested вызовы при удерживаемом journal lock используют non-blocking admission и fail-closed отказ до публикации.
- **Проверка исполнения:** тесты не запускались; сборка не запускалась; настоящий PNX сервер не запускался. Наличие регрессионных тестов не равно TESTS PASSED. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не присваиваются.
- **Оставшиеся ограничения Stage 1.3:** отсутствует FileStore-aware общий byte reservation (WAL/checkpoint/index/scratch/torn evidence), reconciliation фактических committed/leaked bytes, weighted process-wide heap admission, ограничение параллельных тяжёлых shard materializations и cross-process coordination. Текущий gate сериализует только recovery/checkpoint/compaction; это не disk quota и не heap budget.
- **Статус:** slice 1.3-D CLOSED (IMPLEMENTED + SOURCE-VERIFIED); Stage 1.3 IN PROGRESS. Следующую основную стадию не начинать.

### 2026-12-03 — LOG-0064 — Pre-change audit: cross-world shard materialization concurrency
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-E).
- **Тип:** PRE-CHANGE-AUDIT | HEAP-AMPLIFICATION | CROSS-WORLD-INDEX-CONCURRENCY.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `361e757e1026383d5e89dd385ea7431ab51a2c4a`; current ledger blob `ca01d51e6bceb479ebd8a5d6ecdc6dfeb504f444`. Re-fetched `JournalShardedIndex.java` blob `064a5f628ec81850bc5465e81860458602e66edc`, `JournalShardedIndexTest.java` blob `779483d75475fdadc9f380571305ac71b42dd447`, and policy report `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` blob `c578b5b5e60d1d1200e3ddf68da2cf815217c515`.
- **Подтверждённое состояние:** each `JournalShardedIndex` instance owns a separate `ReentrantLock`. Its `get`, `putIfAbsent`, `put`, `entryCount`, `forEach` and `reset` paths use only that local lock. `readShard()` materializes the encoded shard with `Files.readAllBytes()`, validates it and builds a `TreeMap<String, byte[]>`; shard encoded size can reach 80 MiB and values/object overhead are additional. Multiple world instances can therefore materialize/replace shards concurrently even though each individual root is bounded and each instance serializes its own operations.
- **Policy cross-check:** Section 40.1/40.3 requires one process-wide heavy shard read/write/materialization permit initially, until target-JDK object-graph weights are calibrated. The existing `JournalMaintenanceGate` covers recovery/checkpoint/compaction only and must remain separate: taking it from shard operations while a caller holds a journal lock could recreate the lock-order inversion already corrected in slice 1.3-C.
- **Scope proposed for slice 1.3-E:** introduce a distinct fair JVM-local `JournalShardGate`; acquire it before each index instance lock for all shard materialization/publication and full-root scan/reset operations; add a two-instance regression proving a shard read cannot enter while another lease is held and proceeds after release. Do not claim weighted heap accounting or disk reservation.
- **Lock-order review:** gate order is `JournalShardGate -> JournalShardedIndex.instanceLock`; the gate is independent of `JournalMaintenanceGate`. Existing `PlacementJournal` callers may already hold their journal lock, but shard-gate owners never acquire another journal's lock through the audited index methods; callback paths must be checked to avoid cross-index lock cycles.
- **Evidence boundary:** source inspection only. No tests/build/server/runtime/fault-injection executed. Do not assign BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-E pre-change audit recorded, implementation not started.

### 2026-12-03 — LOG-0065 — Process-wide shard admission gate introduced
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-E).
- **Тип:** SOURCE-FIX | PROCESS-WIDE-SHARD-ADMISSION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0064. Source commit based on HEAD `277873a48f66a82b62ac47ec1476cce868fecdbf`.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardGate.java` (new).
- **Изменения:** added a distinct fair JVM-local `ReentrantLock` gate with interruptible acquisition, IOException on interruption, restored interrupt flag, and idempotent AutoCloseable lease. The class explicitly documents separation from `JournalMaintenanceGate` because index operations may be called while a journal lock is already held.
- **Post-change verification:** active branch HEAD `2caaecc0009b215edf1b9b0fda4c23c3e29d06c9`; new source refetched, blob SHA `a674de476492a7e094a7bfcf8a4aa52d3778d288`. Verified fair lock, interruptible acquisition, interrupt restoration and lease release implementation. Source commit: `2caaecc0009b215edf1b9b0fda4c23c3e29d06c9`.
- **Boundary:** gate class exists but is not yet wired into `JournalShardedIndex`; no behavior change is claimed until the next source update. No tests/build/server/runtime executed.
- **Status:** slice 1.3-E IN PROGRESS; gate primitive IMPLEMENTED + SOURCE-VERIFIED, integration pending.

### 2026-12-03 — LOG-0066 — Shard index operations use process-wide admission
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-E).
- **Тип:** SOURCE-FIX | CROSS-WORLD-HEAP-ADMISSION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0064; gate primitive recorded in LOG-0065.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Изменения:** all six shard-heavy entry points (`get`, `putIfAbsent`, `put`, `entryCount`, `forEach`, `reset`) now acquire `JournalShardGate` before their per-instance `ReentrantLock` and release the global lease in finally. `contains` continues to delegate to `get`; path-only test helper and close do not materialize shard contents and remain outside the gate. This serializes decoded shard maps, read buffers, replacement publication and full-root scans across journal instances in one JVM.
- **Post-change verification:** active branch HEAD `d61220f4fe3a16744d73ec8f41ea0dac81cc1c5c`; source refetched, blob SHA `b2a16dab9ce07a5fbac894b59224a14c01ef8962`; gate class refetched, blob SHA `a674de476492a7e094a7bfcf8a4aa52d3778d288`. Verified six global gate acquisitions and that each is outside/around the corresponding instance lock. Source commit: `d61220f4fe3a16744d73ec8f41ea0dac81cc1c5c`.
- **Lock-order boundary:** the shard gate is intentionally independent from the maintenance gate; it does not wait on or acquire another journal lock. This does not create a global FileStore reservation or numeric weighted heap budget.
- **Validation:** source refetch only; no tests/build/server/runtime/fault-injection executed. Do not assign BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Status:** slice 1.3-E IN PROGRESS pending multi-instance regression coverage.

### 2026-12-03 — LOG-0067 — Cross-world shard admission regression added; slice 1.3-E closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-E).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0064; gate implementation LOG-0065; index integration LOG-0066.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexTest.java`.
- **Добавленный сценарий:** `serializesShardReadsAcrossIndexInstances()` создаёт два независимых index roots, записывает данные в оба, удерживает общий shard permit и запускает чтение из второго instance в отдельном потоке. Тест требует, чтобы чтение не завершилось до release, после release завершилось, поток остановился и возвращённое значение совпало с записанным.
- **Post-change verification:** active branch HEAD `61e49ad7eccd21843d46158bc5c1062733ce0121`; `JournalShardedIndex.java` refetched, blob `b2a16dab9ce07a5fbac894b59224a14c01ef8962`; `JournalShardedIndexTest.java` refetched, blob `b529a2aaff232ac84abfeedd52da1666bb80f583`. Подтверждены шесть acquisitions в shard-heavy entry points, invocation нового regression method из `run()`, blocked-before-release assertion и result assertion.
- **Коммиты slice 1.3-E:** gate class `2caaecc0009b215edf1b9b0fda4c23c3e29d06c9`; index integration `d61220f4fe3a16744d73ec8f41ea0dac81cc1c5c`; test `61e49ad7eccd21843d46158bc5c1062733ce0121`.
- **Итог slice 1.3-E:** IMPLEMENTED + SOURCE-VERIFIED. Shard materialization/publication and full-root index operations are serialized across index instances in one JVM, with gate acquired before the index instance lock.
- **Ограничения:** это один process-wide concurrency permit, не weighted heap accounting; не рассчитывает object graph weight, не резервирует filesystem bytes, не координирует другие JVM и не ограничивает память иных journal paths/materializers. Тест добавлен, но не запускался.
- **Проверка исполнения:** no tests/build/server/runtime/fault-injection executed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED не присваиваются.
- **Статус:** slice 1.3-E CLOSED (IMPLEMENTED + SOURCE-VERIFIED); Stage 1.3 IN PROGRESS.

### 2026-12-03 — LOG-0068 — Pre-change audit: FileStore-aware transient disk admission
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** PRE-CHANGE-AUDIT | FILESTORE-SPACE | TRANSIENT-DISK-RESERVATION.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `87d9428966e0f645d859f5e80f221ca4181c70cb`; ledger blob `4eca7d732adc12294d6061e14d31f053cd9642f2`. Re-fetched source blobs: `JournalMaintenanceGate.java` `90130880f9717cd98407a3836a9410017c0a4bca`; `PlacementJournal.java` `840c9d72dd3a0e53de39ca17f249c96cda8afb20`; `JournalShardedIndex.java` `b2a16dab9ce07a5fbac894b59224a14c01ef8962`; `JournalEventSpool.java` `b6ac039f084c1854dd48a3b23d188b1e9142f780`; `JournalCheckpoint.java` `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`.
- **Подтверждённые пробелы:** maintenance gate serializes operations but accepts no path and does not query `FileStore.getUsableSpace()`; compaction/recovery/checkpoint therefore do not verify the Section 40 safety reserve plus 1.5 GiB scratch envelope. `PlacementJournal.appendFrame()` writes and forces WAL frames without a process-wide byte reservation. `JournalShardedIndex.publishShard()` checks only per-root 320 MiB peak and creates a same-directory temporary shard without reserving those temporary bytes against filesystem free space. `JournalEventSpool.append()` also grows a persistent spool under only its per-file cap; this is explicitly outside the first slice and remains a follow-up.
- **Adopted design values:** Section 40.2 defines `R = max(2 GiB, 20% × FileStore capacity)` as non-journal reserve and `S = 1.5 GiB` as one large maintenance reservation. FileStore alias paths must share one process-local reservation key. If FileStore identity/space queries are unavailable or ambiguous, admission must fail closed. These are policy values, not measured capacity claims.
- **Scope proposed for slice 1.3-F:** add a synchronized process-local transient disk reservation helper keyed conservatively by FileStore name/type; resolve a nearest existing path for FileStore lookup; check usable bytes minus R and all active reservations with overflow-safe arithmetic; release reservations through idempotent leases. Wire S reservation into path-aware maintenance gate calls, exact WAL frame reservation into append/force, and exact new-shard temporary bytes into shard publication. Preserve no-argument gate methods only for unit tests; production paths must pass their target path.
- **Explicit exclusions:** this slice does not implement committed journal ceiling J/reconciliation, cross-process locking, physical free-space guarantees against other processes, persistent spool-byte admission, or weighted heap admission. It must not be described as a complete storage coordinator.
- **Lock/failure constraints:** acquire disk reservation before creating temp files or writing WAL bytes; release only after successful commit or verified cleanup; release gate and reservation on all exception paths; never downgrade to a local per-root quota when FileStore inspection fails.
- **Evidence boundary:** source inspection only. No tests/build/server/runtime/disk-full fault injection executed. Do not assign BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-F pre-change audit recorded, implementation not started.

### 2026-12-03 — LOG-0069 — FileStore-aware transient disk reservation primitive added
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** SOURCE-FIX | FILESTORE-RESERVATION-PRIMITIVE | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0068. Source commit based on HEAD `2200cfad1350eef523339b95281087cb1efbe493`.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java` (new).
- **Изменения:** added a process-local synchronized reservation map keyed by conservative `FileStore.name/type`; resolves the nearest existing path before querying the store; reads total and usable bytes; applies `R = max(2 GiB, 20% × capacity)`; uses overflow-safe admission against current usable bytes minus safety reserve and all active reservations; returns an idempotent lease. A failed-cleanup path can retain its reservation for the rest of the JVM rather than releasing capacity optimistically.
- **Post-change verification:** active branch HEAD `8fbaf171c3923578b7ab475662d8e2f28ec02e62`; new source refetched, blob SHA `cf2d1efbe4374c2b5a097c041f9ca6cc4c0a42af`. Verified FileStore lookup, usable-space check, safety reserve, synchronized aggregate reservations, overflow handling and retain-on-cleanup-failure behavior. Source commit: `8fbaf171c3923578b7ab475662d8e2f28ec02e62`.
- **Boundary:** this primitive is not yet wired to WAL, shard temp or maintenance paths. It is process-local, not cross-process; key collisions between distinct stores with the same name/type conservatively share a bucket; it does not track committed journal ceiling J or startup reconciliation.
- **Validation:** source refetch only; no tests/build/server/runtime/disk-full fault injection executed.
- **Status:** slice 1.3-F IN PROGRESS; primitive IMPLEMENTED + SOURCE-VERIFIED, integration pending.

### 2026-12-03 — LOG-0070 — Maintenance gate now reserves the 1.5 GiB FileStore envelope
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** SOURCE-FIX | MAINTENANCE-DISK-ADMISSION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0068; reservation primitive LOG-0069.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.java`.
- **Изменения:** added path-aware `acquire(Path)` and `tryAcquire(Path)`; each successful path-aware lease reserves the Section 40 maintenance envelope of 1.5 GiB through `JournalDiskBudget` while the fair global maintenance lock is held. Reservation failure releases the lock and fails closed. Lease exposes `retainDiskReservation()` for ambiguous cleanup failures. No-argument variants remain for synchronization-only unit tests; production callers must be migrated to path-aware overloads.
- **Post-change verification:** active branch HEAD `97d31255b1f563249bbd19c3f20cfbe5f8a3f73a`; gate source refetched, blob SHA `37b7a48f647914d9588f87c21fe1bd3409f0536d`. Verified 1.5 GiB reservation, path-aware blocking/nonblocking admission, unlock on reservation failure and retained-reservation hook. Source commit: `97d31255b1f563249bbd19c3f20cfbe5f8a3f73a`.
- **Boundary:** production call sites are not yet migrated; no production disk reservation is claimed until they pass a path. No tests/build/runtime executed.
- **Status:** slice 1.3-F IN PROGRESS; maintenance gate primitive IMPLEMENTED + SOURCE-VERIFIED, callers pending.

### 2026-12-03 — LOG-0071 — Recovery, checkpoint and compaction request FileStore reservations
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** SOURCE-FIX | FILESTORE-MAINTENANCE-ADMISSION | FAILURE-RETENTION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0068; path-aware gate recorded in LOG-0070.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
- **Изменения:** constructor recovery now calls `JournalMaintenanceGate.acquire(path)`; standalone checkpoint publication uses destination-path admission; compaction uses WAL-path admission. Each path-aware acquisition reserves the 1.5 GiB maintenance envelope after obtaining the fair gate and before the journal lock/maintenance work. Constructor failure, checkpoint failure and compaction failure retain the reservation conservatively before releasing the gate, so ambiguous scratch/evidence cleanup cannot optimistically return the reserved capacity.
- **Post-change verification:** active branch HEAD `a0b06dd68d73de8b135a1d09f33f381f94640314`; source refetched, blob SHA `22909a3883b37483450d37b39b7c7b46dc882627`. Verified all three production call paths pass their correct target path, no no-argument production gate call remains, and all three failure paths retain the disk reservation. Source commit: `a0b06dd68d73de8b135a1d09f33f381f94640314`.
- **Boundary:** reservation remains process-local and transient. This does not enforce committed journal ceiling J, cross-process coordination, or physical capacity against other processes. No test/build/runtime execution.
- **Status:** slice 1.3-F IN PROGRESS; maintenance path integration IMPLEMENTED + SOURCE-VERIFIED; WAL/shard reservations pending.

### 2026-12-03 — LOG-0072 — WAL append reserves exact frame bytes before durable write
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** SOURCE-FIX | WAL-FILESTORE-ADMISSION | FAILURE-RETENTION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0068; FileStore budget primitive LOG-0069.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
- **Изменения:** centralized `appendFrame()` now reserves exact encoded frame bytes (`HEADER_BYTES + payload.length + TRAILER_BYTES`) against the WAL's FileStore before the first write. The reservation spans all frame writes and `channel.force(true)`. If append fails, the existing truncate+force rollback remains; successful rollback releases the reservation, while rollback failure poisons the journal and retains the reservation for the rest of the JVM.
- **Post-change verification:** active branch HEAD `d8312e628122264e4c12ece40cd9961931284639`; source refetched, blob SHA `faf38174f8722f04fd5adcde77229320af1a6e07`. Verified exact frame-byte calculation, reserve-before-write ordering, force inside lease lifetime, rollback and retain-on-rollback-failure behavior. Source commit: `d8312e628122264e4c12ece40cd9961931284639`.
- **Boundary:** reservation protects WAL append transient bytes plus safety floor, not the full committed J ceiling. History-spool append is not yet wired and remains an explicit gap. No tests/build/runtime executed.
- **Status:** slice 1.3-F IN PROGRESS; WAL append reservation IMPLEMENTED + SOURCE-VERIFIED; shard temp reservation pending.

### 2026-12-03 — LOG-0073 — Shard replacement reserves temporary bytes against FileStore free space
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** SOURCE-FIX | SHARD-FILESTORE-ADMISSION | CLEANUP-RETENTION | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0068; reservation primitive LOG-0069; shard concurrency gate LOG-0066.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Изменения:** after the existing per-root peak-quota preflight and parent-directory creation, shard publication now reserves the complete new temporary shard size against the target FileStore before creating the temp file. Reservation spans stream write, file force, atomic replacement and directory force. If unpublished temp cleanup fails, the reservation is retained rather than optimistically released; otherwise it is released after publication or verified absence.
- **Post-change verification:** active branch HEAD `c7aac04d707dc5470cacaf82c710cfe35f561670`; source refetched, blob SHA `52ac41aa27ffcbca0a3f7d01395e88e6f05d2ac8`. Verified reservation occurs before `createTempFile`, uses full `newSize`, and cleanup failure retains the reservation. Source commit: `c7aac04d707dc5470cacaf82c710cfe35f561670`.
- **Boundary:** per-root 320 MiB peak quota remains in force; FileStore reserve adds a transient safety-floor check but does not implement committed journal ceiling J or history-spool reservation. No tests/build/runtime executed.
- **Status:** slice 1.3-F IN PROGRESS; shard temporary reservation IMPLEMENTED + SOURCE-VERIFIED; regression coverage and remaining WAL/spool accounting pending.

### 2026-12-03 — LOG-0074 — FileStore transient reservations wired to maintenance, WAL and shard publication; slice 1.3-F closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-F).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0068; primitive LOG-0069; maintenance gate LOG-0070; production maintenance callers LOG-0071; WAL append LOG-0072; shard temp publication LOG-0073.
- **Добавленный тестовый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java`.
- **Тестовые сценарии:** invalid negative reservation and impossible `Long.MAX_VALUE` reservation fail closed; nearest-existing-ancestor resolution is exercised; two paths under the same FileStore share active reservation accounting; a second reservation is rejected while the first consumes the available budget and succeeds after release.
- **Post-change verification:** active branch HEAD `e206cd6cf05c9317ff3c126267978501b5bc1b05`. Refetched blobs: `JournalDiskBudget.java` `cf2d1efbe4374c2b5a097c041f9ca6cc4c0a42af`; `JournalMaintenanceGate.java` `37b7a48f647914d9588f87c21fe1bd3409f0536d`; `PlacementJournal.java` `faf38174f8722f04fd5adcde77229320af1a6e07`; `JournalShardedIndex.java` `52ac41aa27ffcbca0a3f7d01395e88e6f05d2ac8`; `JournalDiskBudgetTest.java` `e72987b1c151b6d89b5d620636b36fa0c912a30c`. Verified R safety floor, active reservation aggregation, 1.5 GiB path-aware maintenance reservation, exact WAL frame reservation before write/force, exact shard temp reservation before create, and test invocation methods.
- **Коммиты slice 1.3-F:** disk budget `8fbaf171c3923578b7ab475662d8e2f28ec02e62`; maintenance gate `97d31255b1f563249bbd19c3f20cfbe5f8a3f73a`; maintenance caller wiring `a0b06dd68d73de8b135a1d09f33f381f94640314`; WAL frame `d8312e628122264e4c12ece40cd9961931284639`; shard temp `c7aac04d707dc5470cacaf82c710cfe35f561670`; tests `dd9fcf0641d27bfc4d634ecc9c3dbdb0d293a5e0` and correction `e206cd6cf05c9317ff3c126267978501b5bc1b05`.
- **Итог slice 1.3-F:** IMPLEMENTED + SOURCE-VERIFIED. Transient disk reservations now protect 1.5 GiB maintenance work, WAL frame writes and shard replacement temp bytes against the same process-local FileStore safety floor and active reservation map.
- **Оставшиеся ограничения Stage 1.3:** history-spool append is not yet reserved; committed journal ceiling J and startup file reconciliation are not implemented; torn-tail evidence relies on the maintenance envelope rather than a separate exact reservation; other JVMs/processes are not coordinated; store key collisions may conservatively merge separate FileStores with the same name/type; weighted heap admission and measured object-graph weights remain absent.
- **Проверка исполнения:** tests were added and source-refetched but NOT executed; no build, server, runtime or disk-full fault injection. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED are not awarded.
- **Статус:** slice 1.3-F CLOSED (IMPLEMENTED + SOURCE-VERIFIED); Stage 1.3 IN PROGRESS.

### 2026-12-03 — LOG-0075 — Pre-change audit: history-spool append disk reservations
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-G).
- **Тип:** PRE-CHANGE-AUDIT | HISTORY-SPOOL-GROWTH | COMMITTED-APPEND-RESERVATION.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `9094bb261c8eb445aed2ff3dfbf5d8cfefa5fbbf`; ledger blob `3c9e8fd35c757343213b45349210b2a82f8b98ff`. Re-fetched `JournalEventSpool.java` blob `b6ac039f084c1854dd48a3b23d188b1e9142f780`, `PlacementJournal.java` blob `faf38174f8722f04fd5adcde77229320af1a6e07`, and `JournalMaintenanceGate.java` blob `37b7a48f647914d9588f87c21fe1bd3409f0536d`.
- **Подтверждённое состояние:** `JournalEventSpool.append()` enforces per-file count/byte limits but writes each framed event through a buffered output stream without process-wide disk reservation or explicit flush. `PlacementJournal.appendToHistory()` runs after the authoritative WAL frame has been forced; if spool append fails, the journal is poisoned and recovery is required. `JournalEventSpool.close()` closes output and deletes the spool path, but deletion can fail.
- **Maintenance interaction:** during constructor recovery and compaction, the calling thread holds the 1.5 GiB `JournalMaintenanceGate` reservation, so spool writes in those paths are covered by that envelope. Ordinary append operations do not hold the maintenance gate and need their own per-record reservation. A spool failure must retain the reservation until the temporary spool is successfully deleted; otherwise failed cleanup would release capacity while bytes remain.
- **Scope proposed for slice 1.3-G:** add a thread ownership query to `JournalMaintenanceGate`; for ordinary (non-maintenance) spool appends reserve exact record bytes using `JournalDiskBudget`, write and flush before releasing; if write/flush fails mark spool poisoned and retain the reservation; on successful spool deletion release any retained reservation. Avoid double-counting compaction/recovery spool writes already covered by S. Extend `JournalDiskBudget.Lease` with a safe retained-reservation release path for verified deletion.
- **Explicit exclusions:** this still does not establish committed journal ceiling J or startup reconciliation of existing WAL/checkpoint/index/spool/evidence files; no cross-process coordination or weighted heap admission.
- **Evidence boundary:** source inspection only. No tests/build/server/runtime/disk-full fault injection executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-G pre-change audit recorded, implementation not started.

### 2026-12-03 — LOG-0076 — Retained disk reservations can be released after verified deletion
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-G).
- **Тип:** SOURCE-FIX | LEAKED-RESERVATION-LIFECYCLE | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0075.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java`.
- **Изменения:** separated a retained reservation from a permanently closed lease. `retain()` now marks the allocation as charged; ordinary `close()` does not release a retained allocation; `releaseRetained()` releases it only when the owner has verified deletion. Existing WAL/maintenance/shard failure paths continue to retain capacity if cleanup is uncertain.
- **Post-change verification:** active branch HEAD `57ea343acf5d04f6d77118635c9015684c8d983f`; source refetched, blob SHA `42c988f5a44fd78c486c09ba18aa81b2ada3ac94`. Verified retained state, close-without-release semantics and explicit release path. Source commit: `57ea343acf5d04f6d77118635c9015684c8d983f`.
- **Boundary:** spool has not yet been wired to this lifecycle. No tests/build/runtime executed.
- **Status:** slice 1.3-G IN PROGRESS; retained reservation lifecycle IMPLEMENTED + SOURCE-VERIFIED.

### 2026-12-03 — LOG-0077 — Maintenance gate ownership query added for nested spool accounting
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-G).
- **Тип:** SOURCE-FIX | RESERVATION-DOUBLE-COUNT-AVOIDANCE | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0075.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalMaintenanceGate.java`.
- **Изменения:** added package-private `isHeldByCurrentThread()` so history-spool append can distinguish ordinary append operations from recovery/compaction spool writes already covered by the active 1.5 GiB maintenance reservation. This avoids charging the same spool write both to S and as an independent transient reservation.
- **Post-change verification:** active branch HEAD `35b36cb778161a47d946bab55d619807aecf69ee`; gate source refetched, blob SHA `d0baf977d30cdfdb4ab2bad75353797233fe75c9`. Verified query delegates to the shared lock's current-thread ownership check. Source commit: `35b36cb778161a47d946bab55d619807aecf69ee`.
- **Boundary:** query is not yet used by `JournalEventSpool`; no behavior change is claimed until spool integration. No tests/build/runtime executed.
- **Status:** slice 1.3-G IN PROGRESS; ownership query IMPLEMENTED + SOURCE-VERIFIED.

### 2026-12-03 — LOG-0078 — History-spool append reserves bytes outside maintenance operations
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-G).
- **Тип:** SOURCE-FIX | HISTORY-SPOOL-FILESTORE-ADMISSION | POISONED-FAIL-CLOSED | POST-CHANGE-VERIFICATION.
- **Pre-change record:** LOG-0075; retained lease lifecycle LOG-0076; maintenance ownership query LOG-0077.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java`.
- **Изменения:** ordinary spool appends now reserve exact framed record bytes against the spool FileStore, flush the buffered record before releasing the reservation, and increment logical byte/event counters only after successful flush. Spool writes performed while the current thread owns the maintenance gate rely on the already-held 1.5 GiB envelope and avoid double reservation. A failed write/flush poisons the spool and retains its reservation; successful close-time deletion releases that retained reservation, while uncertain deletion keeps it charged.
- **Post-change verification:** active branch HEAD `a5ba366454251f059f48806dfa6d550c13868a59`; source refetched, blob SHA `121962f4df0c2d2c80776878d28fd0175b83dce8`. Verified conditional reservation, flush-before-release, poison-on-partial-write, retained reservation on failure and release only after verified path absence. Source commit: `a5ba366454251f059f48806dfa6d550c13868a59`.
- **Boundary:** process-local transient admission only. Existing committed spool bytes are not reconciled into global journal ceiling J at startup; no cross-process coordination or weighted heap admission.
- **Validation:** source refetch only; no tests/build/server/runtime/disk-full fault injection executed.
- **Status:** slice 1.3-G IN PROGRESS; spool append reservation IMPLEMENTED + SOURCE-VERIFIED; regression coverage pending.

### 2026-12-03 — LOG-0079 — History-spool disk admission regressions added; slice 1.3-G closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-G).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0075; lease lifecycle LOG-0076; maintenance ownership query LOG-0077; spool implementation LOG-0078.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventSpoolDiskAdmissionTest.java`.
- **Тестовые сценарии:** ordinary append verifies the spool file size matches `bytesWritten` before append returns (reservation is held through flush), event replay works, and close deletes the temporary file. Maintenance-owned append verifies it uses the outer maintenance envelope rather than flushing/reserving every event independently; replay flushes and reads the record after the gate is released, then close deletes the file.
- **Post-change verification:** active branch HEAD `774d0ba1516fe0d997162d2af9f2056286d2cef1`; `JournalEventSpool.java` refetched, blob `121962f4df0c2d2c80776878d28fd0175b83dce8`; `JournalEventSpoolDiskAdmissionTest.java` refetched, blob `804e5366891979122eba0cce0331fd92c83acdb3`. Verified conditional reservation, reserve-before-write, poison/retain-on-failure, release-after-delete and both test methods invoked from main. Test commits: `647d6976a4bb34421817bb7d318a5fdec7098a47` and cleanup `774d0ba1516fe0d997162d2af9f2056286d2cef1`.
- **Итог slice 1.3-G:** IMPLEMENTED + SOURCE-VERIFIED. Ordinary history-spool appends now reserve exact record bytes and flush before release; maintenance-owned writes are covered by S; failed writes poison the spool and keep reservation until verified deletion.
- **Оставшиеся ограничения Stage 1.3:** committed journal ceiling J/startup reconciliation is still absent; existing WAL/checkpoint/index/spool/torn-evidence bytes are not reconciled into one global committed budget; cross-process coordination and weighted heap admission remain absent. No measured memory weights or target-runtime free-space/quota behavior are established.
- **Проверка исполнения:** tests added but NOT executed; no build/server/runtime/disk-full fault injection. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED are not awarded.
- **Статус:** slice 1.3-G CLOSED (IMPLEMENTED + SOURCE-VERIFIED); Stage 1.3 IN PROGRESS.

### 2026-12-03 — LOG-0080 — Pre-change audit: committed journal disk inventory and startup reconciliation
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-H).
- **Тип:** PRE-CHANGE-AUDIT | COMMITTED-DISK-INVENTORY | STARTUP-RECONCILIATION.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `9ef61f6ab3545f94ca75c0fa04f3829f9054c1c2`; ledger blob `1f8a1d17cf064ce8f36ae28a76a4d7a9e86422a1`. Re-fetched `JournalDiskBudget.java` (`42c988f5a44fd78c486c09ba18aa81b2ada3ac94`), `PlacementJournal.java` (`faf38174f8722f04fd5adcde77229320af1a6e07`), `JournalShardedIndex.java` (`52ac41aa27ffcbca0a3f7d01395e88e6f05d2ac8`), `JournalCheckpoint.java` (`23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`) and `JournalCompactionMarker.java` (`bf1c92593e4ab9516eaa9dc5e5f9ab66f7ce1fac`).
- **Подтверждённое состояние:** `JournalDiskBudget` tracks transient FileStore reservations only; it has no committed-file inventory. `PlacementJournal` owns the WAL, sibling checkpoint and compaction marker, a sibling `.scratch` directory and a sibling `.indexes` directory. Torn-tail evidence is stored as WAL sibling files with `.torn-` suffixes. Checkpoint publication can leave sibling `.checkpoint.payload-*` and `.checkpoint.tmp-*` files after a crash; marker publication can leave `.compact.tmp-*`; shard temp files live under `.indexes` and are removed by shard-index startup cleanup; scratch is cleared on journal open.
- **Policy fact correction:** current branch `JournalShardedIndex.MAX_TOTAL_BYTES` is 320 MiB (not the older 64 GiB value in the Stage 1.2 audit's historical snapshot). The per-root quota remains distinct from process-wide committed accounting.
- **Gap:** after a restart there is no inventory of committed WAL/checkpoint/marker/index/history-spool/torn-evidence files and no process-wide sum across opened journal roots. FileStore usable-space checks see physical occupancy but do not expose per-journal ownership or a stable aggregate journal usage metric. No defensible process-wide J ceiling has been selected; Stage 1.2 explicitly requires target-host measurement before choosing one.
- **Slice 1.3-H scope:** add a fail-closed scanner for the exact journal-owned paths and crash-left sibling publication/evidence files; maintain an idempotent process-wide committed-byte snapshot keyed by normalized WAL identity and FileStore; reconcile after successful recovery and successful append/checkpoint/compaction mutations. Do not invent a global J ceiling or claim cross-process accounting. Symlink/special-file entries in owned trees must fail reconciliation rather than silently escape the inventory.
- **Evidence boundary:** static source audit only. No tests/build/runtime/disk-full fault injection executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-H pre-change audit recorded, implementation not started.

### 2026-12-03 — LOG-0081 — Committed journal disk inventory reconciles at startup and lifecycle boundaries; slice 1.3-H closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-H).
- **Тип:** SOURCE-FIX | COMMITTED-DISK-RECONCILIATION | REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0080.
- **Добавленный исходник:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsage.java`.
- **Изменённый исходник:** `.../journal/PlacementJournal.java`.
- **Добавленный тест:** `.../tests/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsageTest.java`.
- **Реализация:** introduced an idempotent process-local snapshot registry keyed by normalized WAL identity. Reconciliation counts the WAL, checkpoint, compaction marker, recursively owned scratch/index files, torn-tail evidence siblings, and crash-left checkpoint payload/temp and marker temp siblings. Per-FileStore byte subtotals and process-wide aggregate bytes are exposed for diagnostics. Directory traversal is streaming (no materialized path list); symbolic links and special files fail closed. `PlacementJournal` reconciles after successful startup recovery, standalone checkpoint publication, successful compaction and close.
- **Performance adjustment:** an initial implementation refreshed the full inventory after each append. Source review showed that this would rescan the entire index tree on every event and impose unbounded O(index-file-count) work on the hot append path. Those per-append scans were removed before closure. Consequently the registry is a point-in-time snapshot refreshed at startup/maintenance/checkpoint/close boundaries, not a continuously exact live counter.
- **Regression source:** test covers exact owned-file inventory including torn evidence and crash-left publication files, excludes unrelated sibling files, verifies idempotent replacement and process-wide multi-journal aggregation, rejects symlinks where supported, and checks PlacementJournal startup/close integration.
- **Post-change verification:** active branch HEAD `39b552d2586f6cfc128f58d00cc54b5f29e8db2e`. Refetched blobs: `JournalCommittedDiskUsage.java` `3b99b3f0a59523c12982073969ce6ab3f2757056`; `PlacementJournal.java` `13bfcb4c69847896129077f19fa3dbd450d775a7`; `JournalCommittedDiskUsageTest.java` `1585bba2432ae82d4ba6d489b8e82d393a6570b7`. Verified owned path coverage, temp/evidence prefixes, symlink rejection, streaming traversal, startup/checkpoint/compaction/close hooks, absence of per-append scans and presence of all four test scenarios.
- **Commits:** inventory scanner `1ca1743b61c596510418f1f9e1435e1fc700554b`; directory traversal correction `54829f6f11fb4f8b5349b9f0f4a542d606bfc89c`; lifecycle wiring `94d437ebdbb60c554220dd07c07e63fd9f0897be`; hot-path scan removal `ed8f1433bb30cbd782da8c381f05ef8c455e812c`; inventory tests `c0ec1894b0b7c77f2677ca0538c9652630243aaa` and lifecycle coverage `f0ba7b63314b9fce252c34c79df9a02852c1a75b`; streaming traversal `39b552d2586f6cfc128f58d00cc54b5f29e8db2e`.
- **Ограничения:** no process-wide committed-byte ceiling J is enforced; no cross-process aggregation; snapshots can be stale during ordinary append activity until a later reconciliation boundary; arbitrary external destinations passed to `writeCheckpoint(Path)` are outside the journal-owned inventory unless they are the configured checkpoint path; no measured target-host capacity policy.
- **Проверка исполнения:** tests added and source-refetched but NOT executed; no build/server/runtime/disk-full fault injection. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED are not awarded.
- **Итог slice 1.3-H:** IMPLEMENTED + SOURCE-VERIFIED; startup committed-file reconciliation and process-local snapshot registry are present. Slice closed with the above explicit freshness/quota boundaries; Stage 1.3 remains IN PROGRESS.

### 2026-12-03 — LOG-0082 — Pre-change audit: shard read heap amplification and process-wide serialization
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-I).
- **Тип:** PRE-CHANGE-AUDIT | SHARD-READ-HEAP | STREAMING-DECODE.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `111df3811703f352da69cefeb34bbe847a30b565`; ledger blob `f67d6289fcb8fc75504576a54e710251c65d562b`. Re-fetched `JournalShardGate.java` (`a674de476492a7e094a7bfcf8a4aa52d3778d288`), `JournalShardedIndex.java` (`52ac41aa27ffcbca0a3f7d01395e88e6f05d2ac8`) and `JournalShardedIndexTest.java` (`b529a2aaff232ac84abfeedd52da1666bb80f583`).
- **Подтверждённое состояние:** `JournalShardGate` is a fair process-wide exclusive lock, so at most one shard read/materialization/publication operation can run at a time across journal instances. Current shard bounds are 4,096 entries, 80 MiB encoded file, 64 MiB individual value and 320 MiB committed bytes per index root. The read path still calls `Files.readAllBytes(path)`, retaining the complete encoded shard byte array while also decoding all values into a `TreeMap`; this duplicates up to the encoded shard size in heap before accounting for map/object overhead. The write path already streams the replacement shard to a temporary FileChannel and no longer builds a full serialized output byte array.
- **Policy constraint:** no target-host heap measurements exist, so no invented per-operation byte weight or global heap budget is safe to certify. Keep the existing single-operation process-wide gate; reduce avoidable duplicate allocation first. The Stage 1.2 audit's historical 64 GiB index-root value is stale for this branch; current source says 320 MiB.
- **Slice 1.3-I scope:** replace whole-file shard read with bounded streaming decode: validate initial/final file size, parse header and entries incrementally, update CRC32C over the exact existing wire bytes, enforce payload/key/value limits before allocation, reject unordered/duplicate keys and trailing data, and preserve the existing return type/API. Add regression coverage for multi-megabyte values and corruption/truncation.
- **Explicit exclusions:** no weighted heap admission number is introduced; no claim that TreeMap/object overhead is measured; no change to shard file format, count/byte ceilings, process-wide lock ordering or per-root quota.
- **Evidence boundary:** source audit only. No tests/build/runtime/heap profiling executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-I pre-change audit recorded, implementation not started.

### 2026-12-03 — LOG-0083 — Shard read now decodes incrementally without retaining the encoded whole-file array; slice 1.3-I closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-I).
- **Тип:** SOURCE-FIX | SHARD-STREAMING-DECODE | CRC-PRESERVATION | REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0082.
- **Изменённый исходник:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Изменённый тест:** `.../tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexTest.java`.
- **Изменения:** replaced `Files.readAllBytes()` and the in-memory ByteArrayInputStream view with buffered sequential decoding. The reader now validates the initial file-size envelope, header, entry count, key/value limits and declared payload remaining bytes before allocation; incrementally updates CRC32C over the original header/length/key/value wire bytes; rejects unordered/duplicate keys, incomplete or excess payload, checksum mismatch and trailing bytes; and rechecks file size after read. Existing shard format and API are unchanged. The global fair `JournalShardGate` still limits the JVM to one shard materialization/publication operation at a time.
- **Regression source:** existing exact-80-MiB shard boundary scenario now performs a successful read of the 64-MiB value through the streaming path before checking over-limit rejection. Added a truncated-shard fixture to verify no partial value is returned. Existing CRC corruption and cross-index serialization tests remain in the test runner.
- **Post-change verification:** active branch HEAD `c0d683ddf59bed115430bf8ed076fc4f457eb4c9`. Refetched source blob `JournalShardedIndex.java` `3692a934f4fc290bdef7c0c3a5ade1bce11fdc76`; test blob `JournalShardedIndexTest.java` `839c8ba2e65dbe0d82062c52acc1225375ca6538`. Verified no whole-file byte array in `readShard`, incremental CRC coverage, payload bounds, exact payload consumption, trailer validation, post-read size check and test invocation.
- **Commits:** streaming decoder `63938d6b81e10c1e6aeb075fd2d19d55d1e89856`; regression additions `c0d683ddf59bed115430bf8ed076fc4f457eb4c9`.
- **Ограничения:** decoded values and the bounded TreeMap remain resident during one operation; map/object-graph overhead is not measured. The process-wide exclusive shard gate is a concurrency ceiling, not weighted heap admission. No target-host heap profiling or global weighted heap budget was introduced.
- **Проверка исполнения:** tests modified and source-refetched but NOT executed; no build/server/runtime/heap benchmark/fault injection. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED are not awarded.
- **Итог slice 1.3-I:** IMPLEMENTED + SOURCE-VERIFIED; duplicate encoded-shard byte-array retention removed. Slice closed with object-graph measurement and weighted admission remaining explicit Stage 1.3 work.

### 2026-12-03 — LOG-0084 — Pre-change audit: prevent deterministic shard quota failures after WAL force
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-J).
- **Тип:** PRE-CHANGE-AUDIT | PRE-WAL-CAPACITY-ADMISSION | RECOVERY-AVAILABILITY.
- **Проверка перед записью:** active branch `pnx-terra-standalone-integration`, HEAD `49445a0cc6deb08bf725c170fd5097ffce8e1c0e`; ledger blob `1d7ff34fbc37b5a0d81392f9913c61fffa2009e1`. Re-fetched `PlacementJournal.java` (`13bfcb4c69847896129077f19fa3dbd450d775a7`) and `JournalShardedIndex.java` (`3692a934f4fc290bdef7c0c3a5ade1bce11fdc76`).
- **Подтверждённое состояние:** logical placement/anchor/applied identity ceilings are checked before WAL append, but physical shard entry/byte/root quotas are currently enforced only inside `publishShard()`, after the WAL frame has been forced. On a deterministic shard/root quota failure the live journal is poisoned; reopen rebuilds the same derived projection and can fail at the same quota again. The WAL remains authoritative, but generation availability is blocked.
- **Mutation inventory:** placement append writes `placements`, zero or more `entity-owners`, and one `targets` entry for each newly indexed target chunk; anchor-start writes `started-anchors`; chunk-applied writes `applied-chunks`; anchor-complete writes `started-anchors` when the identity is new plus `completed-anchors`. These effects can touch multiple keys in the same shard, so a correct preflight must stage all mutations by shard and validate the final projected shard/root size, not independently test each mutation against the original shard.
- **Slice 1.3-J scope:** add a batch preflight API to `JournalShardedIndex` that loads each affected shard once, applies the proposed ordered mutations in memory, checks final per-shard entry/encoded-byte limits and aggregate 320 MiB root quota, and rejects before WAL force. Wire it into all four append event types. Keep actual post-WAL publication unchanged and fail-closed for genuine I/O faults; do not claim that preflight prevents disk-full or external filesystem changes. Add a regression proving deterministic root-quota rejection leaves WAL size and logical indexes unchanged.
- **Locking constraint:** retain existing `PlacementJournal lock → JournalShardGate → JournalShardedIndex lock` order. Preflight must not hold the shard gate while acquiring any maintenance gate.
- **Evidence boundary:** static source audit only. No tests/build/runtime/disk-full fault injection executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-J pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0085 — Re-audit of shard quota preflight after branch advanced beyond LOG-0084
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-J).
- **Тип:** PRE-CHANGE-AUDIT | BRANCH-RECONCILIATION | REGRESSION-GAP.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, current HEAD `f715b80cf0797114148affb2f83ee5c4e6bc3294` (parent `75fb8de891b33ffa44533d534b5f8b7122f43e87`). This supersedes the older HEAD recorded in LOG-0084. Current fetched blobs: `PlacementJournal.java` `dadff1d821526ea657fb2eee2d84d4d4c57f8c82`; `JournalShardedIndex.java` `b2f6d12f70f603a47b3120aee6d114fa208a43ea`; `JournalShardedIndexTest.java` `638b44b4800a3205ade518ceb23ab8e9ddf32aad`; `PlacementJournalShardQuotaPreflightTest.java` `d21619547bada1caaa1d5c02ee4243c350d231f4`.
- **Сверка с LOG-0084:** несмотря на отметку «implementation not started» в LOG-0084, в текущем HEAD уже присутствует `JournalShardedIndex.preflightBatch`, который группирует изменения по shard, моделирует последовательные размеры и проверяет лимиты до публикации. `PlacementJournal` вызывает его перед WAL append для placement (включая entity-owner/target индексы), anchor-start, chunk-applied и anchor-complete. Значит кодовая реализация J была внесена после зафиксированного аудита и до текущей ревизии, но её переходы не были отражены в предыдущем ledger tail.
- **Подтверждённое тестовое покрытие:** `PlacementJournalShardQuotaPreflightTest` уже проверяет отказ до WAL append и отсутствие видимых изменений для anchor-start, placement + secondary indexes, а также multi-shard anchor-complete; после снятия искусственного quota condition проверяется возможность продолжить работу. `JournalShardedIndexTest` отдельно проверяет batch preflight для последовательных same-shard замен и отсутствие публикации во время preflight.
- **Обнаруженный пробел:** dedicated PlacementJournal regression не содержит сценария для `appendChunkApplied`, хотя production path вызывает preflight. Также в этой проверке не подтверждено, что новый dedicated test включён в фактический test runner/CI. Следующий ограниченный шаг: добавить chunk-applied pre-WAL quota regression, проверить включение теста в runner и записать результат. Не менять production algorithm без конкретного дефекта.
- **Ограничения доказательств:** source refetch/static inspection only. Ни тесты, ни сборка, ни runtime не запускались в рамках этой проверки. Никакие BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED статусы не присваиваются.
- **Статус:** slice 1.3-J IMPLEMENTATION PRESENT + PARTIALLY SOURCE-VERIFIED; regression gap remains; Stage 1.3 IN PROGRESS.


### 2026-12-03 — LOG-0086 — Chunk-applied WAL quota preflight regression added; slice 1.3-J closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-J).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0085.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalShardQuotaPreflightTest.java`.
- **Изменение:** added `chunkAppliedQuotaFailureHappensBeforeWalAppend()` and invoked it from the test class main. It injects the 320 MiB index-root ceiling, attempts `appendChunkApplied`, verifies WAL size is unchanged and the acknowledgement is absent from the derived index, removes the injected ceiling, then verifies the same journal can successfully append and query the acknowledgement. Digest fixture uses the existing public `PlacementDigest.compute(Collection<PlacementRecord>, ChunkPos)` contract.
- **Runner audit:** `validation/run-core-tests.sh` compiles all Java sources under `source` and `tests`, then discovers every `*Test.java` under `tests` and invokes its main class (excluding only two explicitly named lifecycle tests). The dedicated quota-preflight test is therefore included by the runner's generic discovery loop; no separate registration change is required.
- **Post-change verification:** branch HEAD after test commit `d2adadddf29a7969783c2d3019ec937e75a8612e`. Re-fetched test blob `76e61480ff85272455910b1b3af897f6738f5494`; verified the new method exists and is called by main. Re-fetched `PlacementDigest.java` and confirmed the invoked compute signature. Production source at the branch HEAD still preflights all four WAL event kinds before `appendFrame`; `JournalShardedIndex.preflightBatch` validates per-shard entry/byte ceilings and process-local root replacement peak in mutation order without publishing data.
- **Итог slice 1.3-J:** implementation present; regression source covers placement and its secondary indexes, anchor-start, anchor-complete multi-shard replacement peak, and chunk-applied; runner discovery verified. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** source inspection only. `run-core-tests.sh` was not executed; no Java compilation, test execution, full build, runtime, disk-full injection, or concurrent external filesystem mutation test was performed. Therefore BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED are not awarded. Preflight prevents deterministic quota rejection based on the observed in-process index snapshot, not external disk exhaustion or races with another process.
- **Следующий шаг:** start a new bounded 1.3-K pre-change audit. Do not start mini-stage 1.4 or any Stage 2–10 work.


### 2026-12-03 — LOG-0087 — Pre-change audit: retained FileStore reservations after failed cleanup
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-K).
- **Тип:** PRE-CHANGE-AUDIT | DISK-RESERVATION-LIFECYCLE | REGRESSION-GAP.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `13c0e4f2c86a9dd392a0f3e1ab15b32e4c2b4f46`. Re-fetched `JournalDiskBudget.java` blob `42c988f5a44fd78c486c09ba18aa81b2ada3ac94` and `JournalDiskBudgetTest.java` blob `e72987b1c151b6d89b5d620636b36fa0c912a30c`.
- **Подтверждённое поведение:** `JournalDiskBudget.reserve` aggregates transient reservations per process-local FileStore key. A `Lease.retain()` prevents ordinary `close()` from releasing bytes after an uncertain/failed cleanup; `releaseRetained()` releases only a retained, not-yet-closed lease after the caller has verified deletion. `PlacementJournal.appendFrame` retains its reservation when rollback truncation/force fails; `JournalEventSpool` retains a failed append reservation until successful spool deletion.
- **Пробел тестирования:** `JournalDiskBudgetTest` currently checks invalid reservations, nearest-existing-parent resolution and shared admission across directory aliases, but does not directly verify the retained-lease state transition. A regression could accidentally release bytes on close despite `retain()`, or fail to release them after verified cleanup, without this test detecting it.
- **Ограниченный scope 1.3-K:** extend only `JournalDiskBudgetTest` with a FileStore admission scenario: reserve nearly all available bytes, retain the lease, call close and prove a second reservation is still rejected; then call `releaseRetained()` and prove a new reservation succeeds. Reuse the existing FileStore safety-reserve calculation and skip safely when the environment has no measurable reservable capacity. No production policy or numerical quota changes.
- **Evidence boundary:** source inspection only. No tests/build/runtime or forced filesystem rollback failure executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-K pre-change audit recorded, regression not yet added.


### 2026-12-03 — LOG-0088 — Retained FileStore reservation lifecycle regression added; slice 1.3-K closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-K).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0087.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java`.
- **Изменение:** added and invoked `retainedReservationsSurviveCloseUntilVerifiedRelease()`. The test reserves all but one byte of the currently admissible FileStore envelope, calls `retain()` and ordinary `close()`, verifies that a reservation through an alias path is still rejected, then calls `releaseRetained()` and verifies that a fresh one-byte reservation succeeds. It reuses the existing 2 GiB / 20%-of-capacity safety reserve calculation and handles environments without measurable reservable capacity consistently with the existing test.
- **Production scope:** no production source or quota constants changed; the existing retain/release semantics were tested directly.
- **Post-change verification:** branch HEAD after test commit `b40b2eddb5a3bdb6bbb287b92ef29afccbd26697`. Re-fetched test blob `113a445f521a80398158448258ac169d76984f05`; verified method presence and invocation from main. Re-fetched `JournalDiskBudget.java` and confirmed production implementation remained unchanged. Re-fetched `validation/run-core-tests.sh`; its generic test discovery and execution loop includes this test.
- **Итог slice 1.3-K:** regression source now protects reservation retention across ordinary close and release after verified cleanup. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** no test execution, Java compilation, full build, runtime, forced WAL rollback failure, or forced spool deletion failure performed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned. The test validates process-local accounting transitions, not OS-level disk reservation or cross-process coordination.
- **Следующий шаг:** begin a new bounded 1.3-L pre-change audit; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0089 — Pre-change audit: maintenance spool writes exceed the reserved disk envelope
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-L).
- **Тип:** PRE-CHANGE-AUDIT | MAINTENANCE-DISK-ADMISSION | SPOOL-RESERVATION-GAP.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `132ef02540f8c76747b15eda0093b73d9618a001`. Re-fetched `JournalMaintenanceGate.java`, `JournalEventSpool.java`, `JournalEventExternalCompactor.java`, `JournalEventSpoolDiskAdmissionTest.java`, and `JournalCheckpoint.java` from this branch.
- **Подтверждённое состояние:** `JournalMaintenanceGate` reserves a fixed 1.5 GiB process-local FileStore envelope. `JournalEventSpool.MAX_SPOOL_BYTES` is 16 GiB. While the current thread owns the maintenance gate, `JournalEventSpool.append` currently skips its exact per-record `JournalDiskBudget.reserve` and skips the immediate flush, relying exclusively on the fixed outer envelope. The external compactor appends to both a deduplicated spool and a result spool while the maintenance gate is held. Thus the spool's permitted logical growth is substantially larger than the fixed reservation; once the operation grows beyond the reserved envelope, the FileStore safety reserve is no longer protected by per-record admission.
- **Existing regression:** `JournalEventSpoolDiskAdmissionTest.maintenanceAppendUsesOuterReservation` explicitly expects a maintenance append to remain buffered and avoid per-record reservation. That expectation codifies the unsafe bypass and must be replaced.
- **Ограниченный scope 1.3-L:** make each spool append reserve its exact framed record bytes and flush before releasing that lease regardless of maintenance-gate ownership. Keep the 1.5 GiB maintenance lease as additional headroom for other maintenance artifacts; do not remove or resize it in this slice. Update the maintenance append regression to require on-disk size to equal `bytesWritten()` before append returns. Do not claim this covers external-sort run/merge files; their separate temporary-file admission requires a subsequent audit.
- **Потенциальная цена:** extra FileStore query/monitor admission and flush per spool event during compaction. Correctness and safety take priority; performance should be measured later, not assumed.
- **Evidence boundary:** static source audit only. No test/build/runtime or low-disk fault injection executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-L pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0090 — Maintenance spool writes now retain per-record FileStore admission; slice 1.3-L closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-L).
- **Тип:** SOURCE-FIX | MAINTENANCE-DISK-ADMISSION | REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0089.
- **Изменённые пути:**
  - `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java`.
  - `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventSpoolDiskAdmissionTest.java`.
- **Реализация:** every spool append now reserves its exact framed record bytes through `JournalDiskBudget.reserve`, including when the current thread owns `JournalMaintenanceGate`. It flushes before incrementing logical counters and before releasing the record lease. On write/flush failure, the spool is poisoned and the reservation is retained until verified deletion. The 1.5 GiB maintenance reservation remains active as additional headroom for other maintenance artifacts; no quota value was changed.
- **Regression update:** renamed the maintenance scenario to `maintenanceAppendStillReservesAndFlushesEachRecord`; while the maintenance gate is held, it now requires the file size to equal `bytesWritten()` before the append returns. The test remains invoked by main.
- **Post-change verification:** branch HEAD after both commits `f6df3db4c0acd4f2c2e2d319e6c4e41dad8fdcc6`. Production source blob `b08b9c91284266e29c5a32e75ff5b66979b7f849`; test blob `578087d9c190786d1c08f94ad5a034cd3ff198ab`. Re-fetch confirmed unconditional per-record reservation, no maintenance bypass, flush-before-counter update/release, retained reservation on failure, and updated test invocation/assertion. `run-core-tests.sh` generic discovery/execution loop includes the test.
- **Итог slice 1.3-L:** the maintenance-owned spool no longer relies solely on the fixed 1.5 GiB envelope for a spool whose own configured maximum is 16 GiB. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Оставшиеся риски:** `JournalEventExternalCompactor` also creates external-sort run and merge files directly under scratch without per-file `JournalDiskBudget` leases. The 1.5 GiB maintenance envelope does not by itself prove a bound for the aggregate run/merge peak. This is explicitly outside this slice and must be audited next. No tests/build/runtime or low-disk fault injection executed; BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned.
- **Следующий шаг:** begin a separate 1.3-M audit for external-sort run/merge temporary-file admission. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0091 — Pre-change audit: external-sort run and merge files bypass FileStore admission
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-M).
- **Тип:** PRE-CHANGE-AUDIT | EXTERNAL-COMPACTION-DISK-ADMISSION | TEMP-FILE-PEAK.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `b799617ae0b106c591fba17603c2d5505a21e475`. Re-fetched `JournalEventExternalCompactor.java` and inspected its complete run-building and merge lifecycle.
- **Подтверждённое состояние:** `flushRun` creates a scratch run file and writes up to `MAX_RUN_BYTES` of encoded event payload plus per-record framing, without a `JournalDiskBudget` lease. `mergeSortedRunGroup` creates a merged file while all source files still exist, also without a lease; the caller deletes source runs only after the merged file has been completely written. The external compactor can therefore temporarily duplicate a substantial portion of the event history. The 1.5 GiB `JournalMaintenanceGate` envelope is fixed and is not tied to the actual output size of these files.
- **Связь с LOG-0090:** spool record writes now re-check current FileStore headroom, but that does not cover the compactor's direct run/merge file writes. This is a separate remaining path in the same maintenance operation.
- **Ограниченный scope 1.3-M:** add pre-write FileStore admission for each run and merge output. For a run, reserve a conservative upper bound of `MAX_RUN_BYTES + 8 * recordCount` before creating the file; for a merge, reserve the sum of the current input-file sizes before creating the merged output. Release the transient lease only after output close/flush succeeds. If a failed output cannot be verified deleted, retain its lease. Preserve the existing fan-in, ordering, CRC, and cleanup protocol. Add a low-capacity regression proving a run is rejected before a scratch run file is created.
- **Ограничения scope:** this protects the write-time peak for each run/merge output and uses fresh FileStore usable-space checks on subsequent writes; it does not introduce cross-process coordination, a process-wide committed-byte ceiling, or a full aggregate scratch inventory. Existing maintenance reservation remains as headroom for checkpoint/marker and other maintenance writes.
- **Evidence boundary:** source inspection only. No tests/build/runtime or low-disk fault injection executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-M pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0092 — External-sort run and merge outputs now acquire write-time disk reservations
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-M).
- **Тип:** SOURCE-FIX | EXTERNAL-COMPACTION-DISK-ADMISSION | POST-CHANGE-SOURCE-CHECK.
- **Pre-change record:** LOG-0091.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java`.
- **Изменения:** `flushRun` now reserves a conservative upper bound of `MAX_RUN_BYTES + 8 * buffer.size()` before creating a run file. `mergeSortedRunGroup` sums the current input-run file sizes with overflow detection and reserves that amount before creating the merged output while source runs still exist. Both paths hold the reservation through output close/flush. If failed output deletion cannot be verified with `NOFOLLOW_LINKS`, its lease is retained; successful cleanup releases the lease. Existing sorting order, CRC encoding, merge fan-in, and source-run deletion order are unchanged.
- **Post-change source verification:** branch HEAD `d27f1bd546e0aacfb4baba0135a0f1f32a5b9dc6`; source blob `074551065ca02aa3a985c2238632c8ce4c5ef44f`. Re-fetched and confirmed pre-create reservation in both output paths, checked sum overflow handling, and fail-closed retained lease when failed-output deletion cannot be verified.
- **Промежуточный статус:** production source fix IMPLEMENTED + SOURCE-VERIFIED. Regression test and mini-slice close still pending. No tests/build/runtime executed.


### 2026-12-03 — LOG-0093 — Run admission refined to exact encoded output size
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-M).
- **Тип:** SOURCE-REFINEMENT | DISK-ADMISSION-BOUND | POST-CHANGE-SOURCE-CHECK.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java`.
- **Изменение:** refined `flushRun` to receive the already-accounted `bufferedBytes` from all six call sites and reserve exactly `encodedPayloadBytes + 8 * recordCount`, rather than pessimistically reserving the full 64 MiB run ceiling for small runs. The method validates the payload-byte bound before admission. Merge reservation remains the sum of input file sizes.
- **Post-change source verification:** branch HEAD `28ca350c3a49bb1e77ddaefab4f31983b2342b74`; blob `dd7c6c91c4bdce00d0c9ab44c89f675600ddd230`. Confirmed all six run flush call sites pass the tracked encoded payload count and both run/merge paths still reserve before creating output files.
- **Статус:** source refinement IMPLEMENTED + SOURCE-VERIFIED; low-capacity regression and slice closure pending. No tests/build/runtime executed.


### 2026-12-03 — LOG-0094 — External-sort temporary-file admission regression added; slice 1.3-M closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-M).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0091; implementation and exact-size refinement: LOG-0092–LOG-0093.
- **Добавленный тест:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorDiskAdmissionTest.java`.
- **Тестовый сценарий:** creates a source event spool and scratch directory, reserves all but one byte of the currently admissible FileStore envelope, invokes the external compactor, expects fail-closed admission, and verifies that no scratch output or final compacted spool remains. If the environment has no measurable capacity beyond the safety reserve, it follows the existing disk-budget test convention and verifies that even a one-byte reservation is rejected. Unexpected successful compactor output is explicitly closed.
- **Post-change source verification:** branch HEAD `7495a5ddafeaa1946621ada328b9ce1defd310d2`; compactor blob `dd7c6c91c4bdce00d0c9ab44c89f675600ddd230`; test blob `ffc29e58aa65a9fd307d9bc396f7ee40baa2b841`. Verified run reservation precedes `pnx-run-` creation; merge reservation precedes `pnx-merge-` creation and uses the sum of input sizes; both failed-output paths retain reservations if deletion cannot be verified. Test invokes the compactor and checks cleanup. `run-core-tests.sh` generically discovers and invokes the new `*Test.java` class.
- **Итог slice 1.3-M:** run and merge outputs now have write-time FileStore admission, cleanup-aware lease retention, and a low-capacity run-admission regression. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** test source has not been executed. Merge admission was verified by source inspection but has no dedicated low-capacity merge-path runtime test. No Java compilation, core test run, full build, runtime, or forced cleanup-failure test performed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned. Admission is process-local and does not provide cross-process coordination or a global committed-scratch quota.
- **Следующий шаг:** begin a separate 1.3-N audit of checkpoint publication temporary-file admission and cleanup. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0095 — Checkpoint and compaction-marker publication admission audited; no source change required
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-N).
- **Тип:** PRE-CHANGE-AUDIT | MAINTENANCE-ENVELOPE-BOUND | NO-CHANGE-JUSTIFIED.
- **Проверка:** active branch HEAD at audit start `4999a82a6b028b725ab6c44965a5bb8820bde151`. Re-fetched `JournalCheckpoint.java` blob `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`, `JournalCompactionMarker.java`, and `PlacementJournal.java`.
- **Подтверждённые пределы:** checkpoint payload is capped at 256 MiB. Atomic publication may temporarily hold the previous checkpoint, the new payload temporary, and the final-format temporary concurrently; a conservative upper bound is approximately 3 × 256 MiB plus small headers/digest. The process-wide maintenance admission reserves 1.5 GiB before production checkpoint publication. `writeCheckpoint(destination)` reserves against the destination FileStore; compaction reserves against the WAL path, with checkpoint and marker as siblings. The marker temporary is only 48 bytes.
- **Cleanup semantics:** checkpoint payload temp is deleted in `finally`; unpublished final temp is also deleted. On an uncertain publication/cleanup failure, the PlacementJournal caller retains the maintenance reservation. Marker publication uses a 48-byte temp and the same maintenance gate during compaction.
- **Conclusion:** the configured 1.5 GiB maintenance envelope exceeds the checkpoint publication's bounded three-copy peak (approximately 768 MiB), leaving additional margin. No separate per-file reservation is required for these bounded checkpoint/marker outputs under the current call graph. No production change made; changing the envelope would add complexity without a demonstrated capacity gap.
- **Ограничения:** conclusion depends on the current 256 MiB checkpoint cap and production callers acquiring the maintenance gate. This is static source reasoning, not a measured filesystem guarantee; no disk-full injection, test execution, build, or runtime performed.
- **Статус:** slice 1.3-N CLOSED as AUDITED / NO CHANGE REQUIRED; Stage 1.3 remains IN PROGRESS.
- **Следующий шаг:** audit the remaining WAL recovery and checkpoint replay heap bounds before selecting the next source fix.


### 2026-12-03 — LOG-0096 — WAL recovery and checkpoint replay heap bounds audited
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-O).
- **Тип:** PRE-CHANGE-AUDIT | RECOVERY-HEAP-BOUND | NO-CHANGE-JUSTIFIED-WITH-LIMITATION.
- **Проверка:** active branch HEAD at audit start `524084cf949413fd70d444ae256f2f38389e57a0`. Re-fetched `PlacementJournal.java` and `JournalCheckpoint.java` and inspected WAL recovery, torn-tail preservation, checkpoint replay, and compatibility snapshot APIs.
- **Подтверждённые bounded paths:** WAL recovery validates frame length against 64 MiB before allocating one payload and processes one decoded event at a time. Torn-tail evidence copying is streamed through a 64 KiB buffer; a valid incomplete final frame cannot exceed the configured 64 MiB frame envelope. Checkpoint `readEach` validates the file against the 256 MiB encoded payload cap, scans once for validation and once for replay, and decodes/forwards one event at a time. Production `PlacementJournal.loadCheckpoint` uses `readEach`, not the whole-snapshot reader. Event spool replay similarly reads one bounded record at a time.
- **Оставшийся API-риск:** compatibility APIs `PlacementJournal.events()`, `PlacementJournal.checkpointSnapshot()`, and `JournalCheckpoint.read()` materialize event lists in heap. Their maximum source histories can be materially larger than a safe heap allocation; no target-host heap measurements or defensible compatibility snapshot cap have been established. These APIs are distinct from the authoritative recovery/replay path and should not be used for large live histories. No arbitrary memory cap was introduced without measurement or a compatibility decision.
- **Вывод:** no defect found in the authoritative WAL/checkpoint replay path that justifies a source change in this slice. Preserve streaming replay. Keep compatibility materialization as an explicit unresolved limitation for later API/heap-policy work.
- **Evidence boundary:** static source audit only. No tests/build/heap profiling/runtime executed.
- **Статус:** slice 1.3-O CLOSED as AUDITED; authoritative replay paths are SOURCE-VERIFIED; compatibility materialization risk remains open. Stage 1.3 IN PROGRESS.
- **Следующий шаг:** audit checkpoint compaction external-run cleanup and failure recovery interactions, including retained disk reservations and scratch cleanup idempotence.


### 2026-12-03 — LOG-0097 — Pre-change audit: external-compactor cleanup can skip later cleanup groups
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-P).
- **Тип:** PRE-CHANGE-AUDIT | COMPACTION-CLEANUP-FAILURE | SCRATCH-RESIDUE.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `a94b41e140e3b7b0b7b4d15d50addcf20a5b0cf8`; `JournalEventExternalCompactor.java` blob `dd7c6c91c4bdce00d0c9ab44c89f675600ddd230`.
- **Подтверждённое состояние:** top-level compactor `finally` executes `deleteRuns(identityRuns)`, then `deleteRuns(sequenceRuns)`, then deletes the deduplicated spool path. Each `deleteRuns` aggregates failures within its own list, but if the first call throws, Java exits the `finally` block and skips the sequence-run cleanup and deduplicated-spool deletion. A cleanup exception can also replace the original compaction failure. The catch path closes the result spool but catches only `IOException | RuntimeException`, not `Error`.
- **Риск:** one undeletable identity-run file can prevent cleanup attempts for unrelated sequence runs and the deduplicated spool. The maintenance reservation is retained by the caller on propagated compaction failure, but scratch residue remains until later startup cleanup; the original failure diagnostics can be obscured.
- **Ограниченный scope 1.3-P:** make cleanup best-effort across every artifact group, aggregate cleanup failures, and attach them as suppressed exceptions to the primary failure rather than skipping later cleanup or masking the cause. Include `Error` in the primary-failure cleanup path while rethrowing it unchanged. Add a deterministic helper-level regression with a non-empty directory in the first cleanup group and deletable files in subsequent groups; verify all later deletions are attempted and cleanup failure is suppressed on the primary exception.
- **Ограничения scope:** do not weaken fail-closed behavior, release retained disk reservations without verified deletion, or change compaction ordering/WAL authority. Startup scratch cleanup remains the final recovery safety net.
- **Evidence boundary:** source inspection only. No tests/build/runtime or filesystem cleanup fault injection executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-P pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0098 — Compactor cleanup now attempts every artifact group and preserves primary failures
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-P).
- **Тип:** SOURCE-FIX | CLEANUP-FAILURE-AGGREGATION | POST-CHANGE-SOURCE-CHECK.
- **Pre-change record:** LOG-0097.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java`.
- **Изменения:** top-level compactor cleanup now delegates to `cleanupArtifacts`, which independently attempts identity-run deletion, sequence-run deletion, and deduplicated-spool deletion, aggregating all cleanup exceptions. When a primary failure exists, the aggregate is attached as suppressed rather than replacing it. The main failure handler now includes `Error`, closes any partially produced result spool, and rethrows the original throwable. If cleanup alone fails after an otherwise successful compaction, the result spool is closed before the cleanup failure is propagated.
- **Post-change source verification:** branch HEAD `67a40c7a8151fd3056aff983f23165a9c335fc11`; source blob `1ce7f6e0c257d94dcf359076485664eda2350858`. Re-fetched source confirms all three cleanup groups are attempted, the original throwable is preserved, and the result spool is closed on failure.
- **Промежуточный статус:** production fix IMPLEMENTED + SOURCE-VERIFIED; deterministic cleanup-failure regression and mini-slice close pending. No tests/build/runtime executed.


### 2026-12-03 — LOG-0099 — External-compactor cleanup failure regression added; slice 1.3-P closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-P).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0097; implementation record: LOG-0098.
- **Добавленный тест:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorCleanupTest.java`.
- **Сценарий:** injects a non-empty directory into the first cleanup group, with deletable sequence-run and deduplicated-spool files in later groups. Calls the production cleanup helper with a primary compaction exception and verifies the undeletable directory remains, both later artifacts are deleted, and the cleanup error is attached as a suppressed exception to the primary failure.
- **Post-change verification:** branch HEAD `4d4cb0fce46e1362f363bb00931c1626034a628b`; compactor blob `1ce7f6e0c257d94dcf359076485664eda2350858`; test blob `c1384d6219155e375637ffb26ba0083c1fb576a5`. Re-fetched source and test; confirmed helper visibility, test invocation of helper, later-group deletion assertions, and suppressed-failure assertion. `run-core-tests.sh` generic discovery/execution loop includes the new test.
- **Итог slice 1.3-P:** cleanup attempts every scratch artifact group even after an earlier deletion failure; original compaction failure remains primary; partial result spool is closed on failure. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** regression source not executed. No Java compilation, core tests, full build, runtime, forced OS-level deletion failure during a live compaction, or restart recovery test executed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned. Undeletable residue is still left for startup scratch cleanup; retained maintenance reservations remain fail-closed.
- **Следующий шаг:** audit startup cleanup of scratch/index trees for symlink and non-regular-file handling, and ensure failures do not partially destroy authoritative data. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0100 — Pre-change audit: startup scratch/index cleanup materializes paths and lacks mount-boundary checks
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-Q).
- **Тип:** PRE-CHANGE-AUDIT | STARTUP-CLEANUP-HEAP | FILESYSTEM-BOUNDARY.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `f1f62e4ea68554f577380ad8c6cee565e3d651ca`; `PlacementJournal.java` current source blob `dadff1d821526ea657fb2eee2d84d4d4c57f8c82`.
- **Подтверждённое состояние:** `clearScratchDirectory` and `clearDerivedIndexDirectory` both use `Files.walk(...).sorted(reverseOrder()).toList()`, materializing the complete path inventory in heap before deleting. They do not explicitly reject symlink/special entries or verify that the owned root and nested directories remain on the journal's FileStore. Java's default `Files.walk` does not follow symbolic links, but it does traverse mounted directories; an unexpected nested mount under `.scratch` or `.indexes` could therefore expose unrelated files to recursive deletion.
- **Data ownership:** these routines target only scratch and derived index directories, which are rebuilt from authoritative WAL/checkpoint state; they do not intentionally delete the WAL, checkpoint, or compaction marker. Nevertheless, deletion should remain confined to the owned filesystem tree.
- **Ограниченный scope 1.3-Q:** replace list-materializing deletion with streaming `Files.walkFileTree` post-order cleanup without `FOLLOW_LINKS`. Before deletion, validate that the root is a real directory, not a symlink/special file, and that root/nested directories (and visited files where practical) remain on the same FileStore as the parent. Fail closed on symlinks, non-regular entries, or FileStore boundary changes. Add a regression with a nested symlink to an external sentinel directory and verify startup refuses the suspicious tree without modifying the target.
- **Ограничения scope:** preserve authoritative WAL/checkpoint/marker files; no symlink following; no full path list; partial cleanup may only affect rebuildable scratch/index content. Cross-process directory mutation/TOCTOU remains outside the process-local WAL lock guarantee.
- **Evidence boundary:** static source audit only. No tests/build/runtime or mount-boundary integration test executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-Q pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0101 — Startup owned-directory cleanup is streaming and validates filesystem boundaries
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-Q).
- **Тип:** SOURCE-FIX | STARTUP-CLEANUP-HEAP | FILESYSTEM-BOUNDARY | POST-CHANGE-SOURCE-CHECK.
- **Pre-change record:** LOG-0100.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
- **Изменения:** both scratch and derived-index cleanup now delegate to `clearOwnedDirectory`. The helper validates the root as a real directory, checks the root against its parent FileStore, performs a complete streaming pre-validation pass, then performs a streaming post-order deletion pass. It rejects symlinks, non-regular file entries, and nested directory/file entries on a different FileStore. No path list is materialized; the directory is recreated after successful cleanup. The validation pass ensures a suspicious entry is discovered before deletion begins.
- **Post-change source verification:** branch HEAD `6465d386aa66fa9e35702ef92afac6c4c6e248a7`; source blob `a7a120ae0a9eb99805e1928024c7fd7b5dec56f6`. Re-fetched source confirms two `walkFileTree` passes, no `toList()` path materialization, NOFOLLOW root inspection, symlink/non-regular rejection, and FileStore checks.
- **Промежуточный статус:** production fix IMPLEMENTED + SOURCE-VERIFIED; nested-symlink regression and mini-slice close pending. No tests/build/runtime executed.


### 2026-12-03 — LOG-0102 — Startup owned-tree symlink regressions added; slice 1.3-Q closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-Q).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0100; implementation record: LOG-0101.
- **Добавленный тест:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalOwnedDirectoryCleanupTest.java`.
- **Сценарии:** independently creates a nested symbolic link inside the journal `.scratch` and `.indexes` directories, each targeting an external directory with a sentinel file. It requires journal startup to fail specifically with the owned-tree non-regular-entry rejection, verifies the suspicious link remains, and verifies the external sentinel contents are unchanged.
- **Post-change verification:** branch HEAD `aadcdac39935f16387aee6dcf3119a7bedba3267`; `PlacementJournal.java` blob `a7a120ae0a9eb99805e1928024c7fd7b5dec56f6`; test blob `99d945f6962ac23c42f6611cc85ca7225b23dfb6`. Re-fetched source/test; confirmed streaming two-pass cleanup, no path-list materialization, FileStore checks, symlink rejection, both scratch/index scenarios, and external sentinel assertions. `run-core-tests.sh` generic discovery/execution loop includes the test.
- **Итог slice 1.3-Q:** startup cleanup no longer materializes the complete directory tree and fails closed before deletion when a symlink/non-regular entry or FileStore boundary is detected. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** regression source not executed. No Java compilation, core tests, full build, runtime, real mountpoint test, or cross-process TOCTOU test executed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned. FileStore checks cannot identify every bind mount that reports the same underlying store.
- **Следующий шаг:** audit `JournalShardedIndex.removeAbandonedTemporaryFiles` and shard publication recovery for the same path-list, symlink, and disk-reservation guarantees. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0103 — Pre-change audit: shard-index startup and reset still materialize paths and follow file symlinks for accounting
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-R).
- **Тип:** PRE-CHANGE-AUDIT | SHARD-INDEX-STARTUP | PATH-LIST-HEAP | SYMLINK-ACCOUNTING.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `2b68c92a2161c31470af3a7dd5aea72b41c33268`; `JournalShardedIndex.java` blob `b2f6d12f70f603a47b3120aee6d114fa208a43ea`.
- **Подтверждённое состояние:** `removeAbandonedTemporaryFiles` and `measureBytes` both use `Files.walk(...).toList()`, materializing all paths before cleanup/accounting. `measureBytes` filters with `Files.isRegularFile(path)` (follow-links behavior), so a symlink to an external regular file can be counted as if it were owned index data when `JournalShardedIndex` is constructed directly. `reset()` also materializes the full tree with `sorted(...).toList()` before deleting it. The constructor currently calls `Files.createDirectories(root)` before validating whether the root itself is a symlink or whether nested directories cross FileStore boundaries.
- **Защитный контекст:** normal `PlacementJournal` startup now validates `.indexes` before constructing `JournalShardedIndex` (LOG-0101), but the index class is also instantiated directly by package-level components and tests; its own constructor/reset should not depend solely on the caller's prior validation.
- **Ограниченный scope 1.3-R:** add defense-in-depth root/tree validation with NOFOLLOW attributes and FileStore boundary checks; replace startup temp cleanup and byte measurement with streaming `walkFileTree`; replace reset's path-list deletion with validated streaming post-order cleanup. Preserve the existing temp filename matcher, quota semantics, shard format and lock order. Add regressions proving a nested symlink is rejected before accounting/deletion and reset does not partially delete the tree when validation fails.
- **Evidence boundary:** static source audit only. No tests/build/runtime or mounted-filesystem boundary test executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-R pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0104 — Shard-index startup accounting and reset now use validated streaming walks
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-R).
- **Тип:** SOURCE-FIX | SHARD-INDEX-STARTUP | STREAMING-ACCOUNTING | FILESYSTEM-BOUNDARY | POST-CHANGE-SOURCE-CHECK.
- **Pre-change record:** LOG-0103.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Изменения:** constructor now prepares and validates the root with NOFOLLOW attributes and parent FileStore checks before scanning. Abandoned-temp cleanup validates the entire tree first, then deletes matching temp files in a streaming `walkFileTree`. `measureBytes` streams regular-file attributes and counts `BasicFileAttributes.size()` without following symlinks or materializing a path list. `reset()` now validates the full tree before a streaming post-order delete, rechecks entries during deletion, and recreates the root. Symlinks, special files, and nested FileStore boundaries fail closed.
- **Post-change source verification:** branch HEAD `48b1ebbe62f4794fd4226569a91fc2f1f7abb506`; source blob `57d061f139a7b8cc8989080daf911c4039ab82b9`. Re-fetched source confirms no `.toList()` path materialization, no follow-links `Files.isRegularFile` accounting, streaming tree walks, NOFOLLOW root checks, symlink rejection, and FileStore validation.
- **Промежуточный статус:** production fix IMPLEMENTED + SOURCE-VERIFIED; startup/reset symlink regression and mini-slice close pending. No tests/build/runtime executed.


### 2026-12-03 — LOG-0105 — Shard-index startup/reset safety regressions added; slice 1.3-R closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-R).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0103; implementation record: LOG-0104.
- **Добавленный тест:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexStartupSafetyTest.java`.
- **Сценарии:** constructor test creates an abandoned shard temp plus a nested symlink to an external sentinel and verifies constructor rejection occurs before the temp is deleted; reset test creates a valid shard, adds a nested external symlink, invokes `reset()`, and verifies rejection occurs before the existing shard is deleted. Both tests verify external sentinel contents remain unchanged.
- **Post-change verification:** branch HEAD `a4db952c5d05cfc16729069e67f281b8f9085bcd`; source blob `57d061f139a7b8cc8989080daf911c4039ab82b9`; test blob `068a7072f7f9663d67a87cf44efbdb88302e2e51`. Re-fetched source/test; confirmed streaming tree walks, no `.toList()`, NOFOLLOW root checks, pre-validation before cleanup/reset, FileStore checks, symlink rejection, and no-partial-delete assertions. `run-core-tests.sh` generic discovery/execution loop includes the test.
- **Итог slice 1.3-R:** shard-index constructor, stale-temp cleanup, disk-size accounting, and reset no longer materialize full path lists or follow symlinks; suspicious trees fail closed before deletion. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** regression source not executed. No Java compilation, core tests, full build, runtime, real mountpoint test, or cross-process TOCTOU test executed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned. FileStore checks cannot identify every bind mount that reports the same underlying store.
- **Следующий шаг:** audit shard publication temp-file lifecycle for write reservation retention and cleanup verification, including exceptions after atomic rename but before directory force. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0106 — Pre-change audit: shard publication cleanup can mask the primary write failure
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-S).
- **Тип:** PRE-CHANGE-AUDIT | SHARD-PUBLICATION-CLEANUP | RESERVATION-RETENTION.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `8501299cafcf76f633dd2f40880dca3ac0cb4948`; `JournalShardedIndex.java` current source blob `57d061f139a7b8cc8989080daf911c4039ab82b9`.
- **Подтверждённое состояние:** `publishShard` reserves the replacement size before creating the temp file and retains the lease when temp deletion throws. However, the `finally` cleanup rethrows the cleanup exception directly, which can replace the original write/force/atomic-move failure. It also trusts `deleteIfExists` completion without verifying that the temporary path is absent under `NOFOLLOW_LINKS`. The normal successful atomic-move path sets `published=true`; its destination already occupies the reserved bytes, so releasing the transient lease after publication remains correct.
- **Ограниченный scope 1.3-S:** extract a small cleanup helper that deletes and verifies the temp path; on uncertain cleanup, retain the disk reservation. If a primary publication failure exists, attach cleanup failure as suppressed and preserve the primary throwable. If cleanup is the only failure, propagate it. Add a helper-level regression using an undeletable non-empty directory and a real FileStore lease to verify reservation retention through ordinary close and release only after verified cleanup.
- **Ограничения scope:** preserve reserve-before-create, atomic replacement, totalBytes update ordering, and the existing WAL fail-closed behavior. Do not release a retained reservation without verified path absence.
- **Evidence boundary:** static source audit only. No tests/build/runtime or injected publication I/O failure executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-S pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0107 — Shard temp cleanup verifies absence and preserves the primary publication failure
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-S).
- **Тип:** SOURCE-FIX | TEMP-CLEANUP-VERIFICATION | RESERVATION-RETENTION | POST-CHANGE-SOURCE-CHECK.
- **Pre-change record:** LOG-0106.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Изменения:** extracted `deleteTemporaryFileOrRetain`. It attempts deletion and then verifies path absence using `NOFOLLOW_LINKS`. If deletion or verification is uncertain, it retains the disk lease; if a primary publication failure exists, the cleanup failure is attached as suppressed. `publishShard` now captures and rethrows `IOException | RuntimeException | Error` unchanged, invokes the helper for unpublished temps, and closes the lease in a nested finally (a retained lease remains charged).
- **Post-change source verification:** branch HEAD `b9801c3724d5c202945a4a889625593c5ea04d84`; source blob `3881de8a1d5a69513a048aad6a8fc99d262b0eb5`. Re-fetched source confirms helper invocation, NOFOLLOW absence verification, retained reservation, suppressed cleanup failure, and primary Error handling.
- **Промежуточный статус:** production fix IMPLEMENTED + SOURCE-VERIFIED; reservation-retention regression and mini-slice close pending. No tests/build/runtime executed.


### 2026-12-03 — LOG-0108 — Shard publication cleanup reservation regression added; slice 1.3-S closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-S).
- **Тип:** REGRESSION-SOURCE | POST-CHANGE-VERIFICATION | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0106; implementation record: LOG-0107.
- **Добавленный тест:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndexPublicationCleanupTest.java`.
- **Сценарий:** uses a non-empty directory as an undeletable temp path and a real FileStore reservation. It verifies the cleanup exception is suppressed onto the primary publication failure, ordinary lease close does not release retained bytes, a competing reservation remains denied, and only after manual deletion plus verified absence does `releaseRetained()` permit a new reservation.
- **Post-change verification:** branch HEAD `7d6c30b1756a13f42d5d71a24b80477f3ced3b21`; source blob `3881de8a1d5a69513a048aad6a8fc99d262b0eb5`; test blob `1526b53d3f2f96e436d5549dee7eb5ba21b8e58d`. Re-fetched source/test; confirmed helper call, suppressed-failure assertion, retained-reservation check, and explicit release only after path deletion. `run-core-tests.sh` generic discovery/execution loop includes the test.
- **Итог slice 1.3-S:** unpublished shard temp cleanup verifies absence, retains disk admission on uncertainty, and preserves the primary publication failure. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** regression source not executed. No Java compilation, core tests, full build, runtime, forced atomic-move/force failure, or OS-level cleanup failure during a live shard write executed. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned.
- **Следующий шаг:** audit cross-instance/process consistency of shard root accounting and the boundary between the process-local shard gate and the WAL file lock. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0109 — Cross-instance/process shard consistency audit
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-T).
- **Тип:** PRE-CHANGE-AUDIT | LOCK-ORDER | CROSS-PROCESS-OWNERSHIP | NO-CHANGE-JUSTIFIED-WITH-FOLLOW-UP.
- **Проверка:** active branch HEAD at audit start `0cfcbda9c8c65c7075a9a4dcd2fac57111bd98ea`. Re-fetched `PlacementJournal.java`, `JournalShardGate.java`, and `JournalShardedIndex.java`.
- **Подтверждённая защита:** `PlacementJournal` opens the WAL and acquires an OS-level `FileChannel.tryLock()` before taking the maintenance gate, clearing scratch/index trees, or constructing `JournalShardedIndex`. A second process opening the same WAL receives a fail-closed IOException. The index root is deterministically derived from that WAL path. `JournalShardGate` is intentionally JVM-local and serializes shard materialization/publication across independent journal roots; its scope is not misrepresented as cross-process coordination.
- **Граница поддержки:** `JournalShardedIndex` is package-private and the production construction path is inside the exclusively locked `PlacementJournal`. Direct same-root index construction outside that owner path is not a supported cross-process coordination mechanism. Two manually created same-root index instances in one JVM could retain stale per-instance `totalBytes` snapshots even though the global gate serializes individual operations; production WAL ownership prevents that topology for a given journal.
- **Отдельный найденный defect для следующего среза:** `PlacementJournal` constructor releases `processLock` and closes the channel only in a catch for `IOException | RuntimeException`; an `Error` during recovery/index reconstruction can bypass that cleanup and leave the WAL locked in the process. This is not a shard-gate defect and will be handled separately.
- **Вывод:** no change to the lock hierarchy or cross-process gate is justified in this slice. Keep the WAL OS lock as the authoritative single-writer boundary. Record the constructor-Error cleanup gap for the next slice.
- **Evidence boundary:** static source audit only. No multi-process lock test or same-root direct-index stress test executed.
- **Статус:** slice 1.3-T CLOSED as AUDITED / NO LOCKING CHANGE REQUIRED; constructor Error cleanup remains open. Stage 1.3 IN PROGRESS.
- **Следующий шаг:** fix and regression-test constructor resource cleanup for `Error` after the WAL lock has been acquired.


### 2026-12-03 — LOG-0110 — Pre-change audit: constructor Error can bypass WAL lock/channel cleanup
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-U).
- **Тип:** PRE-CHANGE-AUDIT | CONSTRUCTOR-FAILURE-CLEANUP | FILE-LOCK-LIFECYCLE.
- **Проверка перед изменением:** active branch `pnx-terra-standalone-integration`, HEAD `2005b456c59033747b60b4cb4c04223dfd3e6fa6`; `PlacementJournal.java` blob `a7a120ae0a9eb99805e1928024c7fd7b5dec56f6`.
- **Подтверждённое состояние:** after acquiring the OS WAL `FileLock`, constructor initialization catches only `IOException | RuntimeException`. An `Error` during maintenance admission, scratch/index validation, checkpoint replay, WAL recovery, or disk reconciliation bypasses cleanup of `history`, `placementStore`, `processLock`, and `channel`. This can leave the WAL locked/open in the current process after failed construction. Cleanup of history currently catches only IOException; an unchecked cleanup failure can also prevent lock/channel release.
- **Ограниченный scope 1.3-U:** catch `Error` as well as checked/runtime failures and centralize failed-open cleanup so every resource is attempted independently. Attach cleanup failures as suppressed to the original throwable; always attempt FileLock release and channel close even if spool/index cleanup fails. Preserve maintenance reservation retention and rethrow the original throwable unchanged. Add a deterministic helper-level regression that injects an `AssertionError` after acquiring a real WAL file lock and verifies spool/index cleanup plus lock reacquisition.
- **Evidence boundary:** static source audit only. No constructor Error injection or lock-reacquisition test executed.
- **Status:** Stage 1.3 IN PROGRESS; slice 1.3-U pre-change audit recorded, implementation not started.


### 2026-12-03 — LOG-0111 — Failed-open Error cleanup regression added; slice 1.3-U closed
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-U).
- **Тип:** SOURCE-FIX | RESOURCE-CLEANUP | FILE-LOCK-RELEASE | REGRESSION-SOURCE | MINI-SLICE-CLOSE.
- **Pre-change record:** LOG-0110; implementation is in the current branch source.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
- **Изменение:** constructor failure handling now catches `IOException | RuntimeException | Error`. `cleanupFailedOpen` independently attempts history spool close, derived index close, WAL FileLock release, and channel close; every cleanup failure is suppressed onto the original throwable so later resources are still attempted. The maintenance disk reservation remains retained before cleanup on failed initialization.
- **Добавленный тест:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalFailedOpenCleanupTest.java`. It injects an `AssertionError`, makes history-spool deletion fail deterministically using a non-empty directory at the spool path, and verifies the cleanup failure is suppressed, index closes, channel closes, WAL lock becomes invalid, and another channel can reacquire the WAL lock.
- **Post-change verification:** branch HEAD `873039611b0031c5adf3fe5b3a82ca53aa80c844`; source blob `347a684971db53f09d7cb277c653c2c7fe6ef6e7`; test blob `ca719ccc5b304de03817b41de270eb16034a3626`. Re-fetched source/test; confirmed Error catch, independent cleanup helper, suppressed failures, injected Error, forced cleanup failure, and lock reacquisition assertion. `run-core-tests.sh` generic discovery/execution loop includes the test.
- **Итог slice 1.3-U:** constructor no longer leaks the WAL lock/channel when initialization fails with an Error, and one resource cleanup failure cannot prevent later cleanup attempts. Status: IMPLEMENTED + SOURCE-VERIFIED; mini-slice CLOSED.
- **Ограничения:** regression source not executed. No Java compilation, core tests, full build, runtime, real OutOfMemoryError, or Windows filesystem behavior tested. BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED remain unassigned. The deterministic test uses POSIX unlink semantics and is intended for the Linux server/CI environment.
- **Следующий шаг:** run a focused core test suite on the accumulated 1.3 changes and repair any compile/test regressions before further source work.


### 2026-12-03 — LOG-0112 — Automatic CI verification triggered for accumulated Stage 1.3 changes
- **Стадия / мини-стадия:** 1 / 1.3 (integration verification checkpoint after slices J–U).
- **Тип:** CI-TRIGGERED | BUILD-AND-TEST-VERIFICATION-PENDING.
- **Проверка:** push-triggered GitHub Actions runs were discovered for branch HEAD `9c6680a2ff874feaa51f3b9b0f5e3d18e485a934`:
  - `Standalone Core overlay compile`, run `47097775398`, status `pending`.
  - `PNX Core overlay CI v2`, run `47097775432`, status `in_progress`.
  - `Standalone Core + Terra integration build`, run `47097775373`, status `pending`.
- **Статус доказательств:** these runs include the accumulated source and test commits through failed-open cleanup. No conclusion is available yet; do not mark BUILD PASSED or TESTS PASSED until the runs finish and their job logs are inspected.
- **Следующий шаг:** inspect each run's final conclusion and logs; repair failures on the same active branch and allow the push-triggered CI to rerun.


### 2026-12-03 — LOG-0113 — CI compile failure identified: missing NIO tree-walk imports
- **Стадия / мини-стадия:** 1 / 1.3 (integration verification repair).
- **Тип:** CI-FAILURE-AUDIT | COMPILE-ERROR-ROOT-CAUSE.
- **Run inspected:** `PNX Core overlay CI v2`, run `47097775432`, job `144223220312`, for commit `9c6680a2ff874feaa51f3b9b0f5e3d18e485a934`; conclusion `failure` during platform-neutral regression-suite compilation.
- **Root cause:** all reported compiler errors point to `JournalShardedIndex.java` and stem from missing imports for `FileVisitResult`, `SimpleFileVisitor`, and `BasicFileAttributes` (plus dependent override/symbol errors). The equivalent `PlacementJournal.java` imports are present. No independent Java type or logic error is visible in the captured compiler diagnostics.
- **Required repair:** add explicit `java.nio.file.FileVisitResult`, `java.nio.file.SimpleFileVisitor`, and `java.nio.file.attribute.BasicFileAttributes` imports to `JournalShardedIndex.java`, then rely on push-triggered CI to recompile and run the regression suites. Do not mark the test suite as passed based on source inspection.
- **Статус:** BUILD/TEST verification failed at compile stage; root cause isolated; repair pending.


### 2026-12-03 — LOG-0114 — Missing NIO tree-walk imports repaired
- **Стадия / мини-стадия:** 1 / 1.3 (integration verification repair).
- **Тип:** SOURCE-REPAIR | CI-COMPILE-ROOT-CAUSE-FIX | POST-CHANGE-SOURCE-CHECK.
- **Pre-change record:** LOG-0113.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java`.
- **Изменение:** added explicit imports for `FileStore`, `FileVisitResult`, `LinkOption`, `SimpleFileVisitor`, and `BasicFileAttributes`, which are required by the streaming root validation, measurement, cleanup, and reset implementations.
- **Post-change source verification:** branch HEAD `432898af8487d52b353852030b41726419b60e57`; blob `fe5e12a164ab9a56c1dcf30287a2bacd7f6f6006`. Re-fetched source and confirmed all five import declarations are present.
- **Статус:** compile root cause repaired in source; push-triggered CI rerun pending. BUILD PASSED / TESTS PASSED not yet assigned.


### 2026-12-03 — LOG-0115 — Repaired branch compiles; regression and Terra integration jobs are running
- **Стадия / мини-стадия:** 1 / 1.3 (integration verification after LOG-0114).
- **Тип:** CI-STATUS-UPDATE | COMPILE-PASSED | TESTS-PENDING | INTEGRATION-PENDING.
- **Verified HEAD:** `d5fc099cdf61e6982abb59d63b06b965c69f1b38` on `pnx-terra-standalone-integration`.
- **CI evidence:** `Standalone Core overlay compile`, run `47098173172`, job `144224641511`, completed with conclusion `success`; the overlay apply-and-compile step passed after the NIO import repair. `PNX Core overlay CI v2`, run `47098172940`, job `144224602083`, has completed its patch application/compile step successfully and is currently running the platform-neutral regression suites. `Standalone Core + Terra integration build`, run `47098172959`, job `144224643299`, remains in progress at the integration compilation stage.
- **Status boundary:** one standalone overlay compile is BUILD PASSED for that workflow only. Regression suite result and full Terra integration build are not yet known. Stage 1.3 remains IN PROGRESS; do not mark the overall stage complete.
- **Next:** inspect final test and integration conclusions/logs; repair any new failures and repeat CI.


### 2026-12-03 — LOG-0116 — Regression failure root cause: test reserved one byte less than the quota
- **Стадия / мини-стадия:** 1 / 1.3 (CI regression repair audit).
- **Тип:** TEST-FAILURE-ANALYSIS | QUOTA-BOUNDARY-TEST-DEFECT.
- **Evidence:** `PNX Core overlay CI v2`, run `47098172940`, job `144224602083`, failed after the source compilation and many prior suites passed. Exact failure: `JournalDiskBudgetTest.retainedReservationsSurviveCloseUntilVerifiedRelease`, assertion at line 65 expected an IOException.
- **Root cause:** test computes `available = usable - safetyReserve`, reserves `available - 1`, then expects a second one-byte reservation to fail. Production admission correctly permits it because exactly one byte remains (`bytes > available - active` is false when both sides equal 1). The test's boundary assumption is off by one; it does not demonstrate a production defect.
- **Same defect found:** new `JournalShardedIndexPublicationCleanupTest` repeats the same `available - 1` plus one-byte-denial assumption and would fail after earlier tests pass.
- **Planned correction:** reserve the full `available` amount in both retained-reservation tests, leaving zero capacity; then verify the one-byte reservation is denied until verified release. Do not change production quota arithmetic.
- **Status:** test defect isolated; repair pending. Integration build on the prior run was cancelled by subsequent pushes; new HEAD CI is running.


### 2026-12-03 — LOG-0117 — Disk-budget quota boundary tests corrected
- **Стадия / мини-стадия:** 1 / 1.3 (CI regression repair).
- **Тип:** TEST-FIX | POST-CHANGE-SOURCE-CHECK.
- **Изменённые пути:** `tests/.../journal/JournalDiskBudgetTest.java`; `tests/.../journal/JournalShardedIndexPublicationCleanupTest.java`.
- **Изменение:** retained-reservation tests now reserve the full computed `available` amount rather than `available - 1` before asserting that another one-byte reservation is denied. This makes the test exercise the zero-capacity boundary and leaves production admission logic unchanged. The separate alias test intentionally retains `available - 1` because its subsequent two-byte request must exceed the one-byte remainder.
- **Post-change source verification:** branch HEAD `3146adf559717d304106952c8f331f35de10143f`; `JournalDiskBudgetTest.java` blob `6a5e98769bd80d1f160e640cbdc95f7bc9c2a05e`; `JournalShardedIndexPublicationCleanupTest.java` blob `b0c0957dff6a12c839a7b23307a1a2ec3a11f7ca`. Re-fetched both tests and confirmed the retained-reservation cases use the full available quota.
- **Verification:** push-triggered CI for HEAD `3146adf...` queued/in progress: PNX Core overlay CI v2 run `47098686308`; standalone overlay compile run `47098685943`; Standalone Core + Terra integration build run `47098685717`. Prior runs were superseded/cancelled by subsequent commits. No test/build pass claim yet.
- **Статус:** test boundary defect repaired; Stage 1.3 IN PROGRESS pending fresh CI conclusions.

### 2026-12-03 — LOG-0118 — Retained disk-reservation regression made deterministic; 40-class suite passed
- **Стадия / мини-стадия:** 1 / 1.3 (CI regression repair for slice 1.3-S).
- **Тип:** TEST-FIX | TEST-SEAM | POST-CHANGE-VERIFICATION | CI-RESULT.
- **Изменённые пути:** `source/.../journal/JournalDiskBudget.java`; `tests/.../journal/JournalDiskBudgetTest.java`.
- **Изменения:** added package-private `reservedBytesForTest(Path)` to read the process-local FileStore reservation total without depending on volatile `usableSpace` measurements. Reworked `retainedReservationsSurviveCloseUntilVerifiedRelease` to reserve one byte, retain and close the lease, assert that the reservation remains charged through an alias path, call `releaseRetained()`, and assert the reservation total returns to zero. This removes a flaky boundary assertion that depended on FileStore free space remaining unchanged between calls; production admission arithmetic was not changed.
- **Post-change source verification:** active branch HEAD `f60cc20e2ff5f143b6c4a78e8391a94ae0311056`; `JournalDiskBudget.java` blob `e792ec7b7cef2139ccb642148ee4c5d3775f2835`; `JournalDiskBudgetTest.java` blob `18d119b09b45368121dfcb7099ac72e10b3116af`. Verified the test seam uses the same FileStore key and synchronized reservation map as production.
- **CI evidence:** PNX Core overlay CI v2 run `47098757196`, job `144226636309`: SUCCESS; platform-neutral `run-core-tests.sh` completed with **40/40 test classes PASS**, including JournalDiskBudget, JournalShardedIndex startup/publication cleanup, external compactor disk admission, failed-open cleanup, checkpoint, compaction and shard-quota preflight tests. Standalone Core overlay compile run `47098757251`: SUCCESS.
- **Integration build boundary:** Standalone Core + Terra integration build run `47098757361` was still compiling Terra/Core/adapter at the time of this ledger update. No BUILD PASSED or RUNTIME VERIFIED claim is made.
- **Итог:** the Stage 1.3-S test-boundary defect is corrected; retained lease lifecycle is deterministically verified. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0119 — Standalone Terra integration compile failure traced to omitted journal dependency in overlay script
- **Стадия / мини-стадия:** 1 / 1.3 (integration verification repair audit).
- **Тип:** CI-FAILURE-AUDIT | SOURCE-OVERLAY-COMPLETENESS | PRE-CHANGE-RECORD.
- **Проверенный HEAD перед аудитом:** `813120af59b0e65eb3804794e8afff238b0a4931` on `pnx-terra-standalone-integration`; the branch was read before inspecting the overlay script. The CI run below had checked out its parent candidate commit `f60cc20e2ff5f143b6c4a78e8391a94ae0311056`; the source/overlay omission was confirmed still present at the newer branch HEAD.
- **CI evidence:** `Standalone Core + Terra integration build`, run `47098757361`, job `144226674370`, checked out exactly `f60cc20e2ff5f143b6c4a78e8391a94ae0311056`. Stage 1–48 application, ConfigPack migration/bounds generation and standalone Core preparation completed successfully. `Compile Terra, standalone Core and PNX-Terra adapter` failed at adapter `:compileJava`.
- **Exact compiler errors:** `JournalShardedIndex.java:353` and `JournalEventSpool.java:35` both report `package JournalDiskBudget does not exist`.
- **Root cause confirmed by source audit:** `apply-stages1-48.sh` explicitly overlays `JournalEventSpool.java`, `JournalShardedIndex.java`, and `JournalEventExternalCompactor.java` (lines 123–129), but omits their required sibling source `JournalDiskBudget.java`. The candidate source exists at `source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java`; the overlay script does not install or compare it. This is a deterministic overlay dependency omission, not a package/import typo in the two consuming classes.
- **Scope for repair:** add `JournalDiskBudget.java` to the same canonical journal overlay loop and add an explicit source/target `cmp` check, keeping the pinned adapter and production quota implementation unchanged. Re-run the integration workflow on the repaired HEAD.
- **Additional CI evidence for candidate `f60cc20e...`:** `PNX Core overlay CI v2` run `47098757196` completed successfully, including platform-neutral regression suites; `Standalone Core overlay compile` run `47098757251` completed successfully. These do not override the failed full integration compile.
- **Status:** integration compile FAILED; root cause isolated; overlay repair pending. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0120 — JournalDiskBudget added to the canonical standalone adapter overlay
- **Стадия / мини-стадия:** 1 / 1.3 (integration verification repair).
- **Тип:** SOURCE-FIX | BUILD-OVERLAY-DEPENDENCY | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change audit:** LOG-0119.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh`.
- **Изменение:** added `JournalDiskBudget.java` to the canonical journal source overlay loop alongside `JournalEventSpool.java`, `JournalShardedIndex.java`, and `JournalEventExternalCompactor.java`; added an explicit `cmp` check between candidate and adapter copies. No production quota code, pinned adapter source, or imports were changed.
- **Post-change source verification:** commit `457ab45e8ae69ad9241ba8d6d7168066965b5ae8`; branch HEAD re-read at the same SHA; script blob `811aae719673c97b73c4ec71ee85813ba3ccd241`. Re-fetched script and confirmed both the overlay loop and the exact source/target comparison include `JournalDiskBudget.java`.
- **CI triggered on repaired HEAD:** PNX Core overlay CI v2 run `47099835949`; Standalone Core + Terra integration build run `47099835900`; Standalone Core overlay compile run `47099835830`. All were queued at the time of this record; no pass claim is made.
- **Статус:** source fix IMPLEMENTED + SOURCE-VERIFIED; integration build verification pending. Stage 1.3 remains IN PROGRESS; mini-slice remains open until the repaired integration workflow completes and its logs are checked.


### 2026-12-03 — LOG-0121 — Repaired overlay passes core CI; 40 regression classes pass; full integration compile still pending
- **Стадия / мини-стадия:** 1 / 1.3 (post-fix CI verification checkpoint).
- **Тип:** POST-CHANGE-CI-RESULT | REGRESSION-VERIFICATION | INTEGRATION-PENDING.
- **Проверенный HEAD:** `38856985cb2eeba61f2e134f70155ce2fe347dc2` on `pnx-terra-standalone-integration`; ledger update is documentation-only and will use `[skip ci]` so it does not cancel the in-flight integration run.
- **PNX Core overlay CI v2:** run `47099875551`, job `144230510685`, conclusion SUCCESS. Build log confirms `BUILD SUCCESSFUL`; exactly **40/40** platform-neutral regression test classes emitted PASS, including `JournalDiskBudgetTest`, `JournalEventExternalCompactorCleanupTest`, `JournalEventExternalCompactorDiskAdmissionTest`, `JournalEventSpoolDiskAdmissionTest`, `JournalShardedIndexPublicationCleanupTest`, `JournalShardedIndexStartupSafetyTest`, `JournalShardedIndexTest`, `PlacementJournalFailedOpenCleanupTest`, and `PlacementJournalShardQuotaPreflightTest`.
- **Standalone Core overlay compile:** run `47099875517`, job `144230535706`, conclusion SUCCESS. Log confirms `BUILD SUCCESSFUL` and all expected core overlay patches, including stages 46, 47, 51, and 52, were applied.
- **Full Core + Terra integration:** run `47099875545`, job `144230554882`, checked out candidate HEAD `38856985cb2eeba61f2e134f70155ce2fe347dc2`. ConfigPack migration/bounds generation and Stage 1–48 application completed SUCCESS. At this checkpoint, `Compile Terra, standalone Core and PNX-Terra adapter` remains IN PROGRESS; artifact collection and deployment validations have not started. Job logs are not yet available while the step is running.
- **Interpretation:** the original missing `JournalDiskBudget.java` overlay dependency has been repaired at source level, and the Core compile/regression evidence is green. The decisive adapter integration compile has not yet returned a result; do not mark full BUILD PASSED or close this mini-slice.
- **Статус:** Core overlay BUILD PASSED; platform-neutral TESTS PASSED (40/40 classes); standalone overlay compile PASSED; full Core + Terra integration BUILD PENDING. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0122 — Pre-change audit: compaction rotation does not poison on Error
- **Стадия / мини-стадия:** 1 / 1.3 (compaction failure-state hardening).
- **Тип:** SOURCE-AUDIT | FAILURE-ORDERING | PRE-CHANGE-RECORD.
- **Проверенный HEAD:** `10af1d7df0d8d078c928124244d20e6283a98084` on `pnx-terra-standalone-integration`.
- **Проверенные файлы:** `PlacementJournal.java` blob `347a684971db53f09d7cb277c653c2c7fe6ef6e7`; `PlacementJournalCompactionTest.java` blob `4f9a18c4bf3cd26a622c0db87f831c2b93967f27`.
- **Finding:** in `PlacementJournal.compact()`, the critical block that publishes `JournalCompactionMarker`, truncates/rewinds/forces the WAL, deletes the marker and forces the directory catches only `IOException | RuntimeException`. The outer maintenance wrapper catches `Error` and retains the maintenance disk reservation, but does not set `poisoned`. An `Error` during the marker/rotation sequence can therefore escape while the in-memory journal remains appendable despite an uncertain on-disk marker/WAL state. Recovery on reopen is the required authority after any uncertain rotation outcome.
- **Existing coverage:** `PlacementJournalCompactionTest` verifies crash recovery after a durable marker and failure on a corrupt marker, but has no in-process injected-Error assertion for the rotation path.
- **Planned minimal repair:** route the marker/rotation critical section through a small fail-closed helper that catches `IOException | RuntimeException | Error`, sets `poisoned = true`, and rethrows the original throwable. Add a deterministic test that injects an `AssertionError` through the same helper and verifies subsequent append is rejected until reopen. Preserve existing IOException/RuntimeException behavior and WAL format.
- **Pre-change status:** finding confirmed from current source; no source or test changes made yet. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0123 — Compaction rotation now fails closed on Error
- **Стадия / мини-стадия:** 1 / 1.3 (compaction failure-state hardening).
- **Тип:** SOURCE-FIX | REGRESSION-TEST | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change audit:** LOG-0122.
- **Изменённые пути:** `source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`; `tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalCompactionTest.java`.
- **Изменение:** extracted the marker publication + WAL truncate/force + marker removal + directory force sequence into package-private `runCompactionRotation(CompactionRotation)`. The helper catches `IOException | RuntimeException | Error`, sets `poisoned = true`, and rethrows the original failure. Production `compact()` now executes the full critical rotation sequence through this helper. The prior catch behavior for IO/runtime failures is preserved and JVM Errors now also force reopen/recovery before future appends.
- **Regression test:** added `poisonsAfterCompactionRotationError`; injects an `AssertionError` through the same helper used by production, verifies the original Error propagates, verifies appends are rejected on the poisoned instance, closes it, reopens the WAL, and verifies the recovered instance is writable.
- **Commit:** `2e81cda948af9997552bb1a57650be63c8c7234c`; branch HEAD was re-read at this SHA. Source blob `ae49fe38a8ef7b77014d9d18cfeece88287a55b1`; test blob `1018e161fdf7e6d3bd649c00d9dcd9a46b7c9be8`.
- **Post-change source verification:** re-fetched both files from the active branch and confirmed production calls the helper, the helper includes `Error` in the fail-closed catch, and the regression test invokes it and verifies poison/reopen behavior.
- **Verification boundary:** no execution claim for the new regression test yet. The earlier Core overlay CI on pre-change HEAD `38856985...` passed 40/40 test classes; it does not cover this new change. New CI triggered by this commit and must be inspected.
- **Статус:** source fix IMPLEMENTED + SOURCE-VERIFIED; regression test ADDED, NOT YET EXECUTED. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0124 — Pre-change audit: three journal runtime dependencies still omitted from adapter overlay
- **Стадия / мини-стадия:** 1 / 1.3 (standalone integration overlay completeness).
- **Тип:** CI-FAILURE-AUDIT | SOURCE-DEPENDENCY-TRACE | PRE-CHANGE-RECORD.
- **Проверенный HEAD:** `9e854f2d28c48de17371d2bd914b4daf46a94f0e` on `pnx-terra-standalone-integration`; overlay script blob `811aae719673c97b73c4ec71ee85813ba3ccd241`.
- **CI evidence:** integration run `47099875545`, job `144230554882`, checked out candidate HEAD `38856985cb2eeba61f2e134f70155ce2fe347dc2`, completed FAILURE in adapter `:compileJava` after the previous `JournalDiskBudget.java` overlay repair. Compiler output identifies unresolved `JournalMaintenanceGate` references in `PlacementJournal.java`, unresolved `JournalCommittedDiskUsage` in `PlacementJournal.java`, and unresolved `JournalShardGate` references in `JournalShardedIndex.java`.
- **Dependency audit:** candidate journal source directory contains all three canonical source files. Current `apply-stages1-48.sh` overlays only `JournalDiskBudget.java`, `JournalEventSpool.java`, `JournalShardedIndex.java`, and `JournalEventExternalCompactor.java`; the three compiler-reported runtime dependencies are not installed or compared.
- **Root cause:** the journal overlay list is still incomplete. The previous LOG-0120 fix corrected one missing sibling dependency but did not make the overlay exhaustive for all classes newly required by the Stage 1.3 journal implementation.
- **Planned repair:** add `JournalMaintenanceGate.java`, `JournalCommittedDiskUsage.java`, and `JournalShardGate.java` to the canonical overlay loop and add source/target equality checks for each. Do not modify the implementations or pinned upstream adapter sources.
- **Pre-change status:** exact compiler failures and source omissions confirmed; no overlay changes made yet. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0125 — Remaining journal runtime dependencies added to the adapter overlay
- **Стадия / мини-стадия:** 1 / 1.3 (standalone integration overlay repair).
- **Тип:** SOURCE-FIX | BUILD-OVERLAY-COMPLETENESS | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change audit:** LOG-0124.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh`.
- **Изменение:** added `JournalMaintenanceGate.java`, `JournalCommittedDiskUsage.java`, and `JournalShardGate.java` to the canonical journal overlay loop, alongside the four previously overlaid journal implementation files. Added explicit candidate-to-adapter `cmp` checks for all three new dependencies. Implementations and pinned upstream sources were not modified.
- **Commit:** `5ed98b63f5f4f2eeecc535fab9533095728c2edc`; branch HEAD was re-read at this SHA. Script blob `d6725a3737debf2685c4a4a92b5bb0570bcd6d9c`.
- **Post-change source verification:** re-fetched the script and confirmed all seven journal implementation/dependency classes are in the install loop and each has a corresponding source/target `cmp` assertion.
- **CI:** push triggered fresh PNX Core overlay CI, standalone Core overlay compile, and full Core + Terra integration workflows on the repaired source commit; outcomes pending.
- **Статус:** overlay dependency fix IMPLEMENTED + SOURCE-VERIFIED; integration BUILD pending. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0126 — Journal overlay repair and Stage 1.3 CI verification completed for this mini-slice
- **Стадия / мини-стадия:** 1 / 1.3 (journal compaction fail-closed + standalone adapter overlay integration).
- **Тип:** POST-CHANGE-CI-RESULT | REGRESSION-VERIFICATION | INTEGRATION-BUILD | MINI-STAGE-CLOSE.
- **Проверенный source commit:** `5ed98b63f5f4f2eeecc535fab9533095728c2edc` on `pnx-terra-standalone-integration`. Current branch tip at the time of this ledger update was documentation-only commit `9bdcdcf0ae11671bff7e80d77ce9e95b6ec1c4ea`, whose parent is the source commit above.
- **PNX Core overlay CI v2:** run `47101400448`, job `144235801481`, conclusion SUCCESS. Log confirms `BUILD SUCCESSFUL` and exactly **40 unique regression test classes PASS**. This includes `PlacementJournalCompactionTest: PASS`; source re-read confirms its main test runner explicitly invokes `poisonsAfterCompactionRotationError()`, so the new Error fail-closed regression is included in the executed passing class. The same run passed `PlacementJournalPoisonedFailClosedTest`, journal quota/budget, maintenance-gate, sharded-index cleanup/startup, external-compactor and spool tests.
- **Standalone Core overlay compile:** run `47101400795`, conclusion SUCCESS (same source commit).
- **Full standalone Core + Terra + PNX-Terra integration:** run `47101400583`, job `144235997407`, conclusion SUCCESS. All substantive workflow steps 11–17 completed successfully: R4 ConfigPack migration and bounds generation; Stage 1–48 application; Terra/Core/adapter compile; executable JAR and ConfigPack collection; bounds-catalog validation inside adapter JAR; deployment layout/world-config validation; artifact upload. Log markers include `STANDALONE_CORE_INTEGRATION_BUILD=PASS`, `JAR_BOUNDS_CATALOG=PASS profiles=235 staticVerified=118 runtimeBounded=117 maxHorizontalReach=256 packId=overworld`, and `TERRA_DEPLOYMENT_LAYOUT_AND_CONFIG_PRESERVATION=PASS`. Artifact `pnx-terra-standalone-integration` finalized successfully (artifact ID `15714889223`, 1,242 files, 112,624,070 bytes).
- **Post-CI source/test verification:** re-fetched `PlacementJournalCompactionTest.java`; confirmed the new Error-injection test is called by `main()`. The CI log reports the enclosing test class PASS. Re-fetched the active branch ledger and confirmed this record is appended after LOG-0125.
- **Interpretation and boundary:** the compaction Error path is now source-implemented, source-verified, and regression-tested in the passing Core CI run. The previously missing journal dependencies are present in the adapter overlay and the full integration workflow is green. This establishes CI build/test and packaging/deployment-layout validation; it does **not** establish a live PNX server boot, real-world chunk generation, or runtime verification that Terra controls the default world generator.
- **Мини-стадия закрыта:** the compaction fail-closed + journal overlay dependency repair slice is complete at CI level. No further source changes were needed for this slice after LOG-0125.
- **Статус:** Core overlay BUILD PASSED; platform-neutral TESTS PASSED (40/40 classes); standalone Core overlay compile PASSED; full Core + Terra + PNX-Terra integration BUILD PASSED; bounds catalog and deployment layout validations PASSED; integration artifact uploaded. Stage 1.3 remains **IN PROGRESS** overall pending remaining Stage 1.3 acceptance criteria and runtime verification. Do not mark Stage 1.3 CERTIFIED.



### 2026-12-03 — LOG-0127 — Pre-change audit: external-sort merge admission lacks a dedicated regression
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-V).
- **Тип:** PRE-CHANGE-AUDIT | MERGE-OUTPUT-DISK-ADMISSION | REGRESSION-GAP.
- **Проверенный HEAD:** `f961a98b99d3725f64c13ee06f0ce9f46fda899e` on `pnx-terra-standalone-integration`; the branch tip was re-read before source inspection.
- **Проверенные файлы:** `JournalEventExternalCompactor.java` blob `1ce7f6e0c257d94dcf359076485664eda2350858`; `JournalEventExternalCompactorDiskAdmissionTest.java` blob `ffc29e58aa65a9fd307d9bc396f7ee40baa2b841`.
- **Подтверждённое production behavior:** `mergeSortedRunGroup` sums the current input run file sizes with overflow detection, acquires a `JournalDiskBudget` lease for that sum before creating the `pnx-merge-*.bin` output, holds the lease through output close, and retains it if failed-output deletion cannot be verified. The input run files remain present during output creation, so the reserved amount corresponds to the additional merge-output peak.
- **Regression gap confirmed:** `JournalEventExternalCompactorDiskAdmissionTest` currently invokes the public compaction path with one event and saturates the FileStore budget to prove run admission rejects before creating scratch output. It does not force the multi-run collapse path and does not directly exercise merge-output admission. LOG-0094 already recorded this limitation.
- **Bounded next change:** add a deterministic package-level test seam for preparing valid run inputs and exercising the production merge-output path; saturate the same FileStore reservation budget immediately before merge admission; assert the merge throws before a `pnx-merge-*.bin` file is created and leaves source runs intact. Keep production merge sizing, fan-in, ordering, CRC, cleanup, and quota constants unchanged. Avoid relying on creating tens of thousands of events or on volatile physical free-space changes.
- **Risk boundary:** current source already performs pre-create merge admission; this audit identifies missing direct regression coverage, not a confirmed production logic failure. No production/test changes have been made in this record.
- **Evidence boundary:** source and existing-test inspection only. No test/build/runtime or low-disk fault injection executed.
- **Статус:** Stage 1.3 IN PROGRESS; slice 1.3-V pre-change audit recorded, regression implementation not started.



### 2026-12-03 — LOG-0128 — Direct external-merge disk-admission regression added
- **Стадия / мини-стадия:** 1 / 1.3 (stabilization slice 1.3-V).
- **Тип:** TEST-SEAM | REGRESSION-TEST | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change audit:** LOG-0127.
- **Изменённые пути:**
  - `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactor.java`.
  - `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorDiskAdmissionTest.java`.
- **Изменение production visibility:** changed only `flushRun`, `encodedLength`, and `mergeSortedRunGroup` from private to package-private so the same-package regression can prepare authentic CRC-framed run inputs and invoke the exact production merge path. No merge reservation arithmetic, ordering, fan-in, CRC format, cleanup behavior, or quota constants changed.
- **Regression:** added and invoked `rejectsMergeBeforeCreatingScratchOutputWhenFileStoreAdmissionFails()`. It creates two valid source runs through production `flushRun`, reserves all but one byte of the current FileStore transient envelope, invokes production `mergeSortedRunGroup`, requires admission IOException before a merge output is created, and verifies both source runs remain present and are the only files in scratch. The test removes its source runs in `finally`.
- **Commit:** `33f1d4f044f09b6993cc8a37bf23d01a5130367c`; branch HEAD was re-read at this SHA. Source blob `02515c665dbd46c20ebd49e7d4b745fad8dbffc4`; test blob `2249a87a33fca150ad7e7574250667d4b58e20c8`.
- **Post-change source verification:** re-fetched both files from the active branch; confirmed the three test seams are package-private, the new test is called from `main()`, it invokes the production merge method, and it asserts that both source runs remain and no third merge file exists.
- **Verification boundary:** test has been added and source-refetched but has **not yet been executed**. No BUILD PASSED / TESTS PASSED claim is made for this commit. Push-triggered CI must be inspected.
- **Статус:** merge admission regression IMPLEMENTED + SOURCE-VERIFIED; slice 1.3-V remains IN PROGRESS pending execution in CI. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0129 — Pre-change audit: merge-admission test fails strict compilation on unused lease
- **Стадия / мини-стадия:** 1 / 1.3 (CI repair for slice 1.3-V).
- **Тип:** CI-FAILURE-AUDIT | TEST-COMPILER-WARNING | PRE-CHANGE-RECORD.
- **Проверенный HEAD:** `3d436b9bad5984e41ee07eb41b6473af29623359` on `pnx-terra-standalone-integration`; re-fetched test blob `2249a87a33fca150ad7e7574250667d4b58e20c8`.
- **CI evidence:** PNX Core overlay CI v2 run `47104283773`, job `144245810426`, failed while compiling the platform-neutral regression suite. Exact diagnostic at `JournalEventExternalCompactorDiskAdmissionTest.java:78`: `[try] auto-closeable resource saturating is never referenced in body of corresponding try statement`; compiler then reports `warnings found and -Werror specified`. This is a test-source lint failure, not a production merge algorithm failure.
- **Secondary test-boundary issue found during the same line review:** the low-capacity fallback currently expects a one-byte reservation to fail whenever `available <= 2`; at exactly one or two admissible bytes, a one-byte reservation may legally succeed. The fallback should instead invoke the merge path directly: its two valid source runs require an output reservation larger than the remaining capacity, so the merge admission must fail without creating output.
- **Planned minimal repair:** reference the acquired lease in a meaningful assertion that verifies the reservation is charged; make the low-capacity fallback exercise the actual merge reservation; factor the source-run-preservation/no-output assertion so both normal and fallback branches verify the same invariant. No production policy or reservation arithmetic changes.
- **Integration boundary:** standalone Core overlay compile run `47104283896` completed SUCCESS with `BUILD SUCCESSFUL`. Full Core + Terra integration run `47104283733` was still running at this audit checkpoint; it does not compile/run this platform-neutral test suite.
- **Pre-change status:** compiler failure and test fallback defect confirmed; no repair made yet. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0130 — Merge-admission regression lint and low-capacity fallback repaired
- **Стадия / мини-стадия:** 1 / 1.3 (CI repair for slice 1.3-V).
- **Тип:** TEST-FIX | STRICT-LINT-COMPATIBILITY | LOW-CAPACITY-BOUNDARY | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change record:** LOG-0129.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventExternalCompactorDiskAdmissionTest.java`.
- **Изменение:** the acquired try-with-resources lease is now meaningfully referenced by an assertion against `JournalDiskBudget.reservedBytesForTest(directory)`, satisfying `-Xlint:all -Werror` while also verifying the test's reservation was actually charged. The low-capacity fallback now calls the production merge path directly and checks the same no-output/source-runs-preserved invariant; it no longer assumes a one-byte reservation must fail when one or two bytes remain. The common scratch assertions were extracted into `assertOnlySourceRunsRemain`.
- **Commit:** `dec2436f65d3961607f3d2fc30dc19d68c5a8730`; branch HEAD was re-read at this SHA. Test blob `8bba88cd0b4014e7c15fdb7ccb71488d0d224aaf`.
- **Post-change source verification:** re-fetched the test from the active branch; confirmed the lease is referenced, the low-capacity branch invokes `mergeSortedRunGroup`, and both branches use the common assertion that exactly the two source runs remain.
- **Verification boundary:** this commit has not yet been executed by CI at the time of this record. The prior PNX Core overlay CI failed only at strict test compilation on the unused-resource warning; the standalone Core overlay compile passed. The full Terra integration workflow was still running. No TESTS PASSED claim for slice 1.3-V.
- **Статус:** test compiler/lower-capacity correction IMPLEMENTED + SOURCE-VERIFIED; slice 1.3-V remains IN PROGRESS pending fresh CI. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0131 — Slice 1.3-V CI and integration verification completed
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-V closure).
- **Тип:** CI-VERIFICATION | REGRESSION-EXECUTION | INTEGRATION-BUILD | ARTIFACT-VALIDATION.
- **Verified source commit:** `dec2436f65d3961607f3d2fc30dc19d68c5a8730`; ledger-only updates follow this source commit.
- **PNX Core overlay CI v2:** run `47104801244`, job `144247631085`, SUCCESS. Gradle output contains `BUILD SUCCESSFUL`; exactly 40 platform-neutral regression classes report PASS. The newly added `JournalEventExternalCompactorDiskAdmissionTest` reports PASS; existing `PlacementJournalCompactionTest` also reports PASS. This verifies the merge-output disk-admission test and compaction suite executed on this source commit.
- **Standalone Core overlay compile:** run `47104802150`, job `144247636001`, SUCCESS; job steps including overlay application, standalone Core compile, and report upload all succeeded.
- **Full standalone Core + Terra integration:** run `47104801204`, job `144247824962`, SUCCESS; integration log contains successful Gradle build outputs. All 26 job steps succeeded, including:
  - exact standalone Core provenance and clean checkout;
  - pinned Terra 6.6.1 and PNX-Terra adapter checkout;
  - R4 ConfigPack migration and complete bounds catalog generation;
  - Stage 1–48 application;
  - Terra + standalone Core + adapter compilation;
  - executable JAR and ConfigPack collection;
  - bounds catalog packaged in adapter JAR validation;
  - deployment layout and world config validation;
  - artifact upload.
- **Artifact:** `pnx-terra-standalone-integration`, artifact ID `15721115045`, size `112,623,718` bytes, not expired at verification time.
- **Warnings:** Terra's pinned `ConfigPackImpl.java` emitted deprecation, unchecked conversion, and possible this-escape compiler warnings; integration build still succeeded. GitHub Actions also emitted the Node.js 20 deprecation notice for the pinned v4 actions. These warnings were not introduced as errors by this slice and did not fail the build.
- **Slice outcome:** LOG-0127..0130 regression and strict-lint repair are now execution-verified. Slice 1.3-V is CLOSED with BUILD PASSED / TESTS PASSED / INTEGRATION BUILD PASSED for the exact source commit above.
- **Limit:** these CI results do not prove server runtime startup, Terra generator attachment in a live PNX world, chunk-generation behavior, WAL crash recovery under actual process termination, or disk-full behavior on a deployed host. Runtime verification remains outstanding; Stage 1.3 overall remains IN PROGRESS.



### 2026-12-03 — LOG-0132 — Pre-change audit: PlacementJournal.close can leak the process WAL lock on unchecked failure
- **Стадия / мини-стадия:** 1 / 1.3 (new resource-lifecycle stabilization slice 1.3-W).
- **Тип:** PRE-CHANGE-AUDIT | CLOSE-FAILURE-AGGREGATION | PROCESS-LOCK-LEAK.
- **Проверенный HEAD:** `1863fb02bcf98e762fbe94362ecae8c21c7952b8` on `pnx-terra-standalone-integration`.
- **Проверенные файлы и blobs:**
  - `PlacementJournal.java` — `ae49fe38a8ef7b77014d9d18cfeece88287a55b1`.
  - `JournalShardedIndex.java` — `af550f8f8da9c05a437d19eea9c8ee18e90c3624`.
  - `RuntimeCloseSequence.java` — `3ff88aab42d7cd2a39d5d5ac4b00fe1e545b60bb`.
  - `Stage32CloseSequenceTest.java` — `3efcd9c2c982f3119bbaca562221d421ba3f4083`.
- **Подтверждённый defect:** `PlacementJournal.close()` sets `closed = true`, then individually catches only `IOException` from `channel.force`, `history.close`, disk-usage reconciliation, `processLock.release`, and `channel.close`; `placementStore.close()` is unguarded. A `RuntimeException` or `Error` from any early close/reconciliation operation exits the method immediately. In particular, if `channel.force(true)` or `history.close()` throws an `Error`, the remaining resources are not attempted, the OS WAL `FileLock` may remain held, and the channel can remain open. The `finally` only unlocks the Java monitor; it does not release the OS lock or close the channel.
- **Existing utility boundary:** `RuntimeCloseSequence.closeAll` catches `Exception` but not `Error`; it cannot alone guarantee cleanup when an `Error` occurs. Existing `Stage32CloseSequenceTest` verifies only IOException aggregation and therefore does not cover this defect.
- **Bounded fix plan:** route the production close sequence through a package-private journal close-action runner that attempts every action after `IOException`, `RuntimeException`, or `Error`, preserves the first failure and attaches later failures as suppressed, then rethrows the original failure category. Add deterministic tests with an injected first `AssertionError` plus later failures and assert all resource actions execute in declared order. Keep the existing close order and idempotent `closed` transition.
- **Risk boundary:** source-audit finding is a real resource-lifecycle defect. No production/test changes or runtime lock-release experiment have been performed yet.
- **Статус:** slice 1.3-W pre-change audit recorded; fix and regression implementation not started. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0133 — PlacementJournal close now attempts every resource after unchecked failures
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-W).
- **Тип:** SOURCE-FIX | RESOURCE-CLOSE-AGGREGATION | ERROR-FAIL-CLOSED | REGRESSION-SOURCE | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change record:** LOG-0132.
- **Изменённые пути:**
  - `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
  - `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalCloseFailureTest.java` (new).
- **Production fix:** `PlacementJournal.close()` now delegates its existing ordered shutdown sequence to package-private `closeResources(CloseAction...)`. The helper attempts every action after `IOException`, `RuntimeException`, or `Error`; preserves the first throwable as primary; adds subsequent distinct failures as suppressed; and rethrows the original failure category. The six production actions retain their prior order: WAL channel force, history spool close, shard index close, committed-disk reconciliation, OS process-lock release, and WAL channel close. The Java lock is still released by the outer `finally`.
- **Regression source:** `PlacementJournalCloseFailureTest` injects an initial `AssertionError`, followed by an `IOException` and a `RuntimeException`, and verifies that all six close actions execute in order, the original Error remains primary, and both later failures are preserved as suppressed.
- **Commit:** `9361b14f991581d0004ea652e85f272f4546703b`; branch HEAD was re-read at this SHA. Source blob `3303d8aa841a638b1a42a0317a41205ed57e703f`; test blob `139a77ca94dc065f1c6504fb1ca0676a827202f5`.
- **Post-change source verification:** both files were re-fetched from the active branch. Confirmed production close calls all six actions through the helper; helper catches all three failure categories and rethrows by category; test invokes the production helper and asserts full ordered execution and suppression.
- **Verification boundary:** test source is added and source-refetch verified but not yet executed at this commit. No BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED claim for slice 1.3-W.
- **Статус:** close failure aggregation IMPLEMENTED + SOURCE-VERIFIED; slice 1.3-W IN PROGRESS pending CI execution. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0134 — Close-failure regression passes strict CI; 41 platform-neutral suites green
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-W execution checkpoint).
- **Тип:** CI-VERIFICATION | STRICT-COMPILATION | REGRESSION-EXECUTION.
- **Verified source commit:** `9361b14f991581d0004ea652e85f272f4546703b`.
- **PNX Core overlay CI v2:** run `47106735753`, job `144254422432`, SUCCESS. Log confirms `BUILD SUCCESSFUL` under the strict Java 21 `-Xlint:all -Werror` compile/test runner and exactly 41 platform-neutral test classes report PASS.
- **New regression evidence:** `PlacementJournalCloseFailureTest: PASS` confirms all six injected close actions execute in order after the first `AssertionError`, while the initial Error remains primary and later IOException/RuntimeException are suppressed. Existing `JournalEventExternalCompactorDiskAdmissionTest`, `PlacementJournalCompactionTest`, and the rest of the 41-class suite also report PASS.
- **Standalone Core overlay compile:** run `47106735766`, job `144254422941`, SUCCESS.
- **Remaining verification:** full Standalone Core + Terra integration run `47106735814` was still in progress at this checkpoint, compiling Terra, standalone Core, and PNX-Terra adapter. Slice 1.3-W is not yet closed until this integration result is checked.
- **Status:** BUILD PASSED / TESTS PASSED for platform-neutral overlay suite on exact source commit; full integration pending. Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0135 — Pre-change audit: event-spool close can skip scratch deletion after unchecked close failure
- **Стадия / мини-стадия:** 1 / 1.3 (resource-lifecycle stabilization slice 1.3-X).
- **Тип:** PRE-CHANGE-AUDIT | SPOOL-CLEANUP | UNCHECKED-CLOSE-FAILURE.
- **Проверенный source commit:** `9361b14f991581d0004ea652e85f272f4546703b` on `pnx-terra-standalone-integration`; the active ledger blob was re-fetched before this record.
- **Проверенные файлы и blobs:**
  - `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java` — `b08b9c91284266e29c5a32e75ff5b66979b7f849`.
  - `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java` — re-fetched at active branch; `close()` delegates to `closeResources`.
  - `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalShardedIndex.java` — `close()` only flips its closed flag under lock and does not own an open file handle.
- **Confirmed defect:** `JournalEventSpool.close()` catches only `IOException` from `output.close()`. A `RuntimeException` or `Error` exits before `output = null`, scratch-file deletion, and retained disk-reservation release. Although `PlacementJournal.closeResources` now continues with later top-level resources after an unchecked failure, it cannot complete the spool's skipped internal cleanup actions. The scratch spool is non-authoritative and is normally removed during the next journal startup, but the current close can leave it on disk and keep its reservation retained until process teardown/reconciliation.
- **Bounded fix plan:** refactor spool shutdown into ordered close actions that independently attempt output close, clearing the output reference, scratch deletion/verification, and retained-reservation release only after verified deletion; preserve the first failure category and attach subsequent failures as suppressed. Add a deterministic same-package regression injecting an initial `AssertionError` from the output-close action and verifying deletion and reservation-release actions still run in order. Keep spool format, quotas, append/replay semantics, and authoritative WAL state unchanged.
- **CI checkpoint:** on source commit `9361b14f991581d0004ea652e85f272f4546703b`, PNX Core overlay CI run `47106735753` and standalone Core compile run `47106735766` succeeded; full Core + Terra integration run `47106735814` was observed in progress at job step 13 (compile). This pre-change audit does not claim integration success.
- **Risk boundary:** source-audit-confirmed cleanup defect; no source/test modification made in this record. No deployed runtime or crash-recovery claim.
- **Статус:** slice 1.3-X pre-change audit recorded; implementation not started. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0136 — Event spool close now continues deletion and reservation cleanup after unchecked failures
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-X).
- **Тип:** SOURCE-FIX | SCRATCH-CLEANUP | FAILURE-AGGREGATION | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change audit:** LOG-0135.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java`.
- **Изменение:** `JournalEventSpool.close()` now delegates to package-private `closeActions(CloseAction...)`. The first action closes the output and clears its reference in a `finally`; the next action attempts scratch-file deletion and records whether absence was verified; the final action releases a retained disk reservation only after verified deletion. The action runner attempts all actions after `IOException`, `RuntimeException`, or `Error`, preserves the first failure category, and attaches later failures as suppressed. Spool encoding, CRC, append/replay, event and byte quotas are unchanged.
- **Commit:** `b395d1ddff33f8e917db73ac321cb0fe0c536140`; source blob `c0dc8c3fc887f9ddc49acdd39a920162564304c6`.
- **Post-change source verification:** re-fetched the production file from the active branch and confirmed the close action order, output-reference clearing in `finally`, deletion verification, reservation-release guard, and all three failure categories.
- **Verification boundary:** implementation and source-refetch verified; regression test and CI execution were not yet complete at this checkpoint. No BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED claim.
- **Статус:** production cleanup fix IMPLEMENTED + SOURCE-VERIFIED; slice 1.3-X remains IN PROGRESS.

### 2026-12-03 — LOG-0137 — Regression added for spool cleanup continuation after unchecked close failure
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-X).
- **Тип:** REGRESSION-TEST | POST-CHANGE-SOURCE-VERIFICATION | CI-TEST-DISCOVERY.
- **Изменённый путь:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventSpoolCloseFailureTest.java` (new).
- **Regression:** the test injects an initial `AssertionError` from the simulated output-close action, then verifies ordered continuation through scratch deletion and reservation release, with the original Error preserved as primary. The test is invoked by its `main()`.
- **Commit:** `0921cabe39f49c32ae4ab383e00472095a4e5882`; test blob `87648a7bde14e3c3e66b5eb06b197d64d342c975`. Production source blob at this branch tip: `c0dc8c3fc887f9ddc49acdd39a920162564304c6`.
- **Post-change verification:** re-fetched both production and test files. Inspected `validation/run-core-tests.sh`: it compiles all Java files under `source` and `tests` with Java 21 `-Xlint:all -Werror`, then discovers and executes every `*Test.java` main class (except its existing explicit exclusions). The new test is not excluded and will be included automatically.
- **Verification boundary:** test source is implemented and source-refetch verified; it has not yet been executed in CI at this commit. No TESTS PASSED / BUILD PASSED claim for slice 1.3-X.
- **Статус:** regression IMPLEMENTED + SOURCE-VERIFIED; slice 1.3-X IN PROGRESS pending CI.


### 2026-12-03 — LOG-0138 — Event-spool close regression passes strict CI; 42 suites green; integration compile remains running
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-X execution checkpoint).
- **Тип:** CI-VERIFICATION | STRICT-COMPILATION | REGRESSION-EXECUTION | INTEGRATION-CI-STATUS.
- **Verified commit:** `4a05b9278e7624b2d15003083c5cd1100a5cc996` (`docs(ledger): record spool close fix and regression`) on `pnx-terra-standalone-integration`.
- **PNX Core overlay CI v2:** run `47108287485`, job `144259849555`, completed SUCCESS. Log contains `BUILD SUCCESSFUL`; `validation/run-core-tests.sh` completed and exactly 42 test classes report PASS. The newly added `JournalEventSpoolCloseFailureTest: PASS` is explicitly present. Existing `PlacementJournalCloseFailureTest: PASS` and disk-admission/compaction suites also pass.
- **Standalone Core overlay compile:** run `47108287504`, job `144259854987`, completed SUCCESS. Job log contains `BUILD SUCCESSFUL`.
- **Full Standalone Core + Terra integration:** run `47108287534`, job `144259901499`, was re-checked and remained IN PROGRESS at step 13, `Compile Terra, standalone Core and PNX-Terra adapter`. Prerequisite steps 1–12, including R4 ConfigPack migration, complete bounds catalog generation, and Stage 1–48 application, are SUCCESS. Artifact collection and package/deployment validations have not yet executed at the time of this record.
- **Source verification:** branch re-fetch confirmed `JournalEventSpool.java` blob `c0dc8c3fc887f9ddc49acdd39a920162564304c6` and regression blob `87648a7bde14e3c3e66b5eb06b197d64d342c975`, matching LOG-0136/0137.
- **Status:** slice 1.3-X has BUILD PASSED / TESTS PASSED for strict Core overlay CI (42 suites), and Standalone Core overlay compile passed. Full Terra/adapter integration still pending; do not close slice X or claim integration/runtime verification yet. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0139 — Pre-change audit: Files.exists can misclassify an unverifiable spool path as deleted
- **Стадия / мини-стадия:** 1 / 1.3 (follow-on lifecycle hardening within slice 1.3-X).
- **Тип:** PRE-CHANGE-AUDIT | DISK-RESERVATION-ACCOUNTING | FILE-DELETION-VERIFICATION.
- **Verified branch state:** active branch `pnx-terra-standalone-integration`; ledger currently contains LOG-0138. Source blobs re-fetched: `JournalEventSpool.java` `c0dc8c3fc887f9ddc49acdd39a920162564304c6`; `JournalDiskBudget.java` `e792ec7b7cef2139ccb642148ee4c5d3775f2835`; close regression `JournalEventSpoolCloseFailureTest.java` `87648a7bde14e3c3e66b5eb06b197d64d342c975`.
- **Confirmed defect:** spool cleanup calls `Files.deleteIfExists(path)` and then sets `deleted[0] = !Files.exists(path)`. The Java NIO contract for `Files.exists` is tri-state in effect: `false` means either the path does not exist **or its existence cannot be determined**. Therefore an access/provider/I/O uncertainty after a normal delete call can be interpreted as verified absence, allowing `retainedDiskReservation.releaseRetained()` to decrement the process-local FileStore reservation without positive evidence that the scratch file is absent. This violates the stated reservation invariant.
- **Bounded correction:** use successful return from `Files.deleteIfExists(path)` as the cleanup completion signal. The API returns normally only when the file was deleted or was already absent; it throws when deletion cannot be completed. Set the deletion-success flag only after normal return. If deletion throws, `closeActions` continues to the reservation action, but the flag remains false and the retained reservation stays charged. Do not change quotas, FileStore keys, spool format, or append/replay behavior.
- **Regression extension:** add a deterministic failure-path test around the deletion action: when deletion throws an `IOException`, assert that later cleanup actions still execute but reservation release is skipped. Keep the existing unchecked output-close test.
- **CI baseline:** LOG-0138 records run `47108287485` SUCCESS with 42 strict platform-neutral test suites and run `47108287504` SUCCESS for standalone Core overlay compile. Full Terra/adapter integration run `47108287534` was still running at its compile step when last checked.
- **Risk boundary:** source-audit finding only at this checkpoint; no code or test changed in this record. No disk-full or deployed-host runtime claim.
- **Статус:** pre-change audit recorded; correction not yet implemented. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0140 — Spool reservation release now requires successful deleteIfExists completion
- **Стадия / мини-стадия:** 1 / 1.3 (follow-on lifecycle hardening within slice 1.3-X).
- **Тип:** SOURCE-FIX | REGRESSION-TEST | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change audit:** LOG-0139.
- **Changed production path:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java`.
- **Production correction:** added package-private `deleteScratchFile(Path)`, which returns success only after `Files.deleteIfExists(path)` completes normally. `close()` now marks deletion verified only after that method returns. Removed the follow-up `Files.exists(path)` probe, whose false result can mean either absence or inability to determine existence. If deletion throws, the cleanup runner still attempts later actions, but the deletion flag remains false and the retained disk reservation is not released.
- **Changed regression path:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalEventSpoolCloseFailureTest.java`.
- **Regression extension:** added a deterministic non-empty-directory deletion failure. The test verifies the IOException propagates through the action aggregator, cleanup continues, deletion is not marked verified, and reservation release is skipped. Existing unchecked output-close continuation test remains.
- **Commits:** production `8882e45ad4065fb5db8fe38d3f86f64a7d00d011`; regression `f813efc497831367e64e717648bb2a5861c2c41b`. Re-fetched blobs: production `d1bf02b83aede643e158a752d2e9806d239a9ae7`; test `3a67cfc73ad099e4c8c80edb6afc34e3ea62b2fb`.
- **Post-change source verification:** confirmed production uses `deleted[0] = deleteScratchFile(path)`, helper only returns after normal `deleteIfExists`, and the unsafe `Files.exists(path)` post-check is absent. Confirmed the new failure-path regression is called from test `main()` and checks that the reservation is not released.
- **Verification boundary:** implementation and test source are re-fetched and source-verified. CI has not yet run on these commits; no BUILD PASSED / TESTS PASSED claim for this change.
- **Статус:** correction and regression IMPLEMENTED + SOURCE-VERIFIED; slice 1.3-X remains IN PROGRESS pending CI and full integration.


### 2026-12-03 — LOG-0141 — Earlier full integration run cancelled before compile result; rerun required on current branch tip
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-X CI status update).
- **Тип:** CI-STATUS-AUDIT | CANCELLED-RUN | VERIFICATION-RETRY-REQUIRED.
- **Checked run:** Standalone Core + Terra integration run `47108287534`, job `144259901499`.
- **Observed outcome:** run/job completed with conclusion `cancelled`; step 13 (`Compile Terra, standalone Core and PNX-Terra adapter`) was cancelled. Steps 14–17 (artifact collection, packaged catalog validation, deployment-layout/world-config validation, artifact upload) were skipped. This is not a build failure diagnosis and cannot be treated as integration success.
- **Current source changes after that run:** LOG-0140 adds a stricter spool deletion/reservation invariant and a regression. The cancelled run therefore does not verify the latest source.
- **Required action:** rerun Core overlay CI and full Standalone Core + Terra integration against current branch ref `pnx-terra-standalone-integration`; only then update acceptance statuses.
- **Статус:** full integration remains NOT VERIFIED for current branch tip; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0142 — Current-source Core overlay CI rerun passed; full Terra integration compile still running
- **Стадия / мини-стадия:** 1 / 1.3 (slice 1.3-X verification checkpoint).
- **Тип:** CI-RESULT | CORE-BUILD | REGRESSION-SUITE | INTEGRATION-PENDING.
- **Core rerun:** workflow run `47108287485`, latest job attempt `144262443279`, completed with conclusion `success`. The job log contains the successful completion marker `BUILD SUCCESSFUL` and 42 passing platform-neutral regression groups. The updated `JournalEventSpoolCloseFailureTest: PASS` is present in this run, so the LOG-0140 delete-failure guard is included in the tested source. Other journal and placement regressions, including `PlacementJournalCloseFailureTest: PASS`, also passed.
- **Integration rerun:** workflow run `47108287534`, latest job attempt `144262480073`, remained `in_progress` at step 13, `Compile Terra, standalone Core and PNX-Terra adapter`, when checked. Steps 1–12 are SUCCESS, including exact baseline/provenance checks, Terra and adapter checkouts, R4 ConfigPack migration, complete bounds catalog generation, and Stage 1–48 application. Steps 14–17 (artifact collection, packaged catalog validation, deployment-layout/world-config validation, and artifact upload) have not yet completed. No integration-build conclusion is available at this checkpoint.
- **Evidence boundary:** current-source Core overlay compile and 42 regression groups are BUILD PASSED / TESTS PASSED for this CI job. The full Terra/Core/adapter integration and its packaging/deployment validations remain pending. No runtime server verification is claimed.
- **Next action:** continue polling integration job `144262480073`; if it fails, inspect the compile log, record the diagnosis before any code change, fix only verified defects, and rerun. If it passes, verify steps 14–17 and record their exact outcomes.
- **Статус:** Core regression verification for the latest spool cleanup change PASSED; slice 1.3-X and Stage 1.3 remain IN PROGRESS pending full integration acceptance.


### 2026-12-03 — LOG-0143 — Second full integration attempt cancelled at compile step; no compile diagnostics available
- **Стадия / мини-стадия:** 1 / 1.3 (integration CI audit after LOG-0142).
- **Тип:** PRE-RETRY-AUDIT | CI-CANCELLED | LOG-AVAILABILITY-CHECK.
- **Checked run/job:** workflow run `47108287534`, latest attempt job `144262480073`.
- **Observed outcome:** job is `completed` with conclusion `cancelled`. Steps 11–12 (R4 ConfigPack migration/catalog generation and Stage 1–48 application) completed SUCCESS. Step 13 (compile Terra, standalone Core and PNX-Terra adapter) ended CANCELLED. Steps 14–17 were SKIPPED. This is the second observed cancellation of the integration compile step; it is not evidence of a source compile failure or a successful integration build.
- **Diagnostics availability:** fetching the job log returned GitHub storage `404 BlobNotFound`; no compiler output or root cause can be inferred from this attempt. The job summary likewise exposes only the cancelled step conclusion.
- **Core CI separation:** LOG-0142 independently records a successful current-source Core overlay build and 42 passing regression groups. That result does not establish Terra/adapter integration.
- **Pre-retry conclusion:** no source defect is demonstrated by this cancellation. Do not edit production code based on this evidence. Retry the integration job and capture its logs while running/completing; if it is cancelled again, investigate workflow orchestration/cancellation configuration before treating it as a build issue.
- **Статус:** full Terra/Core/adapter integration remains NOT VERIFIED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0144 — Ledger push triggered fresh CI runs; integration run was cancelled before a job became visible
- **Стадия / мини-стадия:** 1 / 1.3 (CI orchestration audit; no production change).
- **Тип:** CI-ORCHESTRATION-OBSERVATION | RUN-CORRELATION | NO-SOURCE-CHANGE.
- **Trigger checked:** commit `a650d473285825bec17a82612f5adec3b4517eb2` updates this ledger on branch `pnx-terra-standalone-integration`. Its push-associated workflow runs include Core overlay CI `47110685238` (in progress), standalone Core overlay compile `47110685269` (in progress), and Standalone Core + Terra integration build `47110685316` (completed/cancelled).
- **Integration run details:** run `47110685316` reports `cancelled`; the jobs endpoint currently returns an empty job list, so no step-level cause or compiler diagnostics are available. This run is distinct from earlier cancelled run `47108287534` / job `144262480073`.
- **Interpretation boundary:** the timing establishes that a ledger push was associated with new CI runs and that the integration workflow was cancelled, but it does not prove that the ledger push or concurrency policy caused the cancellation. No workflow YAML or cancellation actor/reason has yet been inspected. Do not modify workflow configuration based only on correlation.
- **Current CI state at checkpoint:** new Core overlay CI job `144268331197` is compiling; standalone Core overlay job `144268331790` is compiling. The earlier latest-source Core test result in LOG-0142 remains valid for its recorded commit/run. These new jobs are not yet concluded.
- **Next action:** collect final outcomes of the two Core jobs; inspect the integration workflow definition/concurrency settings and run metadata through an available repository-file path before another retry. Avoid claiming a Terra/adapter build result until a non-cancelled run reaches steps 13–17.
- **Статус:** no production files changed. Full Terra/Core/adapter integration remains NOT VERIFIED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0145 — Root cause identified: ledger-only pushes trigger integration CI and cancel the active run
- **Стадия / мини-стадия:** 1 / 1.3 (CI orchestration diagnosis before workflow edit).
- **Тип:** WORKFLOW-SOURCE-AUDIT | ROOT-CAUSE-IDENTIFIED | PRE-CHANGE.
- **Exact workflow inspected:** `.github/workflows/standalone-terra-compat.yml`, blob `cb943260147dcd91ddddc0981f661bc7c02d61a7`.
- **Trigger configuration:** workflow runs on every push to `pnx-terra-standalone-integration` and every pull request targeting it; there is no path filter excluding `PROJECT_EXECUTION_LEDGER_10_STAGES.md`.
- **Concurrency configuration:** lines 13–15 define a constant group `terra-standalone-integration-build` with `cancel-in-progress: true`.
- **Correlated run evidence:** ledger-only commits `a650d473285825bec17a82612f5adec3b4517eb2` and `76e415d80e491c5cc234395cfc88ad08688eabbc` triggered fresh integration workflow runs `47110685316` and subsequent runs; prior active integration jobs were observed cancelled during step 13. The workflow configuration provides a direct mechanism: each ledger push starts another run in the same concurrency group, and the new run cancels the running one. This is consistent with the observed repeated cancellations and explains why compiler output is unavailable; cancellation, not a proven compiler defect, is the leading verified workflow-level cause.
- **Independent Core result:** run `47110685238`, job `144268331197`, completed SUCCESS. Log contains `BUILD SUCCESSFUL`, 42 PASS markers, including `JournalEventSpoolCloseFailureTest: PASS` and `PlacementJournalCloseFailureTest: PASS`.
- **Standalone overlay result:** run `47110685269`, job `144268331790`, was CANCELLED at `Compile standalone Core with Terra overlays`; its artifact-report upload step completed, but this is not a successful compile.
- **Pre-change decision:** change the integration workflow so ledger-only pushes do not launch builds; additionally disable cancellation of an already-running integration build by another push. Preserve push/PR triggers for source changes. This is a workflow-only correction; do not alter production Java sources.
- **Статус:** root cause identified from exact workflow source and run correlation. Workflow fix not yet applied; full integration remains NOT VERIFIED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0146 — Integration workflow corrected to avoid self-cancellation from ledger maintenance
- **Стадия / мини-стадия:** 1 / 1.3 (CI orchestration fix).
- **Тип:** WORKFLOW-CHANGE | SOURCE-VERIFIED | POST-CHANGE-CHECK.
- **Changed file:** `.github/workflows/standalone-terra-compat.yml`.
- **Change 1:** added `paths-ignore: PROJECT_EXECUTION_LEDGER_10_STAGES.md` under both `push` and `pull_request`. Ledger-only commits no longer start this integration workflow; pushes/PRs containing source/config changes still trigger it.
- **Change 2:** changed concurrency `cancel-in-progress` from `true` to `false`. A later commit no longer cancels an already-running integration build in the shared concurrency group; a newer pending run may replace an older pending run according to GitHub concurrency behavior.
- **Post-change source verification:** re-fetched workflow on `pnx-terra-standalone-integration`; blob SHA is `d5f6631de23e0d8813279764398fdfbd20c217d8`. Confirmed both path-ignore entries and `cancel-in-progress: false` are present. Workflow commit: `1c9c739ad4d57493d7b6a4287d939ec5b2e0afae`.
- **Build evidence boundary:** this change corrects CI orchestration only. It has not yet been validated by a non-cancelled full Terra/Core/adapter run. Previous cancelled runs remain cancelled; they are not retroactively converted into build results.
- **Next action:** start one explicit integration run from the corrected workflow (workflow_dispatch) or make the next source-bearing push; monitor it through steps 13–17 without updating ledger during the run, then record the final outcome. If manually dispatched, retain the exact run/job IDs.
- **Статус:** workflow fix IMPLEMENTED and SOURCE-VERIFIED; integration BUILD NOT YET VERIFIED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0147 — Corrected integration workflow queued; ledger-only commit no longer triggers it
- **Стадия / мини-стадия:** 1 / 1.3 (post-fix CI observation).
- **Тип:** POST-FIX-CI-SNAPSHOT | QUEUED | NO-CANCELLATION-CLAIM.
- **Triggering workflow commit:** `1c9c739ad4d57493d7b6a4287d939ec5b2e0afae`; corrected integration workflow run `47115881515` (run #444) was created and remains `pending`; the jobs endpoint currently returns no job yet. No integration compile result exists at this checkpoint.
- **Ledger exclusion check:** the later ledger-only commit `4098259de493fd73851216ea54ad47643b92c5ba` produced Core overlay runs `47115918975` and `47115918893`, but did not produce another `Standalone Core + Terra integration build` run. This confirms the new `paths-ignore` rule is effective for ledger-only changes.
- **Parallel Core CI:** PNX Core overlay CI run `47115918975`, job `144286756605`, is in progress at patch application/compile; standalone Core overlay run `47115918893`, job `144286802550`, is in progress at compile. Their results are not yet available.
- **Evidence boundary:** workflow fix remains IMPLEMENTED / SOURCE-VERIFIED; the integration run being pending is not BUILD PASSED. No runtime verification is claimed.
- **Next action:** continue polling run `47115881515` until a job appears and steps 13–17 complete. Do not write to the ledger again until this run has finished, since ledger updates are now excluded from integration triggers and will not cancel it.
- **Статус мини-стадии:** CI self-cancellation fix recorded and source-verified; waiting for a non-cancelled integration build. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0148 — Core regression CI passed; integration workflow remains queued
- **Стадия / мини-стадия:** 1 / 1.3 (post-fix CI monitoring).
- **Тип:** CI-RESULT | BUILD-PASSED | TESTS-PASSED | INTEGRATION-PENDING.
- **Core CI result:** run `47115918975`, job `144286756605`, completed with job status `completed` and conclusion `success`. Steps 1–6 (checkout/setup, rebased patch application and compilation, platform-neutral regression suites) and cleanup/completion steps 10–13 all concluded successfully. The regression-suite step itself concluded `success`.
- **PNX Core overlay CI:** run `47115881617`, job `144286621912`, remains `in_progress`. Patch application and compilation step 5 concluded `success`; platform-neutral regression suites step 6 were still running at this checkpoint. No final PNX overlay test result is claimed.
- **Standalone Core overlay compile:** run `47115918893`, job `144286802550`, concluded `cancelled` at step 6 (`Compile standalone Core with Terra overlays`). Artifact-report upload is not evidence of a successful compile.
- **Full Terra/Core/adapter integration:** run `47115881515` remains `pending`; latest jobs query returns an empty list. No integration compile, packaged-JAR, catalog, or deployment-layout result is available yet.
- **Log retrieval limitation:** fetching job logs for job `144286756605` returned GitHub storage `404 BlobNotFound`; the authoritative job/step conclusion metadata is available and reports success, but the raw log text could not be retrieved in this check.
- **Evidence boundary:** Core regression CI job BUILD PASSED / TESTS PASSED at the workflow-job level. PNX overlay regression suite is IN PROGRESS. Standalone overlay compile and full Terra integration are NOT VERIFIED. No runtime verification is claimed.
- **Next action:** continue monitoring the PNX overlay job and pending full integration run; once the integration job is created, verify compilation, packaged artifacts, catalog inclusion, and deployment layout before updating the stage status.
- **Статус мини-стадии:** Core CI checkpoint recorded; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0149 — Full standalone Terra integration passed; artifact integrity and catalog audited
- **Стадия / мини-стадия:** 1 / 1.3 (full integration CI + artifact inspection).
- **Тип:** FULL-INTEGRATION-CI | BUILD-PASSED | TESTS-PASSED | ARTIFACT-INSPECTED | RUNTIME-NOT-VERIFIED.
- **Integration run:** `47115881515`; job `144291025195`; conclusion `success`. All pipeline steps 1–17 completed successfully, including:
  - step 11: R4 ConfigPack migration and complete bounds-catalog generation;
  - step 12: application of Stage 1–48 against standalone Core;
  - step 13: Terra 6.6.1 + standalone Core + PNX-Terra adapter compilation;
  - step 14: executable JAR and ConfigPack collection;
  - step 15: bounds catalog packaged in adapter JAR validation;
  - step 16: deployment layout and world configuration validation;
  - step 17: integration artifact upload.
- **PNX Core overlay CI:** run `47115881617`, job `144286621912`, conclusion `success`; patch application/compilation and platform-neutral regression suite both passed.
- **Artifact:** `pnx-terra-standalone-integration`, artifact ID `15726208226`, size 112,625,680 bytes, created 2026-12-03T13:42:30Z, expires 2027-01-02T13:42:25Z. GitHub-reported SHA-256: `c4bee9049a2f624be7696ae0c72357d9e25b811df250dcae3c90445fec7c8781`; downloaded ZIP SHA-256 independently matches exactly.
- **Archive integrity:** extracted archive contains 1,241 checksum entries; `sha256sum -c SHA256SUMS.txt` verified all 1,241 entries with zero failures.
- **Packaged runtime files:** adapter `PNX-Terra-1.0.0.jar` (12,019,512 bytes), Terra `Terra-common-6.6.1-BETA+016961c-shaded.jar` (11,645,558 bytes), and PNX `powernukkitx.jar` (97,515,834 bytes) are present. Deployment directory contains `README.md` and `configure-terra-world.sh`.
- **Bounds catalog evidence:** `content-pack/bounds-profile-summary.json` reports 235 generated profiles: 118 static and 117 runtime-bounded; 24 YAML static profiles; zero unverified deny-all profiles. Adapter JAR contains `OrigenBoundsCatalog.class`, `ScriptBoundsProfile.class`, and the bounds validation/runtime classes. The CI step 15 also passed. This exceeds the 228-profile target recorded in prior project requirements.
- **ConfigPack inventory evidence:** 346 feature YAMLs, 300 Terra scripts, 25 Sponge schematics, 28 structure YAML definitions, 235 unique feature-root IDs; zero unmatched feature-root IDs, zero unresolved feature YAMLs, zero schematic parse errors, and zero unresolved metadata references. The inventory separately reports 206 unresolved dynamic-block expressions overall and 300 script status entries marked UNKNOWN; the fantasy-specific unresolved dynamic-block expression count is zero. These counters are retained as audit caveats and must not be silently treated as resolved or as runtime certification.
- **Evidence boundary:** complete integration CI BUILD PASSED; CI regression suites TESTS PASSED; artifact checksums and required package contents verified. This does not establish that the generated world is running correctly on a live PNX server. Terra generator attachment, actual chunk generation, structures, block mappings, and gameplay behavior remain RUNTIME NOT VERIFIED.
- **Next action:** use this exact artifact on the target server in a controlled runtime acceptance test; verify startup/plugin loading, world generator attachment, initial and distant chunk generation, representative terrain/structures, and server logs. Do not mark Stage 1.3 complete until the runtime acceptance criteria are met.
- **Статус мини-стадии:** full CI integration and artifact audit passed. Stage 1.3 remains IN PROGRESS pending runtime verification.


### 2026-12-03 — LOG-0150 — Deployment configurator smoke test passed against the produced artifact
- **Стадия / мини-стадия:** 1 / 1.3 (offline deployment acceptance).
- **Тип:** DEPLOYMENT-SCRIPT-SMOKE-TEST | PASS | NO-LIVE-SERVER.
- **Test input:** exact integration artifact `15726208226`; adapter JAR `adapter/PNX-Terra-1.0.0.jar`; migrated pack `content-pack/terra-overworld-fantasy/pack.yml`; script `deployment/configure-terra-world.sh`.
- **Test performed:** created an isolated temporary server-root fixture with the adapter at `plugins/PNX-Terra-1.0.0.jar`, ConfigPack at `plugins/PNX-Terra/packs/OVERWORLD/pack.yml`, and an existing world config containing an existing seed, extra preset key, and Nether/End entries. Ran the actual deployment script with explicit seed `123456`.
- **Observed output:** plugin metadata validation passed (`PNX-Terra`, main `org.powernukkitx.terra.TerraPlugin`, API `3.0.0`, `load: STARTUP`); pack ID `OVERWORLD` accepted; generator config updated to `terra`; backup `config.json.pre-terra.bak` created.
- **Assertions:** overworld generator set to `terra`; explicit seed preserved; preset pack set to `overworld`; pre-existing custom preset key preserved; Nether and End generator names unchanged. All assertions passed (`DEPLOYMENT_CONFIG_SMOKE_TEST: PASS`).
- **Evidence boundary:** this verifies the packaged adapter metadata, pack placement contract, and deployment config script against a synthetic fixture. It does not start PNX, load the plugin in a live server, or prove that Terra attaches to a real world or generates chunks.
- **Next action:** perform runtime acceptance on the target PNX server using a fresh world folder; confirm startup log `[PNX-Terra] TerraGenerator successfully attached to world!`, then inspect generated chunks and representative features.
- **Статус мини-стадии:** integration CI, archive checksums, packaged bounds catalog and offline deployment smoke test passed; Stage 1.3 remains IN PROGRESS pending live runtime acceptance.


### 2026-12-03 — LOG-0151 — Deployment preflight edge cases passed; content-pack scope limitation confirmed
- **Стадия / мини-стадия:** 1 / 1.3 (post-artifact deployment hardening audit).
- **Тип:** OFFLINE-SMOKE-TEST | PASS | CONTENT-SCOPE-AUDIT | NO-PRODUCTION-CHANGE.
- **Exact input:** downloaded integration artifact `15726208226`; deployment script `deployment/configure-terra-world.sh`; packaged adapter and migrated ConfigPack.
- **Additional deployment tests:** `bash -n` syntax validation passed. Existing-config update passed while preserving seed, custom preset fields, Nether and End generators; repeat invocation preserved the original pre-Terra backup; stray `Terra-common-*.jar` was rejected before config mutation; malformed JSON was rejected without replacing the file or creating a backup. Total: 5/5 checks passed. The malformed-JSON case exits nonzero and emits Python's JSONDecodeError traceback; this is noisy diagnostics, not a destructive write. No production source changed.
- **Content scope finding:** packaged `content-pack/manifest.json` explicitly reports `status: partial-stage49-content-slice`, version `0.9.21`, and lists 13 fantasy feature/structure IDs. Its `structure_scope` documents the current placement wiring and cave/surface constraints but explicitly states runtime placement and actual cave connection are not certified. Therefore, the successful integration pipeline must not be interpreted as completion of the full requested endless medieval-fantasy content catalog. The pack itself declares a partial Stage 49 slice.
- **Inventory caveats rechecked:** ConfigPack inventory reports 346 feature YAMLs, 300 Terra scripts, 28 structure YAML definitions, 25 schematics and 235 unique feature-root IDs; zero unmatched roots, unresolved feature YAMLs, unresolved metadata references or schematic parse errors. It also reports 206 unresolved dynamic-block expressions overall (fantasy-specific unresolved count 0) and 300 script status entries as `UNKNOWN`. These UNKNOWN statuses are not runtime proof and remain an explicit audit caveat.
- **Bounds evidence:** bounds summary reports 235 generated profiles (118 static, 117 runtime-bounded), 24 YAML static profiles and zero unverified deny-all profiles. This proves catalog generation/package validation, not successful runtime placement for all profiles.
- **Evidence boundary:** CI integration and artifact/deployment offline tests passed. Full content scope is partial; runtime generator attachment, chunk generation and in-game structure placement remain NOT VERIFIED. Stage 1.3 remains IN PROGRESS.
- **Next action:** retain the current successful build as an integration candidate; runtime-test it on the target server, then separately plan completion of the broader Stage 49 content catalog. Improve malformed-config diagnostics only if that is within the remaining Stage 1.3 acceptance scope.
- **Статус мини-стадии:** offline deployment edge-case audit passed; content-scope limitation documented; no production changes.


### 2026-12-03 — LOG-0152 — Generator runtime symptoms registered and routed to planned stages
- **UTC timestamp:** 2026-12-03T15:38:10.979Z.
- **Стадия фиксации:** 1 / 1.3 (defect intake, scope routing; no advancement of stage).
- **Тип:** DEFECT-REGISTER | STAGE-ROUTING | USER-REPORTED-SYMPTOM | NO-LIVE-TEST.
- **Branch / baseline:** `pnx-terra-standalone-integration`; pre-update HEAD `6feea7116a1093e22179a053bb1d4acb4604026c`; ledger blob before update `c7c0fea9e60444b0fbc42a2eaed01cf075b4aaab`.
- **Reported functional problem:** пользователь сообщил, что интеграционная сборка Core + Terra + PNX-Terra завершилась успешно, но на сервере ожидаемый fantasy generator не работает: Terra загружает базовый pack, а созданный мир, по наблюдению пользователя, примерно на 90% состоит из воды. Успешная компиляция не подтверждает загрузку нужного pack, выбор генератора или корректность ландшафта.
- **Related earlier diagnostic observation (not an accepted stage test):** в прежнем, преждевременно запущенном серверном логе был виден выбор `default.zip`, ошибка преобразования block state `minecraft:acacia_leaves` из-за отсутствующего свойства `distance`, сообщение о регистрации Terra generator, но не было подтверждения успешного прикрепления генератора к целевому миру и загрузки fantasy pack. Этот лог сохраняется только как диагностическая подсказка; он не является официальным тестом плана, не даёт статуса PASS/FAIL, TESTS PASSED или RUNTIME VERIFIED.
- **Ответственность и процессное ограничение:** преждевременная runtime-проверка была ошибкой исполнения со стороны ассистента. До мини-стадии 10.1 (в рамках стадии 10) новые запуски настоящего PNX-сервера и runtime-проверки запрещены. До этого момента разрешены только source audit, offline проверки, harness, статические проверки и сборки в пределах активной стадии. Пользователю не поручается собирать дополнительные серверные логи.
- **Распределение исправлений по исходному плану (10 стадий / 50 мини-стадий):**
  1. **3.3 — Стабилизация chunk/block/biome адаптации:** исследовать и исправить перевод свойств block state, включая ошибку `acacia_leaves: distance`; подтвердить корректную обработку поддерживаемых и неподдерживаемых свойств тестами. Если аудит стадии 2 выявит несовместимость самого Core API, её контрактная часть должна быть предварительно закрыта в 2.3; реализация адаптерной стороны остаётся в 3.3.
  2. **4.2 — Проверка поиска и загрузки ConfigPack из plugin data folder:** установить по исходникам Terra 6.6.1 точные правила discovery (папка/архив, расширения, ID и ожидаемый путь); исправить deployment layout/configuration так, чтобы загружался именно целевой fantasy pack. Не считать предположение о формате `.zip` доказанным до проверки исходников.
  3. **4.3 — Проверка регистрации TerraGenerator в PNX:** проверить цепочку регистрации, выбор имени генератора, чтение world config и назначение генератора целевому миру; исправить отсутствие фактического attachment. Регистрация генератора сама по себе не считается его назначением миру.
  4. **5.2 — Биомы и природные формы:** после подтверждения, какой pack и generator действительно выбраны, исследовать причину сообщённого водного перекоса; проверить biome distribution, terrain/noise/height settings, water level и переходы. Не приписывать 90% воды только базовому pack без анализа.
  5. **5.5 — Контентная приёмка и полнота пакета:** проверить, что поставляемый pack является полным fantasy ConfigPack, а не partial slice; валидировать inventory, схемы, ссылки и package-level acceptance. Runtime placement остаётся отдельным доказательством стадии 10.
- **Порядок исполнения:** сейчас остаёмся на 1.3 и продолжаем её собственный checklist. Этапы 3.3, 4.2, 4.3, 5.2 и 5.5 не запускаются досрочно; они выполняются только после завершения предшествующих стадий 1 и 2 и в установленном порядке. Данный log entry фиксирует дефекты и маршрутизацию, а не объявляет их исправленными.
- **Проверка записи:** исходный ledger получен непосредственно из указанной ветки; новая запись добавляется в конец файла без перезаписи предыдущих записей. Изменение журнала проверяется повторным чтением после commit.
- **Статус:** проблемы зарегистрированы и назначены точным мини-стадиям; исправления NOT STARTED; Stage 1.3 остаётся IN PROGRESS; никакой runtime verification не заявляется.


### 2026-12-03 — LOG-0153 — Pre-change audit: FileStore admission can walk past an unverifiable path
- **UTC timestamp:** 2026-12-03T15:39:14.214Z.
- **Стадия / мини-стадия:** 1 / 1.3 (WAL disk-budget hardening; source audit before change).
- **Тип:** PRE-CHANGE-AUDIT | FILESTORE-ADMISSION | FAIL-CLOSED-INVARIANT.
- **Verified baseline:** branch `pnx-terra-standalone-integration`; pre-audit commit `30ab31cb5ff8a213a30b0df8be470ede95596357`; `JournalDiskBudget.java` blob `e792ec7b7cef2139ccb642148ee4c5d3775f2835`; `JournalDiskBudgetTest.java` blob `18d119b09b45368121dfcb7099ac72e10b3116af`.
- **Confirmed source behavior:** `JournalDiskBudget.reserve(Path,long)` walks upward while `!Files.exists(existing)`, then queries `Files.getFileStore(existing)`. Java NIO `Files.exists` may return false both when a path is absent and when its existence cannot be determined. Consequently, an access/provider/I/O uncertainty at the requested path can be mistaken for absence; the loop may ascend and reserve against a parent FileStore instead of failing closed on the unresolved target path. This can apply the wrong capacity/reservation bucket and violates the intended disk-admission safety invariant.
- **Existing test gap:** `JournalDiskBudgetTest.rejectsInvalidAndImpossibleReservations()` verifies a genuinely missing descendant path can resolve to its existing parent, but there is no deterministic regression for an unverifiable path that must not fall through to a parent. Permission-based filesystem tests would be environment-dependent and are not an acceptable deterministic substitute.
- **Bounded correction plan:** replace the `Files.exists` probe with direct `Files.getFileStore(candidate)` lookup while walking ancestors; ascend only when the lookup throws `NoSuchFileException`. Propagate `AccessDeniedException` and all other I/O failures without trying a parent. Add a package-private injectable lookup seam and deterministic regression proving a non-`NoSuchFileException` failure is propagated and no parent lookup is attempted; preserve the current valid missing-descendant fallback, reservation arithmetic, safety reserve, FileStore key policy, and lease lifecycle.
- **Scope:** this defect is inside Stage 1.3's existing WAL/disk-reservation stabilization scope. It does not start Stage 2 or any later adapter/Terra/content stage.
- **Verification boundary:** source-audit finding only at this checkpoint; no production or test source changed in this entry; no build/test result is claimed for the proposed correction; no live server/runtime action.
- **Статус:** defect confirmed by source inspection; correction NOT STARTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0154 — Journal FileStore admission now fails closed on unverifiable paths
- **UTC timestamp:** 2026-12-03T15:39:55.975Z.
- **Стадия / мини-стадия:** 1 / 1.3 (WAL disk-budget hardening; implementation and source verification).
- **Тип:** SOURCE-FIX | DETERMINISTIC-REGRESSION | POST-CHANGE-SOURCE-VERIFICATION | CI-PENDING.
- **Pre-change audit:** LOG-0153.
- **Changed production file:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java`.
  - Commit: `9f3af0903a12a11b5df98302ad39a485ccf7438e`; verified blob: `1e7d84e9bbe8ce4ae51d43f22a6dd56105c7fc61`.
  - `reserve()` no longer uses `Files.exists` to decide whether to ascend the path. It delegates FileStore discovery to `findFileStore(path, Files::getFileStore)`.
  - The resolver walks to a parent only after `NoSuchFileException`, which positively identifies a missing candidate. `AccessDeniedException` and other I/O/provider failures propagate without a parent fallback. Reservation arithmetic, safety reserve, StoreKey policy and Lease lifecycle are unchanged.
- **Changed regression file:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java`.
  - Commit: `d88152a3276dbdbe4c5a8b7cfd2d4d2e9c1e989b`; verified blob: `b0f3e8772d3dcde8b0072a3e32d7cbbef0de98d7`.
  - Added deterministic `AccessDeniedException` injection and assertion that the lookup is attempted only for the requested path; the resolver must not query its parent after an unverifiable result. Existing missing-descendant fallback, shared-FileStore reservation and retained-lease cases remain in the test entry point.
- **Post-change verification:** both files were re-fetched from `pnx-terra-standalone-integration`; blob SHAs match the update results. Confirmed production no longer contains the old `Files.exists(existing)` ancestor probe, reserve calls the new resolver, the resolver catches only `NoSuchFileException`, and the new regression is invoked from `main()`.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED. The new regression has not yet been executed by CI at this entry; BUILD PASSED / TESTS PASSED are not claimed. No live server/runtime action.
- **Статус:** WAL disk-budget fail-closed correction IMPLEMENTED + SOURCE-VERIFIED; CI verification pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0155 — Pre-change audit: shard index and committed-disk inventory can silently treat access uncertainty as absence
- **UTC timestamp:** 2026-12-03T15:41:53.158Z.
- **Стадия / мини-стадия:** 1 / 1.3 (WAL index integrity and committed-disk accounting; pre-change audit).
- **Тип:** PRE-CHANGE-AUDIT | FAIL-CLOSED-READS | DISK-INVENTORY-CORRECTNESS.
- **Verified baseline:** branch `pnx-terra-standalone-integration`; commit `0442227b362cccc9738cfd3562c507f935c35552`; `JournalShardedIndex.java` blob `af550f8f8da9c05a437d19eea9c8ee18e90c3624`; `JournalCommittedDiskUsage.java` blob `3b99b3f0a59523c12982073969ce6ab3f2757056`; existing regression files `JournalShardedIndexTest.java` blob `638b44b4800a3205ade518ceb23ab8e9ddf32aad` and `JournalCommittedDiskUsageTest.java` blob `1585bba2432ae82d4ba6d489b8e82d393a6570b7`.
- **Confirmed source behavior — sharded index:** several paths use `Files.exists` to decide whether a shard exists: old-size accounting before replacement, `entryCount`, `forEach`, `readShard`, and the index-root preflight with `NOFOLLOW_LINKS`. Because `Files.exists` can return false when existence is indeterminate, an access/provider/I/O failure may be interpreted as a missing shard. In `readShard`, this can return an empty map for a shard that was not proven absent; a subsequent mutation can then publish a replacement based on incomplete state. In enumeration/accounting paths it can silently omit entries or bytes. The root preflight can also misclassify an unverifiable root as absent before attempting creation.
- **Confirmed source behavior — committed disk inventory:** `JournalCommittedDiskUsage.Inventory.addIfPresent` and `addTree` use `Files.exists(..., NOFOLLOW_LINKS)` and skip the path when it returns false. An indeterminate result can therefore omit committed WAL/checkpoint/scratch/index bytes from accounting rather than fail closed.
- **Related safe pattern:** `JournalShardedIndex.deleteTemporaryFileOrRetain` uses `Files.notExists` in a fail-closed condition: if absence cannot be positively established, cleanup throws and retains the reservation. That behavior is not changed by this audit.
- **Bounded correction plan:** add one package-private journal filesystem helper that checks presence with `Files.readAttributes`, returns false only on `NoSuchFileException`, and propagates access/provider/I/O uncertainty. Replace all existence probes in `JournalShardedIndex` and `JournalCommittedDiskUsage` with that helper while preserving their existing follow/no-follow semantics. Add a deterministic injected-lookup regression proving `AccessDeniedException` is propagated and not converted to absence; retain existing missing-path, symlink, shard-recovery, and disk-inventory tests.
- **Scope:** this is a confirmed WAL index integrity and committed-disk accounting issue within Stage 1.3. It does not start later API, adapter, Terra lifecycle, or content stages.
- **Verification boundary:** pre-change source audit only; no source or test change in this entry; no CI result claimed; no live server/runtime action.
- **Статус:** defects confirmed; correction NOT STARTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0156 — Journal shard and disk inventory probes now fail closed on I/O uncertainty
- **UTC timestamp:** 2026-12-03T15:42:49.479Z.
- **Стадия / мини-стадия:** 1 / 1.3 (WAL index integrity and committed-disk accounting; implementation + source verification).
- **Тип:** SOURCE-FIX | SHARED_FILESYSTEM_GUARD | REGRESSION-SOURCE | POST-CHANGE-SOURCE-VERIFICATION | CI-PENDING.
- **Pre-change audit:** LOG-0155.
- **Added production utility:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalFileSystem.java`; commit `36b99e6643a8ca033a8449a03d57d85e00b83996`; verified blob `23be031941b5e50f50fa909169c9a5ef2fbb8138`. It performs attribute-based existence checks and returns false only for `NoSuchFileException`; all other I/O uncertainty propagates. It forwards caller-supplied link options.
- **Changed production files:**
  - `JournalShardedIndex.java`; commit `25c06068f51e7c1d2ce2dfe0cc1870c1166db0a5`; verified blob `c7151b088172a0dc68c896a47b6f236cfdebdd69`. All six previous `Files.exists` probes now use `JournalFileSystem.exists`, preserving `NOFOLLOW_LINKS` for the owned-root check. Unverifiable shard paths can no longer be silently treated as empty/missing during reads, scans, or size accounting.
  - `JournalCommittedDiskUsage.java`; commit `ce4d30db6f457f7b3fc13513aa599576462906f1`; verified blob `4a38039650003a03858794d3d2baaf343caa0213`. Both inventory presence probes now use the same fail-closed helper, preserving `NOFOLLOW_LINKS`; unknown file/root state no longer silently undercounts committed bytes.
- **Added regression:** `JournalFileSystemTest.java`; commit `5c1e8b9559a54c6b7476e273f1e8e24056574868`; verified blob `7812ab0f1bcfe8a5b03b2c3aaa0893dd05f9a638`. Tests positively missing paths, injected `AccessDeniedException` propagation without fallback/omission, and preservation of `NOFOLLOW_LINKS`. Test main is present for automatic discovery by the existing core test runner.
- **Post-change source verification:** re-fetched all four changed/added files from the active branch. Confirmed zero remaining `Files.exists` calls in `JournalShardedIndex.java` and `JournalCommittedDiskUsage.java`; six and two call sites respectively use the helper; test main invokes all three new cases. Branch HEAD at verification: `5c1e8b9559a54c6b7476e273f1e8e24056574868`.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED only. CI for this new source/test set is pending; no BUILD PASSED / TESTS PASSED claim. No live server/runtime action.
- **Статус:** fail-closed shard and inventory correction IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0157 — Stage 1.3 acceptance boundary corrected; remaining Stage 1.2 policy gaps audited
- **UTC timestamp:** 2026-12-03T15:44:55.948Z.
- **Стадия / мини-стадия:** 1 / 1.3 (scope clarification and implementation-gap audit).
- **Тип:** PLAN-INTERPRETATION-CORRECTION | POLICY-GAP-AUDIT | NO-RUNTIME.
- **Plan source:** this ledger's Section 3 defines 1.3 as source-level implementation/stabilization of the Stage 1.2 policy, 1.4 as regression execution, and 1.5 as full integration build. Section 3 separately assigns real server runtime to 10.1–10.5 (first plugin load, generator/world selection, content/chunk checks, long-running/recovery tests, final certification).
- **Correction to prior next-action wording:** LOG-0149, LOG-0150 and LOG-0151 contained a next-action statement that Stage 1.3 must remain open pending live runtime acceptance. That statement conflicts with the approved 10-stage plan and the explicit no-live-server-before-Stage-10 gate. It is superseded: Stage 1.3 must close against its source-stabilization criterion; 1.4/1.5 follow; runtime is deferred to Stage 10. No live server is required or permitted to close 1.3.
- **Stage 1.2 policy reference:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, Section 40.2–40.4 defines global per-FileStore committed quota J, 1.5 GiB maintenance reservation S, 2 GiB/20% safety reserve R, process-wide maintenance admission, WAL/checkpoint/index/torn-evidence accounting, reserve-before-copy, and weighted process-heap admission. Stage 1.3 is the implementation stage for these requirements.
- **Confirmed implementation gaps from active-branch source audit:**
  1. `JournalCommittedDiskUsage` currently describes itself as accounting/diagnostic state, not a configured global quota; `processWideBytes()` reports reconciled totals but no admission check enforces the policy's J ceiling.
  2. `JournalDiskBudget.reserve` enforces a free-space safety reserve and tracks active transient leases, but does not enforce the global committed J cap `min(20% × capacity, max(0, usable-free − R − S)` across the reconciled journal inventories.
  3. `JournalMaintenanceGate` implements a process-wide single maintenance permit and reserves 1.5 GiB for production calls with a path. No weighted process-wide heap admission coordinator or target-JVM calibration mechanism was found in the journal source tree; Stage 1.2 Section 40.3 explicitly assigns this to implementation/calibration work.
  4. `PlacementJournal.preserveTornTail` copies and forces torn-tail evidence using a 64-KiB buffer, but does not reserve the exact evidence byte count through `JournalDiskBudget` before creating/copying it, contrary to Section 40.2/40.4.
  5. `PlacementJournal.clearOwnedDirectory`, `loadCheckpoint`, and `finishInterruptedCompaction` still use `Files.exists`; an indeterminate result can be treated as absence for an owned root, checkpoint, or compaction marker. These must use the fail-closed `JournalFileSystem.exists` helper introduced in LOG-0156.
- **Execution order:** continue Stage 1.3 only; implement and source-verify the remaining policy gaps before declaring 1.3 complete. After 1.3 is closed, proceed to 1.4 regression/fault-injection execution, then 1.5 clean full integration build and final Stage 1 audit. Do not start Stage 2 until Stage 1 is certified. Do not run PNX server or runtime tests before Stage 10.1.
- **Evidence boundary:** this entry is a source/plan audit, not a fix. The new LOG-0154/0156 changes remain source-verified pending CI. No BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED claim is made for those changes.
- **Статус:** Stage 1.3 remains IN PROGRESS; acceptance boundary corrected; additional source-level policy gaps recorded for implementation within 1.3.


### 2026-12-03 — LOG-0158 — PlacementJournal root, checkpoint and compaction-marker probes fail closed
- **UTC timestamp:** 2026-12-03T15:45:32.435Z.
- **Стадия / мини-стадия:** 1 / 1.3 (WAL recovery and owned-directory safety; implementation + source verification).
- **Pre-change gap audit:** LOG-0157.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`.
- **Commits:** initial replacement `59c13bc84a5db23fb9fd773802b38789764a330a`; follow-up replacement of the second checkpoint probe `9982afeec64df1342ee4d1c990300c65abe46517`; final verified blob `763ff0f83c8b843d9609efcc00bdae0210e612c8`.
- **Change:** all four former `Files.exists` probes now call `JournalFileSystem.exists`: owned scratch/index root (preserving `NOFOLLOW_LINKS`), checkpoint existence in `loadCheckpoint`, compaction-marker existence, and checkpoint existence while completing interrupted compaction. Only a positively reported `NoSuchFileException` is treated as absence; access/provider/I/O uncertainty propagates and prevents destructive cleanup, skipped checkpoint replay, or skipped compaction recovery.
- **Post-change source verification:** re-fetched `PlacementJournal.java` from the active branch and confirmed zero remaining `Files.exists` calls and exactly four `JournalFileSystem.exists` call sites at the expected recovery/cleanup paths. Final branch HEAD at verification: `9982afeec64df1342ee4d1c990300c65abe46517`.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; the helper's deterministic regression is included in the pending CI source set. No BUILD PASSED / TESTS PASSED claim for these changes. No live server/runtime action.
- **Статус:** fail-closed WAL root/checkpoint/marker probes IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0159 — Torn-tail recovery reserves evidence bytes before copying
- **UTC timestamp:** 2026-12-03T15:46:51.972Z.
- **Стадия / мини-стадия:** 1 / 1.3 (WAL recovery disk-admission implementation + source verification).
- **Pre-change gap audit:** LOG-0157, Stage 1.2 policy Sections 40.2 and 40.4.
- **Changed production file:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`; commit `ac812a25afd0400fec88206d9c42341c8c0739d7`; verified blob `6ddbadeebd4274c2f0d68e32fef19a92161ef076`.
- **Change:** `preserveTornTail` computes the exact evidence length, rejects a non-positive range, and obtains a `JournalDiskBudget` lease for those bytes before the first `CREATE_NEW` evidence-file open or copy. Existing collision-safe naming, 64-KiB bounded copy buffer, evidence file force and parent-directory force are preserved. If a failure occurs after this method created an evidence file, it attempts `deleteIfExists`; if cleanup cannot be completed, the reservation is retained and the cleanup error is suppressed onto the primary failure. The original WAL is not truncated because the recovery path propagates the failure.
- **Changed regression:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/Stage37WalRecoveryTest.java`; commit `341e2f2c72a24d6cff64909e86c201865281afe0`; verified blob `913aef5d839ff0b60be4e5991f0182f1467be344`. The successful torn-tail recovery case now asserts that the exact evidence reservation is released after durable evidence preservation and recovery construction complete.
- **Post-change source verification:** both files were re-fetched from the active branch. Confirmed reservation call precedes `FileChannel.open(evidence, CREATE_NEW, WRITE)`, cleanup failure retains the reservation, and the recovery regression includes the reservation-release assertion. Branch HEAD at verification: `341e2f2c72a24d6cff64909e86c201865281afe0`.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; the updated regression awaits CI execution. No BUILD PASSED / TESTS PASSED claim. No live server/runtime action.
- **Статус:** torn-tail reserve-before-copy IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0160 — Regression compile exposed package-visibility error in torn-tail reservation assertion
- **UTC timestamp:** 2026-12-03T15:49:26.680Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change CI diagnosis).
- **Тип:** CI-FAILURE-DIAGNOSIS | TEST-SOURCE-DEFECT | FIX-PLANNED.
- **Checked CI:** PNX Core overlay CI v2 run `47142615394`, job `144381926449`, source commit `341e2f2c72a24d6cff64909e86c201865281afe0`.
- **Observed result:** production patch application and compilation step succeeded (`BUILD SUCCESSFUL`). The regression-suite step failed during Java test compilation with one error in `Stage37WalRecoveryTest.java:81`: `JournalDiskBudget` is not visible from package `org.powernukkitx.terra.crosschunk` because the class is package-private in `org.powernukkitx.terra.crosschunk.journal`. This is a test placement/visibility mistake introduced by the new assertion, not a production source compilation failure and not a runtime failure.
- **Correction:** remove the cross-package reference from `Stage37WalRecoveryTest`; move the successful torn-tail reservation-release assertion into `JournalDiskBudgetTest` (same `.journal` package), where it can create a small WAL, append a provably incomplete final frame, recover it, and inspect `JournalDiskBudget.reservedBytesForTest` without widening production visibility.
- **Evidence boundary:** BUILD PASSED for production overlay compilation; TESTS NOT PASSED for this CI attempt because test compilation failed. No source defect is inferred from this result. No live server/runtime action.
- **Статус:** test correction NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0161 — Torn-tail reservation regression moved into the journal package
- **UTC timestamp:** 2026-12-03T15:50:03.932Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test-source correction after LOG-0160).
- **Тип:** TEST-FIX | PACKAGE-ACCESS-CORRECTION | POST-CHANGE-SOURCE-VERIFICATION | CI-PENDING.
- **Pre-change CI diagnosis:** LOG-0160.
- **Changed test paths:**
  - `Stage37WalRecoveryTest.java`: commit `3c20b37dd8a082e20841c969c535dea804aca1f8`; verified blob remains the original `e56164c6b3f0168780b15fc7f2f1605483addd96` after removal of the invalid cross-package reference.
  - `JournalDiskBudgetTest.java`: commit `8ce17eaa760743c4527abbd216129a07de81c11b`; verified blob `aa9a0cb63ea9a6b52bb26763b39898757a0f4b12`.
- **Correction:** removed the `JournalDiskBudget.reservedBytesForTest` call from `Stage37WalRecoveryTest`, which is in a different package. Added `tornTailEvidenceReservationIsReleasedAfterRecovery()` to `JournalDiskBudgetTest` in the same `.journal` package as the package-private budget class. The test creates a minimal WAL, appends a provably incomplete frame, recovers it, checks the exact evidence length, and asserts that the reservation is released after successful recovery. Production visibility was not widened.
- **Post-change source verification:** both test files re-fetched from the active branch. Confirmed no foreign-package budget reference remains, the new method is invoked from `JournalDiskBudgetTest.main()`, and the assertion accesses the budget from its owning package. Branch HEAD: `8ce17eaa760743c4527abbd216129a07de81c11b`.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; the corrected test awaits a fresh CI run. The prior CI run's test compile failure is not converted into a pass. No runtime server action.
- **Статус:** test visibility correction IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0162 — Regression compile exposed missing ByteBuffer import in torn-tail test
- **UTC timestamp:** 2026-12-03T15:52:13.403Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-correction CI diagnosis).
- **Тип:** CI-FAILURE-DIAGNOSIS | TEST-IMPORT-DEFECT | FIX-PLANNED.
- **Checked CI:** PNX Core overlay CI v2 run `47143262883`, job `144384258533`, source commit `8ce17eaa760743c4527abbd216129a07de81c11b`.
- **Observed result:** production patch application/compilation succeeded (`BUILD SUCCESSFUL`). Regression test compilation failed with one error at `JournalDiskBudgetTest.java:83`: `ByteBuffer` was referenced by the new torn-tail fixture but its import was not added. No production source compile error was reported; test suite did not execute.
- **Correction:** add `java.nio.ByteBuffer` import to `JournalDiskBudgetTest.java`, re-fetch the file to verify imports and test invocation, then await a fresh CI run.
- **Evidence boundary:** BUILD PASSED for production overlay compilation; TESTS NOT PASSED for this attempt due test-source compilation error. No runtime server action.
- **Статус:** import correction NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0163 — ByteBuffer import corrected in torn-tail disk-budget regression
- **UTC timestamp:** 2026-12-03T15:52:33.772Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test-source correction after LOG-0162).
- **Тип:** TEST-FIX | POST-CHANGE-SOURCE-VERIFICATION | CI-PENDING.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java`.
- **Commit:** `60c05634c1d693054aab1e3df2d00d017b080801`; verified blob `fae8ff0a2e23fd1d55b026628d1a3069b6d24070`.
- **Change:** added the missing `java.nio.ByteBuffer` import required by the torn-tail recovery fixture. No production source changed.
- **Post-change source verification:** re-fetched the test file from the active branch; confirmed the import, main-method invocation, and reservation-release assertion are present.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; fresh CI is pending. The prior CI test compilation failure is not counted as a pass. No runtime server action.
- **Статус:** test import correction IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0164 — Pre-change design audit: J quota formula needs an explicit committed-byte term
- **UTC timestamp:** 2026-12-03T15:55:37.425Z.
- **Стадия / мини-стадия:** 1 / 1.3 (storage admission implementation design; pre-change audit).
- **Тип:** POLICY-FORMULA-AUDIT | GLOBAL-FILESTORE-QUOTA | PRE-CHANGE.
- **Policy baseline:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`, Section 40.2 currently defines `J = min(20% × C, max(0, F − R − S))`, where `F` is current usable free space and J is described as the maximum total committed journal bytes.
- **Confirmed mathematical issue:** current usable free space `F` already excludes bytes occupied by committed journal files. Treating `F − R − S` directly as the maximum *total* committed journal size therefore does not produce a stable total quota: as journal bytes are committed, F decreases, while the left-hand committed total increases. The formula can become self-tightening and does not state how already committed bytes participate in admission.
- **Derived correction:** let `Jc` be the complete committed journal bytes already occupying this FileStore. Non-journal used bytes are `C − F − Jc`; therefore the total journal ceiling consistent with the physical reserve is `Jmax = min(0.20 × C, max(0, F + Jc − R − S))`. Admission must compare `Jc + activeCommittedReservations + requestedCommittedBytes` against Jmax. Transient/maintenance reservations need separate accounting so the S headroom is not counted as committed J bytes and not double-counted. The physical free-space check separately preserves R and the active maintenance reservation.
- **Inventory completeness constraint:** `Jc` must cover all journal-owned data on the FileStore across all worlds/dimensions, not merely the currently open WALs. Current `JournalCommittedDiskUsage` snapshots are keyed by opened WAL identities, so the global inventory/discovery boundary must be established before the quota can be certified. If the inventory is incomplete or ambiguous, the global quota must fail closed rather than claim enforcement.
- **Bounded correction plan:** append an implementation erratum to Section 40 of the Stage 1.2 policy document, preserving the original design context but making the total-vs-incremental quota semantics explicit; then implement separate committed/transient/maintenance admission categories and a complete per-FileStore inventory path. Do not silently implement the ambiguous original expression.
- **Verification boundary:** design derivation only; no source or policy document changed in this entry; no CI result claimed; no runtime action.
- **Статус:** formula ambiguity confirmed; erratum NOT STARTED; global J quota NOT IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0165 — Stage 1.2 policy erratum recorded for stable total J quota
- **UTC timestamp:** 2026-12-03T15:56:16.674Z.
- **Стадия / мини-стадия:** 1 / 1.3 (implementation clarification to the certified Stage 1.2 storage policy).
- **Pre-change design audit:** LOG-0164.
- **Changed policy artifact:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`; commit `5d0e655ed368a776b06cd69fa66f0852640173a0`; verified blob `19142f28c70f1dd8440d8eeae77994ecbfe9eff7`.
- **Change:** appended Section 40.7 with the mathematically stable total committed quota: `Jmax = min(20% × C, max(0, F + Jc − R − S))`, where Jc is the complete committed journal bytes already occupying the FileStore. The addendum separates committed J reservations from transient/maintenance S reservations, states the projected-committed admission inequality, and requires complete inventory across all worlds/dimensions, including worlds whose WAL is not open. Incomplete inventory must fail closed.
- **Post-change verification:** re-fetched the policy file from the active branch and confirmed Section 40.7, the corrected formula, and the complete-inventory requirement are present.
- **Scope/status:** this clarifies the Stage 1.2 design before Stage 1.3 implementation; it does not claim global quota enforcement. Stage 1.2 remains accepted for its inventory/design scope with this erratum; Stage 1.3 remains IN PROGRESS.
- **Verification boundary:** document change + source text verification only; no BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED claim.


### 2026-12-03 — LOG-0166 — PNX Core overlay build and 43 regression groups passed for WAL fail-closed changes
- **UTC timestamp:** 2026-12-03T15:57:07.617Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI verification of LOG-0154, LOG-0156, LOG-0158, LOG-0159 and LOG-0161/0163).
- **CI:** PNX Core overlay CI v2 run `47143785019`, job `144386110068`, tested source commit `60c05634c1d693054aab1e3df2d00d017b080801`; conclusion SUCCESS.
- **Build evidence:** log contains `BUILD SUCCESSFUL`; production overlay patch application/compilation succeeded with no compile errors.
- **Regression evidence:** 43 platform-neutral test groups reported PASS. Relevant new/affected groups include `JournalDiskBudgetTest: PASS` (including torn-tail evidence reservation release), `JournalFileSystemTest: PASS`, `Stage37WalRecoveryTest: PASS (36 assertions)`, `JournalShardedIndexTest: PASS`, `JournalCommittedDiskUsageTest: PASS`, and the existing checkpoint, spool, compactor, maintenance-gate, close-failure and recovery suites. The full log was inspected; no failing test group or compilation error was found.
- **Scope limitation:** this is PNX Core overlay build + platform-neutral regression evidence for the source set at commit `60c05634...`. It is not the full Core + Terra + PNX-Terra integration build, not a server launch, and not a generator runtime result. It does not close Stage 1.3 because global J quota and weighted heap admission gaps remain open (LOG-0157/0164/0165).
- **Статус:** BUILD PASSED + TESTS PASSED for this PNX Core overlay CI scope; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0167 — Full integration CI exposed missing Stage 1.3 patch-overlay propagation
- **UTC timestamp:** 2026-12-03T15:59:07.558Z.
- **Стадия / мини-стадия:** 1 / 1.3 (integration-source propagation diagnosis).
- **Тип:** INTEGRATION-CI-FAILURE | PATCH-OVERLAY-GAP | FIX-PLANNED.
- **Checked CI:** Standalone Core + Terra integration build run `47142615458`, job `144383256735`, source branch commit `341e2f2c72a24d6cff64909e86c201865281afe0`.
- **Observed result:** all checkouts, provenance validation, ConfigPack migration/bounds generation, and Stage 1–48 patch application succeeded. Java compilation then failed because the integration build's generated adapter source tree did not contain the new `JournalFileSystem` class. Compiler errors report `cannot find symbol: JournalFileSystem` at call sites in `JournalShardedIndex.java`, `JournalCommittedDiskUsage.java`, and `PlacementJournal.java`. The PNX Core overlay CI had passed because it compiles the candidate source overlay directly; the full integration pipeline compiles the adapter from the patch series and therefore exposed that the new helper and related source diffs had not been propagated into the patch series.
- **Root cause:** source overlay files and integration patch inputs are two distinct representations. The Stage 1.3 edits were committed to `source/`, but the Stage 1–48 integration script/patch set was not updated to carry those edits into the adapter checkout.
- **Correction plan:** inspect `apply-stages1-48.sh` and `37-42-wal-hardening.patch`; add a dedicated Stage 1.3 WAL fail-closed patch containing the helper and all affected source diffs; wire it into the ordered patch application after the existing WAL hardening patch; validate patch application against the exact adapter baseline before rerunning the full integration build. Keep the candidate source overlay and patch-applied adapter source semantically identical.
- **Evidence boundary:** full integration BUILD FAILED due patch-overlay omission; this does not invalidate the PNX Core overlay BUILD PASSED + 43 TESTS PASSED recorded in LOG-0166. No server launch/runtime action.
- **Статус:** patch propagation correction NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0168 — Root cause narrowed to the Stage 1–48 source-overlay allowlist
- **UTC timestamp:** 2026-12-03T15:59:27.228Z.
- **Стадия / мини-стадия:** 1 / 1.3 (integration source propagation; pre-change correction audit).
- **Тип:** ROOT-CAUSE-REFINEMENT | DEPLOYMENT-SCRIPT-OVERLAY | PRE-CHANGE.
- **Follow-up to:** LOG-0167.
- **Verified source:** `PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh`, blob `d6725a3737debf2685c4a4a92b5bb0570bcd6d9c`.
- **Corrected root cause:** the integration workflow does not rely solely on `37-42-wal-hardening.patch` for the journal package. `apply-stages1-48.sh` directly installs the canonical `source/.../journal/*.java` files into the pinned adapter. Its `journal_class` allowlist includes `JournalDiskBudget`, `JournalMaintenanceGate`, `JournalCommittedDiskUsage`, `JournalShardGate`, `JournalEventSpool`, `JournalShardedIndex`, and `JournalEventExternalCompactor`, but omits the newly added `JournalFileSystem.java`; the corresponding `cmp` verification list omits it as well. This exactly explains the unresolved symbol errors. No new patch file is required for this source addition.
- **Bounded correction:** add `JournalFileSystem.java` to the canonical install loop and add a matching `cmp` check. Keep `37-42-wal-hardening.patch` unchanged. Then rerun the integration workflow to verify the generated adapter source tree receives the helper and all affected classes compile.
- **Verification boundary:** script audit only; no file changed in this entry; no CI result claimed; no runtime action.
- **Статус:** exact source-overlay omission identified; script correction NOT STARTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0169 — Stage 1–48 adapter overlay now installs and compares JournalFileSystem
- **UTC timestamp:** 2026-12-03T15:59:52.507Z.
- **Стадия / мини-стадия:** 1 / 1.3 (integration source-overlay correction + source verification).
- **Pre-change root-cause audit:** LOG-0167 and LOG-0168.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh`; commit `cff8e0fbbf5e27e78a1c0c9296d30a7d3347f889`; verified blob `56cc3a63bfdff5fc5d22f5b1b1cc5be73045564e`.
- **Change:** added `JournalFileSystem.java` to the canonical journal source install allowlist and added an explicit `cmp` check against the adapter checkout. The historical `37-42-wal-hardening.patch` was not modified.
- **Post-change verification:** re-fetched the script from the active branch; confirmed the install loop includes `JournalFileSystem.java` and the matching adapter `cmp` is present. No other allowlist entries were removed or reordered.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; the integration workflow rerun is pending. No full integration BUILD PASSED claim yet; no live server/runtime action.
- **Статус:** patch/source propagation correction IMPLEMENTED + SOURCE-VERIFIED; integration CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0170 — Full Core + Terra + PNX-Terra integration build passed after JournalFileSystem overlay fix
- **UTC timestamp:** 2026-12-03T16:55:57.378Z.
- **Стадия / мини-стадия:** 1 / 1.3 (integration CI verification for LOG-0169).
- **CI:** Standalone Core + Terra integration build run `47145237842`, job `144393691666`, branch commit `cff8e0fbbf5e27e78a1c0c9296d30a7d3347f889`; conclusion SUCCESS.
- **Integration steps:** all 26 job steps succeeded, including clean provenance checks, pinned Core/Terra/adapter checkout, R4 ConfigPack migration + bounds generation, Stage 1–48 application, compilation of Terra + standalone Core + PNX-Terra, executable JAR collection, packaged bounds catalog validation, deployment layout/world-config validation, and artifact upload.
- **Build evidence:** log contains `BUILD SUCCESSFUL`; no compiler error or Gradle failure was found.
- **Artifact:** `pnx-terra-standalone-integration`, artifact ID `15748051304`, size `112,628,313` bytes, uploaded successfully; archive SHA-256 `c039914d46b6fe2b65944ec844f5e11f2c0ac49e670676297f8b90afd8619030`.
- **Parallel Core overlay CI:** run `47145237895`, job `144391367476`, conclusion SUCCESS; `BUILD SUCCESSFUL`; all 43 platform-neutral regression groups passed. Relevant suites include `JournalDiskBudgetTest`, `JournalFileSystemTest`, `Stage37WalRecoveryTest (36 assertions)`, `JournalCommittedDiskUsageTest`, shard-index startup/publication cleanup, compactor disk admission/cleanup, PlacementJournal recovery/retention/close-failure, and Stage 15–51 platform-neutral guards.
- **Result of LOG-0169:** the corrected Stage 1–48 overlay copied `JournalFileSystem.java` into the adapter build; the full integration compilation now succeeds. The previous missing-symbol failure is resolved for this CI source commit.
- **Scope boundary:** this proves the integration source/build pipeline and the platform-neutral regression suite only. It does not prove Terra pack discovery, generator attachment, world generation, or server runtime. No server launch or runtime test was performed.
- **Remaining Stage 1.3 gaps:** complete global per-FileStore committed-journal inventory/admission and weighted process-wide heap admission remain open; see LOG-0157, LOG-0164 and LOG-0165. Stage 1.3 remains IN PROGRESS.
- **Статус:** INTEGRATION BUILD PASSED; 43 CORE REGRESSION GROUPS PASSED; RUNTIME NOT TESTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0171 — Deep source audit: global J quota and weighted heap admission are still absent
- **UTC timestamp:** 2026-12-03T16:58:07.169Z.
- **Стадия / мини-стадия:** 1 / 1.3 (resource-admission implementation; pre-change audit).
- **Тип:** SOURCE-AUDIT | GLOBAL-FILESTORE-QUOTA | PROCESS-HEAP-ADMISSION | PRE-CHANGE.
- **Branch/HEAD checked:** `pnx-terra-standalone-integration`, HEAD `d849f27cf1b7adf9908dd8bcda7f9c5703a1f069` (includes LOG-0170).
- **Audited source blobs:** `JournalDiskBudget.java` `1e7d84e9bbe8ce4ae51d43f22a6dd56105c7fc61`; `JournalCommittedDiskUsage.java` `4a38039650003a03858794d3d2baaf343caa0213`; `JournalFileSystem.java` `23be031941b5e50f50fa909169c9a5ef2fbb8138`; `JournalMaintenanceGate.java` `bd41c40059361eb2c791fcb7f03682157d1b1b48`; `JournalShardGate.java` `a674de476492a7e094a7bfcf8a4aa52d3778d288`; `JournalShardedIndex.java` `c7151b088172a0dc68c896a47b6f236cfdebdd69`; `PlacementJournal.java` `6ddbadeebd4274c2f0d68e32fef19a92161ef076`; `JournalEventSpool.java` `d1bf02b83aede643e158a752d2e9806d239a9ae7`; `JournalEventExternalCompactor.java` `02515c665dbd46c20ebd49e7d4b745fad8dbffc4`; `JournalCheckpoint.java` `23bd52ad6ce3bc28630ec0bb50fbf16359a0c101`; `PnxGenerationJournalRuntime.java` `15070c978e087cfbd54812c9fce787f1cf1c6daf`; `TerraGenerator.java` `cd1fa9ae2ddf34a797c68d8a86c21553868739a0`.
- **Finding A — no enforced global J ceiling:** `JournalDiskBudget.reserve` only reserves transient bytes against current usable space minus R and process-local active transient reservations. It does not read committed usage or enforce J. `JournalCommittedDiskUsage.reconcile` inventories only the single WAL/checkpoint/marker/scratch/index set passed by one `PlacementJournal`; `processWideBytes()` merely sums the latest snapshots for WALs opened in this JVM, and `bytesByStore` is not aggregated into an admission decision. Reconciliation is called at the end of one journal's successful construction, not on each committed publication/admission. Consequently unopened worlds/dimensions and crash-left journal identities not represented by an opened WAL are absent from the process snapshot.
- **Finding B — global root boundary is inferable but not yet enforced:** `TerraGenerator.getJournalRuntime` defaults all worlds/dimensions to `plugins/PNX-Terra/journal` and creates one hashed WAL per world/seed/dimension within that directory. The option `cross-chunk-journal-dir` can override this. A safe process-wide inventory can therefore be implemented by requiring one canonical dedicated journal root per JVM, rejecting a second distinct root, and reconciling every regular file beneath that root by actual FileStore key. This captures unopened WAL identities and all sibling checkpoint/torn-tail/scratch/index artifacts. The root must be dedicated to journal data; symlinks, special files, inaccessible entries, arithmetic overflow or ambiguous FileStore identity must fail closed.
- **Finding C — maintenance serialization exists, but it is not the full admission policy:** `JournalMaintenanceGate` already supplies one fair process-wide maintenance permit and reserves 1.5 GiB using the transient-only disk reservation path. `JournalShardGate` serializes shard materialization process-wide. Neither implements a weighted heap budget or target-JVM/cgroup calibration.
- **Finding D — current per-operation disk reservations are not classified:** WAL append and torn-tail evidence, index replacement, history spool, compactor runs/merge outputs, and checkpoint publication use the same transient reservation API or rely on the maintenance envelope. The implementation needs separate committed-J admission and transient/maintenance physical reservations; otherwise the J cap and S headroom cannot be enforced independently. WAL append and torn-tail evidence are committed growth; index publication needs projected net committed growth plus temporary physical headroom; spool/compactor artifacts are transient maintenance allocations; checkpoint publication needs bounded committed growth and temporary overlap admission.
- **Finding E — heap limits remain encoded-byte/count bounds, not weighted process admission:** the source still allows up to a 64-MiB WAL frame and 64-MiB event payload; a frame may coexist with decoded object graphs and re-encoding copies. Shard materialization has 80-MiB per-shard/320-MiB per-root file caps but decoded TreeMap/value copies are not weighted. The one-at-a-time shard gate and maintenance gate serialize selected heavy paths, but no process-wide byte-weighted reservation is acquired before allocations. The exact Xmx/cgroup limit and PNX/Terra baseline are not yet known at runtime; do not invent a numeric heap budget.
- **Implementation sequence for the next mini-pass:** (1) introduce a canonical dedicated journal-root registry and whole-root FileStore inventory; (2) implement stable Jmax admission from Section 40.7 plus active committed reservations and physical R/S accounting; (3) classify WAL/evidence/index/checkpoint committed writes separately from spool/compactor transient writes; (4) add deterministic tests for unopened sibling WALs, multi-world aggregate quota, same-FileStore path aliases, different-root rejection, overflow, unknown inventory fail-closed, and concurrent reservations; (5) add weighted process heap admission with measured runtime budget discovery and conservative operation weights, keeping calibration-dependent limits explicit and fail-closed when unknown; (6) propagate every new source/test file through `apply-stages1-48.sh` and verify the adapter overlay.
- **Verification boundary:** source inspection only. No files changed in this entry; no CI/build/test/runtime result claimed. No server launch.
- **Статус:** global J enforcement NOT IMPLEMENTED; weighted process heap admission NOT IMPLEMENTED; deep audit complete; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0172 — Global FileStore J admission and complete journal-root inventory implemented
- **UTC timestamp:** 2026-12-03T17:10:12.891Z.
- **Стадия / мини-стадия:** 1 / 1.3 (global disk admission implementation; source verification before CI).
- **Pre-change audit:** LOG-0171. **Policy:** Section 40.7 in `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`.
- **Branch/HEAD checked:** `pnx-terra-standalone-integration`, HEAD `4463708f90b1dffcc03530502c7e0ccde343871d`.
- **Production source changes:**
  - `JournalCommittedDiskUsage.java`, blob `90ac85e89106d0cb8f8acb9f6e96bc10703294fe`: replaced per-open-WAL snapshots with a single canonical dedicated journal-root inventory; rejects a second distinct root; walks the whole root and aggregates bytes by actual FileStore key, including unopened-world WALs and crash residue; refuses symlinks, special files, inaccessible entries and arithmetic overflow; tracks active scratch roots separately so live spool/compactor scratch is accounted by S rather than J while abandoned scratch remains in J; supports exact durable size deltas and invalidates stale snapshots after uncertain updates.
  - `JournalDiskBudget.java`, blob `b0277e8edbc8f22ab2f0346062f64336fddba89a`: added committed-J, transient and maintenance reservation classes; enforces `Jmax = min(20% × C, max(0, F + Jc − R − S))` using the cached complete root inventory and active committed reservations; ordinary transient writes preserve unallocated S headroom; all reservation classes share the same per-FileStore physical reserve and fail closed on overflow/unknown capacity.
  - `JournalMaintenanceGate.java`, blob `07a24f9b222a40038e113392598affdb1ef776a8`: routes the process-wide 1.5-GiB permit through the maintenance reservation class.
  - `JournalShardedIndex.java`, blob `4675f18d2e8254f575debddd2629ba852871a7a0`: reserves projected net committed shard growth separately from the full temporary replacement overlap; updates/reconciles the global inventory after durable publication and retains admission on uncertain cleanup.
  - `PlacementJournal.java`, blob `b771cfd950709e6ef6e44b507e869afd6de4e996`: registers/reconciles the shared root before recovery writes; registers active per-world scratch; classifies WAL append, checkpoint and marker publication as committed growth; classifies torn-tail copy as transient overlap while checking current J and reconciling the net-zero transfer after truncation; applies durable usage deltas and full reconciliation on rollback/uncertain state.
- **Test changes:**
  - `JournalDiskBudgetTest.java`, blob `ad57d24f88ecfd0b00683711cd2bb0d0833c34a5`: added stable-total-J formula invariance, 20% cap/zero-cap/overflow, unopened sibling WAL aggregation, active committed reservation denial at the exact ceiling, and S-headroom preservation tests.
  - `JournalCommittedDiskUsageTest.java`, blob `441b77b0ca600b1f981247d836e5c5c1dc0bb51c`: added whole-root/unopened-world accounting, single-root enforcement, active-vs-abandoned scratch classification, and root-symlink rejection coverage; adjusted root snapshot expectations.
  - Updated standalone shard-index, startup-safety, compaction, shard-preflight and owned-directory test fixtures to explicitly initialize/reset the process-wide root between isolated scenarios.
- **Overlay propagation:** no new production class was introduced. The existing `apply-stages1-48.sh` install + `cmp` lists already include `JournalCommittedDiskUsage.java`, `JournalDiskBudget.java`, `JournalMaintenanceGate.java`, `JournalShardedIndex.java` and `PlacementJournal.java`; this was re-fetched and checked after the edits.
- **Performance design:** full-root filesystem traversal occurs at journal startup/recovery, close/compaction, and failure reconciliation. Normal committed writes update the in-memory per-FileStore snapshot by the exact durable byte delta, avoiding a full-root scan on every WAL append. Any uncertain reconciliation/delta invalidates the snapshot and denies further committed admission until a successful full reconciliation.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED by re-fetching all changed production/test files and checking the formula, root traversal, active scratch separation, durable delta call sites and adapter overlay propagation. CI compilation/regression execution is pending. No runtime server action.
- **Remaining Stage 1.3 gap:** weighted process-wide heap admission and exact-JDK/cgroup budget discovery/calibration remain NOT IMPLEMENTED. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0173 — Process-wide weighted heap admission implemented with JVM/cgroup discovery
- **UTC timestamp:** 2026-12-03T17:16:57.636Z.
- **Стадия / мини-стадия:** 1 / 1.3 (heap admission implementation; source verification before CI).
- **Policy basis:** Section 40.3 of `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`: use effective JVM max heap + container memory limit, configurable non-journal floor, weighted process-wide reservations, and at most one large maintenance/recovery operation and one heavy shard materialization until target-JDK calibration.
- **Branch:** `pnx-terra-standalone-integration`.
- **New production source:** `JournalHeapBudget.java`, blob `bc23a14ce84d5ebed935f22b059c614948d66cf7`. It reads `Runtime.maxMemory()` and current heap use; reads cgroup v2 `memory.max/memory.current` or v1 `memory.limit_in_bytes/memory.usage_in_bytes`; if the container memory interface is unavailable/partial or malformed, admission fails closed. It retains a configurable non-journal free-memory floor via `-Dpnxterra.journal.heap.nonJournalFloorBytes`; default is `max(256 MiB, maxHeap/3)`. It tracks weighted reservations under one process-wide monitor, rejects arithmetic overflow/exhaustion, and releases idempotently.
- **Integrated gates/call sites:**
  - `JournalMaintenanceGate.java`, blob `df648d0ce1ba945881c1069dfc3a55bc439b489e`: production maintenance/recovery gate reserves 1,060 MiB heap plus the existing 1.5 GiB disk S envelope; synchronization-only test gate remains resource-neutral.
  - `JournalShardGate.java`, blob `c461556101c51d2474b182ba09821318f03432b3`: outermost process-wide shard materialization/publication acquires 320 MiB weighted heap reservation; reentrant nested calls do not double-reserve.
  - `JournalEventSpool.java`, blob `948aa4992f46f68479938eb99a42d2dcaefab3e6`: counts event encoded length with a bounded counting stream, uses a 2 MiB estimate guard, then reserves 3× encoded bytes + 64 KiB before creating the serialized byte array and writing the spool record.
  - `PlacementJournal.java`, blob `694a1a31a1bf57eefdd67a4700488dfa127dc60b`: reserves 3× the 64 MiB maximum placement frame + 64 KiB before placement serialization and holds it through preflight and WAL append.
  - New test `JournalHeapBudgetTest.java`, blob `d21a5f8924a76dc82504d4c5eda43b80a2bd1e54`: weight arithmetic/overflow, process-wide reservation/release/idempotency and configured-floor fail-closed checks.
- **Overlay propagation:** `apply-stages1-48.sh`, blob `b9c3ca147a757eb73fd21440431e67984db1509c`, now installs and compares `JournalHeapBudget.java` alongside the existing journal classes. `run-core-tests.sh` discovers `*Test.java` automatically, so the new test is included without a hard-coded class list.
- **Calibration boundary:** the weights above are explicit source-derived admission envelopes, not measured object-layout values. The 1,060 MiB maintenance envelope is based on the source-derived compactor phase peak; 320 MiB is the existing complete shard-root cap used as a materialization envelope; placement/spool weights include bounded serialization expansion and output copies. Exact object/array expansion, direct-memory/native baseline, and safe concurrency on the target Java 21/Pterodactyl cgroup remain uncalibrated and must be measured at Stage 10. Do not claim a safe world-count or runtime acceptance from these defaults.
- **Post-change source verification:** re-fetched all new/modified production files, heap test and overlay script; confirmed cgroup discovery/fail-closed behavior, weighted reservations at maintenance/shard/placement/spool boundaries, test inclusion and adapter copy+cmp. CI is running; BUILD/TESTS status is pending.
- **Статус:** heap admission IMPLEMENTED + SOURCE-VERIFIED; CI pending; target-JDK calibration pending Stage 10; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0174 — Stage 1.2 policy updated with provisional heap weights and Stage 10 calibration boundary
- **UTC timestamp:** 2026-12-03T17:17:30.197Z.
- **Стадия / мини-стадия:** 1 / 1.3 (policy synchronization after LOG-0173).
- **Changed policy artifact:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`; commit `8f50dde5dcf36e31eacca45a53b0aa4590c3987b`; verified blob `95b2ca6fc4d0b36402a5fdb56761abcdd55bcb61`.
- **Change:** appended Section 40.8 documenting the cgroup v1/v2 discovery/fail-closed behavior, configurable non-journal floor property and provisional default, 1,060-MiB maintenance/recovery weight, 320-MiB shard weight, placement encoding weight (3×64 MiB + 64 KiB), and spool event weight (3×exact counted length + 64 KiB). It explicitly marks these as source-derived provisional envelopes, not measured object-layout values, and preserves Java 21/Pterodactyl/native/direct-memory/GC calibration and safe-world-count as Stage 10 acceptance evidence.
- **Post-change verification:** policy file re-fetched; Section 40.8, the runtime discovery rules, all four weights and the no-calibration/non-claim boundary are present.
- **Статус:** policy synchronized and SOURCE-VERIFIED; no BUILD/TEST/RUNTIME claim added; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0175 — Heap-admission regression compile found missing OutputStream import
- **UTC timestamp:** 2026-12-03T17:18:38.485Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change CI diagnosis for LOG-0172/0173).
- **CI:** PNX Core overlay CI v2 run `47160440342`, job `144446087580`, source commit `6dfef4a016e3054204110d5de9b5f656b0219478`; conclusion FAILURE.
- **Production overlay compile:** step `Apply rebased patches and compile` succeeded.
- **Regression compile failure:** step `Run platform-neutral regression suites` failed at `JournalEventSpool.java:104`: `CountingOutputStream extends OutputStream` but `java.io.OutputStream` was not imported. The dependent type-conversion and `@Override` diagnostics are consequences of this single missing import. No test group executed.
- **Correction:** add `import java.io.OutputStream;` to `JournalEventSpool.java`, re-fetch/verify the import, then rerun overlay CI. No production behavior change is intended.
- **Evidence boundary:** overlay production compilation passed; test compilation failed; TESTS NOT PASSED. No runtime server action.
- **Статус:** import correction NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0176 — Missing OutputStream import added to event spool counting stream
- **UTC timestamp:** 2026-12-03T17:19:16.086Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test compile correction after LOG-0175).
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalEventSpool.java`.
- **Commit:** `1693745ca2061ea80193b03223943ac96cb32df8`; verified blob `9c1dff0a659f8b01d004aa39485bb31e6ca817c9`.
- **Change:** added the missing `java.io.OutputStream` import required by the new `CountingOutputStream` used for pre-allocation event-size measurement. No behavioral change beyond resolving the type.
- **Post-change source verification:** re-fetched the file and confirmed the import is present.
- **CI rerun:** PNX Core overlay CI v2 run `47160937654` is IN PROGRESS; full integration run `47160937577` is PENDING; standalone overlay compile run `47160937369` is PENDING. No pass claimed yet.
- **Статус:** import correction IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0177 — Cross-chunk finalizer switched from target-sized placement materialization to streaming digest
- **UTC timestamp:** 2026-12-03T17:22:48.478Z.
- **Стадия / мини-стадия:** 1 / 1.3 (production hot-path heap audit and correction).
- **Audit finding:** the production `PnxCrossChunkFinalizer.applyTarget` path called `placementsFor(target)`, materializing every target placement into a list, then `PlacementDigest.compute` built additional per-target filtered lists and one full digest-input byte array. This contradicted Section 40.3's explicit prohibition on large `placementsFor()` materializations on production hot paths.
- **Changed source:**
  - `PlacementDigest.java`, blob `b557d1ddd38c6e9736bb4223fd85f113f681d7f4`: added `computeStreaming`, which accepts already stable-id-sorted records and writes the canonical version-3 digest directly through `DigestOutputStream` into SHA-256. It preserves canonical field order/sorting and validates uniqueness/order, target membership and expected record count; no target-sized byte array is built.
  - `PlacementJournal.java`, blob `7126872f4eaf2eed318ab52c9e5cee6ca2e927a8`: added `placementDigestFor(target)`. It reserves a weighted heap envelope before loading the target index, streams sorted IDs from the disk-backed index, loads/validates one placement at a time, verifies count and trailing bytes, and feeds the streaming digest. The old list API remains for compatibility/tests, not the finalizer hot path.
  - `PnxCrossChunkFinalizer.java`, blob `a9f8074815fd38437b027b235ad04c4a6962b7d5`: replaced `PlacementDigest.compute(journal.placementsFor(target), target)` with `journal.placementDigestFor(target)`; IO failure is returned as a failed future. The production finalizer no longer calls `placementsFor(target)`.
- **Regression test:** added `PlacementDigestStreamingTest.java`, blob `ffb9565fb4be8d718108003eeb27631b9262cb9b`, comparing streaming digest with the canonical list digest for multiple placements appended in non-sorted order and for an empty target.
- **Post-change source verification:** re-fetched all four changed files; confirmed streaming digest, weighted reservation, finalizer use, absence of the materializing call in finalizer, and equivalence/empty-target assertions in the new test.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; CI pending. This removes one confirmed production materialization, but does not certify target-JDK heap weights. No runtime server action.
- **Статус:** production target-digest hot path is streaming; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0178 — Adapter source confirms one shared journal root for world/dimension WALs
- **UTC timestamp:** 2026-12-03T17:24:15.571Z.
- **Стадия / мини-стадия:** 1 / 1.3 (cross-world inventory scope audit).
- **Verified source:** `TerraGenerator.java`, blob `cd1fa9ae2ddf34a797c68d8a86c21553868739a0`; `PnxGenerationJournalRuntime.java`, blob `15070c978e087cfbd54812c9fce787f1cf1c6daf`.
- **Finding:** TerraGenerator resolves `cross-chunk-journal-dir` from options with the common default `plugins/PNX-Terra/journal` and passes that directory to `PnxGenerationJournalRuntime.open`. The runtime derives a distinct WAL filename from the world name, seed and dimension ID, but places every WAL beneath the supplied common directory. Therefore the new canonical-root inventory sees unopened world/dimension WALs as long as all generator instances use the same configured directory. The source also refuses one TerraGenerator instance being reused for a different world key.
- **Fail-closed enforcement:** `JournalCommittedDiskUsage.registerRoot` canonicalizes the first root and rejects a second distinct root. If generator options accidentally diverge across worlds/dimensions, committed admission fails closed instead of silently omitting those journals.
- **Verification boundary:** source-path audit only; configuration values on the live server and runtime multi-world behavior are not tested before Stage 10. No runtime claim.
- **Статус:** shared-root source wiring SOURCE-VERIFIED; runtime configuration remains Stage 10 acceptance; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0179 — CI regression execution exposed runner without visible cgroup memory files
- **UTC timestamp:** 2026-12-03T17:24:50.424Z.
- **Стадия / мини-стадия:** 1 / 1.3 (heap admission CI environment diagnosis).
- **CI:** PNX Core overlay CI v2 run `47161618748`, job `144450364286`, source commit `da507d0a1bc2eb89a9c9cfa841945db6bc5585f4`; conclusion FAILURE.
- **Observed:** production overlay compile succeeded. Regression runner began and `Stage15AdapterGuardContractTest: PASS`, then a PlacementJournal test failed before journal construction completed because `JournalHeapBudget.cgroupAvailableBytes` found neither cgroup v2 nor v1 memory limit/current files in the GitHub-hosted test process and correctly raised `Container cgroup memory limit/current interface is unavailable`.
- **Interpretation:** this is a test-host capability mismatch, not evidence that the production Pterodactyl container has or lacks cgroup files. Production behavior must remain fail-closed when cgroup discovery is unavailable.
- **Correction plan:** introduce an explicitly test-only opt-in `pnxterra.journal.heap.testOnlyAllowHeapOnly=true`, honored only by the heap budget's no-cgroup branch, and set it solely in `validation/run-core-tests.sh`. Production default remains false; no deployment config or runtime fallback will set it. Add a ledger note that CI heap tests then validate JVM-heap weighting, while cgroup discovery remains source-verified and Stage 10 runtime acceptance must verify actual cgroup readings.
- **Evidence boundary:** overlay production compile passed; regression execution did not pass; no test suite result claimed; no runtime server action.
- **Статус:** test-only environment override NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0180 — CI-only heap fallback isolated from production cgroup fail-closed behavior
- **UTC timestamp:** 2026-12-03T17:25:22.395Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test environment correction after LOG-0179).
- **Changed source:** `JournalHeapBudget.java`; commit `62c8228beb9997e8168c2426954756415473159d`; verified blob `9de634500445f6495d335d394989c49d8cd8d09e`.
- **Change:** added the explicit opt-in property `pnxterra.journal.heap.testOnlyAllowHeapOnly` to the no-cgroup branch. It permits heap-only calculation only when explicitly set; otherwise missing/partial cgroup v1/v2 data still throws and blocks admission.
- **Test harness:** `validation/run-core-tests.sh`; commit `63955510597f5f17934dfaf341f1666f9dff1052`; verified blob `0a7b11a50d04637b962a625ba1ac6a59da2899ec`. Each platform-neutral test JVM now sets the test-only property. No deployment script, server config, adapter runtime or production launch command sets it.
- **Post-change source verification:** re-fetched both files; confirmed production default remains fail-closed and only the test runner sets the override.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; fresh CI is pending. CI heap tests will validate JVM-heap weighting with this explicit override; cgroup parsing itself remains source-verified only and must be confirmed against the real Pterodactyl cgroup at Stage 10.
- **Статус:** test environment correction IMPLEMENTED + SOURCE-VERIFIED; CI pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0181 — Applied-chunk acknowledgement path also removed target-sized placement materialization
- **UTC timestamp:** 2026-12-03T17:27:01.784Z.
- **Стадия / мини-стадия:** 1 / 1.3 (follow-up production hot-path audit after LOG-0177).
- **Additional audit finding:** after replacing the finalizer digest call, `PlacementJournal.appendChunkApplied` still computed the pre-acknowledgement digest via `PlacementDigest.compute(placementsForUnsafe(target), target)`, which materialized the same full target placement list. This is also a production path and would have left the heap issue unresolved.
- **Changed source:** `PlacementJournal.java`; commit `0332a7086b82cf8a5f3e7a2c49a58d3f2b3a4157`; verified blob `6045b6c334a97f64c60ab83bfce6b58a48d42d1e`.
- **Correction:** extracted the bounded `placementDigestForUnsafe` implementation and routed both the public streaming digest and `appendChunkApplied` validation through it. The materializing `placementsForUnsafe` is now reached only by the compatibility list API; the finalizer and durable acknowledgement path both use streaming SHA-256 with a weighted heap lease.
- **Regression test:** `PlacementDigestStreamingTest.java`; commit `7897bf66600886fc3dd043e31a50b4a4236100ae`; verified blob `358a8e32b9eb809adaf69de0215eae7a3c997385`. It now also calls `appendChunkApplied` with the streaming digest and verifies the durable acknowledgement.
- **Post-change source verification:** confirmed no `PlacementDigest.compute(placementsForUnsafe(target), target)` remains and the applied-chunk path calls `placementDigestForUnsafe(target)`.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; CI pending. No runtime server action.
- **Статус:** both production target digest call sites use streaming; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0182 — Streaming PlacementDigest source added to adapter overlay install/compare list
- **UTC timestamp:** 2026-12-03T17:28:18.517Z.
- **Стадия / мини-стадия:** 1 / 1.3 (integration source propagation audit after LOG-0177/0181).
- **Pre-change finding:** `PlacementJournal.java` and `PnxCrossChunkFinalizer.java` are explicitly copied from the candidate source tree by `apply-stages1-48.sh`, but the newly modified `PlacementDigest.java` was not in the journal source install allowlist or `cmp` list. The integration adapter could therefore retain the old list-only digest class and fail compilation at `computeStreaming` call sites.
- **Changed script:** `PNX-Terra-stages1-36-unified-candidate/apply-stages1-48.sh`; commit `2eb68dcb762806e3566f996be7b299cca9fcb5ef`; verified blob `95ea310b990da41cce168ab661aa98ad4d9fe318`.
- **Correction:** added `PlacementDigest.java` to the canonical journal source install loop and added a matching `cmp` against the adapter checkout. This makes the streaming digest implementation and its caller a matched source pair in the integration build.
- **Post-change verification:** re-fetched the script; confirmed the allowlist includes `PlacementDigest.java` and the corresponding `cmp` is present. Existing PlacementJournal and finalizer copy/compare entries remain.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; integration CI rerun pending. No runtime server action.
- **Статус:** adapter source propagation correction IMPLEMENTED + SOURCE-VERIFIED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0183 — Stage17 scheduler test adapted to the single process-wide journal-root invariant
- **UTC timestamp:** 2026-12-03T17:29:25.557Z.
- **Стадия / мини-стадия:** 1 / 1.3 (regression fixture correction after LOG-0180).
- **CI diagnosis:** PNX Core overlay CI v2 run `47162139917`, job `144452265205`, source commit `63955510597f5f17934dfaf341f1666f9dff1052`. Overlay compile passed and regression execution reached `Stage17DependencySchedulerTest`; the test then opened a second unrelated temporary journal directory in the same JVM. The new production root guard correctly rejected it: `All worlds/dimensions must use one process-wide journal root`.
- **Changed test:** `Stage17DependencySchedulerTest.java`; first fixture commit `1ba97028a1055da60451aa01a83838ffa3daf7c5`, final commit `cea9dcf6e14d9822de67d598527c02f747830767`, verified blob `a479247eb57494be37860613ecb695d1468bd53a`.
- **Correction:** all ten WAL fixtures now use distinct filenames beneath one temporary root directory; the recovery reopen uses the same WAL path. The test now models the actual process-wide all-world/dimension root contract rather than creating multiple independent roots in one process.
- **Post-change source verification:** re-fetched test; confirmed exactly one `createTempDirectory` and all ten WAL paths resolve beneath `journalRoot`.
- **Evidence boundary:** test fixture correction IMPLEMENTED + SOURCE-VERIFIED; fresh CI pending. Production single-root rejection is retained. No runtime server action.
- **Статус:** test fixture corrected; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0184 — Stage20 stress retry fixture moved under the shared journal root
- **UTC timestamp:** 2026-12-03T17:30:44.416Z.
- **Стадия / мини-стадия:** 1 / 1.3 (single-root regression fixture audit).
- **Changed test:** `Stage20StressTest.java`; commit `8410387f37fd6b4cfd03abacf548f712621cdd69`; verified blob `0dfef2b90c97aedb2d8872affe03a21a31b917fe`.
- **Finding:** the Stage20 stress test opened its primary journal beneath one temporary directory and then opened a retry journal beneath a second directory in the same JVM. This violated the newly enforced production invariant that all world/dimension journals share one canonical root.
- **Correction:** the retry WAL now uses `dir.resolve("retry.wal")`, sharing the original test root. No production code was relaxed.
- **Post-change audit:** Stage16, Stage18, Stage19, Stage22, Stage27 and Stage37 test sources were also checked; their multiple WAL files already reside under one temporary root. Journal-package tests that intentionally create independent roots call `JournalCommittedDiskUsage.resetForTest()` between scenarios.
- **Verification boundary:** test source change + path audit only; fresh CI pending; no runtime server action.
- **Статус:** Stage20 fixture correction SOURCE-VERIFIED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0185 — Standalone overlay CI blocked by external Maven artifact resolution
- **UTC timestamp:** 2026-12-03T17:31:17.037Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI infrastructure diagnosis; no source conclusion).
- **CI:** PNX Core overlay CI v2 run `47162941159`, job `144455163130`, source commit `cea9dcf6e14d9822de67d598527c02f747830767`; conclusion FAILURE.
- **Observed:** failure occurred during Gradle root-project configuration before patch compilation or Java compilation. Gradle could not resolve buildscript dependencies from configured repositories, including `log4j-core:2.23.1`, `jdom2:2.0.6.1`, ASM 9.7, `commons-io:2.16.1`, Ant 1.10.14, Plexus utilities/XML and `jdependency:2.10`. No source compiler diagnostic was produced and regression tests were skipped.
- **Classification:** external dependency-resolution/infrastructure failure; not evidence of a source compile defect and not a pass. Existing earlier overlay production compile passes remain scoped to their exact commits only.
- **Action:** allow the current rerun to retry dependency resolution; if repeated, inspect repository mirror/availability without changing project source or substituting unverified dependency versions.
- **Статус:** CI attempt INFRASTRUCTURE-BLOCKED; BUILD/TEST status for the current source revision remains pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0186 — External compactor disk-admission test updated for protected S headroom
- **UTC timestamp:** 2026-12-03T17:33:06.759Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change regression diagnosis for transient reserve semantics).
- **CI:** PNX Core overlay CI v2 run `47163160804`, job `144455932955`, source commit `8410387f37fd6b4cfd03abacf548f712621cdd69`; production overlay compile passed; regression execution failed in `JournalEventExternalCompactorDiskAdmissionTest`.
- **Observed:** `JournalCommittedDiskUsageTest: PASS`, `JournalDiskBudgetTest: PASS`, and `JournalEventExternalCompactorCleanupTest: PASS`. The next test attempted to reserve `usable - R - 1` bytes through the transient API and was denied before reaching the compactor assertion. The transient API now correctly preserves both R and the unallocated S maintenance envelope, so the old fixture's capacity calculation was obsolete.
- **Correction:** in `JournalEventExternalCompactorDiskAdmissionTest.java`, both run and merge fixtures now calculate saturating transient capacity as `usable - R - S`, where S is 1.5 GiB. This preserves the intended test: consume all ordinary transient capacity, then verify the compactor refuses to create scratch output before admission.
- **Changed test commit:** `d1e8a309e9f6f4231d088e1242166d6955946e61`; verified blob `405497fffaf654f01b999d76e5e07f9169ab2096`.
- **Evidence boundary:** production compile passed; regression suite failed due outdated test capacity math; correction SOURCE-VERIFIED, CI pending. No runtime server action.
- **Статус:** test expectation corrected; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0187 — Production journal materialization audit completed and compatibility APIs documented
- **UTC timestamp:** 2026-12-03T17:35:08.514Z.
- **Стадия / мини-стадия:** 1 / 1.3 (heap hot-path source audit).
- **Audit scope:** `PlacementJournal.events()`, `checkpointSnapshot()`, `incompleteAnchors()`, `placementsFor()`, `JournalCheckpoint.read/readEach`, and all adapter/finalizer/scheduler call sites.
- **Verified production paths:** recovery loads checkpoint events through `JournalCheckpoint.readEach(checkpointPath, this::acceptRecovered)` while holding the maintenance/recovery gate; external compaction streams the event spool/checkpoint under the same gate; shard get/put/preflight use `JournalShardGate`; placement serialization and event-spool serialization now acquire weighted heap reservations before their large buffers; cross-chunk finalizer and `appendChunkApplied` both use the streaming SHA-256 digest.
- **Confirmed non-hot-path APIs:** source search across `TerraGenerator`, `PNXWorldHandle`, `PnxGenerationJournalRuntime`, `CrossChunkDependencyScheduler`, `ChunkFinalizationCoordinator` and `PnxCrossChunkFinalizer` found no production calls to `events()`, `checkpointSnapshot()`, `incompleteAnchors()` or `placementsFor()`. The list APIs remain for tests/offline diagnostics only.
- **Changed source:** `PlacementJournal.java`; commit `e13bba17216997b84d87aad218f4b292473d957c`; verified blob `39639a52e7b039c0d62d21ad3d24bb08f6944c79`. Added explicit API documentation warning that the four compatibility materializers must not be used on generation/finalization hot paths and identifying the streaming alternatives.
- **Verification boundary:** source/call-site audit and documentation only; no new CI result claimed; no runtime server action.
- **Статус:** hot-path source audit SOURCE-VERIFIED; target-JDK calibration remains Stage 10; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0188 — Maintenance-gate regression fixture still created two roots in one test JVM
- **UTC timestamp:** 2026-12-03T17:35:40.450Z.
- **Стадия / мини-стадия:** 1 / 1.3 (single-root fixture audit after LOG-0183/0184).
- **CI:** PNX Core overlay CI v2 run `47163694262`, job `144457835426`, source commit `5678f33dff6b7600bb507281be5c53d25b082ee6`; production overlay compile passed; regression execution passed `JournalCommittedDiskUsageTest`, `JournalDiskBudgetTest`, `JournalEventExternalCompactorCleanupTest`, `JournalEventExternalCompactorDiskAdmissionTest`, `JournalEventSpoolCloseFailureTest`, `JournalEventSpoolDiskAdmissionTest`, `JournalFileSystemTest` and `JournalHeapBudgetTest`, then failed in `JournalMaintenanceGateTest.startupRecoveryWaitsForGlobalMaintenanceAdmission`.
- **Observed:** the same test JVM first created a journal in `journal-checkpoint-gate-test...`, then created another in `journal-recovery-gate-test...`. The production single-root guard correctly rejected the second path.
- **Correction plan:** use one shared temporary root for both checkpoint and recovery gate scenarios, with distinct WAL filenames; delete the shared root once after both scenarios. Keep all production single-root enforcement unchanged.
- **Evidence boundary:** overlay production compile passed; regression execution stopped on a stale fixture; tests after the failure (including streaming digest) were not reached. No TESTS PASSED claim. No runtime server action.
- **Статус:** test fixture correction NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0189 — Maintenance-gate tests consolidated under one shared journal root
- **UTC timestamp:** 2026-12-03T17:36:09.088Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test fixture correction after LOG-0188).
- **Changed test:** `JournalMaintenanceGateTest.java`; commit `6741746ec2f9306af4e5a5e94d5bd3ed322a4d4f`; verified blob `39746e843b85ab904a7b7493ea7263ceb15ad3b6`.
- **Correction:** the checkpoint-publication and startup-recovery scenarios now receive one shared temporary root created by `main`, and use distinct WAL filenames (`checkpoint-world.wal`, `recovery-world.wal`). The root is deleted once after both scenarios. Production single-root enforcement remains unchanged.
- **Post-change source verification:** re-fetched test; confirmed only one `createTempDirectory` and both WAL paths are children of the shared root.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; fresh CI pending. No runtime server action.
- **Статус:** test fixture corrected; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0190 — Test-only heap fallback explicitly prohibited in server deployments
- **UTC timestamp:** 2026-12-03T17:36:41.713Z.
- **Стадия / мини-стадия:** 1 / 1.3 (policy synchronization after LOG-0180).
- **Changed policy:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`; commit `c6d91283309b4ce4814e59c410fb4a06381df045`; verified blob `477b3690882334809ed2d0e1b6f5f6a8b82aff5e`.
- **Change:** Section 40.8 now states that `pnxterra.journal.heap.testOnlyAllowHeapOnly=true` is set exclusively by `validation/run-core-tests.sh` for CI hosts without visible cgroup memory files and must never be set in server deployments. Production continues to fail closed if cgroup v1/v2 limit/current cannot be discovered.
- **Status:** policy updated and SOURCE-VERIFIED; no new CI/runtime claim; Stage 1.3 remains IN PROGRESS.



### 2026-12-03 — LOG-0191 — Pre-change diagnosis: duplicate Javadoc leaves a dangling documentation comment under -Werror
- **UTC timestamp:** 2026-12-03T17:39:00Z (recorded at the current CI diagnosis checkpoint; runner log timestamps are UTC).
- **Стадия / мини-стадия:** 1 / 1.3 (post-change CI diagnosis; source stabilization).
- **Тип:** PRE-CHANGE-AUDIT | STRICT-COMPILER-WARNING | TEST-GATE-BLOCKER.
- **Checked CI:** PNX Core overlay CI v2 run `47164349150`, job `144460180807`, source commit `c6d91283309b4ce4814e59c410fb4a06381df045`.
- **Observed:** production overlay compilation completed with `BUILD SUCCESSFUL`. The subsequent platform-neutral regression compilation failed because javac emitted `[dangling-doc-comments]` at `PlacementJournal.java:368`; the runner uses `-Werror`, so the single warning became a hard failure. No regression suite executed in this job.
- **Exact source cause:** `PlacementJournal.checkpointSnapshot()` has two consecutive Javadoc blocks. The first describes the consistent checkpoint view; the second describes the compatibility/test materializer. Only one documentation comment can attach to the declaration, leaving the preceding block dangling.
- **Source baseline:** active branch `pnx-terra-standalone-integration`; fetched `PlacementJournal.java` blob `39639a52e7b039c0d62d21ad3d24bb08f6944c79`. Fetched ledger blob before this record: `07d299500e7247bfa95c87e7f6d1c45be2a1efd8`.
- **Bounded correction:** merge both accurate descriptions into one Javadoc block directly above `checkpointSnapshot()`. Preserve the compatibility/test-only warning and the lock-consistency description; do not change method behavior or production policy.
- **CI separation:** current full Standalone Core + Terra integration run `47164348952`, job `144460307027`, has completed steps 1–12 and is still compiling at step 13. It is independent of the Core overlay test-runner warning and must be allowed to finish; do not infer integration success or failure yet.
- **Evidence boundary:** overlay production compile BUILD PASSED; regression compilation TESTS NOT PASSED due to a source documentation warning promoted by `-Werror`; no tests executed. Full integration build IN PROGRESS. No live PNX server/runtime action.
- **Статус:** exact test-gate blocker diagnosed; correction NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0192 — Duplicate checkpointSnapshot Javadoc merged; strict-warning blocker removed at source level
- **UTC timestamp:** 2026-12-03T17:40:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source correction after LOG-0191).
- **Тип:** SOURCE-FIX | DOCUMENTATION-COMPILER-GATE | POST-CHANGE-SOURCE-VERIFICATION.
- **Pre-change diagnosis:** LOG-0191.
- **Changed source:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/PlacementJournal.java`; commit `d996bc062f900b4d062052cf3769f905abd7db53`; verified blob `5b03dbf168d010c460409144dde84c72a8b7393a`.
- **Correction:** replaced the two consecutive Javadoc blocks above `checkpointSnapshot()` with one attached block. It preserves both facts: the method captures a consistent immutable snapshot under the journal lock, and it is a compatibility/test materializer while production recovery/compaction use streaming `JournalCheckpoint.readEach`.
- **Post-change verification:** re-fetched the source from `pnx-terra-standalone-integration`; verified blob changed from `39639a52e7b039c0d62d21ad3d24bb08f6944c79` to `5b03dbf168d010c460409144dde84c72a8b7393a`; inspected the exact declaration block and confirmed there is one Javadoc block directly attached to `checkpointSnapshot()`. No method body or runtime behavior changed.
- **CI action:** the prior Core overlay job `144460180807` failed only at the strict regression compilation gate after the production overlay compile succeeded. A rerun of that failed job is required to verify the warning is gone and to expose any subsequent regression failures.
- **Concurrent integration:** run `47164348952` / job `144460307027` was last observed compiling at step 13 after all setup, source application and catalog migration steps passed. Its final compile/package outcome remains pending.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; BUILD/TESTS for the corrected source are pending. No runtime server action.
- **Статус:** dangling-Javadoc source defect corrected; fresh CI verification pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0193 — Fresh verification runs queued after checkpoint Javadoc correction
- **UTC timestamp:** 2026-12-03T17:42:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI re-verification checkpoint after LOG-0192).
- **Triggering source commit:** `d996bc062f900b4d062052cf3769f905abd7db53` (checkpointSnapshot Javadoc correction).
- **Observed new workflows:** PNX Core overlay CI v2 run `47164914453`, job `144462232436`, status IN PROGRESS; Standalone Core overlay compile run `47164914276`, status IN PROGRESS; Standalone Core + Terra integration run `47164914475`, status PENDING with no job visible at the first query.
- **Previous full integration run:** `47164348952`, job `144460307027`, remained IN PROGRESS at compile step 13 on the latest query. Steps 1–12 were SUCCESS; steps 14–17 had not started. It is not a build pass.
- **Retry action:** rerun request for failed Core overlay job `144460180807` was accepted by GitHub; the new commit-associated Core overlay run `47164914453` is the currently visible fresh attempt. No test result is available yet.
- **Verification boundary:** Javadoc correction remains IMPLEMENTED + SOURCE-VERIFIED. Fresh Core regression and full integration outcomes are pending. Do not mark BUILD PASSED / TESTS PASSED or close Stage 1.3 from queued/running runs. No live server/runtime action.
- **Статус:** awaiting fresh Core and integration CI conclusions; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0194 — Post-Javadoc CI reveals two independent blockers: missing adapter projection source and stale disk-admission fixture
- **UTC timestamp:** 2026-12-03T18:05:00Z (runner timestamps are UTC; this entry is written at the current audit checkpoint).
- **Стадия / мини-стадия:** 1 / 1.3 (post-change CI diagnosis; adapter source parity and disk-budget regression).
- **CI evidence A — Core overlay:** run `47164914453`, job `144462232436`. Core production overlay compile completed with `BUILD SUCCESSFUL`; regression tests then passed through `JournalMaintenanceGateTest` and failed in `JournalShardedIndexPublicationCleanupTest.failedTempDeletionRetainsReservationUntilVerifiedCleanup`. Exact exception: `Journal FileStore physical disk reservation denied` from `JournalDiskBudget.ensurePhysicalCapacity` during the test's initial `reserve(directory, available)`.
- **Root cause A:** production transient reservations now protect both the physical safety reserve R and unallocated maintenance headroom S=1.5 GiB. The fixture computes `available = usable - safetyReserve` and attempts to reserve all of it, ignoring S. This is stale test arithmetic, not evidence that production admission should relax its headroom.
- **CI evidence B — full integration:** run `47164914475`, job `144465653867`, failed at adapter `:compileJava`. One hard compiler error: `PlacementDigest.java:142` calls `PlacementProjection.orderedRecords(Collection<PlacementRecord>)`, but that method is absent from the pinned adapter checkout's `PlacementProjection` class.
- **Root cause B:** candidate `PlacementProjection.java` blob `9089bebe8b957313e50ec73b3e78c1c4436eec3e` contains the required public `orderedRecords` canonicalization API; `apply-stages1-48.sh` installs/cmp-checks `PlacementDigest.java` but omits its required paired `PlacementProjection.java`. Thus the adapter receives a new digest implementation against an older API surface. This is an integration source-propagation defect.
- **Additional status:** the fresh standalone Core overlay compile run `47164914276` was CANCELLED (not failed and not passed), while the integration run completed its setup, ConfigPack migration and Stage 1–48 application steps before the adapter compile failure. No executable artifacts were collected.
- **Bounded correction plan:** (1) amend the cleanup regression fixture to reserve ordinary transient capacity as `max(0, usable - safetyReserve - maintenanceHeadroom)`, retaining the existing fail-closed production policy; (2) add `PlacementProjection.java` to the canonical journal install loop and its `cmp` parity check adjacent to `PlacementDigest.java`. Re-run both Core regression CI and the full Core+Terra+adapter integration.
- **Verification boundary:** Javadoc warning blocker is gone from the latest Core regression run (production compile and tests proceeded well beyond it). Core tests currently FAILED at the disk-admission fixture; full integration BUILD FAILED at a missing adapter method. No TESTS PASSED or integration BUILD PASSED claim. No runtime server action.
- **Статус:** two new blockers precisely diagnosed; fixes NOT YET IMPLEMENTED; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0195 — Disk-admission fixture aligned with S headroom; adapter install now propagates PlacementProjection
- **UTC timestamp:** 2026-12-03T18:12:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source corrections after LOG-0194).
- **Correction A — regression fixture:** `JournalShardedIndexPublicationCleanupTest.java`; commit `ed262a8299148cd1f9246a5c5f1cab9c1c901d99`; verified blob `16f50a396fa7faaa7fd75752bbf764cabf9792ae`. Replaced the stale `usable - safetyReserve` test capacity with ordinary transient capacity `usable - safetyReserve - MAINTENANCE_HEADROOM`, where S is explicitly 1.5 GiB. The production guard and headroom were not weakened.
- **Correction B — integration parity:** `apply-stages1-48.sh`; commit `dd580891b964890f65c61e97b443311cf538f1e3`; verified blob `944ebff3b5bc26778da77aff1fdc2cbc9d413a1f`. Added `PlacementProjection.java` to the canonical journal source install loop and added a `cmp` check against the adapter checkout adjacent to the existing `PlacementDigest.java` parity check.
- **Dependency source:** candidate `PlacementProjection.java` blob `9089bebe8b957313e50ec73b3e78c1c4436eec3e`; confirmed it declares `public static List<PlacementRecord> orderedRecords(Collection<PlacementRecord> records)`, the exact API missing in the failed adapter compilation.
- **Post-change source verification:** re-fetched the modified test and script and the candidate projection source. Verified the test uses `ordinaryTransientCapacity` and explicit `MAINTENANCE_HEADROOM`; the script installs `PlacementProjection.java` and compares it with the adapter copy; the candidate class contains the required `orderedRecords` API.
- **Verification boundary:** both corrections IMPLEMENTED + SOURCE-VERIFIED. Fresh Core regression and full integration CI are still required; no build/test pass is claimed yet. No runtime server action.
- **Статус:** both LOG-0194 blockers corrected at source level; CI rerun pending; Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0196 — CI re-verification started; no premature pass classification
- **UTC timestamp:** 2026-12-03T18:43:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change CI monitoring checkpoint after LOG-0195).
- **Core regression CI:** run `47176827846`, job `144504872759`, currently IN PROGRESS at step 5 `Apply rebased patches and compile`; regression suites have not started yet. A second Core run `47176860447` was also observed IN PROGRESS at patch/compile; it was triggered by the subsequent ledger-only commit and is redundant, not separate proof.
- **Standalone Core overlay compile:** run `47176827734` concluded CANCELLED; it is not a pass/fail source verdict.
- **Full Core + Terra integration:** run `47176827820` remains PENDING with no job exposed at the latest poll. It is the workflow triggered by the source propagation script correction commit `dd580891b964890f65c61e97b443311cf538f1e3`; no compile result exists yet.
- **Current source corrections:** LOG-0195 test fixture and adapter source propagation changes are present on `pnx-terra-standalone-integration`; the ledger has recorded their exact commit/blob identities and post-fetch source checks.
- **Verification boundary:** Core regression verification IN PROGRESS; full integration verification PENDING; standalone overlay compile CANCELLED. No BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED claim. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0197 — Core regression isolates missing journal-root fixture initialization
- **UTC timestamp:** 2026-12-03T19:02:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0195 regression diagnosis; failed-open cleanup fixture).
- **CI evidence:** Core overlay runs `47176827846` / job `144504872759` and duplicate `47176860447` / job `144504986687` both completed with failure at `PlacementJournalFailedOpenCleanupTest.cleanupAfterErrorAttemptsEveryResourceAndReleasesWalLock`. The production overlay compile step succeeded (`BUILD SUCCESSFUL`). The earlier DiskBudget fixture correction is verified by `JournalShardedIndexPublicationCleanupTest: PASS`; all preceding journal suites shown in the logs passed.
- **Exact failure:** `java.io.IOException: Journal root has not been registered`, thrown by `JournalCommittedDiskUsage.root()` → `reconcileForPath()` → `JournalDiskBudget.reserveCommitted()` → `JournalShardedIndex.publishShard()` → `JournalShardedIndex.put()` at test line 32.
- **Source diagnosis:** the test creates its own temporary directory and directly constructs `JournalShardedIndex(indexRoot)`, then writes an index record. It does not initialize the process-wide committed-usage inventory. The production invariant is intentional: `JournalCommittedDiskUsage.reconcileForPath` and committed reservations require a single registered dedicated journal root and a reconciled inventory. Other startup-safety fixtures demonstrate the intended test setup by calling `resetForTest()`, `registerRoot(directory)`, and `reconcileRoot()` before constructing/writing the index.
- **Bounded correction plan:** update only `PlacementJournalFailedOpenCleanupTest` to initialize a clean isolated process-wide journal root before the index write, matching the established fixture pattern. Do not add a production fallback, auto-register arbitrary index paths, weaken fail-closed admission, or alter disk-budget limits.
- **Integration status:** full Core + Terra + pinned PNX-Terra integration run `47176827820`, job `144509390381`, is still IN_PROGRESS at step 13 `Compile Terra, standalone Core and PNX-Terra adapter`; setup, ConfigPack migration, and Stage 1–48 source application passed. Packaging/catalog/deployment validation have not started.
- **Verification boundary:** production overlay compile BUILD SUCCESSFUL; regression suite TESTS FAILED on one fixture setup defect; full integration BUILD pending. No runtime server verification. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0198 — Failed-open cleanup fixture now registers and reconciles its isolated journal root
- **UTC timestamp:** 2026-12-03T19:06:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source correction after LOG-0197).
- **Pre-change diagnosis:** LOG-0197. CI showed a fixture-only missing-root initialization before the first committed index write. Production root registration and fail-closed admission remain intentional.
- **Changed source:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/PlacementJournalFailedOpenCleanupTest.java`; commit `e5fce6c694bea02995db9d4ef396721aa0b66764`; blob `1e1af282c4f49f5605aa24263bba868bc12b8614`.
- **Correction:** immediately after creating the temporary test directory, the fixture now calls `JournalCommittedDiskUsage.resetForTest()`, `registerRoot(directory)`, and `reconcileRoot()` before opening the WAL and constructing/writing the sharded index. This matches the established isolated-root setup in `JournalShardedIndexStartupSafetyTest`.
- **Post-change source verification:** re-fetched the file from `pnx-terra-standalone-integration`; verified all three initialization calls occur before `new JournalShardedIndex(indexRoot)`. No production source, admission threshold, root validation, or cleanup behavior was changed.
- **Next verification:** fresh Core overlay regression CI must demonstrate that `PlacementJournalFailedOpenCleanupTest` passes and the complete regression script exits successfully. The already-running full integration run `47176827820` / job `144509390381` is tracked separately; it checks Terra/Core/adapter compile and packaging.
- **Verification boundary:** fixture correction IMPLEMENTED + SOURCE-VERIFIED; BUILD/TESTS after this change pending. No runtime server verification. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0199 — Fresh CI queued for the journal-root fixture correction
- **UTC timestamp:** 2026-12-03T19:10:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (verification dispatch after LOG-0198).
- **Source-fix commit:** `e5fce6c694bea02995db9d4ef396721aa0b66764` (failed-open cleanup fixture root initialization).
- **Fresh CI associated with source commit:** Core overlay run `47179039581` / job `144512813469` is IN PROGRESS; its regression step has not started yet. Standalone Core overlay compile run `47179039642` / job `144512848449` was CANCELLED and is not a pass/fail result. Full Core + Terra integration run `47179039590` is PENDING with no job exposed at this poll.
- **Ledger-triggered duplicate:** run `47179071314` was queued by the ledger-only commit `47783ef09d75c376128189d8520ff8e11ddb2b97`; it is not independent source evidence.
- **Prior full integration run:** `47176827820` / job `144509390381` remained IN PROGRESS at compile step 13 on the latest poll. Steps 1–12 (checkout/provenance/toolchain/config migration/Stage 1–48 application) completed successfully; compile has not produced a final outcome, and artifact/catalog/deployment validation remain pending. Job-log retrieval returned BlobNotFound, so no compiler diagnosis is inferred from unavailable logs.
- **Verification boundary:** LOG-0198 source fix remains IMPLEMENTED + SOURCE-VERIFIED. Fresh Core regression and integration are pending; no BUILD PASSED / TESTS PASSED / RUNTIME VERIFIED claim. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0200 — Core regression and full Core + Terra + PNX-Terra integration CI passed
- **UTC timestamp:** 2026-12-03T19:18:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0198 verification result).
- **Core regression CI:** run `47179039581`, job `144512813469`, conclusion SUCCESS. Step 5 `Apply rebased patches and compile` completed SUCCESS; step 6 `Run platform-neutral regression suites` completed SUCCESS. This validates the failed-open fixture root initialization from source commit `e5fce6c694bea02995db9d4ef396721aa0b66764` and the preceding DiskBudget fixture correction.
- **Independent duplicate Core regression:** run `47179071314`, job `144512929663`, conclusion SUCCESS; compile and complete platform-neutral regression suite both SUCCESS. This run was triggered by ledger-only commit `47783ef09d75c376128189d8520ff8e11ddb2b97`; corroborating CI, not a separate source change.
- **Full integration CI:** run `47179039590`, job `144513700889`, conclusion SUCCESS. All 17 substantive workflow steps completed SUCCESS, including standalone Core provenance, pinned Terra 6.6.1 / PNX-Terra adapter / TerraOverworldConfig checkout, R4 ConfigPack migration and bounds catalog generation, Stage 1–48 application, compilation of Terra + standalone Core + adapter, executable JAR/ConfigPack collection, packaged bounds catalog validation, deployment layout/world-config validation, and artifact upload.
- **Earlier full integration confirmation:** run `47176827820`, job `144509390381`, also completed SUCCESS across the same compile, packaging, catalog, deployment-layout and artifact-upload steps. Its final success arrived after LOG-0199's pending observation.
- **Source linkage:** fixture source fix commit `e5fce6c694bea02995db9d4ef396721aa0b66764`; adapter source propagation fix commit `dd580891b964890f65c61e97b443311cf538f1e3`. Both changes were re-fetched and source-verified in LOG-0195/0198.
- **Verification boundary:** Core overlay compile BUILD PASSED; platform-neutral regression suites TESTS PASSED; full Core + Terra + PNX-Terra integration BUILD PASSED; ConfigPack/catalog/deployment-layout validations PASSED; CI artifact upload PASSED. This is not a live-server runtime test: no evidence yet that the deployed server actually attaches the custom Terra generator or generates the intended world. Do not mark RUNTIME VERIFIED or CERTIFIED from CI alone.
- **Статус:** current Stage 1.3 CI verification gates passed; Stage 1.3 remains IN PROGRESS pending its remaining planned source/runtime/QA checks. Do not advance to Stage 1.4 until Stage 1.3 completion criteria are met.


### 2026-12-03 — LOG-0201 — Final Stage 1.3 source audit finds missing torn-tail evidence diagnostics
- **UTC timestamp:** 2026-12-03T19:24:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-CI source-policy completeness audit; pre-change).
- **CI baseline:** LOG-0200 confirms Core overlay compile and platform-neutral regression suites passed, plus full Core + Terra + PNX-Terra integration build, bounds catalog packaging validation, deployment-layout/world-config validation and artifact upload. These results validate the current implementation but do not by themselves establish every policy requirement.
- **Policy requirement checked:** `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md` Sections 40.1, 40.2 and 40.4 classify torn-tail files as retained authoritative bytes counted in global J, require reserve-before-copy and no automatic pruning, and require evidence inventory/diagnostics (count, bytes and oldest age) with verified archival plus explicit approval before pruning. The policy's retention/archive row also requires a verified external copy before any approved removal.
- **Verified current behavior:** `PlacementJournal.preserveTornTail` reserves committed-J eligibility and physical overlap before creating evidence, forces evidence and its directory before WAL truncation, adjusts committed inventory, and reconciles the root after recovery. `JournalCommittedDiskUsage.Inventory` includes evidence files in global committed bytes because they are outside active scratch roots.
- **Remaining source gap:** `JournalCommittedDiskUsage.Snapshot` exposes only total bytes and per-FileStore byte totals. Its root walker does not classify torn-evidence filenames, count evidence files, sum their bytes separately, or retain the oldest evidence modification timestamp. No diagnostics API currently exposes count/bytes/oldest age to the runtime/management caller. There is no auto-prune path, which is correct; this audit does not propose adding one.
- **Bounded correction plan:** extend the fail-closed root inventory with a torn-tail evidence summary (file count, total bytes, oldest modified timestamp/age); expose a documented diagnostics-only accessor from `PlacementJournal`; add deterministic tests covering multiple evidence files, exact byte totals, oldest timestamp, and empty inventory. Keep evidence counted in J, preserve no-auto-prune semantics, and do not implement deletion or archival automation without a verified external-destination/operator-approval contract.
- **Other acceptance boundaries:** target Java 21/Pterodactyl heap calibration, direct/native memory measurements and safe-world-count remain explicitly assigned to Stage 10; they are not Stage 1.3 blockers. Live server/runtime remains prohibited before Stage 10.
- **Verification boundary:** this is a source-policy audit only. No source changed in this entry; no new build/test/runtime result. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0202 — Torn-tail evidence count/bytes/age diagnostics implemented
- **UTC timestamp:** 2026-12-03T19:31:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source correction after LOG-0201).
- **Pre-change diagnosis:** LOG-0201. Global committed J already counted torn evidence bytes, and recovery already reserved evidence before copy/forced it before WAL truncation, but no source API reported retained evidence file count, byte total or oldest age.
- **Changed source A:** `JournalCommittedDiskUsage.java`; commit `85084c34061f1236e43e967cc691fe4897293056`; blob `103f4e6b78ad67449890cb3c9d15cbf257326e7b`. The complete fail-closed root walk now classifies names matching the actual torn-evidence format `.torn-<offset>[-<collision>]`, counts files, sums exact bytes with overflow checks, and records the oldest last-modified timestamp. Added a diagnostics-only summary accessor that performs a fresh full-root reconciliation; the normal WAL append/admission hot path remains on cached byte deltas and does not trigger a scan. Test reset clears the summary.
- **Changed source B:** `PlacementJournal.java`; commit `9075031682d39d1f46b4f549675fff63bdd4761b`; blob `1ea0a58f3a99d2abf18e431e3d831de8ff823d93`. Added public `tornTailEvidenceSummary()` and `TornTailEvidenceSummary(fileCount,totalBytes,oldestModifiedEpochMillis)`, including a derived `oldestAgeMillis()`. API documentation explicitly marks it diagnostics/management-only and prohibits calling it from chunk-generation hot paths.
- **Regression source:** `JournalCommittedDiskUsageTest.java`; commit `7818c89f8a087aa929e66e227a07142cbd04ef3b`; blob `52e7d85be1f568d727438a918f30d0153a556691`. Added deterministic coverage for two valid evidence names (including a collision suffix), exact file count/byte total, oldest timestamp/age, and rejection of a malformed lookalike filename.
- **Post-change source verification:** re-fetched all three files. Confirmed the root inventory records count/bytes/oldest mtime; the public journal accessor converts the internal summary and documents its non-hot-path contract; the test invokes the public API and asserts count=2, bytes=16, oldest timestamp=1,000,000 ms and positive age. Existing `apply-stages1-48.sh` install loop and `cmp` checks already propagate both modified production classes (`JournalCommittedDiskUsage.java`, `PlacementJournal.java`) to the pinned adapter checkout.
- **Safety boundary:** evidence remains committed J data and is never automatically deleted. This change adds inventory/diagnostics only; it does not add pruning, archival shortcuts, or weaken reserve-before-copy / force-before-truncate ordering. Verified external archival and explicit operator approval remain mandatory before any future pruning mechanism.
- **Verification boundary:** IMPLEMENTED + SOURCE-VERIFIED; fresh Core regression CI and full integration CI are pending for these commits. No runtime server test. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0203 — Torn-tail diagnostics compile passed; regression and integration verification remain active
- **UTC timestamp:** 2026-12-03T19:42:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0202 verification checkpoint).
- **Latest standalone overlay compile:** run `47186717643`, job `144540661464`, conclusion SUCCESS. This run is associated with ledger commit `b8ad809e764cd22e7fa6c7ac056e6a0ee13f7c88`, which contains the complete LOG-0202 source/test changes in its checkout.
- **Latest Core regression:** run `47186717646`, job `144540603507`, status IN PROGRESS at step 6 `Run platform-neutral regression suites`; strict Java 21 overlay compile step 5 completed SUCCESS. A duplicate regression run `47186657054` / job `144540382094` is also IN PROGRESS at the same regression step. No test conclusion is available yet.
- **Full integration for the diagnostics source commit:** run `47186656993` (triggered by test/source commit `7818c89f8a087aa929e66e227a07142cbd04ef3b`) remains PENDING with no job exposed at this poll.
- **Earlier integration run:** `47186642992` / job `144540332627`, triggered by the first inventory-summary source commit `85084c34061f1236e43e967cc691fe4897293056`, is IN PROGRESS at step 13 `Compile Terra, standalone Core and PNX-Terra adapter`; it does not include the later public PlacementJournal API/test commit and is not the final integration verdict for LOG-0202.
- **Verification boundary:** latest strict source overlay compilation BUILD PASSED; regression TESTS and latest full integration BUILD remain pending. No runtime server verification. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0204 — Torn-tail diagnostics empty-state coverage audit (pre-change)
- **UTC timestamp:** 2026-12-03T19:44:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-regression test audit; pre-change).
- **Verification checked:** Core regression runs `47186717646` / job `144540603507` and `47186657054` / job `144540382094` both completed SUCCESS. Strict overlay compile run `47186717643` / job `144540661464` completed SUCCESS. These results cover the torn-tail diagnostics implementation and current test suite.
- **Additional test audit:** re-fetched `JournalCommittedDiskUsageTest.java` at blob `52e7d85be1f568d727438a918f30d0153a556691`. Existing `reportsTornTailEvidenceCountBytesAndOldestAge()` verifies two valid evidence files, collision suffix parsing, exact bytes, oldest timestamp/age and rejection of a malformed lookalike. The suite does not explicitly assert the empty-inventory contract (count=0, bytes=0, oldest timestamp=0, age=0), although production summary initialization and accessor appear to return those zero values.
- **Pre-change decision:** add a focused empty-state assertion to the existing test suite. No production behavior change is indicated by this audit. Preserve the diagnostics-only full scan contract and no-auto-prune semantics.
- **Integration status at audit:** latest integration run `47186656993` still exposes no job; earlier run `47186642992` / job `144540332627` remains in compile step 13 after all preceding 12 steps succeeded. The earlier run predates the final public API/test commit and cannot certify the complete LOG-0202 change.
- **Verification boundary:** no source changed in this entry. Regression suites passed for the existing test set; empty-state test coverage is identified as a small completeness gap. No final full-integration verdict and no runtime verification. Stage 1.3 remains IN PROGRESS.


### 2026-12-03 — LOG-0205 — Empty torn-tail evidence state test added; CI dispatched
- **UTC timestamp:** 2026-12-03T19:46:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (completion of the empty-state diagnostics test mini-stage).
- **Pre-change record:** LOG-0204 documented the missing explicit empty-inventory assertion before any source edit.
- **Change:** updated `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalCommittedDiskUsageTest.java`; commit `d8a78c7920cd5f23fd85e754bd3449262f8bd31f`; blob `edec88a7feae59772ade692592c747a3e9f9f0e8`. Added `reportsAnEmptyTornTailEvidenceInventory()` to the test entry point. It opens a fresh journal with no torn evidence and asserts fileCount=0, totalBytes=0, oldestModifiedEpochMillis=0 and oldestAgeMillis=0. Production classes and runtime behavior were not changed.
- **Post-change source verification:** re-fetched the committed test file and confirmed the test is invoked from `main`, reads the public `PlacementJournal.TornTailEvidenceSummary` API and asserts all four empty-state values. This is source verification only, not a test execution result.
- **CI dispatched for exact test commit:** Core regression run `47188242213` is QUEUED; standalone overlay compile run `47188242377` is PENDING; standalone Core + Terra integration run `47188242198` is PENDING. No conclusion is inferred from queued/pending runs.
- **Prior CI baseline:** the preceding version of the suite passed in Core regression runs `47186717646` / job `144540603507` and `47186657054` / job `144540382094`; standalone overlay compile `47186717643` / job `144540661464` passed. Those runs predate this added empty-state assertion.
- **Integration tracking:** earlier integration run `47186642992` / job `144540332627` was still compiling Terra + Core + adapter at step 13 on the last detailed poll; it predates the public diagnostics API/test commit. Run `47186656993` had no job exposed at that poll. The new exact-commit integration run is `47188242198` and remains the authoritative pending check for this test commit.
- **Mini-stage conclusion:** empty-state test coverage gap CLOSED at source level; IMPLEMENTED + SOURCE-VERIFIED. Regression execution and full integration BUILD are PENDING. No runtime server verification; no auto-prune added; torn evidence remains retained and included in committed disk accounting. This mini-stage is complete, but Stage 1.3 overall remains IN PROGRESS until its remaining acceptance checks close.


### 2026-12-03 — LOG-0206 — Exact-commit CI advanced into compilation and regression gates
- **UTC timestamp:** 2026-12-03T19:48:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0205 CI progress poll).
- **Standalone overlay compile:** run `47188242377`, job `144546199034`; checkout, Java 25 setup and overlay application completed SUCCESS; step `Compile standalone Core with Terra overlays` is IN PROGRESS.
- **Core regression:** run `47188242213`, job `144546160451`; checkout and Java setup completed SUCCESS; step `Apply rebased patches and compile` is IN PROGRESS; platform-neutral regression suites have not started yet.
- **Full Core + Terra integration:** run `47188242198` remains pending with no job exposed at this poll.
- **No new test outcome:** no compile or regression conclusion is available yet. Do not mark the added empty-state test TESTS PASSED, and do not infer integration BUILD PASSED.
- **Current disposition:** LOG-0205 test source remains IMPLEMENTED + SOURCE-VERIFIED. The mini-stage adding empty-inventory coverage is complete; Stage 1.3 overall remains IN PROGRESS while exact-commit CI compiles/runs and full integration remains pending. No runtime server verification.


### 2026-12-04 — LOG-0207 — Exact-commit empty-state regression and full integration passed
- **UTC timestamp:** 2026-12-04T00:36:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change CI verification for LOG-0205).
- **Core regression:** run `47188242213`, job `144546160451`, conclusion SUCCESS. Steps `Apply rebased patches and compile` and `Run platform-neutral regression suites` both completed SUCCESS. This run is for test commit `d8a78c7920cd5f23fd85e754bd3449262f8bd31f`; the new empty torn-tail assertions were included.
- **Full Core + Terra + PNX-Terra integration:** run `47188242198`, job `144552296036`, conclusion SUCCESS. All 26 job steps completed SUCCESS, including provenance/clean checkout, pinned Core/Terra/adapter/config sources, Java 25 Core + Java 21 Terra setup, Stage 1–48 application, compilation of Terra + standalone Core + PNX-Terra adapter, JAR/ConfigPack collection, packaged bounds catalog validation, deployment layout/world config validation and artifact upload.
- **Separate overlay compile:** run `47188242377`, job `144546199034`, conclusion CANCELLED before its compile step completed. Do not treat it as a pass or failure. It does not invalidate the independent successful regression compile or full integration compile.
- **Post-change conclusion:** empty-state test is TESTS PASSED in the Core regression suite. Core + Terra + adapter integration is BUILD PASSED for this commit. Source changes remain test-only since LOG-0204; production torn-tail diagnostics implementation remains unchanged.
- **Remaining Stage 1.3 scope:** these results close the LOG-0205 verification gate only. They do not certify all Stage 1.3 source-policy stabilization work. No live server / RUNTIME VERIFIED claim; no progression to Stage 1.4.

### 2026-12-04 — LOG-0208 — Process-wide admission source audit; FileStore key precision gap identified
- **UTC timestamp:** 2026-12-04T00:40:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source-policy audit after LOG-0207; pre-change).
- **Policy baseline:** Stage 1.2 Section 40.2 requires J/S reservations keyed by physical FileStore identity, shared across aliases; Section 40.3 requires process-wide weighted heap admission; Section 40.4 requires reservations to remain charged until verified commit/deletion.
- **Source inspected at current branch HEAD:** `JournalDiskBudget.java` blob `b0277e8edbc8f22ab2f0346062f64336fddba89a`; `JournalHeapBudget.java` blob `9de634500445f6495d335d394989c49d8cd8d09e`; `JournalMaintenanceGate.java` blob `df648d0ce1ba945881c1069dfc3a55bc439b489e`; `JournalShardGate.java` blob `c461556101c51d2474b182ba09821318f03432b3`; `JournalCommittedDiskUsage.java` blob `103f4e6b78ad67449890cb3c9d15cbf257326e7b`; `JournalShardedIndex.java` blob `4675f18d2e8254f575debddd2629ba852871a7a0`.
- **Confirmed implementation:** committed J admission reconciles a dedicated root inventory, derives a per-FileStore ceiling from capacity/usable/committed bytes plus 2 GiB-or-20% safety reserve and 1.5 GiB maintenance headroom, and tracks active committed/transient/maintenance leases. Heap admission uses JVM max/used heap, cgroup v1/v2 availability and a configurable non-journal floor; missing/partial cgroup data fails closed outside explicit test mode. Maintenance gate serializes large operations and reserves 1.5 GiB disk + 1,060 MiB heap. Shard gate serializes shard materialization and reserves 320 MiB heap. Shard publication streams encoded bytes to a temporary file after calculating bounded encoded length, forces it, atomically replaces destination and accounts the durable delta. These components are present in source; CI in LOG-0207 confirms compile/integration but does not establish host calibration.
- **Identified precision gap:** both `JournalDiskBudget.StoreKey` and `JournalCommittedDiskUsage.storeKey(FileStore)` collapse FileStore identity to `name() + "|" + type()`. The policy requires physical-store identity, but the code does not establish that name/type is unique for distinct mounts or stable across aliases. Current `JournalDiskBudgetTest.reservationsAreSharedAcrossPathsToOneFileStore()` tests two paths on one local FileStore; it does not test distinct FileStore objects with colliding name/type or aliases whose provider reports different names. This is not yet demonstrated as an exploitable over-admission case; it is a proof/robustness gap that can also cause conservative false sharing. Do not describe the current key as a verified physical identity.
- **Pre-change disposition:** no source changed in this audit. Before modifying the key, inspect Java NIO provider behavior and define a provider-safe identity strategy that merges aliases without merging distinct stores. Add deterministic tests for both properties. If the provider cannot supply a stable physical identity portably, retain fail-closed behavior and document the limitation rather than inventing a key.
- **Other boundary:** admission is process/JVM-local, not cross-process; this is explicitly documented in source. It does not claim coordination across multiple server processes sharing one volume. Stage 1.3 cannot claim a tested multi-process envelope.
- **Verification boundary:** LOG-0207 establishes TESTS PASSED for the regression suite and BUILD PASSED for full Core + Terra + adapter integration on the exact test commit. This LOG records a source audit only. Stage 1.3 remains IN PROGRESS; no runtime/host calibration; no Stage 1.4 transition.


### 2026-12-04 — LOG-0209 — FileStore identity semantics researched; no safe portable key established
- **UTC timestamp:** 2026-12-04T00:44:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (follow-up to LOG-0208; pre-change research).
- **External API evidence:** Java SE FileStore API documents `name()` format as highly implementation-specific and `type()` as implementation-specific; neither is specified as a unique physical identity. Reference: https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/nio/file/FileStore.html .
- **OpenJDK Unix provider evidence:** UnixFileStore equality in the inspected OpenJDK implementation uses device ID plus mount-entry directory and name, so equality represents a mount entry as well as a device, not necessarily a single shared physical capacity pool across bind/alias mount points. Reference: https://www.javatips.net/api/openjdk-master/jdk/src/java.base/unix/classes/sun/nio/fs/UnixFileStore.java . This provider source is corroborating implementation evidence, not a Java SE portability guarantee.
- **Conclusion:** simply replacing the current `name|type` key with `FileStore.equals()` is not proven to satisfy both requirements: distinct mount aliases must share one reservation pool when they share the same capacity/quota domain, while genuinely separate capacity domains must not be merged. Java SE does not provide a portable unique physical-volume identifier. A robust fix needs an explicit platform/provider identity strategy plus fail-closed handling for unsupported/ambiguous stores; blindly keying by object equality or by name/type is not certified.
- **Pre-change disposition:** no source changed. Next source work must define the supported Linux/container identity semantics used by the deployment target, inspect the actual JDK 25 provider behavior, and add tests for same-capacity aliases and distinct stores with colliding descriptive names. If a reliable identity cannot be resolved, admission must reject the ambiguous configuration rather than allocate independent budgets.
- **Status:** LOG-0208 concern is confirmed as a specification gap in the current key design. It remains an open Stage 1.3 blocker for claiming full physical-store alias correctness. No runtime host measurement; no Stage 1.4 transition.



### 2026-12-04 — LOG-0210 — User-reported first live-world terrain observations recorded (not yet independently verified)
- **UTC date:** 2026-12-04.
- **Стадия / мини-стадия:** project-wide runtime observation; recorded while Stage 1.3 remains active. This entry does not start Stage 4 or Stage 5 and does not change the sequential execution gate.
- **Source of observation:** user personally generated/explored the current generator's world on the server and reported the following results in chat. These are user observations, not independently inspected server logs, world files, screenshots, seed samples, or a controlled runtime test performed by the development workflow.
- **Observed changes:** terrain generation visibly differs from the prior/vanilla result; more mountains appear. The mountains were described as malformed/buggy and their construction/shape is unclear. Biomes and their distribution appear unchanged/vanilla. Rivers appear at a very high frequency, approximately every 3 chunks. Sea/ocean areas appear approximately every 20 chunks. The spacing figures are approximate user estimates, not measured statistical intervals.
- **Interpretation boundary:** the changed terrain suggests that some non-vanilla terrain influence may be active in the tested world, but it does not prove which generator stage produced it or that the complete custom Terra ConfigPack/biome/feature pipeline is selected. Unchanged biomes and the reported water frequency/terrain quality are defects to investigate; no root cause is established. Possible noise scale, coordinate sampling, biome routing, hydrology and generator-stage routing remain hypotheses only.
- **Routing into the 10-stage plan:** biome definitions/distribution, terrain morphology, river networks and sea/continent layout belong primarily to Stage 5.2 (biomes and natural forms), with generator selection/config routing prerequisites handled by Stage 4.3–4.4. The present report is retained as a future acceptance requirement and defect input; Stage 4/5 implementation work must not begin before Stages 1–3 are closed according to the plan.
- **Acceptance evidence to collect at the designated stages:** exact server/core/Terra/adapter/ConfigPack revisions; world seed and dimension; confirmation that tested chunks were newly generated; representative coordinates and chunk maps; biome IDs at sampled positions; height profiles and chunk-border continuity; river/sea frequency measured over a fixed area; logs proving selected generator/config; comparison against a defined natural-terrain/biome/hydrology acceptance set.
- **Current disposition:** observation recorded as USER-REPORTED / NOT INDEPENDENTLY VERIFIED. No source/config changes were made for this observation. Do not mark biome, terrain or hydrology behavior as fixed or accepted. Stage 1.3 remains the only active stage.



### 2026-12-04 — LOG-0211 — Linux filesystem identity strategy selected for bounded implementation (pre-change)
- **UTC date:** 2026-12-04.
- **Стадия / мини-стадия:** 1 / 1.3 (FileStore identity follow-up to LOG-0208/0209; pre-change design record).
- **Exact source inspected:** `PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudget.java` blob `b0277e8edbc8f22ab2f0346062f64336fddba89a`; `JournalCommittedDiskUsage.java` blob `103f4e6b78ad67449890cb3c9d15cbf257326e7b`; `JournalDiskBudgetTest.java` blob `ad57d24f88ecfd0b00683711cd2bb0d0833c34a5`; `JournalCommittedDiskUsageTest.java` blob `edec88a7feae59772ade692592c747a3e9f9f0e8`.
- **Current defect confirmed in code:** reservation keys are built from `FileStore.name() + "|" + FileStore.type()`; inventory grouping uses the same descriptive key. The key is detached from the path and cannot represent a Linux device identity. All production call sites inspected have a path available (requested reservation path, committed file path, or inventoried regular file), so identity can be derived from an existing path rather than from the opaque FileStore object.
- **JDK 25 provider evidence:** Java SE 25 documents `Files.getAttribute(path, "unix:...")` as an implementation-specific Unix attribute view; OpenJDK's Unix file-attribute test exercises `unix:dev` and expects a `long`. Java SE portability is not claimed. References: https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/Files.html ; https://code.googlesource.com/edge/openjdk/%2B/refs/heads/master/jdk/test/java/nio/file/Files/FileAttributes.java .
- **Linux identity evidence:** Linux `/proc/<pid>/mountinfo` exposes the major:minor device number as the `st_dev` value, plus mount root, mount point, filesystem type and source. Bind mounts have separate mount IDs/mountpoints while retaining the underlying filesystem device/root identity as described by the mount table. Reference: https://www.kernel.org/doc/html/v5.7/filesystems/proc.html .
- **Chosen bounded design:** use the Linux Unix-provider `unix:dev` value from the nearest existing path as the process-local device key for disk reservations and committed inventory. This merges paths on the same Linux device (including ordinary bind aliases) and distinguishes different device IDs even if their descriptive FileStore names/types collide. If the OS/provider does not expose a numeric `unix:dev`, fail closed with IOException; do not silently fall back to name/type or FileStore object equality. Keep FileStore capacity/usable-space measurements for the physical-space calculation, but do not use them as identity.
- **Conservative limits:** `st_dev` identifies the device reported by the Linux filesystem interface; it is not a universal identifier for every possible quota domain. Multiple quota/subvolume domains sharing one device are outside the certified envelope of this source-only fix. The single dedicated journal root remains required; Stage 9/10 must verify the actual container mount and quota configuration. If future evidence shows independently enforced quotas beneath the journal root, reject that layout or add a separately validated quota-domain resolver rather than claiming this device key solves it.
- **Planned source/test changes:** change identity APIs to accept a path and use `unix:dev`; make unsupported platforms/providers fail closed; add deterministic same-device/different-device key tests and verify actual temporary-directory paths resolve to the same device key; update all inventory/admission call sites and adapter overlay installation checks. Preserve the existing same-filesystem reservation regression.
- **No code changed in this entry.** This is the required pre-change audit/design checkpoint. Next action is implementation followed by exact-commit Linux/JDK 25 CI regression and full Core + Terra + adapter integration. No runtime server verification. Stage 1.3 remains IN PROGRESS; no Stage 1.4 transition.



### 2026-12-04 — LOG-0212 — Linux st_dev identity implemented for journal disk admission; CI pending
- **UTC date:** 2026-12-04.
- **Стадия / мини-стадия:** 1 / 1.3 (implementation following the pre-change design in LOG-0211).
- **Changes committed on the required branch:**
  - `JournalCommittedDiskUsage.java`: commit `b05098bde9e9b281f8c90210e0cff993fc8a5af2`, blob `885cbddf42ea2af9c4c1da1b94bcd52fb99a907b`. Inventory and durable-delta accounting now derive their grouping key from a path's numeric Linux `unix:dev` attribute. Missing descendants resolve through the nearest existing ancestor; non-Linux systems, unsupported providers, non-numeric attributes and non-missing lookup failures fail closed. The former `FileStore.name|type` identity function was removed. Added a deterministic `deviceKey(long)` helper for contract tests.
  - `JournalDiskBudget.java`: commit `cd9254c3d4659617f9710cedc21e52e000dd718a`, blob `a7553452411061ae2a3a40e5070f4f04853b7b47`. Committed, transient, maintenance and test reservation lookups now key reservations by the Linux device identity resolved from the path; committed inventory lookup and reservation accounting use the same key.
  - `JournalCommittedDiskUsageTest.java`: commit `1cc869ab622a3092883aa43192d27ce648a19f6f`, blob `5a7cd961f63da2e357d5c1b20c2ed5ce81162980`. Added a regression covering the actual `unix:dev` value on Linux, equal keys for directories on the same device, nearest-existing-ancestor resolution for a not-yet-created journal path, stable equal-device keys, distinct keys for different device IDs, and fail-closed behavior on unsupported OSes.
- **Overlay disposition:** `apply-stages1-48.sh` already installs and `cmp`-verifies both modified canonical source files; no overlay-script change was needed.
- **Post-change source verification:** re-fetched both production files and the test file from the target branch. Confirmed the old `StoreKey.of(FileStore)` and `storeKey(FileStore)` APIs are absent, path-based identity is present, and the new test is invoked from the test main. Target branch HEAD is `1cc869ab622a3092883aa43192d27ce648a19f6f`; all three source/test commits are on `pnx-terra-standalone-integration`.
- **Verification still pending:** no post-change Java 25 compile, regression result, or full integration result has yet been observed. The same-device test uses two paths on one device; an actual privileged bind-mount test is not part of this harness. This implementation keys by Linux `st_dev`; separate quota domains sharing one device remain outside the certified envelope and require target-host mount/quota review in Stage 9/10. No live server was started.
- **Current disposition:** IMPLEMENTED + SOURCE-VERIFIED; BUILD/TESTS PENDING. Stage 1.3 remains IN PROGRESS; no Stage 1.4 transition.



### 2026-12-04 — LOG-0213 — Linux identity provider probe completed; Java 25 CI not yet attached to the new commit
- **UTC date:** 2026-12-04.
- **Стадия / мини-стадия:** 1 / 1.3 (post-implementation verification progress).
- **Local provider probe:** ran a standalone Java probe in the available Linux container using OpenJDK 21.0.12.1. `Files.getAttribute(tempDirectory, "unix:dev")` returned numeric value `27` of type `java.lang.Long`. This confirms the expected attribute shape on this Linux/JDK 21 provider only; it is not a Java 25 build/test result and does not replace the target JDK 25 CI.
- **Branch verification:** target branch HEAD is `3f38c03c005b1b531fbbdcbdaea726202f499339`; LOG-0210, LOG-0211 and LOG-0212 are present in the branch ledger. The implementation commits and test commit are ancestors of this HEAD.
- **CI status:** queried Actions runs for `pnx-terra-standalone-integration` and commit status for the code/test commit `1cc869ab622a3092883aa43192d27ce648a19f6f` and ledger HEAD `3f38c03c005b1b531fbbdcbdaea726202f499339`. No new run or status check is attached to these commits yet (`total_count=0`). Existing successful runs predate the Linux identity implementation and cannot certify it. Do not mark BUILD PASSED or TESTS PASSED for LOG-0212.
- **Current disposition:** Linux provider shape is locally PROBED on JDK 21; source remains IMPLEMENTED + SOURCE-VERIFIED; target Java 25 build/regression and full integration are PENDING. No live server was started. Stage 1.3 remains IN PROGRESS; no Stage 1.4 transition.



### 2026-12-04 — LOG-0214 — CI workflows restricted to the active integration branch
- **UTC date:** 2026-12-04.
- **Стадия / мини-стадия:** 1 / 1.3 (CI routing correction; does not advance the stage).
- **Target branch:** `pnx-terra-standalone-integration`.
- **Root cause found:** all three active workflow files were filtered to `R16`; build and test jobs also hard-coded checkout of `R16`. As a result, these workflows did not validate the current working branch.
- **Files changed:**
  - `.github/workflows/build.yml`: push and pull-request filters now target only `pnx-terra-standalone-integration`; build checkout uses the triggering PR head SHA or push SHA; concurrency/artifact labels updated. Manual dispatch is guarded so the job runs only when dispatched from the active branch.
  - `.github/workflows/test-required.yml`: push and pull-request filters now target only the active branch; candidate checkout uses the triggering PR head SHA or push SHA; concurrency label updated.
  - `.github/workflows/test-full-report.yml`: pull-request filter now targets only the active branch; candidate checkout uses the triggering PR head SHA or push SHA; report metadata and concurrency label updated.
  - `PNX-Terra-stages1-36-unified-candidate/validation/required-tests.yml`: declared branch changed from `R16` to the active branch so the required-test inventory assertion agrees with CI routing.
- **Commits:** build workflow `a455260d6ce8bf74e4180eb2f71b2ae9b6f4a9f8`; required tests workflow `26d596de0ffe8ce885a5551ba1143d3fd4ee3c4d`; full report workflow `6c47c24cb159cf926be7ebc5a6fdd1e66fdc1a13`; required-test inventory `afe77156947cb47f98dff4f5160514038af02933`.
- **Post-change fetch verification:** all four files were fetched again from the active branch. The three workflow files contain the active-branch trigger filters and no longer contain a hard-coded `ref: R16`; all candidate checkouts use the triggering commit expression. The required-test inventory declares the active branch.
- **Verification still pending:** no GitHub Actions run has yet been observed for these new commits. YAML parsing, workflow execution, Java 25 setup and actual build/test outcomes remain unverified. The build and test workflows still use Java 21 as their configured toolchain; Java 25 migration is a separate required decision/check and was not silently changed here.
- **Current disposition:** CI routing corrected and source-verified; workflow execution/build/tests PENDING. Stage 1.3 remains IN PROGRESS; no Stage 1.4 transition. No server was started.



### 2026-12-04 — LOG-0215 — All CI build and test workflows aligned to the active branch and Java 25
- **UTC date:** 2026-12-04.
- **Стадия / мини-стадия:** 1 / 1.3 (CI consistency correction; stage remains open).
- **Single target branch:** `pnx-terra-standalone-integration`.
- **Workflow files updated:**
  - `.github/workflows/build.yml`: push and pull-request base filters both target the active branch; candidate checkout remains pinned to the triggering PR head SHA or push SHA; manual dispatch job is allowed only from the active branch; Java toolchain set to Temurin 25.
  - `.github/workflows/test-required.yml`: push and pull-request base filters both target the active branch; candidate checkout uses the triggering PR head SHA or push SHA; Java toolchain set to Temurin 25.
  - `.github/workflows/test-full-report.yml`: push and pull-request base filters both target the active branch; manual dispatch job is allowed only from the active branch; candidate checkout uses the triggering PR head SHA or push SHA; Java toolchain set to Temurin 25; uploaded artifact renamed from the stale R16 label to `pnx-terra-integration-full-test-report`.
- **Branch alignment:** `PNX-Terra-stages1-36-unified-candidate/validation/required-tests.yml` already declares `pnx-terra-standalone-integration`; the required workflow asserts that exact branch.
- **Write commits:** build workflow `6a280c0115c4e4677ce19690a6bf130015de0fbd`; required workflow `72ec3699ce49c6cc765074b2a83a56ffe1e63fa0`; full-report workflow `09e296397df8ef39822482aa8ec33b9961dd88d5`; full-report manual-dispatch guard `3a080956dc5957eac67899d6cadd0fb27c0958e8`.
- **Verification still pending:** post-write fetch verification, YAML parser validation, Java 25 Gradle compatibility, and GitHub Actions run results. The workflows still build/test pinned upstream revisions; the candidate branch supplies the integration patches and test definitions. This does not change the pinned upstream dependency commits.
- **Current disposition:** CI configuration edits committed; runtime validation PENDING. Stage 1.3 remains IN PROGRESS; no Stage 1.4 transition. No server was started.


### 2026-12-04 — LOG-0216 — Active-branch CI inventory and first runtime dispatch audit (pre-change)
- **UTC timestamp:** 2026-12-04T01:32:00Z (repository audit session; timestamp rounded to minute).
- **Стадия / мини-стадия:** 1 / 1.3 (CI stabilization follow-up; pre-change audit).
- **Verified branch state:** active branch `pnx-terra-standalone-integration` exists. Its current HEAD is `ac2191411a4ac952f1017210035297e6d2cc10d0` (ledger LOG-0215 commit). No other branch was selected as a write target.
- **Workflow inventory:** 14 workflow YAML files exist under `.github/workflows`. The three primary workflows (`build.yml`, `test-required.yml`, `test-full-report.yml`) are filtered to push/PR events targeting the active branch, use the triggering PR head SHA or push SHA for candidate checkout, and configure Temurin Java 25. Their current blob IDs are build `60114361ec8c07a6736c572e978d0e638fa7b42a`, required tests `a3141a6d19ea86b9e30d263db02f53939fa83be8`, full report `17eeff63314f5d8e0f5bc98c09b8a9062030f043`.
- **Newly identified workflow-scope gaps:** `pnx-core-overlay-ci-v2.yml`, `pnx-core-standalone-overlay-ci.yml`, and `pnx-core-rebase-check.yml` accept manual dispatch without a job-level active-branch guard. The two overlay workflows also checkout the active candidate by branch name rather than the triggering commit SHA. `standalone-terra-compat.yml` accepts manual dispatch without an active-branch guard; its candidate checkout uses `github.sha` rather than the PR-head/push-SHA expression used by the primary workflows. These are configuration-scope/reproducibility gaps; no workflow was modified in this audit entry.
- **Baseline ambiguity retained:** the two overlay workflows and the rebase-check workflow checkout `pnx-core-standalone` as a baseline. This audit does not establish that branch as the intended latest server Core baseline for the current integration branch. It was not changed and no write was made to that branch. The failed overlay run below cannot be diagnosed from the available job metadata because its step details/log URL were not returned.
- **Gradle/toolchain evidence:** root `gradle/wrapper/gradle-wrapper.properties` pins Gradle `9.9.3` with SHA-256 `4f2135b741f272acc88c168a52202a0a63fceee0cd61ee753da79694cd2b1e4b`. This is a version declaration only; it is not proof that all upstream build plugins/dependencies work on Java 25. The primary workflows select Temurin 25. No local build was run in this audit.
- **Exact-HEAD Actions observation:** for HEAD `ac2191411a4ac952f1017210035297e6d2cc10d0`, GitHub Actions listed: required tests run `47243229000` IN PROGRESS; build run `47243228909` CANCELLED; full report run `47243228959` CANCELLED; standalone Core overlay compile run `47243229016` CANCELLED; PNX Core overlay CI v2 run `47243229107` FAILURE. The failed overlay job metadata did not expose steps/logs; the other cancelled jobs likewise do not establish a build/test result. Combined commit status returned no legacy statuses. Therefore no BUILD PASSED or TESTS PASSED claim is made for this HEAD at this checkpoint.
- **Prior evidence retained:** LOG-0207 records a successful exact-commit Core regression suite and full Core + Terra + adapter integration build for the earlier diagnostics test commit; it does not certify the newer CI-only workflow edits.
- **Pre-change disposition:** no source/workflow change in this audit. Next correction is limited to deterministic active-branch/manual-dispatch guards and candidate-SHA checkout in the three identified auxiliary workflows; baseline refs remain untouched pending an explicit, evidence-backed baseline decision. After each workflow change, append a separate ledger record before the next independent change.
- **Verification boundary:** SOURCE-AUDITED only. CI for current HEAD is mixed/pending and cannot yet certify the workflow configuration. No real PNX server was started; no runtime claim. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0217 — Auxiliary CI candidate pinning and manual-dispatch scope guards
- **UTC timestamp:** 2026-12-04T01:40:00Z (repository audit session; timestamp rounded to minute).
- **Стадия / мини-стадия:** 1 / 1.3 (CI stabilization change after LOG-0216).
- **Pre-change record:** LOG-0216 identified three auxiliary workflows with unguarded manual dispatch and branch-tip candidate checkout, plus one Terra integration workflow with unguarded manual dispatch and a non-PR-aware candidate ref. No workflow was edited before that finding was committed as `b54a8a25381f75939f3a8006a89108ee69f92aa4`.
- **Change A:** `.github/workflows/pnx-core-overlay-ci-v2.yml`; commit `e9dae7d15843d228c57667e270801b1572d7143b`; blob `6ac84f78cbe4154c841ce3972c5cff0c7cdcd6f7`. Added a job-level guard allowing manual dispatch only when `github.ref` is the active integration branch; candidate checkout now uses `github.event.pull_request.head.sha || github.sha`.
- **Change B:** `.github/workflows/pnx-core-standalone-overlay-ci.yml`; commit `762b2dc116765a13924e13ba39fb31bc22e01463`; blob `534f9142658fb779180d2c4e74de86b8a757d560`. Added the same manual-dispatch guard and exact triggering PR-head/push-SHA candidate checkout.
- **Change C:** `.github/workflows/pnx-core-rebase-check.yml`; commit `088efe5f444ad54e7e091427d72ab0528257abf5`; blob `ef25d8c428e93b69979f09b42e58fa03a6d266d0`. Added the same manual-dispatch guard and exact triggering PR-head/push-SHA candidate checkout.
- **Change D:** `.github/workflows/standalone-terra-compat.yml`; commit `b69fdb1915bcaca3b4ed71e3d2fca0fe0af04923`; blob `4aeb63d2e9d774b2c4d166af430c3bfb614f0d86`. Added the same manual-dispatch guard and changed candidate checkout from `github.sha` to the PR-head/push-SHA expression, so PR checks compile the intended candidate revision rather than an implicit merge ref.
- **Post-change fetch verification:** all four files were fetched again from the active branch. Each contains the expected active-branch manual-dispatch condition and PR-head/push-SHA checkout expression; no candidate checkout remains hardcoded to the branch tip. This verifies committed text, not Actions parser acceptance or job success.
- **Baseline verification:** the `pnx-core-standalone` branch currently points to `94366754702c88cdeea4a2f6316a6785c1099251`, matching the exact baseline SHA asserted by the overlay and Terra integration workflows. The baseline reference is therefore internally consistent at this checkpoint. No commit/write was made to `pnx-core-standalone`; no change was made to R16/R15.
- **Exact latest-HEAD CI dispatch:** new push runs are associated with candidate HEAD `b69fdb1915bcaca3b4ed71e3d2fca0fe0af04923`: full report `47243904318` PENDING; build `47243904282` PENDING; standalone overlay compile `47243904313` PENDING; PNX Core overlay CI v2 `47243904346` QUEUED; standalone Core + Terra integration `47243904423` PENDING; required tests `47243904386` PENDING. No conclusion is inferred from queued/pending states.
- **Remaining diagnosis:** the prior v2 overlay run `47243229107` failed, but the available GitHub job metadata did not expose its step list or logs. Its root cause remains UNKNOWN; do not treat the scope-guard change as a fix for that failure. The new exact-HEAD run `47243904346` is the next evidence source. The build/full-report cancellations on the prior HEAD likewise are not test/build failures and are not passes.
- **Verification boundary:** four workflow edits are IMPLEMENTED + POST-FETCH-VERIFIED. YAML parsing by a workflow parser, Java 25 end-to-end compatibility, and exact-HEAD CI outcomes remain PENDING. No real PNX server was started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0218 — CI cancellation cascade traced to ledger-only commits (pre-change)
- **UTC timestamp:** 2026-12-04T01:43:00Z (repository audit session; timestamp rounded to minute).
- **Стадия / мини-стадия:** 1 / 1.3 (CI stability audit; pre-change).
- **Observed sequence:** four workflow-only commits for LOG-0217 were pushed in rapid succession, followed by a ledger-only commit `dbaaff0fff45e26b1a1c7f9caffcb3d9286ae440`. The branch Actions history shows repeated builds/tests launched for each intermediate commit; older runs were marked CANCELLED while later runs for the same concurrency groups started. Examples include build/required/full-report runs for `e9dae7d1`, `762b2dc1`, `088efe5f`, and `b69fdb19`; the latest set was launched for `dbaaff0f`.
- **Root cause established from configuration and event history:** primary push workflows watch every push to the active branch and do not ignore `PROJECT_EXECUTION_LEDGER_10_STAGES.md`. Their concurrency groups use stable branch/workflow keys with `cancel-in-progress: true`, so documentation-only commits trigger unnecessary runs and supersede active runs. The two overlay push workflows have the same behavior. This explains the observed cancellation cascade; it is not evidence of a source compile/test defect.
- **Workflow exceptions already safe:** `standalone-terra-compat.yml` already ignores ledger-only changes. `pnx-core-rebase-check.yml` has a restrictive `paths` allowlist that does not include the ledger, so ledger-only commits do not trigger it.
- **Pre-change disposition:** add `paths-ignore: PROJECT_EXECUTION_LEDGER_10_STAGES.md` to push and pull-request triggers in the five active-branch workflows that currently react to every commit: `build.yml`, `test-required.yml`, `test-full-report.yml`, `pnx-core-overlay-ci-v2.yml`, and `pnx-core-standalone-overlay-ci.yml`. Preserve existing branch filters and existing path filters. Do not alter workflows that target R16 or the standalone Core branch.
- **Current run checkpoint before correction:** latest active-branch runs for commit `dbaaff0fff45e26b1a1c7f9caffcb3d9286ae440` were still queued/in progress or pending at the last poll; no final conclusion was available. These runs may be superseded by the corrective workflow commit and must not be reported as passes.
- **Verification boundary:** root cause is supported by workflow concurrency configuration plus repeated same-branch push/run/cancellation sequence. No workflow changed in this entry. Stage 1.3 remains IN PROGRESS; no Stage 1.4 transition.


### 2026-12-04 — LOG-0219 — Ledger-only pushes excluded from active-branch CI triggers
- **UTC timestamp:** 2026-12-04T01:46:00Z (repository audit session; timestamp rounded to minute).
- **Стадия / мини-стадия:** 1 / 1.3 (CI stability correction; post-change checkpoint).
- **Pre-change record:** LOG-0218 established that ledger-only pushes triggered all-commit workflows and caused active runs to be cancelled by later pushes through `cancel-in-progress: true` concurrency groups.
- **Change A:** `.github/workflows/build.yml`; commit `0b7df2f86b23c2d55134b8dc9713db7ab06ad6aa`; blob `42c941a2f45b40b928c01d833bb22f353333b429`. Added `paths-ignore: PROJECT_EXECUTION_LEDGER_10_STAGES.md` to both push and pull-request triggers.
- **Change B:** `.github/workflows/test-required.yml`; commit `ad0ebfec78cc2e2cd246187d0aa57260e04e2178`; blob `1c78f6b360242266da39a3ba8d901cb46782f259`. Added the same ignore rule to push and pull-request triggers.
- **Change C:** `.github/workflows/test-full-report.yml`; commit `38de303bd6e07437d85260f52daf97347a210e5f`; blob `1e78dd8ee1ac25213d147c4405784be79078da5d`. Added the same ignore rule to push and pull-request triggers.
- **Change D:** `.github/workflows/pnx-core-overlay-ci-v2.yml`; commit `106beb1e18a28e37ad238e845e0b5c7f07668c66`; blob `b8964387d9429266911b6be0b0c1126e08012280`. Added the ignore rule to its active-branch push trigger.
- **Change E:** `.github/workflows/pnx-core-standalone-overlay-ci.yml`; commit `0c36a0af74304b14c2b9216a572e0d0858db7151`; blob `3fee59b66c2ed6ce66a66fd68217f117fca68c09`. Added the ignore rule to its active-branch push trigger.
- **Existing safe filters preserved:** `standalone-terra-compat.yml` already ignores ledger-only changes; `pnx-core-rebase-check.yml` only triggers for its explicit patch/workflow path allowlist and therefore does not match the ledger. R16-only and standalone-Core-only workflows were not changed.
- **Post-change fetch verification:** all five modified workflows were fetched from the active branch. The three primary workflows each contain the ledger ignore rule under both push and pull_request (two occurrences each); both overlay workflows contain it under push (one occurrence each). All five retain the active branch filter. This confirms committed YAML text; it is not a substitute for an Actions workflow parser/runtime result.
- **Latest code commit and CI dispatch:** current code/workflow HEAD before this ledger entry was `0c36a0af74304b14c2b9216a572e0d0858db7151`. Its new runs were observed: PNX Core overlay CI v2 `47244130487` IN PROGRESS; build `47244130519` PENDING; standalone overlay compile `47244130396` QUEUED; Standalone Core + Terra integration `47244130411` PENDING; full report `47244130611` PENDING; required tests `47244130588` PENDING. These are not passes. Runs for immediately preceding commits were cancelled as expected while the workflow changes were still being pushed; the final commit's runs are the authoritative candidates.
- **Expected effect:** future ledger-only commits should no longer trigger these five workflows, preventing documentation updates from restarting/cancelling code validation. This effect is configuration-verified but has not yet been observed on a subsequent ledger-only commit.
- **Verification boundary:** IMPLEMENTED + POST-FETCH-VERIFIED; exact-HEAD Actions results and actual non-trigger behavior for a ledger-only commit remain pending. No PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0220 — Java 25 required-test compile exposed stale FileStore-key fixture call (pre-change)
- **UTC timestamp:** 2026-12-04T01:49:00Z (runner timestamps UTC; ledger checkpoint rounded to minute).
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0212 Linux device-key regression verification; pre-change diagnosis).
- **Exact CI evidence:** required-tests run `47244130588`, job `144742746424`, candidate commit `0c36a0af74304b14c2b9216a572e0d0858db7151`. Runner setup succeeded with Temurin `25.0.5`; required-test inventory validation, shell syntax verification, active patch parsing, Stage 37–42 fixture, and pinned Stage 1–47 patch application all passed. Failure occurred during Java compilation of platform-neutral regression tests before the test suite executed.
- **Compiler error:** `JournalDiskBudgetTest.java:61: error: incompatible types: FileStore cannot be converted to Path`. The failing expression passes `FileStore store` to `JournalCommittedDiskUsage.storeKey(...)`.
- **Current API contract:** LOG-0212 intentionally replaced descriptive `FileStore.name|type` identity with path-based Linux `unix:dev` identity. The current production method is `JournalCommittedDiskUsage.storeKey(Path)`; `JournalDiskBudget.StoreKey.of(Path)` also uses this path-based contract. A FileStore-only identity overload was intentionally removed to avoid reintroducing an ambiguous key.
- **Exact stale fixture:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java`, blob `ad57d24f88ecfd0b00683711cd2bb0d0833c34a5`, line 61: `inventory.bytesByStore().getOrDefault(JournalCommittedDiskUsage.storeKey(store), 0L)`. The fixture already has the registered journal root path at line 55 and can resolve the same device identity from that path.
- **Bounded correction:** replace only `storeKey(store)` with `storeKey(root)` in the test. Keep `FileStore store` for capacity/usable-space calculations; do not restore a FileStore overload or change production admission logic.
- **Other exact-HEAD CI:** required tests failed before executing regression suites. The standalone overlay, v2 overlay, build and full-report runs were still in progress at the last poll; Terra integration remained pending. No result from those jobs is inferred here.
- **Verification boundary:** Java 25 runtime/toolchain setup and early required workflow gates passed; regression compilation FAILED on one stale test call; no regression tests executed in this run. Production Linux identity implementation is not implicated by this type mismatch. No runtime server verification. Stage 1.3 remains IN PROGRESS.


### 2026-12-04 — LOG-0221 — JournalDiskBudget regression fixture migrated to path-based device key
- **UTC timestamp:** 2026-12-04T01:52:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source correction following LOG-0220).
- **Pre-change diagnosis:** LOG-0220 records the exact Java 25 compiler failure at `JournalDiskBudgetTest.java:61`: stale test code passed a `FileStore` to the new path-based `storeKey(Path)` API introduced by LOG-0212.
- **Changed source:** `PNX-Terra-stages1-36-unified-candidate/tests/org/powernukkitx/terra/crosschunk/journal/JournalDiskBudgetTest.java`; commit `d590132ecb0dbdb8fe5bc160a97b266a6e772654`; blob `95a7106572832cd4487d7cd748b785c13f3edbc4`.
- **Correction:** the committed-inventory lookup now calls `JournalCommittedDiskUsage.storeKey(root)`, using the already registered journal root path to resolve the same Linux device key. The `FileStore store` variable remains for total/usable capacity calculations. No production source, admission threshold or identity implementation changed.
- **Post-change fetch verification:** fetched the modified test from the active branch. Line 61 now uses `storeKey(root)`; no `storeKey(store)` call remains; `FileStore store = Files.getFileStore(root)` remains in place for capacity calculations.
- **Verification dispatch:** required-tests run `47244284500` is IN PROGRESS for exact source commit `d590132ecb0dbdb8fe5bc160a97b266a6e772654`; standalone overlay compile `47244284571` and Standalone Core + Terra integration `47244284633` are PENDING at the latest poll. No outcome is yet available.
- **Verification boundary:** IMPLEMENTED + POST-FETCH-VERIFIED. The previous required-test failure is corrected at source level, but the new exact-commit regression result remains pending. No runtime server verification. Stage 1.3 remains IN PROGRESS.


### 2026-12-04 — LOG-0222 — Java 25 build failure traced to Terra Gradle 8.12 runtime incompatibility (pre-change)
- **UTC timestamp:** 2026-12-04T01:55:00Z (runner timestamps UTC; ledger checkpoint rounded to minute).
- **Стадия / мини-стадия:** 1 / 1.3 (toolchain compatibility audit; pre-change diagnosis).
- **Exact CI evidence:** build run `47244130519`, job `144742751191`, candidate `0c36a0af74304b14c2b9216a572e0d0858db7151`. Temurin `25.0.5` setup succeeded. The build reached `validation/verify-upstream-build.sh`, downloaded and launched Terra's Gradle `8.12` wrapper, then failed while compiling the Gradle build script with `Unsupported class file major version 69` in Groovy semantic analysis. No Terra compile or package task started.
- **Pinned wrapper inventory:** PowerNukkitX at `c57499365737654eca32df008751ef6bca5af142` uses Gradle `9.7.1`; Terra at `016961c19c41c2501737599175937ae40699beb1` uses Gradle `8.12`; PNX-Terra adapter at `74318b4a1eae95322550f12d5eb8a76d92a93731` uses Gradle `8.13`. The current helper runs Terra, PNX and adapter Gradle wrappers under one inherited `JAVA_HOME` (Java 25).
- **Compatibility evidence:** official Gradle compatibility matrix states Java 25 is supported for running Gradle starting at `9.1.0`; Gradle 8.12 and 8.13 are below that runtime threshold. Gradle 9.1 release notes explicitly announce Java 25 runtime support. References: https://docs.gradle.org/current/userguide/compatibility.html and https://docs.gradle.org/9.1.0/release-notes.html .
- **Root cause:** CI incorrectly applies Java 25 as the Gradle runtime for all three upstream projects. Terra 8.12 fails exactly as expected for an unsupported Java 25 runtime; adapter 8.13 is also below the documented Java 25 threshold. The PNX wrapper 9.7.1 is new enough for Java 25. This is a mixed-toolchain orchestration defect, not evidence that the Terra/adapter source itself is incompatible with Java 25 bytecode or server runtime.
- **Existing proven pattern:** `standalone-terra-compat.yml` already installs both Java 25 for standalone Core and Java 21 for Terra 6.6.1. This is consistent with the required split. Do not upgrade or rewrite pinned upstream wrapper files merely to force all projects onto one daemon JDK.
- **Bounded correction plan:** install both Temurin 21 and 25 in the primary build and full-report workflows. In `verify-upstream-build.sh`, run Terra Gradle 8.12 and adapter Gradle 8.13 with `JAVA_HOME_21_X64`, while running PNX Gradle 9.7.1 with `JAVA_HOME_25_X64`. In full-report tests, run Terra/adapter tests on Java 21 and PNX tests on Java 25. Keep Java 25 as the PNX/Core and server target; do not change pinned upstream wrapper distributions.
- **Other CI evidence:** required-tests run `47244130588` failed earlier at a separate stale test call (LOG-0220). Its replacement source commit `d590132ecb0dbdb8fe5bc160a97b266a6e772654` has fresh required/overlay/integration runs pending. The Java 25 toolchain itself installed successfully in the required job.
- **Verification boundary:** build FAILED before any upstream compile task; exact failure is explained by official Gradle runtime compatibility. No Terra/PNX/adapter build pass or test pass is claimed. No live server started. Stage 1.3 remains IN PROGRESS.


### 2026-12-04 — LOG-0223 — Mixed JDK execution wired to pinned Gradle wrappers
- **UTC timestamp:** 2026-12-04T01:58:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (toolchain correction after LOG-0222).
- **Pre-change diagnosis:** LOG-0222. The exact build log showed Terra's pinned Gradle 8.12 failing under Java 25 with unsupported class-file major 69. The PNX wrapper is Gradle 9.7.1 and can run on Java 25. The pinned adapter wrapper is Gradle 8.13, below Java 25 runtime support.
- **Compatibility refinement from existing implementation:** inspected `verify-standalone-core-build.sh`, which already runs Terra with Java 21 and standalone Core with Java 25, then invokes the adapter build using the PNX Gradle wrapper. Reusing the PNX wrapper for adapter compilation avoids running adapter Gradle 8.13 on Java 25 and keeps adapter on the same supported Gradle runtime as the Core dependency build.
- **Change A:** `PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh`; commit `b1bdcdd4f12767e8e42391dce0ec47353425e9cb` then refined by commit `d80c8fc937d1043809e0a2b4fb9a8fdad3f2ddcd`; final blob `52f886312a2dca5e73b874d7e1f4a86a7effffb4`. The helper now requires both `JAVA_HOME_21_X64` and `JAVA_HOME_25_X64`, runs Terra's Gradle 8.12 wrapper with Java 21, runs PNX's Gradle 9.7.1 wrapper with Java 25, and builds the adapter through the PNX Gradle 9.7.1 wrapper with Java 25.
- **Change B:** `.github/workflows/build.yml`; commit `851ea90c391ca992dd16e1b911dfb669ac6a9277`; blob `a875e25055f36d749f371949ad667e43503c0640`. Added a Temurin Java 21 setup alongside Java 25 so both `JAVA_HOME_21_X64` and `JAVA_HOME_25_X64` are available to the build helper.
- **Change C:** `.github/workflows/test-full-report.yml`; commit `37cb3dbf9afffd9fbcd97e0b4ed9390de72c3b95`, then refined by `0ecfcd5c57b3364377f170fad9899418ce057587`; final blob `6101018509cdf33065c144ed37ac8c1f95b4543d`. Added Java 21 setup alongside Java 25; full Terra tests run with Java 21; PNX tests run with Java 25; adapter tests use the PNX Gradle 9.7.1 wrapper with Java 25. The report's adapter command description was updated to match.
- **Post-change fetch verification:** fetched the helper and both workflow files. The helper explicitly requires both JDK environment variables, selects Java 21 for Terra and Java 25 for PNX/adapter, and no longer invokes Terra/adapter's older wrappers under Java 25. Both workflows set up Temurin 21 and 25. The full-report test commands use the intended per-project runtime.
- **No upstream wrapper mutation:** pinned PowerNukkitX/Terra/adapter commits and their checked-in Gradle wrapper files were not changed. The server/PNX Core target remains Java 25; Java 21 is limited to the Terra 6.6.1 Gradle 8.12 build/test runtime.
- **Exact latest-HEAD verification pending:** current candidate HEAD is `0ecfcd5c57b3364377f170fad9899418ce057587`. New Actions runs: build `47244524250` PENDING; standalone overlay compile `47244524274` QUEUED; PNX Core overlay CI v2 `47244524278` QUEUED; Standalone Core + Terra integration `47244524292` PENDING; required tests `47244524314` QUEUED; full upstream report `47244524244` PENDING. Earlier runs for intermediate commits were cancelled by later pushes and are not final evidence.
- **Verification boundary:** IMPLEMENTED + POST-FETCH-VERIFIED. The Java 25 / Gradle 8.12 failure is addressed by selecting a supported runtime per pinned wrapper, but exact-HEAD build and test outcomes remain PENDING. No live PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0224 — Latest exact-HEAD CI failures audited (pre-change)
- **UTC timestamp:** 2026-12-04T11:05:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0223 verification and failure diagnosis; pre-change record).
- **Verified target:** only `pnx-terra-standalone-integration`; branch HEAD at audit start: `665b3dfbaa65f187c73f3dd2256380e2d381b789` (LOG-0223 ledger commit). No writes to R16, R15 or `pnx-core-standalone`.
- **CI event scope:** the current branch HEAD is a ledger-only commit, so the configured `paths-ignore` correctly produced no push workflow runs for that documentation-only SHA. The latest code-triggered candidate remains `0ecfcd5c57b3364377f170fad9899418ce057587`.
- **Exact candidate runs:** build `47244524250` FAILED; required tests `47244524314` FAILED; full-report workflow run `47244524244` has workflow-level conclusion SUCCESS only because its job is `continue-on-error: true`, while the job itself FAILED. The full Gradle test step was SKIPPED because upstream packaging failed. Overlay compile `47244524274`, Core overlay CI v2 `47244524278`, and standalone Core + Terra integration `47244524292` completed SUCCESS. These successes do not replace the failed primary build/required gates.
- **Build failure diagnosis:** the Terra Gradle 8.12 build now completes successfully under Java 21, and the workflow sets up both Java 21 and 25. The next step in `verify-upstream-build.sh` applies the pinned PNX protocol/camera compatibility migration. Its Python edit of PNX `build.gradle.kts` exits with `Expected exactly one explicit libdatachannel Java wrapper dependency`. The failing check is the helper's post-edit literal-count assertion at lines 148–163; PNX compilation and adapter compilation are not reached. The exact source state that caused the assertion is not captured in the log, so whether the count was zero or greater than one remains UNKNOWN. Do not label the JDK split itself as failed; Terra build passed.
- **Required runtime-contract failure diagnosis:** required inventory, shell syntax, patch parsing, Stage 37–42 fixture, Stage 1–47 patch application, platform-neutral regression suites, PNX delegate contract, and PNX block-entity contract all PASSED. The runtime contract step FAILED at Java compilation because its broad `find "$ROOT/source" "$ROOT/tests"` includes platform-bound files not excluded by its legacy filter. Compiler output identifies accidental inclusion of `PNXItemHandle`, `PNXBlockType`, `PNXProtoWorld`, `PNXEntityType`, `PNXItemDelegate`, `PNXBiomeDelegate`, `PNXItemMeta`, `PNXEnchantmentDelegate`, `PNXDamageableItemMeta`, `PNXItemStack`, `PNXPlatform`, `TerraPlugin`, and `PNXAdapter`; their real PNX/Terra dependencies are not part of this stub-only runtime harness. This is a source-selection defect in the test script, not evidence that the actual adapter compile failed. Entity-spawn, Stage 35/36 lifecycle, mob optimization and targeted villager tests were skipped due to fail-fast sequencing.
- **Pre-change disposition:** (A) make the runtime-contract compilation scope explicit and exclude platform-bound adapter sources while retaining the two intended lifecycle test entry points; (B) make the libdatachannel dependency migration idempotent and validate its exact final dependency state with diagnostics that print observed count and relevant declarations. Preserve the pinned upstream refs and do not upgrade upstream wrappers. Record each source change in a separate ledger entry before the next independent change.
- **Verification boundary:** diagnostic evidence confirmed; both primary gates remain FAILED at candidate `0ecfcd5`. No successful full upstream package/test result for that candidate. No real PNX server was started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0225 — Runtime contract harness source scope corrected
- **UTC timestamp:** 2026-12-04T11:08:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source change following LOG-0224).
- **Pre-change diagnosis:** LOG-0224 showed that the stub-only runtime contract harness was compiling 13 production PNX/Terra binding classes whose real upstream APIs are intentionally absent from the narrow stub classpath.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-contract-compile.sh`; final source commit `3c1ceac471c2d2d5a799b87d7fefc8a97fa44e48`; final blob `5171a7949e9504f9279c6d0038833a76f0d8c2d4`. An intermediate malformed edit was immediately replaced before any CI run; the final file was fetched and inspected after correction.
- **Correction:** retained the harness's existing lifecycle/journal source filters and added explicit exclusions for the 13 platform-bound classes named by the compiler log: `PNXItemHandle`, `PNXBlockType`, `PNXProtoWorld`, `PNXEntityType`, `PNXItemDelegate`, `PNXBiomeDelegate`, `PNXItemMeta`, `PNXEnchantmentDelegate`, `PNXDamageableItemMeta`, `PNXItemStack`, `PNXPlatform`, `TerraPlugin`, and `PNXAdapter`. The real integration build remains responsible for compiling those production bindings against the actual pinned Core/Terra dependencies.
- **Post-change fetch verification:** fetched the final script from the active branch; all 13 exclusions are present and the script terminates with the original javac invocation plus the two intended lifecycle test entry points. No production Java source or API was changed.
- **Verification status:** IMPLEMENTED + POST-FETCH-VERIFIED. Shell syntax and the exact-HEAD runtime contract execution are pending the new required-tests run; no test pass is claimed yet.
- **Remaining Stage 1.3 blockers:** the independent build failure in `verify-upstream-build.sh` (libdatachannel dependency migration assertion) remains open and is not changed by this entry.
- **Verification boundary:** no server runtime. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0226 — LibDataChannel dependency migration made deterministic and idempotent
- **UTC timestamp:** 2026-12-04T11:12:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source change following LOG-0224 build diagnosis).
- **Pre-change diagnosis:** LOG-0224. The integration build completed Terra 6.6.1 on Java 21 but stopped in the PNX compatibility helper's dependency normalization assertion. The prior assertion reported only that the expected explicit wrapper count was not one and did not reveal the observed declarations.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh`; initial implementation commit `a08256c9677e37136112db064d1845e549884b18`, regex escaping correction commit `648db7db8526cda544f8a6801e47e42b7d1a34dc`; final blob `6c4065fad2aeca0cd48268905ced0daeae9de269`.
- **Correction:** replaced the brittle one-shot string replacement/count check with a deterministic normalizer. It requires exactly one NetherNet bundle declaration, rewrites it to exclude the transitive `libdatachannel-java` edge, removes any existing direct wrapper declarations regardless of version, inserts exactly one pinned `0.24.6.0-SNAPSHOT` declaration, and reports the observed declarations if the postcondition fails. This makes reruns safe after a transient failure and avoids silently accepting duplicate wrappers.
- **Post-change fetch verification:** fetched the final helper from the active branch and confirmed the regex matches the bundle declaration, old direct wrapper lines are normalized, the diagnostic includes observed declarations, and the file write occurs only after the final count assertion. No pinned upstream source or wrapper ref changed.
- **Verification status:** IMPLEMENTED + POST-FETCH-VERIFIED. The helper has not yet been executed against the actual pinned checkout after this change; the next exact-HEAD build run is required before claiming the dependency normalization or full package build passes.
- **Other open gate:** runtime-contract harness source selection was corrected separately in LOG-0225; its exact-HEAD required-test result is still pending.
- **Verification boundary:** no PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0227 — Latest post-fix CI failures diagnosed (pre-change)
- **UTC timestamp:** 2026-12-04T11:25:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (verification of LOG-0225/0226 changes; pre-next-change record).
- **Exact source candidate:** `648db7db8526cda544f8a6801e47e42b7d1a34dc`.
- **Workflow outcomes:** build run `47322531334` FAILED; required-tests run `47322531245` FAILED; full-report run `47322531300` still IN PROGRESS at audit time; Core overlay CI v2 `47322531226` SUCCESS; standalone Core overlay compile `47322531184` SUCCESS; standalone Core + Terra integration `47322531209` SUCCESS. The latter three successes are separate checks and do not satisfy the primary package/required-test gates.
- **Build exact failure:** job `145005376806` successfully checked out all pinned inputs, installed Java 25 and Java 21, applied the R5 and villager patches, and started Terra/PNX/adapter compilation. The pinned PNX Gradle build then failed while configuring `:buildSrc`: Kotlin Gradle plugin/stdlib/BOM `2.0.21` resolution was throttled with HTTP 429 from `repo.maven.apache.org`. This is a repository-resolution/rate-limit failure, not a source compile diagnostic and not a failure of the LibDataChannel normalizer. Existing helper mirror insertion covers PNX root settings but not PNX's independent `buildSrc` build. The current helper does add the Google Maven Central mirror to Terra buildSrc, demonstrating the required local pattern.
- **Required-tests exact failure:** job `145005377168` passed input/inventory validation, shell syntax, patch parsing, Stage 37–42 fixture, Stage 1–47 patch application, and every platform-neutral regression test (including journal disk budget and lifecycle-related suites) before failing at runtime-contract javac. The previous LOG-0225 source filter removed platform-bound PNX/Terra binding classes but the harness also needs the platform-neutral `org.powernukkitx.level.generator.ChunkGenerationState` enum referenced by `PnxGenerationJournalRuntime`. Its stub tree currently has no `generator` package and its Level stub lacks `requestChunkGenerationToState(...)`. The error is two unresolved references at import line 4 and call line 239. This is an incomplete stub contract, not evidence that the actual adapter build failed.
- **Pending evidence:** full-report run `47322531300` was still executing its evidence-finalization step; its upstream compile step had already failed. Do not treat workflow-level success (if reported later) as a successful Gradle test run unless its job/step result confirms it.
- **Next bounded changes:** (A) extend runtime harness stubs with `ChunkGenerationState` and the Level method signature actually used by `PnxGenerationJournalRuntime`, then rerun the exact required gate; (B) extend the pinned PNX dependency-mirror setup to its separate `buildSrc` repository/plugin resolution so Maven Central 429 can be avoided, then rerun the exact package build. Keep all upstream refs pinned; do not mask dependency resolution failures with `continue-on-error`.
- **Verification boundary:** LOG-0225 and LOG-0226 source changes are present, but neither primary gate is green yet. No PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0228 — Runtime contract stub now models chunk-generation boundary API
- **UTC timestamp:** 2026-12-04T11:28:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source change following LOG-0227).
- **Pre-change diagnosis:** LOG-0227. The narrowed runtime harness no longer compiles unrelated platform bindings, but `PnxGenerationJournalRuntime` legitimately references the platform-neutral `ChunkGenerationState.NEEDS_POPULATION` and `Level.requestChunkGenerationToState(...)`. The minimal stub tree lacked both symbols, causing two javac unresolved-reference errors.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-contract-compile.sh`; commit `f48ec0bd5f16a80b9e0ed733bfdcb5f4455b4a21`; final blob `253eeefffbc3095dc931704f44841b5d788127c1`.
- **Correction:** added a minimal `org.powernukkitx.level.generator.ChunkGenerationState` enum containing the exact `NEEDS_POPULATION` state referenced by production runtime code, and added the matching `Level.requestChunkGenerationToState(int,int,ChunkGenerationState)` stub returning a completed future of the harness's `IChunk` type. The stub API matches the production call's compile-time contract without simulating actual PNX generation.
- **Post-change fetch verification:** fetched the final script and confirmed the generator package directory, enum and method signature are present. The existing production source selection and lifecycle test entry points remain unchanged.
- **Verification status:** IMPLEMENTED + POST-FETCH-VERIFIED. Exact-HEAD javac and runtime lifecycle test execution are pending a new required-tests run; no pass is claimed yet.
- **Other open gate:** PNX Gradle dependency resolution still fails intermittently with Maven Central HTTP 429 as recorded in LOG-0227. This change does not affect that independent build issue.
- **Verification boundary:** no server runtime. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0229 — Upstream build retries transient Maven/HTTP failures
- **UTC timestamp:** 2026-12-04T11:32:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source change following LOG-0227 build diagnosis).
- **Pre-change diagnosis:** LOG-0227. The PNX Gradle build failed during `:buildSrc` configuration because Kotlin plugin dependencies were rate-limited by Maven Central with HTTP 429; no PNX source compilation failure was reported. The standalone build helper already has a bounded retry implementation for this exact class of transient repository/network errors.
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh`; commit `eddb7e12c3e08793257921e6443890a5766e3bea`; final blob `e4ce64fcb955f360f2c8fd2d4ebac5204c77a0c1`.
- **Correction:** ported the bounded three-attempt Gradle retry helper into the unified upstream build script. It retries only recognized transient HTTP 429/502/503/504, gateway, timeout, connection-reset and DNS failures; subsequent attempts add `--refresh-dependencies` and use bounded backoff. Terra, PNX and adapter Gradle invocations all use the helper. Non-transient compilation/configuration errors fail immediately. Existing Java 21/25 runtime selection, upstream refs and dependency pinning are unchanged.
- **Post-change fetch verification:** fetched the final helper and confirmed retry coverage for Terra, PNX and adapter commands, the HTTP 429 matcher, and the original pinned Terra/adapter refs. This does not claim that a future retry will necessarily succeed if Maven Central remains throttled.
- **Verification status:** IMPLEMENTED + POST-FETCH-VERIFIED. Bash syntax and exact-HEAD CI execution are pending the new run.
- **Other open gate:** LOG-0228 added the missing runtime contract stubs; exact-HEAD required-tests execution remains pending.
- **Verification boundary:** no server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0230 — Exact-source CI re-dispatched after LOG-0228/0229
- **UTC timestamp:** 2026-12-04T11:38:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change verification checkpoint).
- **Branch:** `pnx-terra-standalone-integration`; source changes under test are committed through `eddb7e12c3e08793257921e6443890a5766e3bea`. Ledger checkpoint HEAD before this entry: `a7a15ea7f1c29b9efe1ef1a94f08cb6544a4fd40`.
- **New exact-source workflow runs:** build `47325146274`; required tests `47325146374`; full upstream report `47325146229`; PNX Core overlay CI v2 `47325146196`; standalone Core overlay compile `47325146206`; standalone Core + Terra integration `47325146415`.
- **Latest observed state:** build and full-report jobs have completed checkout, Java 21/25 setup and patch-application steps and are executing `Compile and package Terra, PNX and adapter`; required-tests has completed input validation, shell syntax, patch parsing, Stage 37–42 fixture, Stage 1–47 patch application and is executing platform-neutral regression suites. The two primary jobs have not yet reached final conclusions. Core overlay and standalone integration jobs remain separate supporting checks.
- **Interpretation:** these are the first non-cancelled runs that include both LOG-0228 runtime stub changes and LOG-0229 bounded transient-network retries. No result from earlier runs is substituted for these exact-source runs.
- **Verification boundary:** pending; no build/test pass claimed. No PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0231 — Required runtime harness failed on absent cgroup interface (pre-change)
- **UTC timestamp:** 2026-12-04T11:30:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (verification of LOG-0228/0229 exact-source runs; pre-change record).
- **Exact source under test:** `eddb7e12c3e08793257921e6443890a5766e3bea`; required workflow run `47325146374`, job `145014407613`.
- **Observed results:** input validation, required-test inventory, shell syntax, patch parsing, Stage 37–42 fixture, Stage 1–47 patch application, all platform-neutral regression tests, and `LevelLifecycleHooksTest` passed. The runtime contract then failed in `JournalHeapBudget.cgroupAvailableBytes()` with `IOException: Container cgroup memory limit/current interface is unavailable`; the exception propagated through `JournalHeapBudget.reserve` and `JournalMaintenanceGate.acquireInternal` during `PnxGenerationJournalRuntimeLifecycleTest`. This is a harness environment precondition, not a compile/API error.
- **Root cause confirmed from source:** `JournalHeapBudget` intentionally fails closed if neither cgroup v1 nor v2 memory files are exposed. It has a narrowly named test-only override, system property `pnxterra.journal.heap.testOnlyAllowHeapOnly`, which permits JVM-heap-only budgeting when no cgroup interface exists. The test harness currently invokes the test JVM without that property.
- **Required correction:** pass the explicit test-only property to the harness JVM invocation. Do not weaken production default behavior, change the cgroup fail-closed policy, or set this property in the server/runtime configuration.
- **Build gate status:** build run `47325146274` was still in progress at the time of this record; full-report run `47325146229` was also in progress. No final upstream package outcome can be stated yet.
- **Verification boundary:** this entry records evidence only; no source changed here. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0232 — Runtime harness uses explicit heap-only test mode when cgroups are absent
- **UTC timestamp:** 2026-12-04T11:31:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source change following LOG-0231).
- **Changed file:** `PNX-Terra-stages1-36-unified-candidate/validation/run-runtime-contract-compile.sh`; commit `cc21283450692812333130d48caed93e6721a3f7`; final blob `9e4d760945872c84335120d5b47060c05d74206d`.
- **Correction:** added `-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true` only to the standalone Java invocation of `PnxGenerationJournalRuntimeLifecycleTest`. This uses the existing explicit test-only escape hatch in `JournalHeapBudget` when the CI runner does not expose cgroup memory files. The javac compile remains unchanged.
- **Production safety:** no production Java source, cgroup detection, fail-closed behavior, heap admission algorithm, server JVM options, or Gradle runtime flags were changed. The property is not added to build workflows or server configuration.
- **Post-change fetch verification:** fetched the script from the active branch and confirmed the property is attached to exactly the runtime lifecycle test JVM invocation.
- **Verification status:** IMPLEMENTED + POST-FETCH-VERIFIED. Exact-source required-tests run is pending; no test pass is claimed yet.
- **Other open gate:** the upstream package build and full-report runs from LOG-0230 were still in progress at the time of this change; their terminal outcomes must be inspected separately.
- **Verification boundary:** no server runtime. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0233 — Exact-source validation queued after runtime harness correction
- **UTC timestamp:** 2026-12-04T11:33:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change verification checkpoint).
- **Source commit under test:** `cc21283450692812333130d48caed93e6721a3f7` (includes LOG-0232 test-only JVM flag correction).
- **Exact-source GitHub Actions runs:** build `47325695965`; required tests `47325695951`; full upstream report `47325695930`; Core overlay CI v2 `47325695888`; standalone Core overlay compile `47325695936`; standalone Core + Terra integration `47325696007`.
- **Observed state at 2026-12-04T11:33Z:** required tests had started and were running input/inventory validation; build had started checkout; Core overlay and standalone Core overlay compile were running. Full-report and standalone Core + Terra integration had not yet exposed jobs. No terminal outcome for any primary gate was available at this checkpoint.
- **Previous candidate disposition:** run `47325146274` was cancelled by the subsequent push before final result; full-report run `47325146229` was still executing its evidence-finalization step. The previous required-tests run `47325146374` failed only at runtime lifecycle due to missing cgroup files, diagnosed in LOG-0231 and corrected in LOG-0232.
- **Next verification:** poll all six exact-source runs; inspect job-level conclusions and logs for any remaining failure. Do not equate workflow-level success with success of a `continue-on-error` job. If required-tests passes, verify the previously skipped entity-spawn, Stage 35/36 lifecycle, mob optimization and villager tests have actually run. If build passes, verify Terra, PNX and adapter packaging plus artifact/JAR validation.
- **Verification boundary:** pending; no build/test pass claimed. No live PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0234 — Required tests passed on exact source commit; build gates still running
- **UTC timestamp:** 2026-12-04T11:40:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (exact-source verification of LOG-0232).
- **Exact source commit under test:** `cc21283450692812333130d48caed93e6721a3f7`.
- **Required-tests workflow:** run `47325695951`, job `145016183143`, terminal conclusion `success`.
- **Step-level evidence:** all steps completed successfully, including repository input/inventory validation, shell syntax, patch parsing, Stage 37–42 fixture, Stage 1–47 patch application, platform-neutral regression suites, PNX delegate contract, block-entity contract, runtime contract, entity-spawn contract, Stage 35/36 entity lifecycle API, mob optimization regression checks, Camera API compatibility migration, Maven Central mirror configuration for PNX Gradle plugin resolution, and targeted villager trade regression test.
- **Interpretation:** the test-only cgroup override from LOG-0232 resolved the previous harness-only lifecycle failure. Production fail-closed cgroup behavior was not changed. All previously identified fail-fast-skipped test groups were reached and passed in this run.
- **Other exact-source workflows at this checkpoint:** standalone Core overlay compile run `47325695936` SUCCESS. PNX Core overlay CI v2 run `47325695888` still IN PROGRESS at platform-neutral regression suites. PNXRTP build/JAR run `47325695965` still IN PROGRESS at “Compile and package Terra, PNX and adapter”; JAR collection, ConfigPack assembly, JNI audit and artifact upload had not yet run. Standalone Core + Terra integration run `47325696007` IN PROGRESS during initial checkout. Full upstream test report run `47325695930` remained PENDING with no jobs exposed.
- **Verification boundary:** required-tests gate PASSED for this exact source commit; package/build, full-report, Core overlay CI and standalone integration gates remain pending. No server runtime has been started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0235 — Pinned PNX/adapter compile moved to JDK 21 after JDK 25 Lombok failure
- **UTC timestamp:** 2026-12-04T12:05:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI failure diagnosis and bounded build-toolchain correction).
- **Exact source under review:** `cc21283450692812333130d48caed93e6721a3f7`; active branch `pnx-terra-standalone-integration`.
- **Observed CI:** build run `47325695965` failed at PNX `:compileJava`; full-report run `47325695930` failed in its compile/package gate and consequently skipped the full Gradle test-suite step. Logs show Lombok annotation processor initialization failing with `NoSuchFieldException: com.sun.tools.javac.code.TypeTag :: UNKNOWN` under JDK 25. This is a pinned upstream Lombok/Javac compatibility failure, not a Terra content-pack failure.
- **Separate successful evidence:** required tests `47325695951` PASSED; standalone Core overlay compile `47325695936` PASSED; PNX Core overlay CI v2 `47325695888` PASSED. Standalone Core + Terra integration `47325696007` PASSED and uploaded artifact `pnx-terra-standalone-integration` (artifact ID `15837776475`, 112,650,302 bytes; SHA-256 `829cd77e61373f4b56fa9af244c588a3e4f7a6b54c6aba4f2fd766a1b3b86b20`).
- **Changed files:** `PNX-Terra-stages1-36-unified-candidate/validation/verify-upstream-build.sh` and `.github/workflows/test-full-report.yml`.
- **Correction:** PNX and adapter Gradle compilation/test execution now use the installed JDK 21 toolchain, compatible with the pinned upstream Lombok processor. Terra remains on JDK 21. JDK 25 remains installed and available for server runtime; this change does not alter server launch/runtime Java configuration or bytecode/runtime requirements. No production source or Lombok dependency was modified.
- **Commits:** build helper `f87be99f404e0a1ce85a85e64c8b8dc9b72173ca`; full-report workflow `5f733cd62630aabdf717ec516ad2640f0ff70c11`.
- **Post-write source verification:** fetched both changed files from the active branch; confirmed `PNX_JAVA_HOME=JAVA_HOME_21_X64`, explicit JDK 25 Lombok compatibility note, and JDK 21 selection for PNX/adapter full-test invocations.
- **Next gate:** run exact-HEAD CI on the latest active branch HEAD. Verify PNX compilation first; if it passes, inspect adapter compilation independently. Full Gradle tests are not yet certified.
- **Verification boundary:** no server runtime. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0236 — Post-JDK21 CI: upstream adapter classpath still lacks PNX generation API
- **UTC timestamp:** 2026-12-04T13:10:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (exact-source CI diagnosis after LOG-0235).
- **Source commit under test:** `5f733cd62630aabdf717ec516ad2640f0ff70c11`.
- **CI results:** required tests `47336098568` PASSED; PNX Core overlay CI v2 `47336098708` PASSED; standalone Core overlay compile `47336098742` PASSED; standalone Core + Terra integration `47336098833` PASSED. Main build `47336098627` FAILED. Full-report run `47336098756` has workflow conclusion success but job conclusion failure; its full-test step was skipped, so no full upstream test pass is certified.
- **Failure evidence:** JDK 21 eliminated the previous Lombok/Javac TypeTag UNKNOWN error. PNX upstream buildForGithubAction and publishToMavenLocal completed successfully, but adapter compileJava cannot resolve PNX API types including ChunkGenerationDependency, ChunkGenerationState, ChunkGenerationTask, Level, and PNX block/entity/NBT packages. The helper supplies $PNX/build/powernukkitx.jar as the adapter compileOnly file dependency. This indicates the ordinary upstream PNX build artifact/classpath is not the same API surface as the separately successful standalone Core + Terra overlay integration build.
- **Workflow report caveat:** full-report job-level continue-on-error allows workflow conclusion success despite job failure. Treat job conclusion and test step outcome as authoritative; full Gradle test suites did not run.
- **Current diagnosis:** main packaging path compiles the adapter against a PNX artifact that does not contain the generation API expected by this adapter revision. Do not paper over this by adding stubs or excluding production adapter classes. The successful standalone Core + Terra integration workflow is the evidence-backed build path to compare and align with.
- **No production source changes made in this checkpoint.** No server runtime started.
- **Next action:** compare the standalone Core + Terra integration workflow's exact Core overlay source/build/artifact wiring against build.yml and verify-upstream-build.sh; make the main build consume the same verified standalone Core output/API or explicitly split unsupported packaging path. Then rerun exact-HEAD build and full-report gates.
- **Status:** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0237 — Main build path diverges from the verified standalone Core baseline
- **UTC timestamp:** 2026-12-04T16:38:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI failure root-cause confirmation; pre-change record).
- **Branch / inspected HEAD:** `pnx-terra-standalone-integration` / `64c772c52e4492a2b315b430a787868d6ff0a6e7`. The branch currently reports `protected=false`; no branch-protection change was made.
- **Exact-source CI inspected:** build run `47336098627`, job `145051740411`; full-report run `47336098756`, job `145051741927`; standalone Core + Terra integration run `47336098833`, job `145056542012`.
- **Failure evidence:** the main build successfully compiles/publishes the pinned upstream PNX checkout at `c57499365737654eca32df008751ef6bca5af142`, then fails adapter `:compileJava` because its compile classpath lacks PNX packages and generation API symbols (including `ChunkGenerationDependency`, `ChunkGenerationState`, `ChunkGenerationTask`, `org.powernukkitx.block`, `org.powernukkitx.entity`, and related types). The full-report job has the same classpath failure and skips all upstream Gradle test suites; workflow-level success is not a pass because the job conclusion is failure.
- **Positive comparison evidence:** standalone integration run `47336098833` checks out the explicit Core baseline `94366754702c88cdeea4a2f6316a6785c1099251`, applies the same Stage 1–48 integration overlay, and successfully completes Core build, adapter compile, JAR collection, ConfigPack packaging, bounds catalog JAR validation (minimum 228), deployment-layout/config preservation checks, and artifact upload. Its build helper compiles Core on Java 25 and pins adapter Lombok to 1.18.48.
- **Root cause:** the main build and standalone integration workflows do not build against the same PNX Core source baseline. Main build uses the older upstream PNX ref `c574993...`; the verified integration workflow uses the standalone Core baseline `943667...`, which supplies the API surface required by the adapter. Changing Java 21/25 alone did not resolve this mismatch.
- **Required correction:** align the main build/JAR and full-report workflows with the verified standalone Core baseline and its exact build helper/toolchain. Preserve real production adapter classes; do not add compile stubs, exclude adapter sources, or treat workflow-level `success` as evidence when the job failed. Re-run exact-HEAD build, inspect job-level conclusions, and require the full Gradle test step to execute before claiming full-test success.
- **No source or workflow changes made in this entry.** No PNX server started.
- **Verification boundary:** diagnosis is evidence-backed; corrective workflow change and exact-HEAD rerun are pending. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0238 — Main build and full-report workflows aligned to verified standalone Core
- **UTC timestamp:** 2026-12-04T16:42:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI workflow correction following LOG-0237).
- **Changed files:** `.github/workflows/build.yml`; `.github/workflows/test-full-report.yml`.
- **Correction:** both workflows now check out the verified standalone Core baseline `94366754702c88cdeea4a2f6316a6785c1099251` from this repository, invoke `apply-stages1-48.sh --standalone-core`, and use `validation/verify-standalone-core-build.sh`. Removed the separate PNX mob-optimization application step because the verified standalone Stage 1–48 integration path already owns the corresponding overlay. This avoids applying the retired upstream PNX 3.0.6 build path to the standalone Core baseline.
- **Toolchain alignment:** the standalone helper builds Terra on Java 21 and Core/adapter on Java 25, with adapter Lombok pinned to 1.18.48. The full-report workflow now runs Terra tests on Java 21 and Core/adapter tests on Java 25.
- **Reporting correction:** removed job-level `continue-on-error: true` from the full-report workflow so a failed full Gradle test job is not presented as a successful workflow conclusion.
- **Commits:** build workflow `88fba00df8ad02da1e8dc8bba1afcab35e5b5b3e`; full-report workflow `49307d3945b3d85dfcae46a669b05f6e6b483b8e`.
- **Post-write fetch verification:** fetched both workflow files from the active branch and confirmed the standalone baseline SHA, `--standalone-core`, and `verify-standalone-core-build.sh` are present. Confirmed full-report job-level error suppression is absent and PNX Core tests use Java 25.
- **Exact-HEAD CI dispatched automatically by push:** candidate HEAD `49307d3945b3d85dfcae46a669b05f6e6b483b8e`; build/JAR run `47346268078`; full-report run `47346268115`; required tests run `47346270779`; Core overlay CI v2 run `47346268108`; standalone Core + Terra integration run `47346268054`; standalone Core overlay compile run `47346267999`. At ledger time these runs were queued/in progress; no result is claimed.
- **Superseded intermediate push:** build run `47346262148` and full-report run `47346261807` were cancelled when the second workflow commit advanced the branch. They are not evidence.
- **Verification boundary:** workflow source is updated and post-fetch verified; exact-HEAD build, full-test and artifact gates remain pending. No PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0239 — Consolidated master project dossier created
- **UTC timestamp:** 2026-12-04T14:05:00Z.
- **Стадия / мини-стадия:** Project documentation update during Stage 1.3; no stage acceptance status changed.
- **New file:** `PROJECT_DOSSIER_MASTER.md`; commit `3e3e2bdc91988f5b7bc5b05ec05a50c6416933ed`; fetched blob `d33a077edd4b04cc86a74532ebe534437875302a`.
- **Inspected source baseline:** `f8276d0bf6a1ebf40040d876c8156ddd5abf84e0`; repository tree was complete (not truncated).
- **File register included:** 128 Markdown/text/log documents, 23 workflow files (active GitHub Actions and preserved upstream workflows), 50 Python/shell tools, 55 patch files, 39 fantasy ConfigPack YAML/manifest/TerraScript assets, 79 Java overlay source files, 47 Java candidate test files, and 13 additional key manifests/config files.
- **Content coverage:** separated Terra/PNX integration, standalone Core, BDS research and the independent PNXRTP plugin; documented source pins, formal 10-stage plan, WAL/storage limits and open risks, ConfigPack inventory, historical report conflicts, exact CI run evidence, next actions and the path registry.
- **Review boundary:** ordinary project docs and supporting scripts/patches were inspected for their project role and evidence. Very large append-only ledgers and generated audit logs are summarized by headings, key status sections and relevant latest entries; binary archives/mappings/NBT assets are inventoried and referenced as data artifacts, not reproduced as prose. This dossier does not claim a line-by-line audit of every inherited upstream Java source file.
- **Post-write verification:** fetched `PROJECT_DOSSIER_MASTER.md` from the active branch; confirmed 951 lines and sections A1–A8. Active branch HEAD after dossier creation: `3e3e2bdc91988f5b7bc5b05ec05a50c6416933ed`.
- **CI effect:** because the new dossier is not yet in workflow `paths-ignore`, its push triggered fresh CI on HEAD `3e3e2bdc91988f5b7bc5b05ec05a50c6416933ed`: build `47349884999`, full report `47349884827`, required tests `47349884798`, Core overlay CI `47349884921`, standalone Core compile `47349884856`, standalone Core + Terra integration `47349884866`. At this entry all six had started; no conclusion is claimed.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0240 — Exact-HEAD artifact integrity and packaged generator configuration verified
- **UTC timestamp:** 2026-12-04T14:15:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-build artifact audit; no mini-stage closure).
- **Candidate source commit:** `3e3e2bdc91988f5b7bc5b05ec05a50c6416933ed`; current branch head before this ledger-only update: `9adc3baf34a1347a228bbd1a19e97ec1e43d24ec`.
- **Build evidence:** workflow `47349884999` completed SUCCESS; artifact ID `15849053263`, name `pnx-terra-integration-jars`, size `112,649,642` bytes, archive SHA-256 `bf6226c9029a4e2d62871dd2e9cb218242a2449f202bbf222eccdc1fd175ab97`.
- **Independent artifact verification:** downloaded the exact workflow artifact and recomputed the archive SHA-256; it matches GitHub's artifact digest. Parsed `SHA256SUMS.txt` and independently verified all 1,241 listed files: 0 mismatches, 0 missing entries. Three JARs present: PNX runnable JAR, Terra 6.6.1 shaded JAR, and PNX-Terra 1.0.0 adapter JAR. All three are valid ZIP/JAR containers.
- **Adapter JAR checks:** `org/powernukkitx/terra/TerraPlugin.class`, `org/powernukkitx/terra/TerraGenerator.class`, and `org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class` are present. Adapter `plugin.yml` identifies `org.powernukkitx.terra.TerraPlugin`, version 1.0.0, API 3.0.0, load STARTUP.
- **Core bytecode check:** inspected `org.powernukkitx.Server` bytecode in the exact packaged runnable JAR. The default-world creation path constructs the overworld GeneratorConfig with generator name `terra`; Nether and End retain their own generator names. This is artifact-level proof of the compiled default-world config patch, not proof that the plugin registers successfully or that the live world actually uses Terra.
- **Bounds inventory:** packaged inventory reports 235 feature roots and the generated catalog summary reports 235 profiles: 118 static profiles, 117 runtime-bounded profiles, 0 unverified deny-all profiles. This meets the configured minimum of 228 roots. Runtime-bounded entries still require the runtime guard and are not static interval proofs.
- **ConfigPack:** packaged manifest version 0.9.21. The full migrated ConfigPack is included in the artifact and covered by the 1,241 checksums.
- **Full upstream test gate:** run `47349884827` remained IN PROGRESS at the time of this record; the compile/package step had passed and the full Gradle test step was executing. No full upstream TESTS PASSED claim is made.
- **Other exact-candidate CI:** required tests `47349884798`, Core overlay CI `47349884921`, standalone Core overlay compile `47349884856`, and standalone Core + Terra integration `47349884866` all completed SUCCESS.
- **Verification boundary / risks:** no PNX server was started. Plugin startup ordering, Terra ConfigPack discovery by the running adapter, actual generator registration, generated chunk contents, and save/reload behavior remain unverified. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0241 — Required regression suite exact-candidate log audit completed
- **UTC timestamp:** 2026-12-04T14:17:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (exact-source regression evidence review).
- **Candidate source commit:** `3e3e2bdc91988f5b7bc5b05ec05a50c6416933ed`; current branch HEAD before this ledger-only update: `ada55f7813f15da66c8eec02ae92e99f8f958ff3`.
- **Workflow:** required tests run `47349884798`, job `145099212595`, conclusion SUCCESS.
- **Log review:** downloaded and inspected the completed job log (117,327 characters). Confirmed PASS output for the WAL/storage suites including `JournalCommittedDiskUsageTest`, `JournalDiskBudgetTest`, `JournalHeapBudgetTest`, `JournalMaintenanceGateTest`, `JournalShardedIndexTest`, `PlacementJournalCompactionTest`, `PlacementJournalEncodingLimitTest`, `PlacementJournalFailedOpenCleanupTest`, `PlacementJournalPoisonedFailClosedTest`, `PlacementJournalRetentionLimitTest`, and `PlacementJournalShardQuotaPreflightTest`.
- **Additional exact-source contract evidence:** PASS for `PnxGenerationJournalRuntimeLifecycleTest`, `LevelLifecycleHooksTest`, block-entity/NBT/sign/spawner/container contracts, entity-spawn intent applier, Stage 35/36 lifecycle ordering/retry safety, PNX mob optimization validation, and targeted `VillagerTradeRegressionTest` cases for two-input and one-input recipe handling.
- **Observed totals:** 64 explicit `PASS` log markers across the harness/contract checks; PNX Gradle test task completed with `BUILD SUCCESSFUL`. The 64 markers are log assertions, not a count of all individual JUnit test methods. The required workflow conclusion is the authoritative pass for this required gate.
- **Interpretation:** required regression gate is TESTS PASSED on the exact candidate source commit. This does not substitute for the separate full upstream Terra/Core/adapter Gradle test report, which remains IN PROGRESS.
- **No source files changed.** This is an evidence/ledger-only update. No live PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0242 — Full-report adapter test discovery and report heredoc defects diagnosed (pre-change)
- **UTC timestamp:** 2026-12-04T14:22:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-CI failure diagnosis; pre-change record).
- **Branch / inspected HEAD:** `pnx-terra-standalone-integration` / `a7ba981a794c80124a642311bfd4222d07dd4b63`.
- **Workflow source:** `.github/workflows/test-full-report.yml`, blob `e9f524eca044cf2680181fc0f10abfa0ca198d9d`.
- **Exact-source run:** full-report `47349884827`, job `145099212464`, terminal FAILURE. Upstream compile/package step SUCCESS. Full Gradle test step FAILURE.
- **Downloaded report artifact:** ID `15849189001`; `test-exit-codes.txt` records `terra=0`, `pnx=0`, `adapter=1`.
- **Test evidence:** Terra root test task completed successfully (including subproject tasks marked NO-SOURCE/UP-TO-DATE); PNX full Gradle test task completed BUILD SUCCESSFUL after 1,442 test executions shown in the job log. Adapter `compileTestJava` and `testClasses` completed, then Gradle `:test` failed because test sources existed but no tests were discovered.
- **Root cause confirmed from pinned adapter source:** upstream adapter `build.gradle.kts` applies only `java-library`, Shadow and Lombok; it declares no JUnit/TestNG test engine or test dependencies. Historical adapter test sources added by candidate patches are standalone `public static void main` harnesses (e.g. Stage 8 request/scheduler/journal tests, Stage 9 transaction test, Stage 11 seal ledger, and Stage 27–34 adapter contract tests), not Gradle-discoverable JUnit tests. Candidate required-tests workflow executes the canonical current tests under `candidate/tests`, but does not automatically execute every legacy main-based test left under `adapter/src/test/java`. Therefore the current `gradlew test` call is the wrong runner for this adapter test source set.
- **Independent workflow defect:** the “Write full-test evidence status” step uses an unquoted heredoc containing Markdown backtick code spans. Shell treats backtick-delimited test-command examples as command substitutions, so it unexpectedly executes text embedded in the report, corrupts `test-full-report-status.md` with Gradle output, and emits invalid `JAVA_HOME_25_X64` directory errors. The authoritative test exit codes were still written correctly, but the report artifact is malformed and duplicate unintended commands were invoked.
- **Required correction:** retain strict no-silent-test-discovery behavior. Compile adapter test sources via Gradle `testClasses`, then execute every discovered main-based `*Test.java` entry point using the adapter test runtime classpath; fail closed if any source is not an executable main-based test or if no test sources are found. Keep Terra and PNX Gradle test suites. Replace the unquoted/backtick heredoc with a non-executable status writer that records exit codes without command substitution.
- **No source/workflow change made in this entry.** No production code, dependencies, test framework or failOnNoDiscoveredTests setting changed. No PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0243 — Adapter main-based test runner and inert full-report status writer implemented
- **UTC timestamp:** 2026-12-04T14:26:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source/workflow correction following LOG-0242).
- **Branch / inspected HEAD after changes:** `pnx-terra-standalone-integration` / `5214789ca205fa1bfc5185776e6029cf491f28b6`.
- **Changed files:**
  - `PNX-Terra-stages1-36-unified-candidate/validation/run-adapter-main-tests.sh`, blob `f2125e2b80109f46d7587848e73b759965289981`.
  - `.github/workflows/test-full-report.yml`, blob `2ad66b098e98da04833264ef158f4bd7380466ca`.
- **Adapter test runner:** discovers every adapter `src/test/java/**/*Test.java`, fails closed if no test sources exist, requires every test source to expose a public static main method, verifies the compiled class file exists, and executes each class with assertions enabled. Runtime classpath includes adapter main/test classes and resources, the shaded adapter JAR, standalone PNX runnable JAR and Terra shaded JAR. A non-main-based test source or missing compiled class fails the step instead of being silently skipped.
- **Full-report workflow:** keeps Terra and PNX Gradle test tasks; adapter is compiled with Gradle `testClasses` under JDK 25, then the new main-based test runner executes the adapter tests. The Gradle adapter `:test` task is no longer misused for a main-method-only test suite; no test-discovery suppression or fake JUnit dependency was added.
- **Evidence writer:** replaced the unquoted heredoc containing Markdown backticks with a report built only from the saved exit-code file and step outcomes. The status report contains no executable shell snippets, preventing accidental command substitution and duplicate Gradle invocations.
- **Post-write source verification:** fetched both changed files from the active branch. Confirmed the old adapter `:test` command is absent, `testClasses` and `run-adapter-main-tests.sh` are wired, the status section contains no backticks, and the runner checks source count, main-method contract and compiled class presence.
- **Verification pending:** required-tests workflow includes a repository-wide `bash -n` scan and will validate the new script; exact-HEAD full-report run must prove every discovered adapter main test passes and the status artifact is clean. No pass is claimed until these runs complete.
- **No production Java/Core/Terra/adapter implementation or dependency version changed.** No server runtime started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0244 — Build artifact integrity verified; corrected full-report adapter runner is under exact-HEAD CI
- **UTC timestamp:** 2026-12-04T14:30:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change verification checkpoint after LOG-0243).
- **Candidate source commit:** `5214789ca205fa1bfc5185776e6029cf491f28b6`; active branch HEAD before this ledger update: `0676149aa010ea39dd60854605b8ef5ff7bd366a`.
- **Build:** workflow `47352884351`, job `145109742184`, completed SUCCESS. All build steps passed: Terra/PNX/adapter compilation, executable JAR collection, ConfigPack assembly, NetherNet JNI audit, and artifact upload.
- **Artifact:** ID `15852585245`, `pnx-terra-integration-jars`, 112,649,599 bytes; GitHub SHA-256 `f84cfbadb3001ec4b22ae7d00804da419eb54a76e693be8fe0cd1546e53ebe77`. Independently downloaded archive SHA-256 matches exactly; ZIP integrity test passed; all 1,241 entries in `SHA256SUMS.txt` independently verified with 0 mismatches and 0 missing files. PNX runnable JAR, Terra 6.6.1 shaded JAR, and PNX-Terra 1.0.0 adapter JAR are present and each opens as a valid JAR with a manifest.
- **Required regression suite:** workflow `47352884378` SUCCESS on the exact candidate source commit. PNX Core overlay CI v2 `47352884369` SUCCESS; standalone Core overlay compile `47352884373` SUCCESS.
- **Pending exact-source gates:** full upstream report `47352884520` and standalone Core + Terra integration `47352884347` were still IN PROGRESS at this checkpoint. The full-report run must demonstrate that the corrected main-based adapter test runner executes every adapter `*Test.java` and that the status artifact is clean. No full upstream TESTS PASSED or standalone integration result is claimed yet.
- **Ledger formatting correction:** normalized accidentally escaped Markdown code delimiters in prior LOG-0240–LOG-0243 entries; factual content and recorded outcomes were not changed.
- **No server runtime started.** Artifact/package integrity is verified; live Terra plugin loading, generator attachment, chunk generation and world save/reload remain outside this checkpoint. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0245 — Exact-HEAD CI progress rechecked after LOG-0244
- **UTC timestamp:** 2026-12-04T14:31:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (CI monitoring; no stage acceptance change).
- **Branch:** `pnx-terra-standalone-integration`.
- **Candidate source commit under test:** `5214789ca205fa1bfc5185776e6029cf491f28b6`.
- **Build run:** `47352884351` — SUCCESS. The exact candidate build and JAR packaging completed.
- **Required regression run:** `47352884378` — SUCCESS on the exact candidate source commit.
- **Core overlay CI v2:** `47352884369` — SUCCESS.
- **Standalone Core overlay compile:** `47352884373` — SUCCESS.
- **Full upstream test report:** `47352884520` — still IN PROGRESS at recheck. Checkout, toolchain setup, ConfigPack migration/audit, bounds generation and Stage 1–48 application completed; Terra/PNX/adapter compile-and-package step was still running. Full Gradle tests and adapter main-based test execution had not started yet.
- **Standalone Core + Terra integration:** `47352884347` — still IN PROGRESS at recheck. Checkout, source provenance validation, R4 ConfigPack migration, complete bounds catalog generation and Stage 1–48 application completed; Terra/Core/adapter compile step was still running. Artifact layout and packaged bounds validation had not started yet.
- **Interpretation:** required tests and the build are proven PASS. The corrected adapter main-test runner is wired into the full-report workflow but has not yet executed in this run. No full upstream test pass or standalone integration pass is claimed while those jobs remain active.
- **Changes in this checkpoint:** no production source or workflow changes; status-only ledger entry. No PNX server started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0246 — Packaged default generator and fantasy ConfigPack scope inspected
- **UTC timestamp:** 2026-12-04T14:32:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (offline artifact content audit).
- **Exact artifact:** build run `47352884351`, artifact `15852585245`; archive SHA-256 `f84cfbadb3001ec4b22ae7d00804da419eb54a76e693be8fe0cd1546e53ebe77`. Archive and all 1,241 member checksums passed independent verification (LOG-0244).
- **PNX bytecode:** extracted `org.powernukkitx.Server` from the exact packaged `pnx/powernukkitx.jar` and inspected with `javap -c -p`. The default Overworld creation path contains generator literal `terra`; the corresponding Nether and End entries remain `nether` and `the_end`. Separate world-creation defaults still contain `normal`; this is not evidence that every subsequently created world automatically selects Terra.
- **Adapter package:** `PNX-Terra-1.0.0.jar` contains `TerraPlugin.class`, `TerraGenerator.class`, `OrigenBoundsCatalog.class`, and `BoundsCatalogValidator.class`. `plugin.yml` identifies main class `org.powernukkitx.terra.TerraPlugin`, version 1.0.0, API 3.0.0, load STARTUP. The adapter JAR contains `packs/default.zip`; the migrated fantasy pack is separately staged in the artifact at `content-pack/terra-overworld-fantasy/pack.yml` and is installed by the deployment layout/configuration process.
- **Content-scope limitation:** packaged `content-pack/manifest.json` declares version `0.9.21`, status `partial-stage49-content-slice`, and 13 fantasy features/structures. The manifest explicitly does not certify runtime placement or actual cave connection; biome and density targets also require runtime sampling. This is not the complete requested endless fantasy catalog.
- **Interpretation:** bytecode proves the compiled default-overworld generator setting, and the archive proves the adapter and separate ConfigPack are packaged. Neither proves plugin load, pack discovery, live generator attachment, actual chunk terrain, structure placement, or save/reload.
- **No server runtime started.** Exact-source full-report and standalone integration workflows for candidate commit `5214789ca205fa1bfc5185776e6029cf491f28b6` remain pending at this checkpoint. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0247 — Pre-change audit: Terra ConfigPack deployment path differs from packaged platform data path
- **UTC timestamp:** 2026-12-04T14:35:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (offline deployment/runtime-contract audit; pre-change record).
- **Exact packaged artifact:** build run `47352884351`, artifact `15852585245`, source commit `5214789ca205fa1bfc5185776e6029cf491f28b6`; archive SHA-256 `f84cfbadb3001ec4b22ae7d00804da419eb54a76e693be8fe0cd1546e53ebe77`.
- **Source/bytecode comparison:** candidate source `source/org/powernukkitx/terra/PNXPlatform.java` sets `DATA_PATH` to `TerraPlugin.getInstance().getDataFolder()` when plugin instance exists. The exact packaged adapter JAR's `PNXPlatform.class`, inspected with `javap -c -p`, instead hardcodes `./terra`; `apply-stages1-48.sh` never installs the candidate `PNXPlatform.java` overlay. PNX `PluginBase.getDataFolder()` returns the plugin-loader-supplied data folder.
- **Terra 6.6.1 loader contract:** packaged `ConfigRegistry.loadAll()` constructs its search root as `Platform.getDataFolder()/packs`; it enumerates child directories as ConfigPack folders and child `.zip`/`.terra` archives. `ConfigPackImpl(File,...)` loads a folder through `FolderLoader`. Thus the actual artifact's hardcoded platform data path is `./terra`, not `plugins/PNX-Terra`.
- **Confirmed mismatch:** deployment script and README require `plugins/PNX-Terra/packs/OVERWORLD/pack.yml`, while the exact artifact's platform implementation searches `./terra/packs`. Existing deployment smoke test creates the path expected by the script itself and does not invoke Terra's actual ConfigRegistry loader; it therefore cannot catch this mismatch. The current successful offline deployment smoke is insufficient evidence of pack discoverability.
- **Likely correction:** install the candidate `PNXPlatform.java` into the pinned adapter during `apply-stages1-48.sh`, verify the resulting bytecode uses the plugin data folder, and retain the deployment destination `plugins/PNX-Terra/packs/OVERWORLD`. Add an offline acceptance probe that binds the plugin data folder contract and checks the ConfigRegistry search root, rather than only asserting the script's own destination. Do not silently change the deployment path to `./terra` if the intended candidate platform implementation is the plugin-scoped folder.
- **Impact:** this is a plausible explanation for the reported default ConfigPack being loaded instead of the fantasy ConfigPack. It is not yet a live-runtime root-cause confirmation.
- **Pending:** source/workflow change, post-change artifact bytecode inspection, ConfigPack-loader path smoke test and exact-HEAD CI. Current full-report run `47352884520` and standalone integration run `47352884347` are still active for the pre-fix candidate; their outcomes must be recorded separately and must not certify this newly identified deployment-path defect.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0248 — Standalone integration PASS was a false-positive for ConfigPack path; exact artifact confirms mismatch
- **UTC timestamp:** 2026-12-04T14:37:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-build audit of the completed pre-fix integration candidate).
- **Integration run:** `47352884347` completed SUCCESS on source commit `5214789ca205fa1bfc5185776e6029cf491f28b6`; artifact ID `15852131308`, SHA-256 `708b88f1c3981fbb125604030cf43aee7da994213e1239784d1388e2b2592d9f`.
- **Independent artifact check:** downloaded the integration artifact and inspected `adapter/PNX-Terra-1.0.0.jar`. Its `PNXPlatform.class` bytecode sets `DATA_PATH` to literal `./terra`; it does not call `PluginBase.getDataFolder()`. This independently confirms LOG-0247 against the standalone integration artifact.
- **Why CI still passed:** integration workflow's deployment fixture copied the ConfigPack to `plugins/PNX-Terra/packs/OVERWORLD` and asserted that same path. It did not inspect the built adapter's `PNXPlatform.class` or run Terra's `ConfigRegistry.loadAll()`. Therefore run SUCCESS proves compile, pack migration, bounds packaging and world-config mutation, but does not prove that the packaged adapter will discover that ConfigPack.
- **Correction to prior evidence:** the successful deployment-layout smoke is not accepted as proof of runtime pack discovery; this remains a confirmed source/artifact mismatch requiring a code and test correction.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0249 — Full upstream test report exposed stale Stage 15 adapter contract test
- **UTC timestamp:** 2026-12-04T14:38:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (exact-HEAD regression audit; pre-fix record).
- **Run:** full upstream test report `47352884520` completed FAILURE on candidate commit `5214789ca205fa1bfc5185776e6029cf491f28b6`; report artifact ID `15852636555`.
- **Upstream results:** Terra Gradle tests exit code 0; PNX Gradle tests exit code 0; adapter `testClasses` compilation exit code 0. The main-based adapter harness discovered 12 tests; the first six passed.
- **Exact failure:** `Stage15AdapterGuardContractTest` called `OrigenBoundsCatalog.requireVerified("waterfall")`; the generated catalog has no statically verified `waterfall` profile, so it correctly failed closed with `IllegalStateException`. The test also incorrectly expected `mangrove_tree_procedural` to be statically verified even though the generated catalog classifies it as `RUNTIME_BOUNDED_FALLBACK`. Its assertions are stale relative to the current generated catalog and contradict the current fail-closed distinction.
- **Current candidate test source:** `tests/Stage15AdapterGuardContractTest.java` already contains a synthetic `ScriptBoundsProfile` fixture and tests the zero-budget deny-all fallback. The adapter patch `patches/15-stage15-adapter.patch` still embeds an older test implementation that refers to `waterfall` and treats the mangrove runtime fallback as static. The patch, not the current test source, is applied by CI.
- **Required correction:** synchronize the Stage 15 adapter patch with the current candidate test source, strengthen the test to assert that the mangrove runtime-bounded profile is present but rejected by `requireVerified`, and rerun the complete 12-test adapter harness.
- **No Terra/PNX Gradle regression is indicated by this run.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0250 — Applied PNXPlatform plugin-data-folder overlay and synchronized Stage 15 test contract
- **UTC timestamp:** 2026-12-04T14:40:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (source correction after LOG-0247–LOG-0249).
- **Pre-change findings addressed:** exact packaged PNXPlatform used `./terra` while the deployment layout targeted the plugin data folder; Stage 15 adapter test patch referred to stale/nonexistent static profiles `waterfall` and `mangrove_tree_procedural`.
- **Source overlay:** `apply-stages1-48.sh` now installs and byte-compares candidate `source/org/powernukkitx/terra/PNXPlatform.java` into the pinned adapter. Its `DATA_PATH` resolves to `TerraPlugin.getInstance().getDataFolder()` when the plugin is initialized, matching Terra 6.6.1's `Platform.getDataFolder()/packs` ConfigPack loader contract. The deployment path remains `plugins/PNX-Terra/packs/OVERWORLD`.
- **Stage 15 test:** candidate test now uses a synthetic finite profile for runtime-guard behavior, verifies the unknown-root zero-budget deny-all fallback, and asserts that `mangrove_tree_procedural` is inventoried as `RUNTIME_BOUNDED_FALLBACK` with finite entity budget but is rejected by `requireVerified`. The stale waterfall assumptions were removed. The `15-stage15-adapter.patch` test hunk was regenerated from the candidate test source.
- **CI acceptance guard:** standalone integration workflow now inspects the packaged adapter bytecode with `javap`, requiring `PNXPlatform` to call `PluginBase.getDataFolder()` and requiring Terra's `ConfigRegistry` to load packs under `Platform.getDataFolder()/packs`. The existing deployment fixture still verifies the plugin-scoped folder and world-config preservation.
- **Post-write source checks:** fetched all changed files from branch and confirmed PNXPlatform install+cmp lines, patch test content exactly matches candidate test source, no stale `waterfall` test reference remains, runtime-fallback assertion exists, and CI bytecode guards are present.
- **Candidate commit after source correction:** `90dfbc9f8fab34b1768bdb1c4209b853d68fd018`. No post-change build or runtime acceptance is claimed yet; exact-HEAD CI must pass before this correction is accepted.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0251 — Required CI caught stale Stage 15 test hunk in supplemental patch
- **UTC timestamp:** 2026-12-04T14:41:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change exact-HEAD CI; pre-correction record).
- **Candidate commit under test:** `90dfbc9f8fab34b1768bdb1c4209b853d68fd018`.
- **Run:** required tests `47356351459` FAILURE. Repository inventory, shell syntax, active patch parsing, and Stage 37–42 fixture validation passed. The failure occurred while applying `supplemental-stages15-25-runtime-hardening.patch`; its Stage15AdapterGuardContractTest hunk expected the old waterfall/mangrove test body and no longer applied after the synchronized Stage 15 patch.
- **Root cause:** two patch layers modified the same adapter test. The Stage 15 patch now adds the current candidate fixture-based test, but the supplemental patch still tries to rewrite it to a superseded strict-runtime-envelope test contract. That later hunk conflicts and is obsolete relative to the current candidate test.
- **Required correction:** remove only the stale Stage15AdapterGuardContractTest diff section from the supplemental patch; retain its production-source changes, including `ScriptBoundsProfile.allowsNestedStructure`. Re-run required tests and the full adapter main-test harness.
- **Other exact-HEAD workflows:** build, full report, standalone compile, and Core overlay CI were still running at this checkpoint; their outcomes must be recorded separately.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0252 — Removed obsolete duplicate Stage 15 test hunk from supplemental patch
- **UTC timestamp:** 2026-12-04T14:42:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (patch-chain correction after LOG-0251).
- **Changed file:** `patches/supplemental-stages15-25-runtime-hardening.patch`.
- **Correction:** removed only the stale `Stage15AdapterGuardContractTest.java` diff section that attempted to rewrite the file after the current Stage 15 patch had already installed the candidate test. All production-source hunks in the supplemental patch, including `ScriptBoundsProfile.allowsNestedStructure` and delegate hardening, were retained.
- **Expected patch order:** Stage 15 adapter patch now installs the synchronized fixture-based candidate test; supplemental patch no longer edits that same test file. The candidate test and Stage 15 patch were previously verified byte-identical.
- **Exact-HEAD verification pending:** commit `10d8f2441ba431c217b48b84116e04f6b7549689` triggered fresh required tests, main build, full report, standalone integration, Core overlay and standalone compile workflows. The required patch chain must pass before this correction is accepted.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0253 — Required source-only suite has no generated bounds catalog
- **UTC timestamp:** 2026-12-04T14:43:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-patch-chain regression; pre-correction record).
- **Candidate commit under test:** `10d8f2441ba431c217b48b84116e04f6b7549689`.
- **Run:** required tests `47356603383` now passes patch application through Stages 1–47, but fails in `Stage15AdapterGuardContractTest.runtimeBoundedEntityProfilesAreNotStaticallyVerified`: the profile `mangrove_tree_procedural` is absent.
- **Root cause:** required-tests applies the adapter patch chain against the pinned source but does not run `generate_bounds_profiles.py`; candidate `OrigenBoundsCatalog.java` is intentionally a placeholder with an empty map until ConfigPack inventory generation. Full-report and standalone integration generate the catalog before compiling the adapter. A test that unconditionally requires a generated profile cannot run in both environments.
- **Required correction:** make the Stage 15 test tolerate an intentionally empty pre-generation catalog while still asserting the mangrove runtime-fallback contract whenever the generated profile is present. The full-report run must execute the assertion against the generated catalog.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0254 — Stage 15 test now supports both source-only and generated-catalog CI modes
- **UTC timestamp:** 2026-12-04T14:44:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test correction after LOG-0253).
- **Changed source:** `tests/Stage15AdapterGuardContractTest.java` and matching test hunk in `patches/15-stage15-adapter.patch`.
- **Correction:** the runtime-bounded mangrove assertion now runs when the generated profile is present; it returns without that generated-catalog-specific assertion when the intentionally empty source-only placeholder is used. In generated-catalog CI, it still requires `RUNTIME_BOUNDED_FALLBACK`, a positive entity budget, and rejection by `requireVerified`.
- **Patch consistency:** fetched candidate test and Stage 15 patch; verified their added test lines are byte-for-byte identical. Verified supplemental patch no longer contains a duplicate Stage15 test hunk.
- **Candidate commit:** `0e7ce52954e5005dc9e2a39381a07a98e067a314`.
- **Exact-HEAD CI:** required tests `47356889186`, full upstream report `47356889310`, standalone integration `47356889938`, standalone Core compile `47356889210`, build `47356889083`, Core overlay CI `47356889966`, and Core rebase compatibility `47356889018` have started or are queued. No pass is claimed yet.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0255 — Required regression suite and standalone Core checks passed on corrected Stage 15 candidate
- **UTC timestamp:** 2026-12-04T14:46:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change exact-HEAD verification).
- **Candidate source commit:** `0e7ce52954e5005dc9e2a39381a07a98e067a314`.
- **Required tests:** workflow `47356889186`, job `145123751002`, completed SUCCESS. The active Stage 1–47 patch chain applied, platform-neutral regression suites completed, and the targeted villager trade regression step completed successfully.
- **Standalone Core overlay compile:** workflow `47356889210` SUCCESS.
- **PNX Core overlay CI v2:** workflow `47356889966` SUCCESS.
- **PNX Core rebase compatibility:** workflow `47356889018` SUCCESS.
- **Still pending:** main JAR build `47356889083` and full upstream test report `47356889310` were compiling Terra/PNX/adapter; standalone Core + Terra integration `47356889938` remained queued. These must validate the PNXPlatform overlay, Stage 15 adapter harness, packaged ConfigPack loader bytecode guard and deployment fixture.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0256 — Stage 15 test must assert the actual finite runtime fallback, not the source placeholder
- **UTC timestamp:** 2026-12-04T14:47:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test audit before full-report execution).
- **Candidate under test:** `0e7ce52954e5005dc9e2a39381a07a98e067a314`.
- **New finding:** `supplemental-stages15-25-runtime-hardening.patch` changes the adapter's `OrigenBoundsCatalog.BOUNDED_FALLBACK` from the candidate placeholder's zero-sized/zero-budget deny-all profile to the intended finite runtime-enforced envelope: X/Z ±32, Y ±128, 65,536 writes and reads, zero entities, and wildcard nested structures under the same root guard. `maxHorizontalReach()` is 32.
- **Test mismatch:** the synchronized Stage 15 test currently asserts the source placeholder's zero-sized fallback. The required-tests workflow passed because it does not execute the adapter main-based test harness; the full-report workflow does execute it. The adapter test must validate the finite fallback actually applied by the supplemental patch.
- **Required correction:** update `unknownProfilesAreStrictDenyAll` to assert the finite runtime envelope, zero entity budget, wildcard nested permission under the shared guard, max horizontal reach 32, one allowed edge write and one out-of-envelope write that fails the root. Keep the optional mangrove assertion for generated-catalog mode.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0257 — Stage 15 test aligned to finite fallback enforced by runtime hardening patch
- **UTC timestamp:** 2026-12-04T14:48:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test correction after LOG-0256).
- **Changed source:** candidate `tests/Stage15AdapterGuardContractTest.java` and synchronized hunk in `patches/15-stage15-adapter.patch`.
- **Correction:** the unknown-root test now asserts the actual fallback supplied by the supplemental production patch: X/Z ±32, Y ±128, 65,536 reads/writes, zero entity spawns, shared wildcard nested guard, and scheduler reach of at least 32. It verifies an edge write is accepted and a write just outside the envelope fails the root placement.
- **Generated-catalog mode:** the optional mangrove assertion remains active when the generated profile exists; it checks runtime-fallback evidence, positive entity budget and rejection by `requireVerified`. Source-only mode can omit the generated profile.
- **Patch consistency:** candidate test and Stage 15 patch hunk fetched and verified byte-for-byte identical; stale zero-budget assertions and waterfall references are absent.
- **Candidate commit:** `5387e80d38712d3f377096b7fecb014acbdedff8`.
- **Exact-HEAD CI:** required tests `47358022355`, full report `47358022351`, build `47358022435`, standalone integration `47358022618`, Core overlay CI `47358022516`, standalone compile `47358022357`, and Core rebase `47358022422` have started or are queued. No result is claimed yet.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0258 — Stage 15 test runs against two intentionally different catalog fallback implementations
- **UTC timestamp:** 2026-12-04T14:50:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change required-test diagnosis; pre-correction record).
- **Candidate commit under test:** `5387e80d38712d3f377096b7fecb014acbdedff8`.
- **Run:** required tests `47358022355` FAILURE in `Stage15AdapterGuardContractTest.unknownProfilesUseStrictRuntimeEnvelope`; assertion expected the finite ±32/±128 fallback.
- **Corrected understanding:** required-tests does execute the candidate Stage15 test through `validation/run-core-tests.sh`, but it compiles against the candidate source-only `OrigenBoundsCatalog.java`, whose intentionally empty generated map uses the zero-sized `UNVERIFIED_DENY_ALL` placeholder. Full-report/integration compile the adapter after the supplemental patch and ConfigPack catalog generation; that implementation uses the finite ±32/±128 runtime-enforced fallback.
- **Required correction:** make the same Stage 15 test explicitly branch on fallback evidence: validate zero-sized/zero-budget deny-all behavior for the source placeholder, and validate finite ±32/±128, finite budgets, no entities and shared nested root guard for the runtime-enforced adapter fallback. Keep the optional mangrove assertion for generated-catalog mode.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0259 — Stage 15 test now validates source placeholder and patched runtime fallback separately
- **UTC timestamp:** 2026-12-04T14:51:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (test correction after LOG-0258).
- **Changed source:** candidate Stage 15 test and matching hunk in `15-stage15-adapter.patch`.
- **Correction:** the test branches on fallback evidence. Candidate source-only mode validates the zero-sized `UNVERIFIED_DENY_ALL` placeholder; patched adapter mode validates the finite ±32/±128 runtime envelope, 65,536 read/write budgets, zero entity budget, shared nested guard, scheduler reach and fail-closed behavior outside the envelope. Generated-catalog mangrove checks remain conditional on profile presence.
- **Patch consistency:** candidate test and Stage 15 patch hunk are byte-for-byte identical; both fallback modes and optional generated-profile behavior are present.
- **Candidate commit:** `cb2d9f67840de1151f835aeda0f8e84082cdbcfb`.
- **Exact-HEAD CI:** required tests `47358397632`, full report `47358397574`, build `47358397564`, standalone integration `47358397463`, Core overlay CI `47358397679`, standalone compile `47358397613`, and Core rebase `47358397442` have started or are queued.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.



### 2026-12-04 — LOG-0260 — Required regression suite passed with dual-mode Stage 15 fallback assertions
- **UTC timestamp:** 2026-12-04T14:55:30Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-change exact-HEAD verification).
- **Candidate source commit:** `cb2d9f67840de1151f835aeda0f8e84082cdbcfb`.
- **Required tests:** workflow `47358397632`, job `145129027167`, completed SUCCESS. The active Stage 1–47 patch chain applied, platform-neutral regression suites passed, and the targeted villager trade regression test passed.
- **Core checks:** PNX Core overlay CI `47358397679`, standalone Core overlay compile `47358397613`, and PNX Core rebase compatibility `47358397442` completed SUCCESS.
- **Still pending:** full upstream report `47358397574` and main build `47358397564` were compiling Terra/PNX/adapter; standalone Core + Terra integration `47358397463` was running its Gradle configuration/build steps. The full report must exercise the generated-catalog branch of the Stage 15 test; integration must pass the packaged PNXPlatform/ConfigRegistry bytecode guard.
- **No server runtime started.** Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0261 — Exact-HEAD failures isolated; deployment bytecode guard corrected and PNX baseline control added
- **UTC timestamp:** 2026-12-04T16:19:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-LOG-0260 full-report and integration diagnosis).
- **Candidate source commit tested:** `cb2d9f67840de1151f835aeda0f8e84082cdbcfb`.
- **Build:** workflow `47358397564` — SUCCESS.
- **Required regression suite:** workflow `47358397632` — SUCCESS.
- **Core checks:** overlay CI `47358397679`, standalone overlay compile `47358397613`, and Core rebase compatibility `47358397442` — SUCCESS.
- **Terra Gradle tests:** exit code 0.
- **PNX Gradle tests:** exit code 1; 1,442 tests completed with one failure in `BlockEntityPickNbtTest.campfireFoodIsNotCopied()`. Failure: `ClassCastException: java.lang.Boolean cannot be cast to TickingAreaManager`. The failure is observed; its origin (pinned baseline vs candidate overlay/test interaction) is not yet established.
- **Adapter main-based tests:** `ADAPTER_MAIN_TESTS=PASS (12 tests)`; all 12 discovered adapter entry points completed, including Stage 15 and Stage 31 bounds contract tests. Adapter compile exit code 0.
- **Standalone integration:** workflow `47358397463` compiled and packaged successfully; ConfigPack migration, complete bounds catalog generation, Stage 1–48 application and packaged catalog validation passed. Final deployment-layout gate failed because the workflow expected bytecode reference `PluginBase.getDataFolder`, while the verified adapter JAR emits `TerraPlugin.getDataFolder` (the inherited method is invoked through a receiver whose static type is TerraPlugin). This was a false-negative CI assertion, not a missing data-folder call.
- **Artifact inspection:** downloaded integration artifact `15853774010`; inspected `PNXPlatform` with `javap`. Confirmed `TerraPlugin.getInstance` and `TerraPlugin.getDataFolder` references in the static initializer. Confirmed Terra `ConfigRegistry` calls `Platform.getDataFolder()` and appends `packs`.
- **Workflow correction committed:** `b795d6a8cfea359b1692f9a209cd9462bce0dcb2`.
  - `.github/workflows/standalone-terra-compat.yml`: corrected the bytecode guard to require the actual `TerraPlugin.getInstance` and `TerraPlugin.getDataFolder` references.
  - `.github/workflows/test-full-report.yml`: added a diagnostic run of `BlockEntityPickNbtTest` against the pinned, unmodified PNX baseline before applying candidate overlays. Its exit code and log are retained separately; the diagnostic does not suppress or alter the later full-suite result. This will determine whether the observed PNX failure predates the candidate overlay.
- **Exact-HEAD CI after workflow correction:** full report `47375570894`, standalone integration `47375570854`, build `47375570864`, required tests `47375571144`, Core overlay CI `47375570809`, and standalone Core compile `47375570963` were IN PROGRESS at this checkpoint. No result is claimed for these runs yet.
- **No production Java implementation changed in this checkpoint.** No PNX server runtime started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0262 — Standalone integration artifact independently verified
- **UTC timestamp:** 2026-12-04T16:26:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (artifact audit for integration run `47358397463`).
- **Artifact:** `pnx-terra-standalone-integration.zip`, artifact ID `15853774010`, uploaded size 112,650,286 bytes; workflow-reported ZIP SHA-256 `6cea3ec73bfbdc1a8c5f135e48709c058c1b93d8ea39d9f812c770067e418dbf`.
- **Independent integrity check:** downloaded the artifact, extracted it, and ran `sha256sum -c SHA256SUMS.txt`; all 1,241 listed files passed with no mismatch.
- **Generated bounds catalog:** ConfigPack inventory reports 235 feature roots; 235 profiles generated; 118 statically analyzed profiles; 117 explicitly runtime-bounded profiles; 24 YAML-static profiles; 0 unverified deny-all profiles. This exceeds the configured minimum of 228 roots.
- **Packaged content:** runnable PNX JAR, shaded Terra 6.6.1 JAR, PNX-Terra 1.0.0 adapter JAR, migrated Terra ConfigPack, manifest, inventory, migration report, bounds summary, deployment scripts and checksums are present.
- **Bytecode inspection:** `PNXPlatform` references the loaded `TerraPlugin` instance and its inherited data-folder method; Terra `ConfigRegistry` resolves `Platform.getDataFolder()/packs`. The workflow guard correction for this verified bytecode is recorded in LOG-0261.
- **Limit:** this verifies artifact integrity and deployment layout inputs only. It does not prove live plugin startup, generator attachment, chunk generation or save/reload behavior.
- **No production source changed.** No server runtime started. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0263 — Corrected standalone integration passes; deployment configuration smoke-tested
- **UTC timestamp:** 2026-12-04T16:34:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (post-workflow-correction build, artifact and deployment-script verification).
- **Candidate workflow commit:** `b795d6a8cfea359b1692f9a209cd9462bce0dcb2`.
- **Main build:** workflow `47375570864` — SUCCESS.
- **Standalone integration:** workflow `47375570854` — SUCCESS. The previously false-negative deployment bytecode gate now passes.
- **Required regression suite:** workflow `47375571144` — SUCCESS.
- **Core overlay CI:** workflow `47375570809` — SUCCESS; standalone Core compile `47375570963` — SUCCESS.
- **Fresh integration artifact:** artifact `15862148771`, downloaded and extracted. ZIP integrity test passed. Independent `sha256sum -c SHA256SUMS.txt` verified all 1,241 packaged files; zero checksum failures.
- **Catalog audit:** 235 feature roots and 235 generated profiles; 118 static, 117 runtime-bounded, 24 YAML-static; zero unverified deny-all profiles. This is a package/catalog result, not evidence of live generation.
- **Bytecode recheck:** packaged `PNXPlatform` references `TerraPlugin.getInstance` and `TerraPlugin.getDataFolder`, matching the corrected CI guard and the actual compiled receiver type.
- **Deployment script smoke test:** created an isolated temporary server layout with the packaged adapter and ConfigPack, ran `configure-terra-world.sh`, and verified it changed only the overworld generator to `terra`, retained the original seed and existing preset options, preserved Nether/End and unrelated configuration, and emitted a backup. Result: PASS.
- **Full upstream test report:** workflow `47375570894` remains IN PROGRESS in the full Gradle test-suite step. The new isolated PNX baseline diagnostic step completed at the workflow-step level, but its captured exit-code artifact is not yet available; no conclusion about the `BlockEntityPickNbtTest` baseline failure is claimed.
- **Limits:** no live PNX server was started; plugin enable, ConfigPack runtime load, default-world generator attachment, generated chunk contents and save/reload remain unverified. Stage 1.3 remains IN PROGRESS; Stage 1.4 remains NOT STARTED.
- **Production Java implementation:** unchanged in this checkpoint.


### 2026-12-04 — LOG-0264 — Full upstream test report passes; prior PNX test failure not reproduced
- **UTC timestamp:** 2026-12-04T16:38:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (final result of corrected full-report workflow).
- **Workflow:** `47375570894`, job `145189627702` — SUCCESS.
- **Report artifact:** `15862129537` (`pnx-terra-integration-full-test-report`), downloaded and inspected.
- **Authoritative exit-code file:** `test-exit-codes.txt`: `terra=0`, `pnx=0`, `adapter=0`, `pnx_baseline_pick_nbt=0`.
- **PNX full suite after candidate overlays:** Gradle BUILD SUCCESSFUL; 1,434 tests completed; no test failure reported.
- **Clean pinned PNX baseline diagnostic:** isolated `BlockEntityPickNbtTest` executed before candidate overlays; exit code 0. The earlier `campfireFoodIsNotCopied()` ClassCastException was not reproduced in either this isolated baseline test or the subsequent full candidate PNX suite. Root cause of the earlier one-off failure remains unknown; do not classify it as a confirmed upstream defect or candidate regression.
- **Terra Gradle tests:** exit code 0; BUILD SUCCESSFUL (Terra test task reports NO-SOURCE in this checkout).
- **Adapter:** compile exit code 0; main-based harness `ADAPTER_MAIN_TESTS=PASS (12 tests)`.
- **Interpretation:** CI evidence for compile, package, platform regression suites, the full PNX test suite, clean-baseline targeted test and adapter harness is now green on the corrected workflow. This removes the previously observed PNX test failure as a current reproducible blocker.
- **Still not verified:** live PNX process startup, Terra plugin enablement, ConfigPack discovery/load at runtime, generator attachment to the default Overworld, generated chunk/structure contents, and world save/reload. Stage 1.3 remains IN PROGRESS until runtime acceptance evidence is obtained; Stage 1.4 remains NOT STARTED.
- **Production Java implementation:** unchanged by this diagnostic checkpoint.


### 2026-12-04 — LOG-0265 — Added packaged-server runtime smoke gate for PNX-Terra
- **UTC timestamp:** 2026-12-04T16:42:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (runtime acceptance instrumentation after LOG-0264).
- **Artifact bytecode audit:** inspected the nested class `TerraGenerator$TerrainStage` (not only the outer class). Confirmed the packaged bytecode contains the one-time log marker `[PNX-Terra] TerraGenerator successfully attached to world!`; it is emitted on the first terrain-stage execution. The corresponding canonical candidate source has the same marker and logs the first chunk coordinates.
- **Local runtime attempt:** this execution container has Java 21 only. The packaged PNX main class is class-file version 69 (Java 25), while Java 21 supports up to class-file version 65; launch stopped before PNX main initialization with `UnsupportedClassVersionError`. This is an environment/runtime-version mismatch, not evidence of a plugin or generator defect. No PNX server process or world was started locally.
- **New runtime smoke script:** `deployment/smoke-test-terra-runtime.sh` (commit `506985d8c767431e3d9e9b78f9cf60931a2f3e55`). It provisions an isolated server root with only the shaded adapter plugin and migrated ConfigPack, configures a new Terra overworld, requires Java 25+, launches the packaged PNX server with bounded neighbor-generation smoke mode, and checks plugin initialization, ConfigPack readiness, generator attachment, terrain chunk generation, a generated-block column sample, and persisted world data. Fatal Terra initialization/generation errors fail the check.
- **CI runtime gate:** updated `.github/workflows/standalone-terra-compat.yml` to invoke the smoke script using the configured Java 25 toolchain, retain the runtime log in the integration artifact, and regenerate/verify artifact checksums after adding the log. Workflow update commit: `a5b81f836abf54d8dd1403f5832796c4ac27ee00`.
- **Exact-push CI runs triggered for the workflow update:** integration build `47378441697` (PENDING at first poll); Core overlay `47378441807`, required tests `47378441793`, standalone Core compile `47378441743`, full upstream report `47378441740`, and main build `47378441691` were IN PROGRESS. No runtime smoke result is claimed yet; integration workflow must complete its new runtime step.
- **No production Java implementation changed.** The runtime gate is an acceptance/test addition. Stage 1.3 remains IN PROGRESS until the Java 25 CI server smoke passes and runtime output is inspected; Stage 1.4 remains NOT STARTED.


### 2026-12-04 — LOG-0266 — Runtime smoke запуск переведён на явное разрешение
- **UTC timestamp:** 2026-12-04T16:45:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (процессный контроль runtime acceptance).
- **Проверка плана:** в обязательных правилах журнала, пункт 9, прямо указано: не запускать настоящий PNX сервер до отдельного разрешения. Предыдущая редакция workflow ошибочно запускала packaged PNX runtime smoke автоматически после push; это противоречило указанному ограничению.
- **Исправление:** workflow `.github/workflows/standalone-terra-compat.yml` теперь запускает шаг `Run packaged PNX + Terra runtime smoke test` только при ручном `workflow_dispatch` с boolean input `run_runtime_smoke=true`. Значение по умолчанию — `false`; push/PR сборки не запускают сервер.
- **Commit:** `7514403b132d42395841b174a0dd91a7083f58b2`.
- **Текущий статус запуска:** предыдущий integration run `47378441697` на commit `a5b81f836abf54d8dd1403f5832796c4ac27ee00` оставался PENDING при последней проверке; job ещё не был создан, следовательно runtime step не запускался. Новый workflow commit отправлен в ту же concurrency group; статус старого pending run и нового push-run требуется перепроверить.
- **Ограничение:** отдельное разрешение пользователя на запуск реального PNX процесса в рамках runtime smoke пока не получено. Никакой runtime PASS не заявляется. Статический bytecode marker и успешные compile/test результаты не заменяют runtime acceptance.
- **Статус:** Stage 1.3 IN PROGRESS; Stage 1.4 NOT STARTED.

### 2026-12-13 — LOG-0267 — Exact-HEAD CI завершился успешно; runtime acceptance остаётся не выполнен
- **UTC timestamp:** 2026-12-13T17:16:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (повторная проверка CI после введения ручного runtime gate).
- **Проверенный CI HEAD:** '7514403b132d42395841b174a0dd91a7083f58b2', ветка 'pnx-terra-standalone-integration'. Текущий HEAD после ledger-only обновления: 'ad89259a7b3ba6a912d60f359ec26b077a06bdda'.
- **Workflow results на проверенном HEAD:**
  - Standalone Core + Terra integration '47379349190' — SUCCESS.
  - Main build/JAR artifacts '47379349244' — SUCCESS.
  - Full upstream test report '47379349453' — SUCCESS.
  - Standalone Core overlay compile '47379349297' — SUCCESS.
  - Required tests '47379349263' — SUCCESS.
  - PNX Core overlay CI '47379349129' — SUCCESS.
- **Integration artifact:** '15864855484', 'pnx-terra-standalone-integration', 112,652,241 bytes. Downloaded and extracted independently; 'sha256sum -c SHA256SUMS.txt' passed for all 1,243 files. Packaged PNX JAR, Terra shaded JAR, PNX-Terra adapter, migrated ConfigPack and deployment scripts are present.
- **Catalog/package evidence:** 235 feature roots; 235 profiles generated; 118 static profiles; 117 runtime-bounded profiles; 24 YAML-static profiles; 0 unverified deny-all profiles. ConfigPack migration reports 0 active unsupported attribute sections, 127 preserved attribute files, 127 removed attribute blocks in this migration pass, and pack ID 'OVERWORLD'.
- **Test report artifact:** '15865255423'. Exit-code file: 'terra=0', 'pnx=0', 'adapter=0', 'pnx_baseline_pick_nbt=0'. PNX Gradle suite BUILD SUCCESSFUL; Terra Gradle task BUILD SUCCESSFUL but test tasks are reported as NO-SOURCE in this checkout; adapter harness passed all 12 main-based tests. Do not describe Terra NO-SOURCE as executed Terra unit tests.
- **Runtime gate:** integration job step 'Run packaged PNX + Terra runtime smoke test' was explicitly SKIPPED because this was a push event and no manual workflow_dispatch input run_runtime_smoke=true was supplied. This is the intended safety gate. No PNX server was launched; plugin enable, ConfigPack runtime load, default-world generator attachment, actual chunk/structure generation and save/reload remain unverified.
- **Interpretation:** build, packaging, static catalog, deployment-layout checks and listed regression suites are green. These results do not establish runtime acceptance or certify Stage 1.3.
- **Next action:** retain the current manual authorization gate. Obtain explicit user permission before dispatching the integration workflow with run_runtime_smoke=true; then inspect the runtime log and persisted world evidence. If permission is not given, continue only non-runtime audit work.
- **Status:** Stage 1.3 IN PROGRESS; Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.


### 2026-12-13 — LOG-0268 — Усилены runtime smoke проверки остановки и сохранения мира
- **UTC timestamp:** 2026-12-13T17:22:58Z.
- **Стадия / мини-стадия:** 1 / 1.3 (статическая стабилизация acceptance smoke harness; без запуска PNX).
- **Проверенный исходный HEAD:** `5f6223e38f1e2cff067f2f8e980641f062740694`, рабочая ветка `pnx-terra-standalone-integration`.
- **Выявленные слабые места старого smoke harness:** ожидание завершения PNX после SIGINT не имело верхней границы; проверка persistence принимала любой непустой файл в папке мира, включая файлы, не доказывающие запись LevelDB чанков.
- **Изменённый файл:** `PNX-Terra-stages1-36-unified-candidate/deployment/smoke-test-terra-runtime.sh`.
  - Остановка ограничена по времени: SIGINT, затем SIGTERM, затем SIGKILL при необходимости; graceful grace period — 15 секунд, дополнительное ожидание после SIGTERM — 5 секунд.
  - Неожиданный код завершения сервера теперь приводит к FAIL; допускаются 0 и 130 (обычный выход либо завершение через SIGINT).
  - Проверка сохранения требует `worlds/<world>/db/CURRENT`, корректного непустого `MANIFEST-<n>`, а также непустого LevelDB data-файла `.log`, `.ldb` или `.sst`. Произвольный конфиг или другой файл больше не засчитывается как сохранённый мир.
- **CI:** в `.github/workflows/standalone-terra-compat.yml` добавлен отдельный шаг `Validate runtime smoke script statically (no server launch)`: `bash -n` и проверки наличия обязательных guard-условий. Шаг не запускает PNX.
- **Commits:** smoke harness updates: `500975d02630f4967c28e456ae4cf2a080f0b0fa`, `4ffdeeac002845759ac84c4c62d533bdf4ae9686`, `8c36e475b80fe1d42b8365e110a311b2ddce0906`; workflow static validation: `590e061658d5a98d7c2968eab1ca288f57f9ea35`.
- **Проверка на момент записи:** GitHub Actions exact-HEAD проверки после workflow commit ожидаются; локальная проверка `bash -n` и mock-server сценарий ещё не выполнялись. Их результаты нельзя считать PASS до фактического запуска.
- **Runtime restriction:** настоящий PNX server не запускался. Ручной workflow gate `run_runtime_smoke=true` сохранён и не активирован.
- **Статус:** Stage 1.3 IN PROGRESS; Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.


### 2026-12-13 — LOG-0269 — Исправлено адресное завершение PNX в runtime smoke
- **UTC timestamp:** 2026-12-13T17:28:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (дальнейшая статическая стабилизация runtime acceptance harness).
- **Проверка CI commit `590e061658d5a98d7c2968eab1ca288f57f9ea35`:** standalone Core overlay compile `49140052378` — SUCCESS; PNX Core overlay CI `49140052422` — SUCCESS. Required tests `49140052446`, main build `49140052442` и full upstream report `49140052376` ещё выполнялись на момент проверки. Standalone integration `49140052424` находился в PENDING без созданной job; runtime step не запускался.
- **Новая найденная проблема:** smoke harness запускал Java внутри фонового subshell без `exec`; сохранённый PID мог относиться к оболочке, а не непосредственно к PNX JVM. Сигналы остановки поэтому не были гарантированно адресованы самому серверному процессу.
- **Исправление:** запуск изменён на `exec "$JAVA_BIN" ...` внутри subshell после `cd`, чтобы PID фонового job соответствовал PNX Java process. Ограниченная цепочка SIGINT/SIGTERM/SIGKILL теперь адресуется фактическому процессу сервера.
- **CI guard:** в `.github/workflows/standalone-terra-compat.yml` добавлена проверка наличия `exec "$JAVA_BIN"` в smoke script.
- **Commits:** smoke fix `f4fb2f9392f1769312c065c0da02f7474d507e9b`; static CI guard `16c60d94dec76ac9bef5418cd3b36e3c2e2830a9`.
- **Runtime:** сервер не запускался; ручной gate `workflow_dispatch` + `run_runtime_smoke=true` не активировался.
- **Статус:** Stage 1.3 IN PROGRESS; Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.



### 2026-12-13 — LOG-0270 — Повторная проверка CI после исправления PID smoke harness
- **UTC timestamp:** 2026-12-13T17:32:00Z.
- **Стадия / мини-стадия:** 1 / 1.3 (контроль exact-HEAD CI и статуса runtime gate).
- **Проверенный code commit:** `16c60d94dec76ac9bef5418cd3b36e3c2e2830a9`; рабочая ветка `pnx-terra-standalone-integration`. HEAD ветки на момент проверки — `d3326f5ac026b8d5229d1d5d1072af883833fc0d` (ledger-only commit после code commit).
- **Exact-HEAD CI results:**
  - Required tests workflow `49140439679` — SUCCESS.
  - PNX Core overlay CI v2 `49140439808` — SUCCESS.
  - Standalone Core overlay compile `49140439776` — SUCCESS.
  - Main build/JAR artifacts `49140439677` — IN PROGRESS; compile/package step выполнялся.
  - Standalone Core + Terra integration `49140439879` — IN PROGRESS; compile step выполнялся.
  - Full upstream test report `49140439674` — IN PROGRESS; compile/package step выполнялся.
- **Integration runtime gate:** workflow job ещё не дошёл до статической проверки smoke script; runtime smoke step оставался PENDING. Push event не удовлетворяет условию запуска. Никакой PNX server не запускался.
- **Branch protection:** GitHub branch metadata вернула `protected=false`. Это отдельный governance-риск: требуемые checks не обеспечены защитой ветки. Изменения branch protection в этом checkpoint не выполнялись.
- **Интерпретация:** три независимые CI-проверки завершились успешно; полная сборка, integration packaging/static validation и full upstream report пока не имеют конечного результата. Не делать вывод о полном CI PASS до завершения этих workflow runs.
- **Следующий шаг:** повторно опросить оставшиеся workflow runs, проверить шаг статической валидации smoke harness и артефакты после завершения сборки; при ошибках получить логи и исправить. Runtime smoke запускать только после отдельного явного разрешения пользователя.
- **Статус:** Stage 1.3 IN PROGRESS; Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.


### 2026-12-13 — LOG-0271 — Повторная проверка завершения сборки и интеграционных jobs
- **UTC timestamp:** 2026-12-13T17:34:39Z.
- **Стадия / мини-стадия:** 1 / 1.3 (продолжение exact-HEAD CI аудита).
- **Проверенная рабочая ветка:** `pnx-terra-standalone-integration`; HEAD `8f6624d78eeae4fb345e7933feb89d575816d023`. Кодовый commit, проверяемый CI: `16c60d94dec76ac9bef5418cd3b36e3c2e2830a9`; текущий HEAD отличается только ledger updates.
- **Обновлённые CI результаты на кодовом commit:**
  - Required tests `49140439679` — SUCCESS; все 23 рабочих шага завершились успешно, включая platform-neutral regressions, PNX delegate/block-entity/runtime/entity-spawn contracts, Stage 35/36 lifecycle API и targeted villager trade regression.
  - PNX Core overlay CI v2 `49140439808` — SUCCESS.
  - Standalone Core overlay compile `49140439776` — SUCCESS.
  - Main build/JAR artifacts `49140439677` — SUCCESS; compile/package, сбор executable JARs, ConfigPack и аудит JNI прошли.
  - Standalone Core + Terra integration `49140439879` — IN PROGRESS; шаги миграции R4 ConfigPack, генерации bounds catalog и применения Stage 1–48 завершены; шаг compile Terra/Core/adapter всё ещё выполнялся. Последующие package, catalog, deployment и static smoke checks ещё не стартовали.
  - Full upstream test report `49140439674` — IN PROGRESS; compile/package выполнялся, полный Gradle test stage ещё не начался.
- **Аудит workflow и smoke harness:** подтверждено, что статическая проверка smoke script выполняется отдельным шагом; реальный PNX server smoke имеет условие только для ручного `workflow_dispatch` при `run_runtime_smoke=true`. Push-triggered CI не может запустить сервер.
- **GitHub governance:** branch metadata по-прежнему показывает `protected=false`; защита ветки и обязательные checks не настроены. В этом checkpoint настройки не менялись.
- **Runtime:** не запускался. Наличие успешных compile/test jobs не доказывает plugin enable, ConfigPack runtime load, generator attachment, chunk generation или сохранение мира.
- **Изменения production-кода:** не выполнялись; добавлена только эта запись журнала, чтобы не менять исходники во время активных exact-HEAD CI jobs.
- **Следующий шаг:** дождаться завершения integration и full upstream report; проверить все оставшиеся шаги, особенно static smoke validation и публикацию артефакта. При failure получить job logs и исправить на этой же ветке. Runtime gate сохранять закрытым до отдельного явного разрешения.
- **Статус:** Stage 1.3 IN PROGRESS; Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.


### 2026-12-13 — LOG-0272 — Завершение exact-HEAD CI и публикация интеграционного артефакта
- **UTC timestamp:** 2026-12-13T17:37:51Z.
- **Ветка:** `pnx-terra-standalone-integration`; предыдущий branch HEAD `c833791f399052551c73a215a41783b0fcbe0830`.
- **Проверяемый кодовый commit:** `16c60d94dec76ac9bef5418cd3b36e3c2e2830a9`.
- **Full upstream test report:** workflow run `49140439674` — SUCCESS.
- **Standalone Core + Terra integration:** workflow run `49140439879` — SUCCESS. Завершились успешно миграция R4 ConfigPack и генерация полного bounds catalog, применение Stage 1–48, компиляция Terra/Core/adapter, упаковка JAR/ConfigPack, проверка каталога внутри adapter JAR, deployment layout/world config и статическая проверка runtime smoke script.
- **Runtime smoke:** шаг 18 завершился как SKIPPED. Сервер не запускался; это ожидаемо для push event при выключенном manual runtime input.
- **Артефакт:** `pnx-terra-standalone-integration`, artifact ID `16687094378`, размер 112,717,495 bytes, не expired на момент проверки. Run upload завершился успешно.
- **Вывод:** CI build/package и статические integration gates пройдены. Это не является runtime acceptance: фактический запуск PNX, plugin enable, ConfigPack load в runtime, Terra generator attachment, генерация чанков/структур и проверка persistence не доказаны.
- **Изменения production-кода:** не выполнялись. Записан только результат CI в журнал.
- **Дальше:** перейти к аудиту содержимого опубликованного артефакта и его manifest/checksums; затем определить минимальный набор runtime acceptance assertions для отдельного ручного запуска. Запускать PNX только после явного отдельного разрешения.
- **Статусы:** Stage 1.3 остаётся IN PROGRESS до runtime acceptance. Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.


### 2026-12-13 — LOG-0273 — Аудит опубликованного integration artifact
- **UTC timestamp:** 2026-12-13T17:40:00Z.
- **Артефакт:** workflow `49140439879`, artifact `16687094378`, ZIP `pnx-terra-standalone-integration.zip` (112,717,495 bytes).
- **Целостность:** ZIP распакован для read-only проверки. Найдено 1,243 файла: 1,242 записи в `SHA256SUMS.txt` и сам checksum-файл. Все 1,242 контрольные суммы прошли `sha256sum -c`, расхождений нет.
- **Состав верхнего уровня:** adapter `PNX-Terra-1.0.0.jar` (12,046,251 bytes), PNX `powernukkitx.jar` (97,594,211 bytes), shaded Terra 6.6.1 (11,645,704 bytes), migrated ConfigPack, migration logs/reports, bounds summary, deployment scripts и runtime smoke harness.
- **Adapter inspection:** в JAR присутствуют `plugin.yml`, `TerraPlugin.class`, `PNXPlatform.class`, `TerraGenerator.class` и класс `OrigenBoundsCatalog`; plugin metadata: `name: PNX-Terra`, `main: org.powernukkitx.terra.TerraPlugin`, `api: 3.0.0`, `load: STARTUP`.
- **ConfigPack inspection:** `pack.yml` найден, id равен `OVERWORLD`; runtime version в manifest — Terra 6.6.1. Bounds summary: 235 roots / 235 profiles, 118 static, 117 runtime-bounded, 24 YAML-static, 0 unverified deny-all.
- **Существенное ограничение содержимого:** `content-pack/manifest.json` явно помечает статус как `partial-stage49-content-slice`; заявлено 13 fantasy features, 13 structures и 12 biomes. Следовательно, этот артефакт нельзя считать полным завершённым fantasy content scope. Отдельно в manifest указано, что фактические частоты размещения, runtime placement и соединение cave structures с естественными пещерами ещё не сертифицированы.
- **Deployment scripts:** README требует ставить только shaded `PNX-Terra-1.0.0.jar` в plugins и ConfigPack в `plugins/PNX-Terra/packs/OVERWORLD/`; скрипт preflight проверяет plugin metadata/classes и pack id, а smoke harness требует attachment/terrain/persistence markers. CI подтвердил только статическую проверку harness, не запуск сервера.
- **Вывод:** опубликованный ZIP целостен по SHA-256 и содержит ожидаемые runtime/deployment компоненты. Это подтверждает происхождение и упаковку артефакта, но не runtime correctness и не полноту всего Stage 49 fantasy content.
- **Изменения production-кода:** не выполнялись; добавлена запись аудита.
- **Следующий шаг:** сопоставить partial Stage 49 manifest с master content requirements и определить оставшийся scope; затем подготовить ручной runtime acceptance protocol. Реальный сервер запускать только после отдельного явного разрешения.
- **Статусы:** Stage 1.3 IN PROGRESS до runtime acceptance и закрытия content/provenance критериев; Stage 1.4 NOT STARTED; Stages 2–10 NOT STARTED.


### 2026-12-15 — LOG-0274 — Stage 1.3 exact-HEAD source audit and pre-change record
- **Starting branch / HEAD:** `pnx-terra-standalone-integration` / `f766dc3f1a71f1c6653cf96b33ca2837038fd101`; upstream tracking ref matches, zero ahead/behind. The pre-existing untracked `PNXRTP_CODEX_CONTEXT.md` is preserved.
- **Scope authority checked:** formal Stage 1.3 criterion in this ledger §3; Stage 1.2 WAL policy and errata in `STAGE_1_2_WAL_CAPACITY_AND_STORAGE_POLICY.md`; `PROJECT_DOSSIER_MASTER.md` §§10–14; current Terra adapter overlay, WAL/disk/heap implementation, tests, Gradle and integration/required-test workflows. Historical R15/STATUS and 2026-12-02 Stage 1 audit documents are stale snapshots and are not treated as exact-HEAD evidence.
- **Formal criterion:** Stage 1.3 is source stabilization: “Исправления внесены; нет известных незакрытых блокирующих дефектов в охваченном объёме; каждое изменение отражено в журнале”. Stage 1.4 owns regression verification and Stage 1.5 owns complete integration build. This work does not start either later mini-stage.
- **Pre-change blocker confirmed by source tracing:** `JournalDiskBudget.reserveCommitted()` reads `JournalCommittedDiskUsage.reconcileForPath()` before taking the reservation monitor, while `adjustCommitted()` publishes durable deltas under a different monitor. A concurrent writer can obtain a stale committed snapshot, then observe another writer's committed lease already released, and undercount total committed bytes. Existing disk-budget tests cover total-quota arithmetic, sibling WAL inventory, active reservations, aliases and cleanup but contain no deterministic snapshot/delta/reservation interleaving test.
- **Related source scope:** committed-root inventory/reconciliation, Linux `unix:dev` keying, committed/transient/maintenance reservations, retained cleanup leases, WAL append accounting, shard replacement publication and process-wide heap/maintenance gates are present. Their target-host resource calibration and cross-process coordination are explicitly not guaranteed by the source and are assigned to later runtime/environment validation in the Stage 1.2 policy; no such claim is made here.
- **Contradictory Stage 1.3 boundary records:** the formal criterion above and LOG-0209's correction state that live PNX runtime acceptance is not needed for Stage 1.3 and is deferred to Stage 10; policy erratum §40.8 likewise assigns target-JDK/runtime calibration to Stage 10. Later LOG-0265–LOG-0273 instead keep Stage 1.3 open pending live runtime acceptance, and LOG-0273 additionally conditions it on content/provenance scope. These statements conflict. No criterion is chosen or rewritten by this entry; no real server is launched.
- **Content boundary:** the current fantasy manifest labels itself `partial-stage49-content-slice` (12 biomes, 13 feature/structure roots). This is a real project/content-scope limitation, but the formal mini-stage 1.3 criterion does not define completion of the full fantasy catalog as a source-stabilization criterion. Its classification remains subject to the documented boundary conflict; no content work is started here.
- **Planned source correction:** make the committed inventory snapshot, admission reservation, and durable delta publication mutually serialized using one lock order; add deterministic concurrent regression coverage for durable-delta publication racing a second writer's admission, plus multiple simultaneous admission writers. Preserve fail-closed behavior and cleanup semantics.
- **Checks before change:** source and test files inspected; no test/build/runtime command executed in this pre-change record. No files outside the current branch are targeted. No commit/push/server launch.
- **Disposition:** Stage 1.3 remains IN PROGRESS pending source correction and focused verification. Stage 1.4 and 1.5 remain NOT STARTED.


### 2026-12-15 — LOG-0275 — Committed-usage admission made atomic; focused Stage 1.3 verification
- **Starting branch / HEAD:** `pnx-terra-standalone-integration` / `f766dc3f1a71f1c6653cf96b33ca2837038fd101`; no branch switch, commit, push, or PNX server launch.
- **Source changes:** `JournalCommittedDiskUsage.withSnapshotForAdmission()` now holds the inventory monitor across snapshot selection and the caller's admission action. `JournalDiskBudget.reserveCommitted()` reads capacity/free space, checks committed J and physical reserve, and installs the active committed reservation inside that action. `adjustCommitted()` already publishes durable deltas under the same inventory monitor. Therefore the order is inventory monitor → reservation monitor; durable delta publication cannot interleave between the snapshot read and reservation insertion. Lease closure remains reservation-monitor-only, so the reviewed production lock paths do not acquire the monitors in reverse order. A failure before reservation insertion releases the inventory monitor without creating a reservation; after a durable delta, failure recovery continues to invalidate/reconcile the inventory and retain reservations where existing callers require it.
- **New regression coverage:** `JournalDiskBudgetTest.committedAdmissionSerializesSnapshotWithDurableDeltas()` holds an admission snapshot, starts a durable delta writer and verifies that delta publication blocks until the second writer has installed its reservation; it then checks the updated snapshot and surviving reservation. `concurrentWritersShareTheCommittedQuota()` starts 12 writers against the final committed byte and verifies exactly one admission and exact aggregate reservation accounting.
- **Targeted compile results:** 87 selected platform-neutral candidate Java source/test files compiled with `javac --release 21 -Xlint:all -Werror` — PASS; same 87 files compiled with `javac --release 25 -Xlint:all -Werror` — PASS. No upstream Gradle full integration build was run because that is the distinct Stage 1.5 gate, which remains NOT STARTED by instruction.
- **WAL/journal regression results:** all 22 `tests/org/powernukkitx/terra/crosschunk/journal/*Test.java` main-based suites passed. This includes the new disk-budget concurrency tests, committed-root inventory, cleanup/publication failure tests, checkpoint, compaction, retention, encoding limits, poisoned fail-closed handling, spool/external-compactor admission, and shard startup/publication tests. The first run with the default JVM heap envelope stopped in the existing 320-MiB shard admission because available test-process budget was 266,957,520 bytes; rerun with test-only `-Xmx4g`, `pnxterra.journal.heap.nonJournalFloorBytes=0`, and `pnxterra.journal.heap.testOnlyAllowHeapOnly=true` passed all 22 suites. These are test-process overrides only; production defaults and fail-closed cgroup behavior were not changed. The new `JournalDiskBudgetTest` also passed five consecutive additional runs.
- **No-claim boundary:** no tests for the entire project or full upstream PNX/Terra/adapter workflow were run here; no runtime behavior, target-host heap/disk calibration, cross-process coordination, or exact-current-working-tree GitHub Actions run is claimed. The last documented successful upstream integration/required-test evidence remains LOG-0272/LOG-0273's source predecessor. The required validation for this local uncommitted source correction is the focused compile and 22 journal suites above.
- **Stage 1.3 criterion matrix:**

  | Formal requirement | Implementation/evidence | Result |
  |---|---|---|
  | Implement the Stage 1.2 global committed J policy, including stable total quota semantics and full dedicated-root inventory | `JournalDiskBudget`, `JournalCommittedDiskUsage`; formula, unopened sibling WAL and quota tests | IMPLEMENTED; focused tests PASS |
  | Keep snapshot, active reservation, and durable committed delta consistent with concurrent writers | Shared inventory lock around admission snapshot + reservation; durable deltas use that lock; two new deterministic concurrency regressions, 5 repeat runs | FIXED; PASS |
  | Reserve transient/maintenance/heap growth before allocation/publication and fail closed on uncertainty | `JournalDiskBudget`, `JournalMaintenanceGate`, `JournalShardGate`, `JournalHeapBudget`, `PlacementJournal`, `JournalShardedIndex`, spool/compactor call sites | Source present; related journal suites PASS; target runtime calibration is explicitly deferred to Stage 10 by policy §40.8 |
  | Preserve WAL/persistence/recovery, evidence and cleanup semantics; retain reservations if deletion/accounting is uncertain | `PlacementJournal`, checkpoint/compaction, `JournalEventSpool`, `JournalShardedIndex`; checkpoint, compaction, torn-tail, failed-open/close, poison and cleanup suites | Source reviewed; related journal suites PASS |
  | Keep every stabilization change recorded and avoid known blocking defects in this scope | This entry and LOG-0274 record the pre-change finding, fix, tests and limits | Formal source-stabilization criterion appears met |

- **Unresolved acceptance-boundary conflict (not changed):** ledger §3 says Stage 1.3 is source stabilization and assigns complete regression verification to 1.4 and complete integration build to 1.5. More specifically, LOG-0157 says “Stage 1.3 must close against its source-stabilization criterion” and explicitly defers runtime to Stage 10. Stage 1.2 policy §40.8 likewise assigns target-JDK/runtime calibration to Stage 10. Later LOG-0265–LOG-0273 instead state that Stage 1.3 remains open pending live PNX runtime acceptance; LOG-0273 additionally makes full content/provenance a condition. These requirements cannot be reconciled by implementation without choosing or rewriting a criterion. No server was launched and no criterion was silently selected. The fantasy manifest remains explicitly `partial-stage49-content-slice` (12 biomes and 13 roots); content catalogue completion is not stated by the formal Stage 1.3 row.
- **Disposition:** source fix and focused Stage 1.3 verification complete. Stage 1.4 and 1.5 remain NOT STARTED. Stage 1.3 remains **IN PROGRESS / NOT CERTIFIED** pending resolution of the documented acceptance-boundary contradiction; this is not a claim that the source-stabilization criterion itself failed.


### 2026-12-15 — LOG-0276 — Уточнение границ и сертификация Stage 1.3
- **Основание и сохранение истории:** эта запись не удаляет и не переписывает LOG-0157, LOG-0265, LOG-0273, LOG-0274 или LOG-0275. Она фиксирует разрешение противоречия и supersedes только выводы LOG-0265/LOG-0273 о том, что runtime acceptance и полнота контента являются блокерами Stage 1.3.
- **Первичный источник границ:** Ledger §3 задаёт Stage 1.3 как стабилизацию исходников с критерием «Исправления внесены; нет известных незакрытых блокирующих дефектов в охваченном объёме; каждое изменение отражено в журнале». В той же таблице Stage 1.4 отдельно требует регрессионные проверки критичных изменений Stage 1, а Stage 1.5 отдельно требует полной интеграционной сборки изменённых Core/Terra/adapter и итогового аудита.
- **Подтверждающие исходные записи:** LOG-0052 и Stage 1.2 policy report (§§40.7–40.8) сохраняют именно это разделение: реализация/стабилизация относится к 1.3, регрессионное исполнение — к 1.4, полная интеграционная сборка — к 1.5; target-JDK/runtime calibration относится к Stage 10. LOG-0157 разрешил предшествующую неоднозначность прямо: Stage 1.3 закрывается по source-stabilization criterion; live PNX runtime не нужен и не разрешён как условие закрытия; runtime отнесён к Stage 10. Dossier §11 повторяет формальную структуру, а его risk register не подменяет критерии мини-стадий.
- **Происхождение runtime-требования:** LOG-0265 описал runtime smoke instrumentation, появившуюся после CI/artifact work; LOG-0266 добавил ручной workflow gate, чтобы smoke нельзя было запустить без явного runtime input. Это подготовка и safety gate для последующей runtime-проверки, а не утверждённое изменение Stage 1.3. Ни запись, ни §3 не фиксируют принятого изменения плана, отменяющего LOG-0157. Runtime acceptance принадлежит Stage 10 (включая запуск сервера, plugin/ConfigPack load, attachment и проверку генерации/persistence); реальный сервер в рамках этой работы не запускался.
- **Происхождение fantasy content/provenance:** LOG-0273 проверил опубликованный artifact и верно зафиксировал SHA-256 и partial manifest (`partial-stage49-content-slice`, 12 biomes, 13 feature/structure roots), но затем ошибочно сделал полноту fantasy content и runtime acceptance условиями Stage 1.3. Полный каталог и schema/package acceptance принадлежат Stage 5 (в частности 5.1–5.5; требования каталога определяются content requirements), packaged ConfigPack/manifest/checksum — Stage 8 (8.3 и связанные delivery checks), а фактическое размещение в мире — Stage 10. Это остающиеся требования проекта, а не снятые критерии; их выполнение не является критерием Stage 1.3.
- **Окончательная граница:** критерий Stage 1.3 — формулировка Ledger §3 с учётом WAL-рисков, ограничений и дефектов, входящих в охваченный source scope. Она не включает критерии Stage 1.4, 1.5, 5, 8 или 10. Наличие унаследованных более поздних артефактов и CI материалов не означает принятия этих стадий и не меняет их критерии.
- **Проверка критериев 1.3:**

  | Требование Stage 1.3 | Реализация и доказательство | Результат |
  |---|---|---|
  | Внести стабилизирующие исправления по WAL bounded-capacity policy и выявленным дефектам в согласованном source scope | Исправление атомарного admission committed usage описано в LOG-0275; источники `JournalCommittedDiskUsage` и `JournalDiskBudget` | Выполнено; выбранные Java 21/25 компиляции PASS |
  | Не оставлять известный блокирующий дефект согласованного scope | Устранена гонка snapshot/durable-delta/reservation; проверены lock order, durable accounting и fail-closed/cleanup последствия (LOG-0274/0275) | Выполнено по проверенному source scope; известного открытого блокера 1.3 не осталось |
  | Отразить каждое изменение и доказательства в журнале | LOG-0274 — исходный дефект и scope; LOG-0275 — исправление и проверки; эта запись — формальная граница стадий | Выполнено |
  | Проверить исправление доступными focused regressions без заявления о полном Stage 1.4/1.5 или runtime | 87 выбранных Java-файлов компилируются `--release 21` и `--release 25` с `-Xlint:all -Werror`; все 22 journal suite PASS; `JournalDiskBudgetTest` дополнительно PASS 5/5 повторов (подробности/ограничение JVM envelope в LOG-0275) | Выполнено; это локальное evidence для source correction, не сертификация 1.4/1.5/10 |
- **Что остаётся за пределами 1.3:** обязательные критерии не удалены и не ослаблены: Stage 1.4 остаётся NOT STARTED (полный набор регрессионных проверок по её критерию); Stage 1.5 остаётся NOT STARTED (полная интеграционная сборка и итоговый audit); content completeness — Stage 5; delivery provenance/checksums — Stage 8; live runtime acceptance — Stage 10. Никаких серверных или smoke запусков не выполнялось.
- **Итог:** Stage 1.3 **CERTIFIED** по её исходному критерию Ledger §3. Stage 1 остаётся **IN PROGRESS**; 1.4 и 1.5 — **NOT STARTED**. Изменение статуса не утверждает готовность последующих стадий, полный fantasy catalog или runtime acceptance.


### 2026-12-15 — LOG-0277 — Stage 1.4 regression verification
- **Критерий:** Ledger §3 требует адресные regression checks для границ, роста индексов, checkpoint/recovery и регрессий критичных изменений Stage 1. Stage 1.4 завершена до приёмки Stage 1.5; запуск PNX/runtime не входит в эту мини-стадию.
- **Изменение теста:** `PlacementJournalCompactionTest` теперь проверяет, что malformed `placements` index root выявляется во время preflight, WAL остаётся пустым, а после исправления производного index root тот же открытый journal принимает запись. Старое имя/утверждение теста предполагали post-WAL публикационный отказ, но на Java 21 `JournalFileSystem.exists()` корректно распространял `FileSystemException: Not a directory` уже при первом чтении индекса до append. Это была неверная предпосылка fault fixture, не production-дефект; fail-closed код не ослаблялся.
- **Основной runner:** `validation/run-core-tests.sh` собрал candidate Java 21 regression source set с `javac --release 21 -Xlint:all -Werror` и выполнил все 45 включённых `*Test` main classes — PASS. Включены точные shard entry/byte ceilings и replacement preflight, placement/event bounds, disk budget/admission and concurrent writer regression, cleanup reservation, checkpoint stream/integrity, torn-tail/corruption recovery, interrupted compaction/marker recovery, WAL replay, poisoning and lifecycle shutdown. В частности `JournalShardedIndexTest` проверяет 80 MiB exact boundary, many-small-value growth и replacement peak; `Stage37WalRecoveryTest` завершил 36 assertions; `PlacementJournalCompactionTest` включает bounded 65,537-event multi-pass merge и crash-recovery cases.
- **Contract regressions:** на JDK 21 прошли `run-delegate-contract-compile.sh` (`PNXDelegateContractTest`), `run-pnx-be-contract-compile.sh` (BlockEntity NBT, intent applier, staged sign, spawner/container), `run-runtime-contract-compile.sh` (`LevelLifecycleHooksTest`, `PnxGenerationJournalRuntimeLifecycleTest`) и `run-entity-spawn-contract-compile.sh` (`PnxEntitySpawnIntentApplierContractTest`). `run-stage36-pnx-api-patch-test.sh` на exact standalone Core overlay прошёл: lifecycle ordering/retry safety и API checks — PASS.
- **Required static validation:** `validate-project-inputs.py` — PASS (60 YAML, 28 JSON, 20 Python, 1 TOML, 7 XML; required inventory and manifest checks); bash syntax check всех candidate shell scripts — PASS; `git apply --stat` всех active patches — PASS; `check-stage37-42-patch.sh` — exact baseline/parity PASS.
- **Среда и точность результата:** JVM-процессы regression suites использовали только test-process overrides `-Xmx4g` и `pnxterra.journal.heap.nonJournalFloorBytes=0`, поскольку изолированный heap gate при default JVM budget отказывал на доступных ~269 MiB при shard admission 320 MiB. Production settings, quota checks и тестовые assertions не менялись ради прохождения.
- **Результат:** все требуемые границы, индексный рост, checkpoint/recovery и смежные regression/contract checks пройдены; Stage 1.4 **CERTIFIED**. Stage 1.5 перешла в **IN PROGRESS**; Stage 1 остаётся IN PROGRESS. PNX-сервер/smoke не запускались.


### 2026-12-15 — LOG-0278 — Stage 1.5 integration progress and Java 25 compatibility audit
- **UTC timestamp:** 2026-12-15T02:04:33Z.
- **Критерий:** Ledger §3 требует полную интеграционную сборку изменённых PNX Core, Terra и adapter на закреплённых ревизиях, проверку артефактов и итоговый аудит Stage 1. Пропуски обязательных задач не засчитываются.
- **Закреплённые исходники во временных изолированных checkout:** standalone Core `94366754702c88cdeea4a2f6316a6785c1099251`; Terra `016961c19c41c2501737599175937ae40699beb1`; PNX-Terra adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`. Рабочая ветка проекта не переключалась; коммиты и push не выполнялись.
- **Java target audit:** пользователь подтвердил, что целевой PNX runtime работает на Java 25; pinned Core build также задаёт toolchain 25, `sourceCompatibility`/`targetCompatibility` 25 и `options.release=25`. Terra 6.6.1 требует build runtime Java 21: её pinned Gradle/Groovy/ASM pipeline не читает Java 25 classfiles; Terra `buildSrc/CompilationConfig.kt` задаёт `sourceCompatibility`/`targetCompatibility` 21, а все `JavaCompile` tasks задают `options.release=21`. Adapter запускался на Java 25 (Core wrapper) с Core JAR на compile classpath; его закреплённые `sourceCompatibility`/`targetCompatibility` равны 21, `options.release` отдельно не задан. Это означает JDK 25 для чтения classpath и компиляции, но classfiles adapter уровня Java 21; настройки проекта не менялись.
- **Основные сборки:** standalone Core `assemble buildForGithubAction` на Java 25 завершилась `BUILD SUCCESSFUL` (Gradle 9.9.3, 9 задач выполнено). Terra `:platforms:bukkit:common:shadowJar` на Java 21 завершилась `BUILD SUCCESSFUL` (125 задач, 4 выполнено, 121 up-to-date). Adapter `assemble shadowJar` на Java 25 против только что собранного Core JAR завершилась `BUILD SUCCESSFUL` (5 задач, 4 выполнено, 1 up-to-date; 14 deprecation/removal warnings).
- **Корректировка сборочной среды adapter:** первая ручная попытка adapter не имела локально опубликованного Terra shaded dependency и завершилась 8 `cannot find symbol` ошибок для `PlacementGuardHost`. Был повторён официальный helper шаг публикации фактически собранного shaded Terra JAR в локальный Maven repository и повторно выполнена та же adapter сборка. Повторный запуск прошёл; production-код и критерии не менялись.
- **Полный Terra assemble:** обязательная команда `assemble :platforms:bukkit:common:shadowJar` на Java 21 запускалась несколько раз. Остальные видимые задачи Terra, включая compile/assemble CLI, Fabric, Minestom, mixin и Bukkit-common, завершились или были up-to-date; полный build завершился ошибкой `:platforms:bukkit:nms:v1_21_5:paperweightUserdevSetup`. Paperweight завершил `remapMinecraft`, затем вызванный `org.jetbrains.java.decompiler.main.decompiler.ConsoleDecompiler` завершился exit code 143 во время `setupMacheSources`; одинаковый результат воспроизведён отдельным task и повторным полным assemble. Это блокирует прохождение полного Terra assemble gate; причина SIGTERM не установлена, поэтому результат не классифицируется как подтверждённый кодовый дефект или как успешная сборка.
- **Артефакты и фактический bytecode:** получены `powernukkitx.jar` (97,594,208 bytes, SHA-256 `c4710c988a7d602f772610aa49b55b582ebd607716b21b6fb74f9b75d9f1b442`), Terra shaded `Terra-common-6.6.1-BETA+016961c19-shaded.jar` (11,646,163 bytes, SHA-256 `bca2d11e081618edcf37004edb4e006b0df641f8b52e3ee2fbce06547795e5a1`) и `PNX-Terra-1.0.0.jar` (12,047,741 bytes, SHA-256 `d19bd97792255bff6417c2f6e8daafbd3a10cd0c5efc0358ed22d38beddd8e8a`). Сканирование всех class entries: Core содержит maximum major 69 (Java 25) и зависимости с более старыми major; Terra shaded и adapter содержат maximum major 65 (Java 21). Все три JAR технически совместимы с Java 25 runtime по версии classfile; Terra не может быть собран JDK 25 по ограничению своего build tooling. Это проверка individual JARs, не подтверждение полного Terra assemble или deployment package.
- **Не выполнено:** полный Terra `assemble`; end-to-end официальный integration helper до финальных manifest/config/deployment/artifact checksums; окончательный аудит Stage 1. Сервер, runtime smoke и Stage 2 не запускались. Smoke не требуется для Stage 1.5 и остаётся вне этой проверки.
- **Disposition:** Stage 1.4 остаётся CERTIFIED; Stage 1.5 остаётся IN PROGRESS, поскольку обязательный полный Terra assemble завершился неуспешно. Основная Stage 1 остаётся IN PROGRESS. Сертификация не выдана; критерии и задачи не исключались.


### 2026-12-15 — LOG-0279 — Stage 1.5 SIGTERM diagnosis and artifact/deployment gates
- **UTC timestamp:** 2026-12-15T02:11:53Z.
- **Продолжение LOG-0278:** повторные успешные сборки Core, Terra shaded JAR и adapter не запускались. Анализ использовал сохранённые Gradle/Paperweight логи, cgroup/ulimit и уже собранные JARs; Terra full assemble для проверки временного fixture был снова выполнен и вновь завершился на `setupMacheSources` с Vineflower exit code 143.
- **Лимиты среды:** видимый `/sys/fs/cgroup/memory.max=max`; в `memory.events` `oom=0`, `oom_kill=0`, `high=0`, `max=0`; `memory.current` при проверке около 2.59 GB. `pids.current=205` при `pids.max=9521`; `cpu.max=max 100000` (нет квоты CPU). `ulimit` показывает unlimited для CPU time, virtual memory и max memory size. В доступных cgroup counters признаков OOM или исчерпания process/pid/cpu лимитов нет. Это не позволяет исключить внешнюю квоту Codespaces, не отображённую в текущем cgroup namespace.
- **Gradle/Paperweight:** полный Terra assemble последовательно выполняет остальные видимые Terra модули; `remapMinecraft` завершается за ~35.5 s, затем запускается Vineflower для `setupMacheSources`, где процесс заканчивается с 143. В `paperweight-userdev` `Jar_runnerKt.runJar` запускает отдельный JVM через `ProcessBuilder` и вызывает `Process.waitFor()` без заданного timeout. Следовательно, явный Gradle/Paperweight task timeout в inspected path не найден. Gradle daemon logs не сообщают sender PID или причину доставленного SIGTERM.
- **Ограничение диагностики:** `strace` недоступен текущему sandbox из-за `PTRACE_TRACEME: Operation not permitted`. Для установления отправителя SIGTERM потребовалась бы трассировка процесса/ядра, которая в текущем исполнении недоступна без отдельного privileged authorization; такой запрос не делался. Итоговая наблюдаемая причина: дочерний Vineflower JVM получает внешний SIGTERM; конкретный supervisor/timeout не установлен. Нельзя обоснованно утверждать, что это OOM, явный Gradle timeout или доказанный предел Codespaces.
- **Доступные Stage 1.5 package/deployment gates:** `check-bounds-catalog-jar.sh` на собранном adapter JAR прошёл: 235 profiles, 118 statically verified, 117 runtime bounded, max horizontal reach 256, packId `overworld`. JAR содержит `plugin.yml`, `TerraPlugin`, `PNXPlatform`, `TerraGenerator`, `OrigenBoundsCatalog` и `packs/default.zip`; plugin descriptor проверен как PNX-Terra 1.0.0, main `org.powernukkitx.terra.TerraPlugin`, API 3.0.0, `load: STARTUP`. `deployment/configure-terra-world.sh` прошёл на изолированном временном deployment fixture: ConfigPack `OVERWORLD`, ожидаемый shaded adapter, выбор pack `overworld`, сохранение seed и остальных generator options/Nether/End, backup исходного config — PASS. Сервер не запускался.
- **Checksum evidence:** SHA-256 трёх собранных JARs записаны в LOG-0278 и сверены повторным чтением артефактов. Полный интеграционный delivery/archive manifest, собранный только после успешного полного Terra assemble, не создан; этот критерий нельзя считать закрытым на основании individual JAR checksums.
- **Оценка выполнимости:** в текущем Codespace доступные наблюдаемые лимиты не объясняют SIGTERM, а сам SIGTERM sender недоступен для идентификации из-за запрета ptrace. Несколько полных попыток не смогли завершить обязательную Terra task; поэтому Stage 1.5 сейчас не может быть сертифицирована здесь. Воспроизводимая сертификация требует выполнить pinned Terra `assemble :platforms:bukkit:common:shadowJar` в execution environment, где Vineflower child process может завершиться без внешнего SIGTERM, сохранить полный process/Gradle log, затем повторить оставшиеся официальные helper package/manifest/checksum gates. Ни одна обязательная задача не исключалась.
- **Disposition:** Stage 1.5 остаётся IN PROGRESS; Stage 1 остаётся IN PROGRESS. Итоговый аудит и CERTIFIED не выдаются до полного Terra assemble и оставшихся integration gates. Stage 1.4 остаётся CERTIFIED; Stage 2 не начиналась. PNX server/runtime smoke, commit и push не выполнялись.


### 2026-12-15 — LOG-0280 — Stage 1.5 continuation preflight
- **Основание:** продолжение прямо разрешено пользователем после восстановления состояния; задача продолжается с незакрытого блока LOG-0279. Stage 2, server и runtime smoke пока не запускались.
- **Local state:** active branch `pnx-terra-standalone-integration`, HEAD `f766dc3f1a71f1c6653cf96b33ca2837038fd101`; существующие working-tree changes сохранены. `CONTRIBUTORS.md` содержит требуемый username/model disclosure для fork checkpoint; `AGENTS.md` не изменён. `i-didnt-check-my-work.md` сохранён без правок.
- **Build environment:** JDK 21 (`/usr/local/sdkman/candidates/java/21.0.13.0+2-ms`) и JDK 25 установлены. Ни pinned source checkout, ни Stage 1.5 build artifacts/logs из LOG-0278/0279 в текущем `/tmp`, workspace build directories или Gradle daemon log paths не обнаружены. Поэтому успешные отдельные Core/Terra shaded/adapter builds из LOG-0278 в этой сессии повторно не запускаются.
- **Pinned source provenance correction:** Terra `016961c19c41c2501737599175937ae40699beb1` получен из `PolyhedralDev/Terra`; adapter `74318b4a1eae95322550f12d5eb8a76d92a93731` — из `PowerNukkitX-Bundle/PNX-Terra`. Core `94366754702c88cdeea4a2f6316a6785c1099251` не находится в `PowerNukkitX/PowerNukkitX`; GitHub metadata связывает его с fork `fjdjkd619-source/PNXRTP`, откуда exact commit получен. Checkouts находятся в `/tmp/PNXRTP-stage15/{terra,pnx,adapter}`. Первая попытка получить Core SHA из upstream отвергнута как отсутствующий ref; production/workspace files не затронуты.
- **SIGTERM status:** причина exit 143 остаётся неустановленной. Доступные прошлые Gradle/Paperweight raw logs отсутствуют в текущем execution filesystem; предыдущие ledger claims о cgroup/ptrace не выдаются за повторённые измерения. Для следующей попытки предусмотрена запись полного Gradle output и периодического process/resource snapshot без изменения pinned source semantics.
- **Next operation:** применить только уже описанные в `validation/verify-standalone-core-build.sh` deterministic build-preparation edits к изолированному Terra checkout, затем выполнить exact pinned full Terra `assemble :platforms:bukkit:common:shadowJar` под JDK 21 с полным сохранённым log и процессной диагностикой. Успешные PNX Core и adapter task не запускать, пока Terra build не завершится; после успешного Terra build использовать существующий integration helper и проверять Gradle UP-TO-DATE для ранее успешных компонентов.
- **Disposition:** Stage 1.5 остаётся IN PROGRESS; Stage 1 остаётся IN PROGRESS. Данная preflight запись сама по себе не подтверждает build или test результат.


### 2026-12-15 — LOG-0281 — Terra build diagnostic preparation
- **Pinned checkout:** preparation edits applied only to `/tmp/PNXRTP-stage15/terra`, at the exact Terra pin from LOG-0278. The edits match the existing `verify-standalone-core-build.sh` build preparation: exclude the optional unpublished Allay platform, prefer the existing Google Maven Central mirror, remove the redundant pinned Kotlin/JVM plugin declaration, and apply the existing pinned Minecraft 1.21.5 VillagerType compatibility adjustment. No source or build file in the PNXRTP workspace was changed for this preparation.
- **Measured current environment before build:** JDK 21 and 25 are installed; active default is 25. Visible cgroup memory limit is `max`; memory events show `oom=0`, `oom_kill=0`, `high=0`, `max=0`; CPU quota is unlimited (`max 100000`); PID count 166/9521; `ulimit` CPU time, memory size and virtual memory are unlimited. These readings do not rule out an external supervisor or host-level termination.
- **Permission boundary:** pinned checkouts were obtained with an approved network clone. A new Gradle build must download/resolve Gradle and Maven artifacts, which requires separate network-enabled command authorization. No Gradle task has been started yet. Pending command: pinned Terra full `assemble :platforms:bukkit:common:shadowJar`, JDK 21, dedicated Gradle cache under `/tmp/PNXRTP-stage15`, complete console log and one-second process/resource sampling.
- **Disposition:** SIGTERM root cause remains undetermined until the monitored build produces evidence. Stage 1.5 remains IN PROGRESS; no previous successful Core or adapter build was repeated.


### 2026-12-15 — LOG-0282 — Restore pinned Terra checkout and prepare monitored build
- **UTC timestamp:** 2026-12-15T16:46:39Z.
- **Основание:** продолжение Stage 1.5 по запросу пользователя. `/tmp/PNXRTP-stage15` отсутствовал в текущем execution filesystem, поэтому build-preparation checkout из предыдущей сессии нельзя было использовать; успешные Core/adapter проверки не повторялись.
- **Checkout:** после отдельного сетевого разрешения восстановлен `PolyhedralDev/Terra` в `/tmp/PNXRTP-stage15/terra`; `HEAD` проверен как `016961c19c41c2501737599175937ae40699beb1`.
- **Подготовка только изолированной копии:** повторены ранее описанные детерминированные правки: исключён optional unpublished Allay platform, добавлен Google Maven Central mirror, удалено повторное объявление Kotlin/JVM plugin в buildSrc, применён pinned 1.21.5 VillagerType fallback compatibility fix. Проверен `git diff --check`; изменены только три файла изолированного Terra checkout. Исходники/конфигурация рабочего репозитория не менялись.
- **Проверка:** exact pinned HEAD подтверждён перед подготовкой; diff совпадает с четырьмя ранее описанными подготовительными действиями. Gradle пока не запускался; build/test status не менялся.
- **Ограничения / разрешение:** для Gradle/Maven dependency resolution запрошено отдельное сетевое разрешение. Полный monitored `assemble :platforms:bukkit:common:shadowJar` под JDK 21 ещё не запускался.
- **Disposition:** Stage 1.5 и Stage 1 остаются IN PROGRESS; Stage 2 не начата. Сервер, runtime smoke, commit и push не выполнялись.


### 2026-12-15 — LOG-0283 — Monitored Terra full assemble in progress
- **UTC timestamp:** 2026-12-15T16:52:20Z.
- **Command:** pinned Terra `./gradlew --no-daemon --build-cache --parallel --max-workers=2 assemble :platforms:bukkit:common:shadowJar --stacktrace`, OpenJDK 21.0.13, dedicated `GRADLE_USER_HOME=/tmp/PNXRTP-stage15/gradle-home`.
- **Permission:** separate user-approved network authorization was used for Gradle/Maven dependency resolution and this single Terra build.
- **Observed progress:** Gradle 8.12 wrapper distribution downloaded; `buildSrc` configuration/compile tasks progressed; project configuration reached Fabric/Loom and remapped 3 modImplementation API mods plus 4 runtime mods, then began remapping 50 runtime-only mods. At the timestamp above, the build was still running and no Vineflower process/result had been observed.
- **Diagnostics:** complete console output is being retained at `/tmp/PNXRTP-stage15/diagnostics/terra-full-assemble.log`; one-second process/resource samples at `/tmp/PNXRTP-stage15/diagnostics/terra-process-samples.log`. Latest visible cgroup sample had no memory OOM/high/max or PID/CPU limit event; this does not exclude external termination.
- **Disposition:** no build pass/failure declared while command is active. Stage 1.5 remains IN PROGRESS; no Core/Adapter task, server, runtime smoke, commit or push was started.


### 2026-12-15 — LOG-0284 — Full Terra assemble reproduced Vineflower SIGTERM with process samples
- **UTC timestamp:** 2026-12-15T16:58:07Z.
- **Result:** pinned Terra full assemble failed after 8m29s, exit 1, at `:platforms:bukkit:nms:v1_21_5:paperweightUserdevSetup` / `setupMacheSources`; `remapMinecraft` succeeded in 58.821s. The nested `ConsoleDecompiler` exited 143. Other parallel Terra tasks continued; overall Terra full assemble did not pass.
- **Retained evidence:** Gradle output `/tmp/PNXRTP-stage15/diagnostics/terra-full-assemble.log`; one-second samples `/tmp/PNXRTP-stage15/diagnostics/terra-process-samples.log`; Paperweight/Vineflower output `/tmp/PNXRTP-stage15/gradle-home/caches/paperweight-userdev/v2/work/setupMacheSources_88b139dc3db00242d3592731e450bc84107e5b172b0bedcd12d938ab88d8c46d/decompile.jar.log` (10,637 lines, 2,155,825 bytes; ends during tag-provider classes without a Java exception).
- **Process measurements:** Vineflower PID 17208 ran for 23 sampled seconds before disappearing with exit 143; peak sampled RSS was 2,420,584 KiB, and its command line specified `-Xmx4G`. Overall cgroup `memory.peak` was 6,696,603,648 bytes; sampled `memory.current` peak was 6,561,792,000 bytes. `memory.max`/`memory.high` were `max`, `memory.events` remained `oom=0`, `oom_kill=0`, `high=0`, `max=0`; CPU quota and PID limits were not reached. These readings show no cgroup OOM event but do not identify an external signal sender or exclude host supervision.
- **Diagnosis:** Paperweight reports a child-process SIGTERM/exit 143; Vineflower log ends without an internal exception. Cause and sender remain unconfirmed. `strace` is installed; next diagnostic is a privileged, signal-focused trace of the failing Paperweight task using already cached inputs, followed by full assemble only if that task succeeds.
- **Disposition:** Stage 1.5 and Stage 1 remain IN PROGRESS. The integration helper and Core/Adapter checks after Terra success were not run; server/runtime smoke, Stage 2, commit and push remain unstarted.


### 2026-12-15 — LOG-0285 — Paperweight trace attempt inconclusive
- **UTC timestamp:** 2026-12-15T17:03:22Z.
- **Command:** privileged, offline `strace -f` attempt around only `:platforms:bukkit:nms:v1_21_5:paperweightUserdevSetup`; cached vanilla download/extract/remap steps were skipped and the task reached `setupMacheSources`.
- **Result:** no `SIGTERM`, `kill`, `tgkill`, `tkill`, or `pidfd_send_signal` record was captured. The trace file contains only helper-process exits; the traced Gradle command remained without further task output, and this diagnostic attempt was interrupted, exiting 130. It provides no attribution for the prior Vineflower SIGTERM.
- **Next diagnostic:** run the exact cached Vineflower `ConsoleDecompiler` command directly under `strace`, using its recorded input JAR/config and Java 21. This avoids Gradle's single-use daemon fork and allows the trace to observe the decompiler process directly. If it completes, rerun the official Terra full assemble with cached dependencies.
- **Disposition:** Stage 1.5 and Stage 1 remain IN PROGRESS. No integration helper, Core/Adapter task, server, runtime smoke, Stage 2, commit or push.


### 2026-12-15 — LOG-0286 — Direct Vineflower decompilation completed under signal trace
- **UTC timestamp:** 2026-12-15T17:13:04Z.
- **Command:** replayed the exact cached `ConsoleDecompiler` invocation recorded from Paperweight, with Java 21, the pinned Vineflower 1.11.1 JAR, same config and remapped Minecraft input, same `-Xmx4G`, and the expected `decompile.jar` output; wrapped directly by privileged signal-focused `strace`.
- **Result:** Vineflower exited 0; `decompile.jar` is 6.7 MiB and `unzip -t` reported no errors. Direct log ends with normal class decompilation completion. The direct-process strace contains no SIGTERM/kill record.
- **Diagnosis update:** Vineflower itself can finish successfully on the pinned input when run directly. Prior SIGTERM occurs in Paperweight/Gradle execution context or from an external actor during that context; this comparison does not yet identify a sender or prove a memory/timeout cause.
- **Next operation:** retry the official pinned Terra full assemble with `--offline`, using the now-populated dependency cache and generated Paperweight output. Preserve a new complete Gradle/process log. If it passes, continue with the existing integration helper and required artifact/deployment/checksum gates.
- **Disposition:** Stage 1.5 / Stage 1 remain IN PROGRESS; no certification or downstream component/runtime work yet.


### 2026-12-15 — LOG-0287 — Offline full assemble blocked by sandbox daemon socket
- **UTC timestamp:** 2026-12-15T17:13:47Z.
- **Command:** retried pinned Terra full `assemble :platforms:bukkit:common:shadowJar` on JDK 21 with `--offline`, using the populated Gradle dependency cache and retaining process/resource diagnostics.
- **Result:** Gradle failed before project configuration/tasks because its single-use daemon could not bind its local TCP socket: `java.net.SocketException: Operation not permitted`. This is a sandbox socket restriction; no dependency resolution or Terra task ran in this attempt.
- **Next step:** request elevated execution for the same offline full assemble. It needs local daemon socket access only; no external dependency downloads are expected.
- **Disposition:** Stage 1.5 / Stage 1 remain IN PROGRESS; direct Vineflower success does not count as Terra full assemble. No integration helper, Core/Adapter task, server, runtime smoke, Stage 2, commit or push.


### 2026-12-15 — LOG-0288 — Saved stopping point after user interruption
- **UTC timestamp:** 2026-12-15T17:27:23Z.
- **User direction:** preserve completed work and record the exact stopping point in this ledger and `CODEX_RECOVERY_STATE.md`.
- **Pending operation:** elevated offline Terra full assemble was requested after LOG-0287 because Gradle daemon startup needs local TCP socket access. The command request was aborted by the user before execution. Verified that no Gradle/Vineflower/strace process remains and the expected elevated-build log/sample files were never created.
- **Current evidence:** direct pinned Vineflower command completed under Java 21 and output JAR validated; official Terra full assemble still failed in Paperweight under the prior run with nested exit 143; offline retry in the restricted sandbox failed before any tasks due local socket denial. Therefore Stage 1.5 is NOT certified.
- **Next step:** resume only when directed/approved: run pinned Terra `assemble :platforms:bukkit:common:shadowJar` on Java 21 with `--offline` and elevated local daemon socket access. No dependency download is required based on the populated cache. On Terra success, run the existing integration helper, finish artifact/deployment/manifest/checksum gates, then certify Stage 1 if all criteria pass. After that, proceed to Stage 2 without creating mini-stages, per user instruction.
- **Boundaries:** do not launch PNX or runtime smoke; do not commit/push; do not begin Stage 3. Preserve existing workspace modifications and the fork review checkpoint files.
- **Disposition:** Stage 1.5 and Stage 1 remain IN PROGRESS; Stage 2 has not started.


### 2026-12-15 — LOG-0289 — Android-local Stage 1.5 environment recovery preflight
- **Инструкции / recovery:** прочитаны `AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `README.md`, `CODEX_RECOVERY_STATE.md` и предыдущие записи ledger до LOG-0288. Ветка соответствует recovery. Обязательные fork-checkpoint файлы уже существуют: `i-didnt-check-my-work.md` содержит ожидаемую строку; `CONTRIBUTORS.md` содержит `fjdjkd619-source via GPT-6 (unreviewed AI-assisted contribution)`. GitHub CLI в текущем окружении отсутствует; существующие записи не менялись.
- **Локальная среда:** `uname` подтвердил Android `aarch64` PRoot-Distro Linux; Codespaces/cloud checkout не использовались. Рабочее дерево PNXRTP доступно, содержит 4,757 Java production source files; ветка `pnx-terra-standalone-integration`, HEAD `f766dc3f1a71f1c6653cf96b33ca2837038fd101`, `git status` чистый.
- **Java / Gradle:** доступен OpenJDK `21.0.13.1` (`/usr/lib/jvm/java-21-openjdk-arm64/bin/java`); JDK 25 и системный Gradle не обнаружены. В wrapper PNXRTP указан Gradle `9.9.3`; wrapper JAR присутствует и имеет SHA-256 `621008afc4f5d59357fcf06ffa644dd5aade5e091bdc363742710445f73cdaf8`. Локальные `~/.gradle`, project `.gradle`, wrapper distributions и caches не найдены; Gradle wrapper ещё не запускался. Terra pin использует Gradle 8.12 согласно предыдущей инвентаризации.
- **Pinned checkouts:** ожидаемый recovery path `/tmp/PNXRTP-stage15/terra` отсутствует. На Android storage найдены каталоги `/storage/emulated/0/генератор/1/{terra,pnx,adapter}`, но все пусты (только каталоги, без git metadata или файлов); pinned Terra checkout `016961c19c41c2501737599175937ae40699beb1` в текущем локальном окружении не найден. Отдельных Core `94366754702c88cdeea4a2f6316a6785c1099251` и adapter `74318b4a1eae95322550f12d5eb8a76d92a93731` checkouts и предыдущих build artifacts/logs также нет.
- **Helper и сборочный gate:** `validation/verify-standalone-core-build.sh` проверяет точные HEAD для Core/Terra/adapter; применяет документированные deterministic build-preparation edits только к изолированным source checkouts; выполняет Terra `assemble :platforms:bukkit:common:shadowJar` под JDK 21, затем standalone Core `assemble buildForGithubAction` под JDK 25 и adapter `assemble shadowJar` против собранного Core JAR. Скрипт проверяет по одному Terra shaded JAR, Core runnable JAR, adapter JAR и manifest Main-Class. Полный Terra gate обязателен и прежняя неудача Paperweight/Vineflower exit 143 остаётся незакрытой; прямой успешный decompiler запуск его не заменяет. Дополнительные package/deployment/manifest/checksum gates из LOG-0279 обязательны для итогового Stage 1 audit.
- **Ресурсы:** на момент проверки `free -h` показывал 7.5 GiB RAM всего, 2.5 GiB доступно и 4.4 GiB swap; файловая система имела около 153 GiB свободного места. Это моментальный снимок Android-хоста, а не гарантия доступного лимита для Java процесса; предыдущий Vineflower запуск запрашивал `-Xmx4G` и завершался внешним SIGTERM.
- **Конкретное продолжение:** (1) восстановить Terra, Core и adapter в изолированные локальные checkout paths по зафиксированным SHA и сверить их перед любыми edits; (2) применить только существующие helper build-preparation edits в соответствующих checkout’ах; (3) получить локальные Gradle wrapper distributions и Maven dependencies, затем выполнить Terra full assemble под Java 21 с полным Gradle log и процессными/ресурсными samples; (4) только при его успехе выполнить helper-компоненты Core/adapter после обеспечения JDK 25, затем оставшиеся packaging/deployment/manifest/checksum gates; (5) выдать Stage 1.5/Stage 1 certification только при выполнении каждого критерия и записать evidence. В этой preflight сборка, сервер, runtime smoke и Stage 2 не запускались.
- **Disposition:** рабочее дерево Stage 1.5 локализовано, но источники и build cache не восстановлены; Stage 1.5 и Stage 1 остаются IN PROGRESS. Никакая сертификация не выдана; commit/push не выполнялись.


### 2026-12-15 — LOG-0290 — Restore pinned Terra source on Android-local storage
- **Действие:** восстановлен только pinned Terra source checkout в `/tmp/PNXRTP-stage15/terra` через локальный Git fetch с `PolyhedralDev/Terra` на текущем Android `aarch64` устройстве. Cloud/Codespaces не использовались.
- **Проверка pin:** `HEAD` точно `016961c19c41c2501737599175937ae40699beb1`; checkout detached и чистый. Terra `gradlew` исполняемый; его wrapper distribution закреплён на Gradle `8.12` с SHA-256 `7a00d51fb93147819aab76024feece20b6b84e420694101f276be952e08bef03`.
- **Границы восстановления:** Terra build-preparation edits пока не применялись; wrapper не запускался, Gradle distribution/dependencies и cache не скачивались. Core и adapter checkouts не восстановлены. Ни одного Gradle task не запускалось.
- **Следующий план Stage 1.5:** сначала применить только четыре существующие в helper deterministic Terra build-preparation edits; затем восстановить exact pinned Core и adapter checkouts и обеспечить Java 25 для Core. Под Java 21 выполнить обязательный Terra `assemble :platforms:bukkit:common:shadowJar` с полным логом/process-resource sampling. Только при Terra pass запускать оставшуюся цепочку `verify-standalone-core-build.sh` (Core `assemble buildForGithubAction`, adapter `assemble shadowJar` против собранного Core JAR), затем завершить отдельные package/deployment/manifest/checksum gates из LOG-0279 и Stage 1 audit. С учётом Vineflower `-Xmx4G` и текущих 2.5 GiB доступной RAM до сборки повторно проверить освобождённую память; это измерение не подтверждает, что полный build завершится.
- **Disposition:** pinned Terra source восстановлен локально; build environment восстановлена частично. Stage 1.5 и Stage 1 остаются IN PROGRESS. Не запускались полный build, server, runtime smoke или Stage 2; commit/push не выполнялись.

### 2026-12-15 — LOG-0291 — Stage 1.5, сверка исходников
- LOG-0278/0280/0289 и helper закрепляют Core 94366754702c88cdeea4a2f6316a6785c1099251 и adapter 74318b4a1eae95322550f12d5eb8a76d92a93731. В recovery до обновления оба SHA отсутствовали. Объект Core есть локально. Terra 016961c19c41c2501737599175937ae40699beb1 чиста.
- Уточнение LOG-0289. Фактический HEAD рабочей ветки 2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10. До продолжения изменены только ledger и recovery.
- Восстановлен pnx из /root/projects/PNXRTP в /tmp/PNXRTP-stage15/pnx. HEAD 94366754702c88cdeea4a2f6316a6785c1099251 совпал, detached, status --porcelain пуст, gradlew исполняемый.
- Восстановлен adapter из https://github.com/PowerNukkitX-Bundle/PNX-Terra.git в /tmp/PNXRTP-stage15/adapter. HEAD 74318b4a1eae95322550f12d5eb8a76d92a93731 совпал, detached, status --porcelain пуст, gradlew исполняемый.
- В Terra применена только часть helper для Terra. Исключён Allay, добавлено зеркало Maven Central, снято повторное объявление Kotlin JVM, исправлен fallback VillagerType. Проверены diff и status, изменены только settings.gradle.kts, buildSrc/build.gradle.kts и LifecycleBiomeUtil.java. git diff --check прошёл.
- Android has JDK 21 at /usr/lib/jvm/java-21-openjdk-arm64. JDK 25 is missing. RAM 7.5 GiB total, 113 MiB free, 3.0 GiB available, swap 5.4 GiB free. No ~/.gradle, ~/.m2/repository, stage15 gradle-home or checkout .gradle directories. Previous logs and decompile.jar were not recovered. Offline build is not ready.

Before integration, prepare JDK 25 and dependencies, reconcile the standalone overlay (apply-stages1-48.sh --standalone-core) with the prepared Terra diff. Overlay not applied in this recovery. The helper uses Terra Gradle 8.12 on JDK 21 for assemble :platforms:bukkit:common:shadowJar and Core Gradle 9.9.3 on JDK 25 for Core and adapter. Adapter's own wrapper is 8.13. Retain full logs and resource samples. Require full Terra success, integration helper, artifact, deployment, manifest and checksum checks and final audit before certification.
- Обновлён CODEX_RECOVERY_STATE.md. Stage 1.5 и Stage 1 IN PROGRESS. Сборки, тесты, сервер, smoke, Stage 2, commit и push не выполнялись.

### 2026-12-15 — LOG-0292 — Android local build environment preparation
- Проверены AGENTS.md, recovery и LOG-0291. Три checkout сохранены, Terra содержит три ожидаемых изменённых файла, Core и adapter чистые. На устройстве доступна Java 21.
- `apt-get -s install openjdk-25-jdk-headless` предложил два новых Debian security arm64 пакета версии 25.0.5.1+2-1~deb13u1 без удаления пакетов. Запущена установка, результат будет записан отдельно.
- `apply-stages1-48.sh` требует сгенерированный каталог bounds с минимум 228 профилями и 13 fantasy roots. В рабочем candidate найден пустой PROFILES, поэтому запуск скрипта сейчас преждевременен. Workflow использует закреплённый TerraOverworldConfig 445848bc9f9f28fab1d760f01f9a552d93944681. Этот checkout восстановлен в /tmp/PNXRTP-stage15/terra-config, SHA проверен.
- Python import yaml завершился ModuleNotFoundError. Для генерации каталога требуется PyYAML. В ~/.gradle, ~/.m2/repository и /tmp/PNXRTP-stage15/gradle-home данные отсутствуют.
- free -h показал 7.5 GiB RAM, 2.9 GiB доступно, 5.3 GiB свободного swap; df -h / показал 153 GiB свободно. ulimit -v unlimited. Эти данные не подтверждают достаточность памяти Vineflower с -Xmx4G.
- Создана изолированная копия candidate в /tmp/PNXRTP-stage15/candidate для генерации каталога и применения overlay. Исходный candidate сохранён без правок. Загрузка Debian JDK 25 и Gradle 8.12 начата, для каждого результата требуется проверка завершения и SHA.
- Debian security arm64 OpenJDK 25.0.5.1+2-1~deb13u1 установлен локально через apt. Проверены java -version для /usr/lib/jvm/java-25-openjdk-arm64 и /usr/lib/jvm/java-21-openjdk-arm64. JDK 21 сохранён. apt автоматически переключил системные alternatives на Java 25, поэтому Terra следует запускать с явным JAVA_HOME 21.
- PyYAML 6.0.2 извлечён из Debian arm64 пакета в изолированный /tmp/PNXRTP-stage15/python-deps. Миграция закреплённого ConfigPack и генерация bounds запущены в изолированных каталогах.
- В изолированном ConfigPack выполнены миграция, fantasy overlay и audit. Сгенерирован каталог для изолированной копии candidate: 235 profiles, 118 static, 117 runtime bounded, yaml_parse_errors=0. Подробные результаты в /tmp/PNXRTP-stage15/{migration.log,fantasy.log,audit.log,inventory.json,bounds-summary.json}.

- Overlay apply-stages1-48 завершился с кодом 1. Полный вывод /tmp/PNXRTP-stage15/overlay.log.

- Overlay повторён с отдельной чистой Terra копией после отказа из-за подготовительных изменений. Код 0, журнал /tmp/PNXRTP-stage15/overlay-retry.log.
- Stage 1–48 overlay успешно применён в pnx, adapter и отдельной terra-overlay; лог завершился Stage 1–48 source overlay complete. Затем прежние четыре Terra build-preparation edits перенесены в terra-overlay через git apply --check и git apply. git diff --check трёх checkout прошёл. Подготовленный overlay checkout Terra теперь /tmp/PNXRTP-stage15/terra-overlay.
- Gradle 8.12 архив загружен, SHA-256 7a00d51fb93147819aab76024feece20b6b84e420694101f276be952e08bef03 совпал с Terra wrapper. Следующая загрузка 8.13 завершилась curl TLS unexpected EOF. Дистрибутивы и Maven зависимости полностью не восстановлены.
- Gradle 8.12 распакован в /tmp/PNXRTP-stage15/gradle-distributions, команда gradle --version вернула Gradle 8.12. Gradle cache и зависимости проектов остаются незаполненными. При повторной проверке free показал 2.9 GiB available и 5.3 GiB свободного swap. /sys/fs/cgroup/memory.max и memory.current отсутствуют, лимит процесса и возможность полного Vineflower запуска не подтверждены.

- Gradle 9.9.3 загружен и распакован, SHA-256 4f2135b741f272acc88c168a52202a0a63fceee0cd61ee753da79694cd2b1e4b совпал с wrapper Core.
- Повторная загрузка Gradle 8.13 была прервана при медленной передаче примерно на 40 MiB. Частичный файл сохранён для продолжения. Зависимости Gradle/Maven не восстановлены, достаточность кэша не подтверждена. Сборка и тесты не запускались. Stage 1.5 IN PROGRESS, Stage 2 не начиналась.
- Обновлён CODEX_RECOVERY_STATE.md. Системные alternatives Java переключены apt на JDK 25; JDK 21 сохранён. Полная сборка Terra пока не готова.


### LOG-0293 — Tectonic repository diagnosis
- Previous Terra dependency-resolution log `/tmp/PNXRTP-stage15/logs/terra-dependencies.log` ends in `:buildSrc:compileKotlin` because buildSrc compileClasspath could not resolve `com.dfsek.tectonic:common:4.2.1`. Exact failure: GET `https://repo.codemc.org/repository/maven-public/com/dfsek/tectonic/common/4.2.1/common-4.2.1.pom`; `Remote host terminated the handshake` (TLS 1.2/1.3). This run did execute compileKotlin, despite intended dependency-only scope.
- `buildSrc/build.gradle.kts` declares Maven Central before CodeMC and declares the artifact at line 25. No HTTP availability checks against alternative repositories have been run yet. No Terra build file changed in this diagnostic.
- Downloaded Gradle 8.13 SHA is `20f1b1176237254a6fc204d8434196fa11a4cfb387567519c61556e8710aed78`, matching official `https://services.gradle.org/distributions/gradle-8.13-bin.zip.sha256`. The archive remains `.part` pending the user's prior request; no extraction confirmed.
- No dependency mirror is confirmed and no corrective buildSrc edit is made. Stage 1.5 remains IN PROGRESS.

### 2026-12-15 — LOG-0294 — Tectonic HTTP endpoint checks
- Выполнены curl проверки с TLS verification, max-time 40s, connect-timeout 12s. Скрипт `/tmp/PNXRTP-stage15/logs/tectonic-network/check.sh`; metadata, stderr и ответы сохранены в той же директории.
- CodeMC исходный POM URL вернул HTTP 200, ssl_verify_result=0, effective URL перенаправился на `https://maven.solo-studios.ca/releases/com/dfsek/tectonic/common/4.2.1/common-4.2.1.pom`. GET ответ успешно разобран Python XML, Maven namespace project, artifactId common, version 4.2.1.
- CodeMC исходный JAR HEAD вернул HTTP 200, ssl_verify_result=0, effective URL `https://maven.solo-studios.ca/releases/com/dfsek/tectonic/common/4.2.1/common-4.2.1.jar`. JAR не скачивался.
- Maven Central POM GET и JAR HEAD вернули HTTP 404, ssl_verify_result=0, URL остался на `repo.maven.apache.org`. Central не является зеркалом для этой версии.
- CodeMC endpoint перенаправил оба запроса на Solo Studios releases, где артефакт доступен и POM подтверждает те же coordinates. Подготовить минимальную repository правку в изолированном Terra checkout допустимо, но изменение пока не сделано по условию пользователя подготовить, не применять.
- Gradle, compilation, tests and Vineflower не запускались.

### LOG-0295 — Подготовлено зеркало Tectonic в Terra buildSrc
- HTTP записи LOG-0294 подтверждают POM/JAR 4.2.1 через redirect CodeMC → maven.solo-studios.ca/releases, TLS verify 0, HTTP 200; Maven Central 404. POM распарсен и координаты проверены.
- В изолированном `/tmp/PNXRTP-stage15/terra-overlay/buildSrc/build.gradle.kts` добавлен `maven("https://maven.solo-studios.ca/releases") { name = "SoloStudios" }` после Gradle Plugin Portal и перед CodeMC. Maven Central, Google mirror, Plugin Portal, CodeMC и PaperMC сохранены. Область действия — только buildSrc repositories, используемые зависимостью Tectonic buildSrc.
- `git diff --check` в Terra checkout и основном checkout прошёл. Изменённый файл основной ветки отсутствует. Gradle и прочие задачи не запускались. Исправление подготовлено к последующей проверке dependency resolution.

### LOG-0296 — Изолированный Gradle probe SoloStudios Tectonic
- Подтверждено, что единственные изменения основного checkout — Ledger и Recovery State. Изменение buildSrc расположено в `/tmp/PNXRTP-stage15/terra-overlay/buildSrc/build.gradle.kts`.
- Создан независимый probe `/tmp/PNXRTP-stage15/tectonic-probe`, отдельный Gradle user home `/tmp/PNXRTP-stage15/probe-gradle-home`, Gradle 8.12 и JDK 21. Выполнена только пользовательская задача `resolveTectonicProbe`, которая разрешает единственную прямую зависимость `com.dfsek.tectonic:common:4.2.1` с воспроизведённым порядком репозиториев. Исходный проект/buildSrc не загружались.
- Exit 0, `BUILD SUCCESSFUL in 1m`. Лог `/tmp/PNXRTP-stage15/logs/tectonic-probe.log` показывает POM и module metadata, а также JAR загруженные с `https://maven.solo-studios.ca/releases/...`. Разрешённый JAR: `/tmp/PNXRTP-stage15/probe-gradle-home/caches/modules-2/files-2.1/com.dfsek.tectonic/common/4.2.1/917a5cd4b9071ae6df61ac52a815db8fff3c7305/common-4.2.1.jar`. Транзитивный commons-io 2.11.0 получен из Google Maven Central mirror.
- Mirror подтверждён для Tectonic. Исходный проект, компиляция, тесты, Vineflower и Terra build не запускались.

### LOG-0297 — Dependency resolution safety gate
- Актуальные HEAD: Terra `016961c19c41c2501737599175937ae40699beb1`, Core `94366754702c88cdeea4a2f6316a6785c1099251`, adapter `74318b4a1eae95322550f12d5eb8a76d92a93731`. Wrapper: Terra 8.12 (SHA pinned), Core 9.9.3 (SHA pinned), adapter 8.13 (wrapper has no checksum field). SoloStudios change находится только в `/tmp/PNXRTP-stage15/terra-overlay/buildSrc/build.gradle.kts`; основной checkout изменён только ledger/recovery.
- Cache: Gradle home `/tmp/PNXRTP-stage15/gradle-home` 475 MiB; independent probe cache 2.2 MiB. Свободно 152 GiB.
- Full project dependency resolution невозможно выполнить с заданным запретом compile задач: предыдущий `gradle dependencies` для Terra запустил `:buildSrc:compileKotlin` ещё до resolution и завершился CodeMC TLS failure. Отдельная resolvable configuration Gradle задача потребует конфигурации проекта, которая включает сборку buildSrc. Для Core/adapter также нельзя безопасно подтвердить отсутствие compile задач без запуска их конфигурации. Поэтому project Gradle не запускался в этом шаге. Таблица результатов resolution: Terra 0 подтверждённых конфигураций в этой попытке; Core 0; adapter 0. Tectonic standalone probe остаётся успешен по LOG-0296.
- Disposition: зависимости всех checkout не подтверждены, полная Terra build readiness не достигнута. Нужен отдельный согласованный безопасный механизм получения dependency graphs без Gradle buildSrc compilation либо ослабление запрета на compileKotlin. Сборки/тесты/server/Stage 2 не запускались.

- Gradle 8.13 archive verified against official checksum file and unpacked.

### LOG-0298 — Terra assemble stopped during Fabric dependency download
- Command ran pinned `/tmp/PNXRTP-stage15/terra-overlay` on Java 21, Gradle 8.12, `--max-workers=1`, tasks `assemble :platforms:bukkit:common:shadowJar --stacktrace`.
- Result: exit failure after 24m34s. Remapping completed, then Gradle could not determine dependencies of `:platforms:fabric:shadowJar`: GET of `https://repo.maven.apache.org/maven2/com/google/errorprone/error_prone_annotations/2.21.1/error_prone_annotations-2.21.1.jar` ended with `Remote host terminated the handshake`; deepest cause `java.io.EOFException: SSL peer shut down incorrectly`. This is a network/TLS transfer failure, not a confirmed source compile error. Full log: `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0298.log`. Thread dump: `/tmp/PNXRTP-stage15/logs/gradle-thread-dump-0298.txt`.
- Build processes have exited. Memory after exit: 3.6 GiB available, 5.7 GiB free swap. No successful Terra shaded artifact claimed. Stage 1.5 / Stage 1 remain IN PROGRESS.

### LOG-0303 — Stage 1.5 acceleration plan and active build check
- Создан `STAGE_1_5_ACCELERATION_PLAN.md` с порядком gates, обоснованием двух workers, сохранением cache, проверкой итоговых artifacts и критериями статуса.
- Проверена активная Terra assemble 0302: процесс Gradle работает, полный лог `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0302.log`. Последний наблюдаемый шаг — `:platforms:mixin-lifecycle:compileJava`; Paperweight `setupMacheSources` завершился за 4m32s. Это промежуточный статус, не результат сборки.
- Снимок ресурсов: 3.4 GiB доступной RAM, 6.1 GiB свободного swap, 150 GiB свободного диска. Сборка выполняется двумя workers; кэш не очищался.

### LOG-0304 — Новый сквозной маршрут завершения генератора
- Создан `PROJECT_COMPLETION_ROADMAP.md` с рабочими этапами A–G, критериями, причинами порядка, связью с исходными 10 стадиями/50 mini-stages и журналом текущей работы.
- Проверка актуальной Terra сборки 0302 показала `BUILD FAILED` через 11m03s, 178 actionable tasks, 37 выполнено, 141 UP-TO-DATE. Ошибка в `:platforms:fabric:remapJar`, конфигурация `minecraftRuntimeLibraries`: TLS EOF при запросе `lwjgl-openal:3.3.3` linux-arm64 native jar из Maven Central и `jtracy:1.0.29` linux native из libraries.minecraft.net. Полный лог `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0302.log`. Наличие частичного Terra shaded JAR не считается build pass.
- Roadmap сохраняет исходные acceptance-критерии и ledger как официальный источник статусов. `git diff --check` пройден. Основные Java исходники, workflows, ветка, commit/push не затрагивались.

### LOG-0305 — Единый маршрут завершения и очистка BDS research track
- По последнему указанию пользователя текущий порядок разработки переключён на `PROJECT_COMPLETION_ROADMAP.md`; стадийные планы и ledger остаются справочными источниками требований/evidence и не задают последовательность работ.
- Инвентаризация: `git ls-files 'AI mobs'` вывел 14 tracked-файлов; `du -sh 'AI mobs'` — 607 KiB. Поиск вне каталога обнаружил ссылки только в `PROJECT_DOSSIER_MASTER.md` и `STAGE_1_1_SOURCE_INVENTORY.md`, как описание research-пакета и исторического inventory. Компонент не является зависимостью генератора.
- Удалены 14 файлов каталога `AI mobs/` (BDS 1.26.66.1 research и сопутствующие инструменты) и отдельный `reference/BDS/bedrock-server-1.26.66.1.zip` (98,095,547 bytes) с `.gitkeep` и пустыми каталогами. Поиск по имени архива и пути нашёл только историческую ссылку в Dossier; pipeline генератора их не использует. В `PROJECT_DOSSIER_MASTER.md` разделы обозначены историческими, добавлено пояснение о дате удаления; старые ссылки в appendices являются snapshot на ревизию `f8276d0bf6a1ebf40040d876c8156ddd5abf84e0`.
- `PROJECT_COMPLETION_ROADMAP.md` обновлён как единственный действующий маршрут A–G; добавлена эта запись в журнале. `STAGE_1_5_ACCELERATION_PLAN.md` сохранён как относящаяся к проекту историческая заметка, но больше не управляет ходом работ. `PROJECT_DOSSIER_MASTER.md` и `STAGE_1_1_SOURCE_INVENTORY.md` обновлены, чтобы пометить BDS пути историческими.
- Проверки: `git diff --check` прошёл; `test -e "AI mobs"` и `test -e reference` подтвердили отсутствие удалённых путей; удалено 14 tracked файлов AI mobs, 2 tracked entries `reference/`; нет изменений в `src/main/java` и `.github/workflows`. Удалённый `AI mobs/tools/ghidra/ExportRelevantFunctions.java` — research tooling, не production source. Build/test не запускались этим действием; commit/push не выполнялись.

### LOG-0306 — Terra full assemble passed with checksum-verified local native mirror
- Повторная сверка: pinned Terra overlay HEAD `016961c19c41c2501737599175937ae40699beb1`; Java 21.0.13.1; Gradle 8.12; checkout `git diff --check` прошёл. Git branch/HEAD основного repo не менялись.
- Диагностика старой ошибки run 0302: оба точных artifact URL отвечают HTTP 200 по IPv4 и `curl` сообщает TLS verify result 0. `libraries.minecraft.net` native jtracy endpoint и Maven Central LWJGL arm64 native endpoint передали artifacts с TLS. SHA-256 по издательским `.sha256` endpoints совпали: jtracy `d9f5ed87582bdd39e3f36641373d1aa60e6d097f699f759feb595abace5c76b1`; LWJGL `abf392487b3587da89b655250008df4a360a2fd5e1ee00abd61f7f52915205a1`. Companion JARs, уже бывшие в Gradle cache, прошли SHA-1 match с content-address directory.
- Временный Maven mirror: `/tmp/PNXRTP-stage15/local-maven-mirror/`; init scripts: `/tmp/PNXRTP-stage15/init-local-native-mirror.gradle`, `/tmp/PNXRTP-stage15/init-terra-compileclass-resolution.gradle`. Independent native artifact probe exit 0 (`native-artifact-probe-0305.log`); фактическое offline разрешение `:platforms:mixin-common:compileClasspath` exit 0 (`terra-lwjgl-resolution-task-0305c.log`) и выдало cached compile files, включая `lwjgl-openal-3.3.3.jar`, `common-4.2.1.jar`.
- Первая попытка Terra с `exclusiveContent` не сработала для Loom-added repository; exit 1 по `Could not find org.lwjgl:lwjgl-openal:3.3.3`, log `terra-full-assemble-0305b.log`. Диагностика показала, что local repo присутствовал, но metadata resolver не прочитал lwjgl из него. Переход на обычный Maven repository с узким content includeModule фильтром решил разрешение; это временный init script, product files не менялись.
- Полная команда: `/tmp/PNXRTP-stage15/gradle-distributions/gradle-8.12/bin/gradle --parallel --max-workers=2 --stacktrace --init-script /tmp/PNXRTP-stage15/init-terra-compileclass-resolution.gradle assemble :platforms:bukkit:common:shadowJar`, рабочий каталог `/tmp/PNXRTP-stage15/terra-overlay`, `JAVA_HOME=/usr/lib/jvm/java-21-openjdk-arm64`. Exit 0; `BUILD SUCCESSFUL in 2m 6s`; 240 actionable tasks, 47 executed, 193 up-to-date. Full log `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c.log`; resource samples `/tmp/PNXRTP-stage15/logs/terra-full-assemble-0305c-resources.log`.
- Ровно один shaded JAR в `platforms/bukkit/common/build/libs`: `Terra-common-6.6.1-BETA+016961c-shaded.jar`, 11,646,324 bytes, SHA-256 `d591195b2002b66f55574bbb51edbb25a39e88efccf60af2e997fdce1d0f3cea`. `unzip -t` passed. Manifest saved to `/tmp/PNXRTP-stage15/logs/terra-manifest-0305.txt`; содержит `Manifest-Version: 1.0`, без Main-Class. Gradle additionally printed `Could not determine Mixin version for jar manifest` for remapped mixin artifacts; relevance to Terra Bukkit shaded JAR не установлена.
- Terra B build baseline проходит, но полного integration gate ещё нет: Core/adapter builds и artifacts не подтверждены. Внешний Gradle TLS EOF первично не объяснён; эта сборка прошла через временный локальный verified mirror. Далее — cache exact Gradle wrapper distributions and invoke existing integration helper with explicit Java 21/25.

### LOG-0307 — Исправлен барьер helper после успешной сборки Terra
- Интеграционный helper run 0306 заново собрал Terra: Gradle сообщил `BUILD SUCCESSFUL in 3m 2s`; shaded artifact повторно появился в `/tmp/PNXRTP-stage15/terra-overlay/platforms/bukkit/common/build/libs/`. Сразу после этого helper завершился с кодом 1 до Core.
- Первопричина: строка 133 `mapfile -t TERRA_JARS < <(find ...)` полагалась на Bash process substitution. В окружении вызова `/dev/fd` не предоставляет открытые дополнительные дескрипторы: даже независимое `bash -c 'mapfile ... < <(printf ...)'` завершилось `No such file or directory` на `/dev/fd/63`. Helper log: `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0306.log`; resource log: `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0306-resources.log`.
- Минимально изменён только `PNX-Terra-stages1-36-unified-candidate/validation/verify-standalone-core-build.sh`: сбор списка shaded JAR теперь использует glob с проверкой `-f`, сохраняя проверку ровно одного артефакта. `bash -n` прошёл; проверка против фактического Terra output нашла ровно один ожидаемый JAR; `git diff --check` прошёл. Изменения production исходников отсутствуют.
- Следующее действие: повторно запустить helper для pinned Terra/Core/adapter. Terra должен быть up-to-date; Core и adapter до сих пор не запускались этим helper.

### LOG-0308 — helper пройден барьер обнаружения Terra artifact
- После замены process substitution повторный интеграционный helper run 0307 обнаружил ровно один Terra shaded JAR и завершил Terra phase: exit 0, `BUILD SUCCESSFUL in 2m 59s`, 240 actionable tasks (47 executed, 1 from cache, 192 up-to-date). Подготовка/сборка использовали Terra pinned checkout, Gradle 8.12, JDK 21, два worker.
- Затем helper штатно переключился на JDK 25 и начал pinned Core с его wrapper; на момент записи Core ещё выполняется. Полный текущий журнал: `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0307.log` (включает полные stack traces); ресурсы на переходе: 3.6 GiB RAM available, 8 GiB swap configured. Не запускать конкурирующие задачи.

### LOG-0309 — Core blocked by transient TLS EOF and stale snapshot metadata
- Pinned Core helper attempt 1 failed before task execution while resolving `:runtimeClasspath` (Gradle 9.9.3/JDK 25); top-level error was `Could not determine the dependencies of task ':shadowJar'`. Full log: `/tmp/PNXRTP-stage15/logs/pnx-gradle-attempt-1.log` and combined helper log `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0307.log`.
- Root-cause evidence: Gradle logged `SSLHandshakeException: Remote host terminated the handshake` / `EOFException: SSL peer shut down incorrectly` fetching Central POMs from the injected Google mirror and snapshot POMs from several project repositories. Curl verified TLS was not disabled. Canonical Maven Central POM GET: HTTP 200, TLS_VERIFY=0; OpenJDK 25 `HttpClient` GET returned HTTP 200 for canonical Central, Google mirror and OpenCollab. Diagnostics: `/tmp/PNXRTP-stage15/logs/pnx-tls-diagnosis-0307.log`.
- Confirmed an additional stale cached snapshot: Gradle requested OpenCollab `netty-transport-nethernet` timestamp `2.0.0.CR6-20261026.130552-16`, which returns HTTP 404. Current repository metadata advertises `2.0.0.CR6-20261215.174015-31`; current POM parses as XML and current JAR HEAD returns HTTP 200/TLS_VERIFY=0. Metadata/POM: `/tmp/PNXRTP-stage15/logs/opencollab-nethernet-metadata.xml`, `/tmp/PNXRTP-stage15/logs/nethernet-current.pom`.
- Corrective helper-only edits: use canonical `https://repo.maven.apache.org/maven2/` instead of intermittently failing Google endpoint; recognize verified TLS EOF/remote handshake closure as transient and retry with backoff plus Gradle `--refresh-dependencies` (which also refreshes timestamped snapshots); append `--console=plain` to Gradle invocations to keep machine logs legible and avoid TUI output flooding context. Earlier run 0307 glob correction remains. No project Java/Kotlin source, workflows, branch or primary checkout was changed by these edits; Terra/Core/adapter source edits remain in their isolated checkouts.
- Before retry: run `bash -n`, targeted `git diff --check`, and review the exact helper diff; then rerun the sequential pinned helper. Retry is the next operation; do not infer Core/adapter or full integration success from Terra alone.

### LOG-0310 — TLS retries populated additional Terra build dependencies
- Helper run 0309 stopped before the Terra assemble after three transient verified-TLS EOFs while resolving pinned Terra `buildSrc`: attempt 1 could not GET Kotlin sam-with-receiver compiler plugin 2.0.21 from canonical Central; attempt 2 could not resolve Gradle Kotlin DSL plugin 5.1.2 from Gradle Plugin Portal; attempt 3 could not HEAD Kotlin stdlib 2.0.21 from canonical Central. Each log records remote handshake termination/`SSL peer shut down incorrectly`; no TLS checks were bypassed. Per-attempt logs `/tmp/PNXRTP-stage15/logs/0309/terra-gradle-attempt-{1,2,3}.log`; combined log `/tmp/PNXRTP-stage15/logs/standalone-integration-helper-0309.log`.
- Direct transport check for the exact Kotlin stdlib JAR succeeded with curl GET and HEAD (HTTP 200, TLS_VERIFY=0; downloaded temporary diagnostic copy 1,747,660 bytes): `/tmp/PNXRTP-stage15/logs/kotlin-stdlib-transport-probe-0309.log`. The earlier pinned Core run showed the same EOF pattern across repositories and an independently confirmed stale timestamped OpenCollab snapshot; refresh is necessary.
- Based on each retry advancing to a different missing artifact and populating cache, increased only the integration helper's transient-network retry ceiling from 3 to 6, with bounded linear backoff and `--refresh-dependencies` on retries. This is not a build success; it allows verified downloads to resume without weakening TLS. Helper now uses canonical Maven Central and plain-console output. `bash -n` and `git diff --check` passed after the prior helper edits; rerun both against the final helper diff before starting the next attempt.

### LOG-0311 — Dependency networking bounded; pivot to independent requirements audit
- Run 0309 exhausted its original three TLS-only retries at Terra buildSrc dependency resolution; each failed on a different artifact, and a direct verified curl GET/HEAD for the third exact artifact returned 200. This is bounded evidence of intermittent Gradle transport failure, not proof the full dependency set is available.
- Per user instruction, stop repeating network operations without new evidence. Current A state is `BLOCKED_EXTERNAL_DEPENDENCY`; do not treat partial cache population as complete. Exact logs/diagnostics in LOG-0309/0310.
- Roadmap B now records Terra-only build pass and unresolved Core/adapter dependency resolution. Next work is independent audit of actual pinned source/API, ConfigPack/static biome and structure wiring, bounds catalog, WAL/recovery/compaction, test evidence, and a requirement-to-source/test/runtime traceability matrix. Preserve original A–G order.

### LOG-0312 — ConfigPack/bounds static gates и stale finalization hardening
- `validate-project-inputs.py --repo-root .`: exit 0; YAML 60, JSON 28, Python 13, TOML 1, XML 7, 35 patch references, manifest 0.9.21. Log `/tmp/PNXRTP-stage15/logs/project-input-validation-0311.log`.
- `test_bounds_expression_analyzer.py`: 21 tests, exit 0, `OK`; log `/tmp/PNXRTP-stage15/logs/bounds-analyzer-tests-0311.log`. `validate-standalone-terra-contracts.py`: `STANDALONE_TERRA_CONTRACTS=PASS`, log `/tmp/PNXRTP-stage15/logs/terra-contract-static-0311c.log`. Its old exact-string contract had drifted from pinned `Generator.runGenerationTask` implementation; expectation now checks `stage.applyAsync(context).join()` and terminal-stage failure behavior. It also previously false-flagged a forbidden entity call present only in a code comment; check now ignores line comments.
- Stage 50 static acceptance: exit 0, JSON status `PASS`, scope explicitly says actual world placement still requires runtime acceptance. Inputs: `/tmp/PNXRTP-stage15/terra-config`, `/tmp/PNXRTP-stage15/inventory.json`, `/tmp/PNXRTP-stage15/bounds-summary.json`, catalog from pinned isolated adapter. 235 roots; 118 static bounds; 117 finite runtime bounds; 0 unverified/deny-all enabled profiles. Evidence `/tmp/PNXRTP-stage15/logs/stage50-static-acceptance-0311c.{log,json}`.
- During review, `PnxCrossChunkFinalizer.applyTarget` ignored `discardStaleFinalization` false. Runtime refuses discard while target is being persisted or runtime is closing; continuing could report a stale prepared target as ready. Added fail-closed guard in candidate overlay and pinned isolated adapter source; added lifecycle regression for rejection during persistence and successful removal of the exact stale handle while open. Static Stage 50 gate now asserts this guard. This source change is not yet compiled/tested because actual Core/adapter dependency resolution remains `BLOCKED_EXTERNAL_DEPENDENCY`.
- To make dependency-independent full Stage 50 tests runnable on this environment (where Bash process substitution fails `/dev/fd/63`), changed only test runners' Java source-list collection to use temporary list files. Full runner next, with `BUILD_DIR` outside the candidate so it cannot clear prior evidence.


### 2026-12-16 — LOG-0314 — Codespaces checkout audit and Gradle cache verification

- **Actual checkout:** branch `pnx-terra-standalone-integration`, HEAD `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`. This differs from the HEAD recorded in `CODEX_RECOVERY_STATE.md` (`f766dc3f1a71f1c6653cf96b33ca2837038fd101`). At the time of this initial audit, `PROJECT_COMPLETION_ROADMAP.md` was absent from the checkout. It was subsequently recovered from the remote branch and restored unchanged; its A–G order is authoritative. `/tmp/PNXRTP-stage15/terra` is also absent. Existing `.gitignore`, `gradle.properties`, `.devcontainer/`, and root fork checkpoint/disclosure files were preserved.

- **Audit artifact:** added `CODEX_CODESPACES_INITIAL_AUDIT.md` with findings, contradictions, environment state, source inventory, and unverified criteria.

- **Gradle issue/fix:** first current-checkout `./gradlew test` succeeded in 3m50s (9 actionable; 5 executed, 4 up-to-date), but Configuration Cache reported execution-time `Project` access from `Test.onlyIf`. Updated `build.gradle.kts` to read `skipTests` as a provider-backed Boolean at configuration time and capture only that Boolean. An intermediate provider-only predicate still serialized Project and failed; it was corrected before the successful validation.

- **Tests and cache evidence:** with `GRADLE_USER_HOME=/workspaces/PNXRTP/.gradle-user-home`, `./gradlew test` passed in 2m32s (9 tasks; 2 executed, 7 up-to-date) and stored Configuration Cache without problems. Immediate repeat passed in 1s with 9/9 tasks up-to-date and configuration cache reused. `compileJava` no-change run was up-to-date; one reversible source input change caused only `compileJava` to execute and incrementally compile one class in 2.474s. The source was restored byte-for-byte. No cache directories were cleared.

- **Persistent location:** `.devcontainer/devcontainer.json` points `GRADLE_USER_HOME` to `/workspaces/PNXRTP/.gradle-user-home`; the directory was about 318 MiB. This shell did not inherit the devcontainer environment variable, so measurements set it explicitly. Standard `/home/codespace/.gradle` was not removed. Existing memory settings (3 GiB heap, 768 MiB metaspace, 3 Gradle workers) are retained; four workers were not enabled absent memory/performance evidence because compile and test JVMs fork separately.

- **Documentation:** added `GRADLE_PERFORMANCE_REPORT.md` with exact timings, task outcomes, cache paths, known non-cacheable/side-effect considerations, and remaining gaps. Network traffic was not captured at packet level; no repeated dependency downloads appeared in repeat output.

- **Commands/results:** `git diff --check` passes. Root Gradle tests passed after the cache fix. Full build/package, Terra/adapter exact component builds, runtime and gameplay remain unverified. No server launch, commit, or push.

- **Remaining blockers at the time of this audit:** roadmap recovery and recovery snapshot mismatch; pinned Terra/adapter external checkouts absent; no full integration build or live server/gameplay acceptance. Existing Gradle sourceSets delegate deprecation and Gradle 10 compatibility warning remain.

- **Next step at the time of this audit:** recover the authoritative roadmap and reconcile exact HEAD; then run the next confirmed product integration gate. Preserve the current policy of not launching PNX/runtime smoke without separate explicit direction as recorded by prior project state.

- **Additional cache proof:** after restoring the temporary source exactly, `./gradlew compileJava` with the persistent workspace Gradle home reported `:compileJava FROM-CACHE`; total 2 tasks, 1 from cache and 1 up-to-date, configuration cache reused. This verifies a local cache restore without clearing any cache.

### 2026-12-16 — LOG-0315 — Codespaces warm tests, candidate contracts and root packaging verification

- **Checkout:** remained on `pnx-terra-standalone-integration`, HEAD `2ccf99b402ee9dd0d9b6f4a9e4adc7938b6eeb10`.

- **Warm test:** persistent Gradle home root `test` passed in 888 ms; 9 actionable tasks all up-to-date; Configuration Cache reused.

- **Candidate contracts:** `bash validation/run-core-tests.sh` from `PNX-Terra-stages1-36-unified-candidate` passed all listed Stage 15–51, cross-chunk, WAL/recovery, journal and bounds contracts. External compaction test processed 65,537 events and completed in ~2m40s; it was not skipped.

- **Root package build:** `./gradlew buildSkipChores` passed in 30s (7 actionable, 3 executed, 4 up-to-date), producing `build/powernukkitx.jar` (94 MiB). `unzip -t` passed; SHA-256 `2665da27d546e86fa4e736b39fe0a41d62c57949139f362c866573fc40869e15`.

- **Repeat packaging:** immediate repeat passed in 2s (1 executed, 6 up-to-date), next repeat in 792 ms (7/7 up-to-date); Configuration Cache reused both times.

- **Roadmap recovery:** At the time of this audit, no roadmap was present in the checkout, so a provisional reconstruction was created. The authoritative remote roadmap was subsequently recovered and restored; the provisional reconstruction is not authoritative.

- **Remaining:** exact pinned Terra/adapter source unavailable; root packaging does not establish integration, runtime startup, content generation, save/restart, or gameplay acceptance. No server launched. No commit/push.
