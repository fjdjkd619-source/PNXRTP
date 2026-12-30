# PNXRTP 1.5.2 — history-v3 checkpoint (BENCH-ONLY)

Изолированный стенд координатора; связанная CI-сборка
[52201134071](https://github.com/fjdjkd619-source/PNXRTP/actions/runs/52201134071).
Это сохранение переданного проверенного результата, **не Nexuz/deploy**.
Git worker повторил offline-проверки данных (ниже), не генерацию Java.

## Дополнено: runtime/export и public-constructor recovery PASS

Новый неизменяемый экспорт стендового запуска завершён после первоначального
TSV checkpoint. Его source-only часть сохранена в `runtime-export/`, подробности
и команды: [RUNTIME-EVIDENCE.md](RUNTIME-EVIDENCE.md).
Это обновляет прежнюю отметку «отдельный recovery не подтверждён»:
теперь получен **BENCH-ONLY public-constructor recovery PASS** на отдельной
primary-копии — 603063 событий / 598759 уникальных placement identities.
Git worker независимо повторил offline-проверки 120 canonical целей,
1532 raw records / 1172 subchunks и полных sorted identity digests, но не
запускал Java-конструктор повторно.

## Повторить проверку из Git

Из корня репозитория, Python 3 (стандартная библиотека):

```sh
python3 recovery-r16/bench/bench152/history-v3/verify_history_v3.py
cd recovery-r16/bench/bench152/history-v3
python3 -m unittest -v
```

`before.tsv` и `after.tsv` сохранены без изменений из
`/work/bots/pnxrtp-md/bench152/history-v3/`. SHA256 входов и итог проверки:
`verification.json`; тестовый вывод: `tests.txt`.

В TSV 169 строк квадратной области; **принимаются ровно 120 целей**
по независимо вычисляемому правилу центров чанков:
`(16*x+8)^2 + (16*z+8)^2 <= 10000`.
Это не выборка только успешных строк: отсутствие хотя бы одной целевой
координаты, дубликат или неверные данные завершают CLI с ошибкой.
По 49 строк снаружи круга в каждом TSV не входят в приёмку.

Проверено 120/120: persisted `finalization=DONE` до/после, `nonAir>0`
(минимум **20040**), равны `nonAir`, `blockStatesSHA256`,
`biomesSHA256`, `minSurface`, `maxSurface`. Диапазон поверхностей целей
**64…100**. Runtime `state` после reload может отличаться и не является
persisted finalization; принимаются только известные post-population states.

По методике canonical Probe `blockStatesSHA256` — **единый** канонический
хеш block states обоих слоёв (не два раздельных хеша), `biomesSHA256` —
хеш 3D-биомов. TSV хранит результаты измерений, а не сами блоки. Offline CLI
проверяет формат и равенство этих записанных хешей; без внешнего мира/Probe
он не может заново вычислить их из LevelDB или доказать полноту измерения.
Фактический V3 Probe: `runtime-export/Probe.java`, `plugin.yml` рядом.
Он не открывает новый journal runtime в read-only `pjournal` диагностике.

## Границы

- Полная PNG квадратной области **не совпала**. Её нельзя выдавать за
  идентичность карты после restart. PNG как бинарники в этот checkpoint не входят.
- Само равенство TSV не доказывает recovery. Отдельный public-constructor
  recovery PASS сохранён в runtime-export; он не доказывает аварийное
  восстановление после power loss или корректность actor/entity.
- Этот checkpoint не включает мир, JAR, приватные конфиги или player data;
  полный runtime повторить из этих файлов нельзя.
- Нет приёмки Bedrock-клиентом, lighting, extra NBT, ticks, power loss,
  двух игроков, длительной нагрузки, художественного качества или live Nexuz.
- CI ID и PNXRTP 1.5.2 — provenance, переданный координатором;
  наличие ссылки не заменяет независимую сверку бинарников.
- **Nexuz не трогать** в рамках этой ветки. BENCH-ONLY сборки, Probe и
  heap overrides нельзя ставить на production.

## До / после сохранения

До (`9d709d31`) в ветке не было `bench152/history-v3` и проверки строгого
120-целевого множества. После — исходные TSV, самостоятельный CLI и шесть
тестов, включая отказы при пропавшей цели, дубликате, незавершённом/пустом
чанке, неверном хеше, изменении содержимого или высот. Новый UI отсутствует;
Before/After screenshots неприменимы.
