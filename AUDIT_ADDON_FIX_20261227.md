# Фикс несовместимости addon-id: `structure-function-check-noise-3d` (2026-12-27)

## Вывод

**Фикс в pack.yml НЕ нужен и вреден.** Единственный «несовпадающий» аддон на самом деле
**присутствует** в адаптере — у него имя jar не совпадает с внутренним `id`.

## Доказательства

1. Внутри `~/artifacts-fresh/run-52140570974/adapter/PNX-Terra-1.0.0.jar` лежит
   `addons/Terra-terrascript-function-check-noise-3d-1.0.1-BETA+016961c19-all.jar`, а в нём
   `terra.addon.yml`:
   ```
   id: structure-function-check-noise-3d
   version: 1.0.1-BETA+016961c19
   entrypoints: com.dfsek.terra.addon.terrascript.check.TerraScriptCheckFunctionAddon
   depends: structure-terrascript-loader 1.+, chunk-generator-noise-3d 1.+
   ```
   Классы: `CheckFunction`, `TerraScriptCheckFunctionAddon`, `CheckFunctionBuilder`.
   Т.е. **id = `structure-function-check-noise-3d`** (как требует pack.yml), а имя файла
   модуля — `terrascript-function-check-noise-3d` (историческое имя upstream-модуля).
   Это тот же самый аддон (`check()` в TerraScript), а не другой.

2. Как резолвится addon id в Terra (`Terra-common-6.6.1-BETA+016961c19-shaded.jar`):
   - `ConfigPackAddonsTemplate.addons: Map<BaseAddon, VersionRange>` — pack.yml-ключ
     резолвится в зарегистрированный `BaseAddon`, а не в имя jar.
   - `GenericLoaders` регистрирует TypeLoader для `BaseAddon` → `Platform.getAddons()`
     (реестр по внутреннему `id` из `terra.addon.yml`). `resources.yml` отвечает
     только за то, какие jar распаковать/загрузить (35+2 bootstrap), к id отношения не имеет.
   - `DependencySorter` проверяет `depends` каждого аддона против реестра
     (`…but no such addon is installed` — только для отсутствующих в реестре).
     Все зависимости (depends) 35 аддонов в адаптере разрешаются (0 проблем).

3. Пакет старой ревизии `verify-pinned-addon-bundle.py` (repo) прямо знает об этом:
   ```python
   # This single upstream module name differs from its declared Terra addon ID.
   expected_id = 'structure-function-check-noise-3d' if ident == 'terrascript-function-check-noise-3d' else ident
   ```
   Поэтому проверка 37/37 аддонов проходит.

4. Итоговая проверка по `terra.addon.yml` всех 35 аддонов адаптера:
   **22/22 аддона из pack.yml найдены по внутреннему id** (0 недостающих); версии
   1.x корректно удовлетворяют `"1.+"`. Оба прогона (run-52074454339 и run-52140570974) — одинаково.

## Что было в прошлом аудите (ошибка)

`AUDIT_FULL_PACK_20261227.md` искал по имени jar и не нашёл `Terra-structure-function-check-noise-3d-*.jar`.
Неверный вывод: «аддон отсутствует». Корректно: **аддон присутствует, id внутри совпадает**.

## Патч (подготовлен, НЕ применять)

`~/deploy/pack-fix/pack.yml`, diff: `~/deploy/pack-fix/pack.yml.diff`
```diff
-  structure-function-check-noise-3d: "1.+"
+  terrascript-function-check-noise-3d: "1.+"
```
**Применять нельзя:** после этого pack.yml будет требовать несуществующий id
`terrascript-function-check-noise-3d` (у аддона id = `structure-function-check-noise-3d`) —
это создаст настоящую ошибку загрузки/зависимости вместо мнимой. Файл оставлен только как
артефакт анализа; сервер и репозиторий не менялись.

## Вердикт
Несовместимости addons нет — **правка не требуется**. Закрыть пункт 2 из `AUDIT_FULL_PACK_20261227.md`
как ложное срабатывание (jar-имя ≠ addon id). Реальный остаток из аудита — только 45/60 биомов и устаревший overlay.
