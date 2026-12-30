# R16: воспроизводимые исходники и доказательства изолированного P0

Сохранён **принятый результат изолированного стенда**, не deployment на Nexuz.
Изменений ядра, production admission, генерационного алгоритма здесь нет.

## Что сохранено

- База: [Fantasy-pack 4afda3b](https://github.com/fjdjkd619-source/Fantasy-pack/commit/4afda3bc0b1782aa2d26e5bbf00ec2bd7c145e6224ae339a0a01fd086bd4bc11).
- `pack-overlay/`: только 157 реально изменённых исходных файлов:
  15 YAML и 142 текстовых TerraScript (`.tesf`), **не бинарные схематики**.
  Исправлены palette mappings, синтаксис сравнений/арифметических предикатов
  TerraScript и совместимые имена блоков. Число файлов не означает число
  полноценных биомов, зданий или закрытых требований.
- `pack-manifest.json`: исходные и итоговые SHA256 всех 1557 файлов;
  побайтовое восстановление сохраняет CRLF. 25 неизменённых бинарных
  `.schem` берутся из базы, в этот checkpoint не добавляются.
- `probe/`: фактический диагностический Probe, канонические block state
  fingerprints (identifier + отсортированные именованные properties), оба
  слоя, Y=-64…319, 3D biome IDs. **Только изолированный loopback стенд**.
- `heap-bench-only/`: production original + bench-only Java + проверка,
  документирующие единственное послабление стенда: явный test-only opt-in
  для среды без cgroup v2 accounting. **Не устанавливать на Nexuz.**
  Без opt-in fail-closed сохранён; production memory admission не проверялся.
- `evidence/`: принятые текстовые журналы и результаты, канонические TSV,
  хеши внешних бинарных артефактов, результаты повторной offline-проверки.

Старый `runtime.patch` оставлен как исторический аудит. Он зависит от CRLF и
**не является инструкцией восстановления**. Старый `recovery-r16/ldb.py` —
исторический инструмент; канонический bench reader: `verify_disk_records.py`.

## Восстановить пак только из Git

Нужны Python 3.12+ и Git с поддержкой SHA256 object format. В примере запуск
из `recovery-r16/bench` текущего checkout PNXRTP:

```sh
git init --object-format=sha256 /new/scratch/Fantasy-base
git -C /new/scratch/Fantasy-base fetch \
  https://github.com/fjdjkd619-source/Fantasy-pack.git \
  r16/fantasy-content-completion
git -C /new/scratch/Fantasy-base checkout --detach \
  4afda3bc0b1782aa2d26e5bbf00ec2bd7c145e6224ae339a0a01fd086bd4bc11
python3 restore_pack.py --source /new/scratch/Fantasy-base \
  --destination /new/scratch/OVERWORLD-restored
```

Уточнение: ветка источника может уйти вперёд; checkout обязателен на указанном
commit. Если commit больше не доступен с этого ref, fetch ref, содержащий его.
Скрипт проверяет каждый исходный файл по manifest, а не доверяет имени ref.
Дополнительные tools/docs в базе не включаются в восстановленный pack.
Альтернатива: `--source /path/to/OVERWORLD-r16-4afda3b-original.zip`
(точный хеш архива закреплён manifest). Выходная папка должна быть новой.
Неверная база, повреждённый overlay или существующий destination → отказ
до записи. После восстановления: **1557/1557 хешей совпадают** с fixed pack.
ZIP-контейнер повторно не создаётся: его metadata/порядок не равны file tree.

Не копировать исходный 4afda3b без overlay на сервер: на нём были ошибки
загрузки скриптов, блоков и палитр. Не класть ZIP и распакованную папку с
одинаковым pack ID рядом. `dump-default: false` и отсутствие второго
загружаемого OVERWORLD обязательны; этот checkpoint live-конфиг не меняет.

## Проверки

```sh
python3 -m unittest -v test_restore_pack.py test_disk_reader.py
# Дополнительно весь текущий Python-suite bench:
python3 -m unittest discover -v
```

`evidence/recovery-validation.log` — фактический прогон восстановления из
архива **и** независимого Git checkout с полным сравнением деревьев.
`evidence/source-tests.log` — unit suite; `evidence/offline-recheck.log` —
повторная проверка принятых данных на Git worker.

### Принятое доказательство P0

| Проверка | Результат |
|---|---|
| Генерация seed 20261220, центр 0,0, квадрат 3×3 | 9 success / 0 failed, 310 с |
| Пак | 13 стадий, dependencyReach=256, duplicate exceptions=0 |
| Закрытые LevelDB до/после restart | 117 byte-identical записей; 90 subchunks, 9 DONE=2 |
| Каноническая загрузка после reload | 9/9 совпадений blocks обоих слоёв и 3D biomes |
| Содержимое | 289700 non-air blocks, поверхность Y=64…94 |
| Отдельный штатный replay без pgen | 9/9; no regeneration; JVM остановлена |

`1369 durably completed anchor population` — не число целевых чанков.
`381898 structure placement events` — **не число уникальных зданий**.
41 biome ID — выборка biome provider, не визуальная приёмка сгенерированных
биомов. Состояния runtime `NEEDS_CFRD`/`NEEDS_LIGHTING` после reload временные;
проверяется сохранённая finalization DONE и реальные данные.

### Внешние артефакты и границы восстановления

Бинарники, миры, изображения, приватные настройки и ключи намеренно
**не включены в Git**. Полный принятый набор артефактов хранится у
координатора в `/work/bots/pnxrtp-md/bench/results`; его контрольные суммы
в `evidence/SHA256SUMS` и `evidence/replay-input-sha256.json`.
Это локальное хранилище, не обещание постоянной внешней публикации.

Для повторения **runtime**-доказательства нужен полный внешний results-набор,
JDK 25, новая scratch-папка и свободный loopback 27052.
Исходный `replay_saved_world.py` запускается с `--artifacts` на полный набор,
`--jdk /path/to/jdk25 --destination /new/scratch/replay`.
Исходные `verify_disk_records.py` и `verify_snapshots.py` также принимают
путь к полному набору. Одних текстовых хешей из Git недостаточно, чтобы
заново прочитать LevelDB; это явно не заявляется.

Не проверены: Nexuz в этом прогоне, PNXRTP 1.5.2, аварийный power-loss,
entities/light/extra NBT/scheduled ticks, Bedrock-клиент, художественное
качество, два игрока/длительная нагрузка. Production adapter сообщает
`git.dirty=true`; идентичность фактического бинарника задаётся SHA256, не
встроенным commit ID. Готовность полного проекта в процентах не оценивалась.

Metadata `evidence/core-git.properties` очищен от author/build identity; исходные бинарные хеши не менялись. SHA256SUMS относится к внешнему исходному results-набору, а не к отредактированной копии metadata в Git.
Полный Gradle/JDK build проекта здесь не запускался: это source/evidence checkpoint принятого bench, не изменение production Java-кода. Python py_compile и bash -n для сохранённых скриптов пройдены.
