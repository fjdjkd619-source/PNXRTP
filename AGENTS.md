# PNXRTP: правила для агентов

Начинать с [остановился-тут.md](остановился-тут.md), затем [PROJECT_MASTER.md](PROJECT_MASTER.md)
и [PNXRTP_FULL_COMPLETION_SPEC.md](PNXRTP_FULL_COMPLETION_SPEC.md) (главное ТЗ).
Старые инструкции ядра лежат в [AGENTS.upstream-pnx.md](AGENTS.upstream-pnx.md), это справка.

## Запреты

- Не трогать `/pnx.time` на сервере, `/pnx.gen/pnx.yml` и корневой `/server.properties`.
- Не создавать `/pnx.gen/start.sh`: запуск только через корневой `/start.sh`.
- Не удалять пользовательские миры.
- Не коммитить и не печатать ключи и токены.
- Не менять `main`, не делать force push.

## Среда

- Сервер Nexuz `bc1224dc`: 300% CPU, 6144 МБ RAM, 25 ГБ диска, Java 25.
- Локально (Termux) нет JDK, Maven и Gradle. Сборка через `.github/workflows/nexuz-fresh-artifacts.yml`.
- Управление сервером: `scripts/nexuz/nexuz.py`, описание в `scripts/nexuz/README.md`.
- Панель всегда показывает `starting`. Готовность: `Opening server` и `Done (` в `/pnx.gen/logs/server.log`.

## Доказательства

- Сохранение чанков доказывает только их чтение из LevelDB после перезапуска. Рост папки `db`
  и пустой `.wal` ничего не доказывают.
- `packs/default.zip` нельзя просто переименовать или удалить: при `dump-default: true` в
  `plugins/PNX-Terra/config.yml` Terra распакует его снова, а любой `.zip` в `packs/` загрузится как пак.

## Субагенты

- Модель и `reasoning_effort` назначать явно: HIGH для P0 (WAL, потоки), MEDIUM для контента и
  разработки, LOW для сборки и деплоя.
- Два агента не работают одновременно с одним файлом или с сервером.
