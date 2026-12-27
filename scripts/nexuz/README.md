# nexuz.py — управление сервером Nexuz (Pterodactyl Client API)

Установка: `cp scripts/nexuz/nexuz.py ~/bin/nexuz.py && chmod 700 ~/bin/nexuz.py`
Ключ: `~/.config/nexuz/api.key` (никогда не коммитится).

## Проверенная конфигурация (bc1224dc)

- панель: https://mgr.nexuz.ru, нода MSK-2
- лимиты: CPU 300%, RAM 6144 МБ, диск 25 ГБ
- Java 25: `/java25/bin/java` (Temurin 25.0.5.1), Java 21: `/java21`
- рабочий каталог генератора: `/pnx.gen` (ядро, PNX-Terra, 37 аддонов, OVERWORLD pack, PastelCuteWorld, мир `world`)
- `/pnx.time` — ЗАПРЕЩЕНО изменять (защищено в коде `_guard_remote`)
- порт: 27052 (в `/pnx.gen/pnx.yml` и `/pnx.time/pnx.yml`)
- запуск: корневой `/start.sh` (рядом с java21/java25/pnx.gen/pnx.time); `pnx.gen/start.sh` удалён и не создаётся.

## Особенности реального API Nexuz (выяснено эмпирически)

- `files/write` — JSON `{file, contents}`
- `files/delete` — JSON `{root, files:[...]}` (не `directory`)
- `files/chmod` — JSON `{root, files:[{file, mode}]}`
- консольная команда — `POST /servers/{id}/command` (НЕ `/commands` — 404)
- питание — `POST /servers/{id}/power` `{signal: start|stop|restart|kill}`
- Pterodactyl-совместимый `/websocket` отдаёт токен/URL, но WSS-прокси Nexuz нестабилен
  (403/таймаут на handshake), поэтому логи надёжно читаются файлом `/pnx.gen/logs/server.log`.

## Команды

```
nexuz.py status [--monitor 10 --count N --csv PATH]
nexuz.py info
nexuz.py activity
nexuz.py files list|cat|write|upload|download|delete|rename|compress|decompress|chmod ...
nexuz.py power start|stop|restart --yes|kill --yes
nexuz.py console "list" [--wait 3]
nexuz.py logs [--lines 120 --path ... --follow 30 --grep ...]
nexuz.py monitor --interval 10 --count N --csv PATH
nexuz.py backup list|create|restore --yes|snapshot DIR|rollback DIR ZIP
nexuz.py deploy ZIP DIR [--no-unpack --no-backup]
nexuz.py test --marker "Done (" --timeout 600 [--command "list"] [--no-stop]
```

## Проверено на живом сервере

- `status`, `info`, `logs`, `monitor`, `files list/cat/download/delete/upload/chmod`, `console`, `power start`
- реальный запуск корневым `/start.sh`: Java 25, Terra, OVERWORLD pack v2.0.0 + default.zip,
  `TerraGenerator successfully attached to world! world=world dimension=0 seed=728181877272`,
  `Opening server on 0.0.0.0:27052`, `Done (10.923s)`
- удалён дубль плагина `PNX-Terra-1.0.0 copy.jar`, из-за которого был `Could not load plugin "PNX-Terra": plugin exists`

## Ещё не проверено end-to-end

- `deploy`/`backup`/`rollback` (нужен тестовый zip), `test` (маркеры), WS-чтение логов (нестабильно у прокси).

## Проверка сохранения чанков (`persist`)

`persist` считает успехом только записи чанков, прочитанные из LevelDB после перезапуска
(строка PNXRTP `indexed N saved chunk records in world ...`). Рост папки `db` не доказательство:
LevelDB сразу выделяет `.log` и `MANIFEST` по 1 МиБ, даже если чанков нет. Команда создаёт
тестовый мир, перезапускает сервер и возвращает прежние мир, радиус и скорость `/rtpgen`.
Минимальный радиус 100: меньшие значения PNXRTP отклоняет.
