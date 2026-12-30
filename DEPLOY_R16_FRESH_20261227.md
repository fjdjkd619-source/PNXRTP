# Деплой R16 fresh на Nexuz (/pnx.gen), сервер bc1224dc — 2026-12-27

## Что установлено (через `decompress` zip `pnx.gen/...` в `/`, zip `r16fresh.zip` удалён)

| Файл на сервере | Размер | SHA-256 (проверен с сервера) |
|---|---|---|
| `/pnx.gen/powernukkitx.jar` | 97 657 027 | `dab6d7f9f9c7bc152c298a6706bb013d9cf623110bf67b510da108bacc4529cf` |
| `/pnx.gen/plugins/PNX-Terra-1.0.0.jar` | 12 167 469 | `d0c69956fd676269186a8c1ab711c874e11770e3565ba38de12a5d01fc5ea99c` |
| `/pnx.gen/plugins/R16StructureRegistry.jar` | 4 824 | `b859f46cdcf9c8f3a468cf6cf594cb19231df7d2f714e0e70774ad792fbb3358` |
| `/pnx.gen/plugins/PNX-Terra/config.yml` | 495 | без изменений (текущий с сервера) |
| `/pnx.gen/plugins/PNX-Terra/packs/OVERWORLD/**` | 1 508 файлов | pack.yml `12ca99bd…` (id OVERWORLD, v2.0.0, addons "1.+"); colors.yml `0fc6dc0d…` |
| `/pnx.gen/plugins/PNX-Terra/addons/**` | 37 jar (`+016961c19`) | из нового адаптера (resources.yml) |

Локальный zip: `~/deploy/r16fresh-20261227T185848Z.zip` (106 107 848 B, sha256 `4b0eef27d62e9094bc870a26efe7ee50e9d14308782485f6cea3e833d53f0bb6`, 1 549 записей: 4 файла + 1 508 pack + 37 addons). Внутри только префикс `pnx.gen/`; `pnx.time`, `worlds`, `pnx.yml`, `server.properties`, `keys`, `resource_packs`, `ops.txt`, `command_data`, `structures`, `server_data`, `journal` — отсутствуют.

Источники: `~/artifacts-fresh/run-52140570974/` (Core, adapter, R16StructureRegistry), `~/artifacts-download/run-52074454339/content-pack/terra-overworld-fantasy/` (pack; побайтно совпадает с run-52140570974: 1508 файлов, 0 отличий), `config.yml` скачан с сервера, addons — 37 jar из `adapter/PNX-Terra-1.0.0.jar` (`+016961c19`, 35 top + 2 bootstrap).

## Очистка от старых файлов после распаковки
- Удалено 63 файла, которых нет в новом паке, но которые были в старом: `biomes/**/*obsidian_crown_range*` и др. (15 biomes, 19 features/fantasy, 19 structures/fantasy, 10 palettes) — полный список в `~/artifacts-rollback-20261227/`.
- Удалены 37 старых аддонов `+016961c` (35 top + 2 bootstrap) — оставлены только `+016961c19` (37 jar).
- После очистки: OVERWORLD = 1508 файлов ровно (0 extra / 0 missing к манифесту zip), addons = 37 jar.

## Роллбэк (локально, `~/artifacts-rollback-20261227/`)
- `old-powernukkitx.jar` (97 655 245, `376283a7…`), `old-PNX-Terra-1.0.0.jar` (11 937 451, `f70026a3…`)
- `old-addons-config-packs-FULL.tar.gz` (старые addons + config.yml + packs/OVERWORLD 1545 файлов + default.zip, `85014d95…`)
- `old-packs-OVERWORLD-and-default.tar.gz`, `old-addons-and-config.tar.gz`, `old-OVERWORLD-{pack,meta,customization}.yml`, `old-PNX-Terra-config.yml`

## Запуск/логи
- Сервер был запущен НЕ мной: другая сессия вызвала `power start` в 19:32:43 UTC (через 3 с после старта сервер прочитал pack).
- Лог `server.log` (19:32:47–):
  - `Loaded 36 Terra addons` (+016961c19) — OK; `Enabling R16StructureRegistry v1.0.0` — OK;
  - `19:32:52 Loading config pack "OVERWORLD:OVERWORLD"` → `19:32:53 ERROR Error loading config pack OVERWORLD: No such key OBSIDIAN_CROWN_RANGE in configuration biomes/colors.yml` — в момент загрузки ещё лежали старые файлы (удалены мной в 19:32:49, после старта);
  - далее загружен `default.zip` → `OVERWORLD v1.3.4` (не наш v2.0.0), `TerraGenerator successfully attached` (world, r16test), `Opening server on 0.0.0.0:27052`, `Done (8.801s)`;
  - `/r16structures list fantasy_` → `R16 structures: 154 matches; page 1/20.` (регистрация работает — это ключи default.zip-пака);
  - других ERROR/Exception нет (кроме метрик timeout).
- Итог: на диске установлен согласованный комплект (Core 97657027, adapter 12167469, R16StructureRegistry 4824, pack v2.0.0 1508, addons 37×c19), но текущий процесс поднят ДО очистки и загрузил default.zip v1.3.4. Для загрузки OVERWORLD v2.0.0 нужен рестарт сервера (не делал: сервер не мой запуск; `state` панели остаётся `starting` при рабочем процессе).

## Следующий шаг
1. `python3 ~/bin/nexuz.py power restart --yes` (или stop/start) — после него в логе ожидается `Loaded config pack "overworld:overworld" v2.0.0` и `ConfigPack ready: id=overworld generationStages=13 dependencyReach=256`.
2. Проверить `/r16structures list fantasy_ 1` (должно быть ~169 совпадений для v2.0.0).
