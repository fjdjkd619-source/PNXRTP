# Stage680 — только отдельный тест Nexuz, не выпуск
Stage679 Java25 CI53179462810 прошёл точную композицию классов. Stage680 сохраняет эти проверенные классы и добавляет точное изменение native leaf marking для защиты незавершённой durable публикации. Реальная Stage671b: 0,323 native used/s, 30с визуальной пустоты, критический prephysics projected hash mismatch 844 клеток; ACK был правильно удержан. Исправление проверяется отдельно, не считается подтверждённым, пока actual leaf guard CI и реальные raw/ACK/recovery не прошли.

Сборка сохраняет все изменения Stage679, исходные R16 packs/addons, seed999, 3 CPU/6ГБ, Xmx2560. Дополнительная дельта только:
* BlockLeaves.onUpdate(I)I: единственная исходная строка deferExact перед native marking; исходный класс сохранён, лишь точный скомпилированный метод переносится в него.
* Level.tickAndAdjustTickRate(I)V: из отдельно трансформированного SHA-pinned frozen Level переносится вызов drain в начало реального owner tick. Методы Stage674 trySendChunk/processChunkRequest остаются неизменными. Полные canonical class images всех прочих методов/полей/аннотаций сохраняются; исходные frozen классы и успешные Stage679 class SHA проверены.
* LeafDecayBoundary: guard по умолчанию включён. Откладывает native decay bit только для физически существующего, незавершённого владельца; повторно проверяет identity/доступность после публикации, не force-load. Никаких изменённых WAL/ACK/raw проверки, никакого fixture adapter/auth или unsafe JVM параметра в настоящем launcher. Точные fixture-guard условия исходного helper сохранены (активируются только отдельно маркированным CI fixture, отсутствующим в реальном комплекте). Никаких обещаний о скорости или корректности до реального теста.

Только после разрешения координатора: новый отдельный каталог /home/container/pnx.fix/nexuz-bench-stage680 (старый мир pnx.time не трогать). Обычный Bedrock, seed999, порты27052; Xmx2560. Для сравнения транспорта, перед запуском выбрать настоящий arm:
- `PNX_NEXUZ_FULL_INLINE=false` (обычный native, по умолчанию)
- `PNX_NEXUZ_FULL_INLINE=true` (полный inline, новая отдельная копия тестового мира)
- `PNX_NEXUZ_ENTITY_TRACE=true` (по умолчанию, bounded accepted packet trace)
- `PNX_NEXUZ_NEAR_FOCUS=true` (по умолчанию)
Все значения только literal true/false. Accepted серверный packet не доказывает клиентский render. Console `nexuzbench start join`, вход с устройства, `nexuzbench phase walk` 32с, `nexuzbench phase sprint` 32с, `nexuzbench stop`; сравнить 3×3 дырки, native used, TPS, actor-before-terrain; сделать cold resume и сравнить raw/ACK. Если durable mismatch/ошибка сохранения повторилась, сохранить журнал и остановиться; не отключать проверку. Не выпускать архив как production сборку, пока не выполнены actual acceptance gates.
