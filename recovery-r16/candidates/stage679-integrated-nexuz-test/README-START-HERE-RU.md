# Stage679 — интегрированный диагностический комплект для Nexuz (НЕ выпуск)

**Не запускать до разрешения координатора после проверки защиты сохранения.** Реальная Stage671b показала только 0,323 нового native used чанка/с при ходьбе; пользователь наблюдал 30с пустоты и мобов. Durable prephysics mismatch на 844 клетках (target 5,12) — критический отдельный блокер, который этот пакет не исправляет. ACK и halt не отключены. Никаких обещаний о скорости или готовности.

Сборка сохраняет исходные ядро Stage671b, packs/addons, 3 CPU/6ГБ, Xmx2560 и seed999. Точные дельты:
- Stage676: повторное использование immutable owner stable-layer view, только точная native identity; все исходные layer reads сохранены. При recompilation прежних nested классов сравнивается canonical ASM class (без debug только; MethodParameters отдельно проверяются); в конечном JAR остаются **исходные байты всех nested классов**, ни один из этих классов не заменяется.
- Stage675: порядок уже запрошенных близких чанков, без создания новых корней и без fake readiness.
- Stage674: обычный transport по умолчанию, опциональный полный inline и трасса настоящих accepted пакетов actor/LevelChunk. Трасса не доказывает клиентский render.
- Stage677: первая точка спавна разрешается только на физически готовой, освещённой и native-sent опоре; сохраняется начальная позиция/сохранение и настоящие проверки. Совместное изменение Player доказано отдельными полными canonical images каждого класса от одной Stage671b базы, затем **только** sendPacketAccepted из Stage674 переносится в Player Stage677. Все прочие методы/поля/аннотации/класс сравниваются. Level только Stage674, Server только Stage677 после pinned direct registry patch, manager только675. Четыре изменённых core class и 7 новых helper class; прочие entries побайтно исходные.

Только новый отдельный каталог /home/container/pnx.fix/nexuz-bench-stage679. Никогда не распаковывать в существующую папку мира. Оригинальный pnx.time не трогать. Операторские режимы fresh/resume/auto, версия Java25, writable pnx.yml, explicit ports27052. Обычная Bedrock авторизация без fixture обходов, открытый access по явному прежнему выбору владельца. Тестовые JVM параметры:
- PNX_NEXUZ_FULL_INLINE=false (по умолчанию): исходный transport; true отдельная A/B рука.
- PNX_NEXUZ_ENTITY_TRACE=true: лог accepted отправки, максимум два игрока и bounded rows.
- PNX_NEXUZ_NEAR_FOCUS=true: порядок near-hole.
Все три допускают только literal true/false. Пока не готова защита durable mutation, комплект **не разворачивать** и не приглашать игрока.

После одобрения: console nexuzbench start join; обычный вход с Bedrock; nexuzbench phase walk 32с, затем phase sprint 32с, nexuzbench stop. Отдельно native cold restart/rejoin и сырые raw/ACK на одинаковом сиде. Повторить arm fullInline=true только с новым чистым тестовым миром и одинаковым профилем. Сравнить TCP/UDP, actual player-used/native available, TPS, 3×3 дырки, actor-before-terrain, cgroup memory, стабильность. При любом durable/hash/ACK fail немедленно остановиться, сохранить trace, не обходить проверку. Не выпускать финальный ZIP до реального теста.

CI этого комплекта доказывает точную композицию и проверки классов, но не реальное движение на Nexuz. Stage674 и675 Java25 CI отдельно прошли; Stage677 exact fixture transform прошёл, actual runtime ещё проверяется. Stage676 исходная сборка отклонена по побайтовой вложенной class разнице, здесь доказательство canonical semantic difference строго fail-closed. Stage673 и последующий guard отдельны.
