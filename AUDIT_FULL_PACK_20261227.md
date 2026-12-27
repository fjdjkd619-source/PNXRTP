# Полный статический аудит контент-пака Terra Overworld Fantasy (v2.0.0) — 2026-12-27

Объекты (сеть не использовалась):
- `~/artifacts-download/run-52074454339/content-pack/terra-overworld-fantasy/`
- `~/artifacts-fresh/run-52140570974/content-pack/terra-overworld-fantasy/` (побайтно совпадает с run-52074454339: 1494 файла, 0 отличий)
- адаптер `~/artifacts-fresh/run-52140570974/adapter/PNX-Terra-1.0.0.jar`
- для сравнения: overlay `PNX-Terra-stages1-36-unified-candidate/content-pack/fantasy/`

## 1. Сводные числа

| Метрика | run-52074454339 | run-52140570974 |
|---|---|---|
| Всего файлов в паке | 1508 (1023 yml, 437 tesf, 25 schem) | 1508 (совпадает) |
| YAML биомов (`biomes/**/*.yml`) | 369 файлов → **267 неабстрактных** + 100 abstract (+2 служебных: `colors.yml`, `carving_sampler_template.yml`) | то же |
| Целевые ID R16 (из 60) | **45 / 60** | то же |
| `.tesf` всего | **437** | то же |
| `.tesf` в `structures/fantasy` | **150** | то же |
| Feature YAML (`features/**/*.yml`) | **474** (из них `features/fantasy` — 150; 150/150 имеют `structures: <script>`) | то же |
| Structure YAML definitions (`.yml` в `structures/`) | 28 | то же |
| Отсутствующие целевые ID (15) | AZURE_MIST_FEN, EMBERGLASS_VENTS, FROSTFIRE_CALDERA, GLASSWIND_BADLANDS, GLOAMFATHOM_TRENCH, GOLDEN_ASPEN_SANCTUM, LUMEN_MYCOGLEN, MOONLIT_CYPRESS_MARSH, OBSIDIAN_CROWN_RANGE, ROOTWOUND_HOLLOW, SAPPHIRE_TIDAL_REACH, SKYFALL_MEADOW, SUNKEN_KELP_CATHEDRAL, THUNDERROOT_WOODLAND, WRAITHBONE_STEPPE | то же |

## 2. Ссылки .tesf ↔ feature/distributor

- 150/150 `features/fantasy/*.yml` содержат `structures: <script_id>`, 0 ссылок на несуществующий .tesf.
- 150/150 `structures/fantasy/*.tesf` упомянуты ровно одним fantasy feature ("висящих" нет).
- Всего по пакету: 348 из 437 .tesf — root-скрипты, на которые ссылаются feature YAML (остальные 89 — вложенные/под-скрипты, вызываемые из других tesf: 107 скриптов имеют nested calls).
- `terra-configpack-inventory.json`: unresolved_feature_yaml=0, unmatched_feature_root_ids=0, unresolved_meta_references=0, duplicate_script_ids=0.
- В overlay (репо) `features/fantasy` = 150, `biomes/` = 15 — согласовано с полным пакетом.

## 3. pack.yml addons vs адаптер (resources.yml + addons/)

- pack.yml v2.0.0 объявляет **22 аддона** с версиями `"1.+"`.
- В адаптере: **37** jar в `addons/` (35 обычных + 2 bootstrap `addons/bootstrap/*`), все указаны в `resources.yml`.
- Все 21 из 22 аддонов pack.yml присутствуют в адаптере; версии 1.x (1.0.0…1.2.1-BETA) удовлетворяют `1.+` — для Terra 6.6.1 это норма.
- **Не найден в адаптере 1 аддон: `structure-function-check-noise-3d`** (в адаптере есть только `terrascript-function-check-noise-3d` 1.0.1). Это единственное расхождение `pack.yml` ↔ `resources.yml`.
- Дополнительно в адаптере есть 14 аддонов, не заявленных в pack.yml (image/image-v2, command-*, biome-query-api, pipeline-image, config-structure, structure-mutator, generation-stage-structure, biome-provider-pipeline) — это встроенные, не мешают.

## 4. Распределение структур/фич по биомам

- Неабстрактных биомов с секцией `features:` — 212 из 267 (55 биомов без фич — океаны/глубины/шаблоны).
- Биомов, у которых есть хотя бы одна **FANTASY_** feature — **180 из 267**.
- Различных feature ID, на которые ссылаются биомы — 405 (все определены в `features/*.yml`, 0 undefined).
- FANTASY_ features, не привязанные ни к одному биому — **0 из 150**; каждый FANTASY_ feature встречается от 1 до 147 биомов.
- Секция `structures:` присутствует в 181 файле биомов (включая abstract); земные FANTASY_* структуры раздаются через features (150 scripts) + 9 «surface roots» (actual распределение — в `manifest.json` → surface_feature_scope).

## 5. Overlay (репо) vs полный пакет

- 316 файлов overlay: **300 совпадают по SHA-256** (150 features/fantasy, 150 structures/fantasy, manifest.json = идентичный).
- 15 файлов биомов имеют другое содержимое **из-за другого пути и другой версии** (в полном пакете они лежат в `biomes/land/**/fantasy/*.yml` и содержат больше FANTASY_* ссылок, например `fantasy_canyonlands.yml` в полном добавлено 6 фич) → overlay устарел, применять его поверх полного пакета нельзя (перезапишет биомы старыми).
- 1 файл — `manifest.json` (в overlay `manifest.json` совпадает с `content-pack/manifest.json` вне `terra-overworld-fantasy`).

## 6. TerraScript: логика/типизация/циклы

- `BOOLEAN_AND` в tesf: **0** вхождений во всём пакете (0 файлов).
- `&&`/`||` внутри `if(...)`: **113 файлов с `&&`, 62 с `||`** — все в **не-fantasy** скриптах (geological/trees и т.п.), **0 в structures/fantasy**.
- `if(...)` с разными типами: в `fantasy_*.tesf` только 2 файла имеют `if` (`fantasy_ancient_city.tesf`, `fantasy_village.tesf` — `if (court == 0)` / `if (district == 0)`, сравнение числа — корректно). Упоминаемый в ТЗ `fantasy_floating_island.tesf` **не содержит `&&`/`||`/`if`** — историческая ошибка в текущем билде отсутствует.
- Синтаксис циклов: 1048 `for`-конструкций, допустимые формы (`for(num x = -radius; x <= radius; x = x + 1)`); 25 файлов с `while`, 0 `while(true)`.
- `!!`/`!` на non-boolean: 58 файлов не-fantasy используют `!ident` (e.g. `if (NW && !NE && !SW && !SE)`) — статически не проверяемо без парсера TerraScript; в fantasy-файлах нет.
- Несбалансированные `{}`/`()`: 0 файлов; пустых/битых tesf: 0; `if(` без пробела: 5 (не ошибка).

## 7. Прочие проверки

- Bounds: `bounds-profile-summary.json` → 372 feature root, 372 профиля (259 static, 113 runtime-bounded); `unverified_deny_all_profiles=0`; `yaml_parse_errors=0`.
- Миграция Terra 6.6.1 r4: `active_unsupported_attribute_sections=0`, 127 attribute-файлов сохранено.
- `floating_island_max_y` в `meta.yml` = 271 (top-y − 24) — корректно для Terra 6.6.1.

## TOP-20 проблем / замечаний

1. **Целевых биомов 45/60** — не хватает 15 (список в §1): это не весь R16-набор.
2. `structure-function-check-noise-3d` объявлен в `pack.yml`, но отсутствует в адаптере (`resources.yml`) — единственное расхождение addons; надо либо добавить аддон, либо убрать строку из pack.yml.
3. Overlay `content-pack/fantasy` в репо устарел: 15 биомов перезапишут биомы полного пакета старыми версиями (потеря FANTASY_* ссылок).
4. `&&`/`||` в 175 не-fantasy .tesf (исторический риск `BOOLEAN_AND not supported` при регенерации/исполнении) — в fantasy-скриптах отсутствует.
5. В `fantasy_*.tesf` есть только 2 `if`-условия; остальное — «линейный» скрипт; нет циклов — норм.
6. 55 неабстрактных биомов без `features:` (океаны/глубины) — ожидаемо.
7. 89 tesf без root-ссылки — вложенные скрипты (вызываются из 107 других), не висячие.
8. Все 474 feature YAML имеют `id` (472 уникальных id + 2 YAML без `id` — служебные).
9. `.github`, `.wiki`, `.scripts`, `*.md`, `schem/` включены в пакет — лишний вес, не ошибка.
10. Физическое размещение и качество (runtime) статикой не проверяются — 0/60 биомов и 0/150 архитектурных по критериям матрицы остаются открытыми.

## Вердикт

**Пакет структурно валиден** (все файлы, id, ссылки согласованы; `BOOLEAN_AND`-проблема отсутствует; bounds-профили покрывают 372 root), но **требует правок**:
- pack.yml: удалить/заменить `structure-function-check-noise-3d` или добавить аддон в адаптер (1 блокер загрузки);
- не применять устаревший overlay `content-pack/fantasy` поверх полного пакета;
- 45/60 биомов — контент неполный по критерию R16 (15 целевых ID отсутствуют).
