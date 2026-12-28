# R16: восстановление четырёх отсутствующих маршрутов (P0/P2)

Полная CI-сборка `b58fba6…`, run 52352322816, artifact 18074048620: полный Core, Terra и adapter, 659 native state checks, 80/80 art geometry tests, контрольные суммы всех файлов и внешнего ZIP (`79a0692a…`) совпали. Однако проверка реального графа выявила 4 зарегистрированных FEATURE без единой биомной ссылки (165/169). Ни один из них не мог быть выбран этой системой. Также `pack.yml` использовал 22 широких ограничения `1.+`, хотя встроенный bundle фактически закреплён на 016961c19.

Исправлены только пять существующих YAML: `pack.yml` с точными 22 версиями из фактических внутренних манифестов addon, и четыре конкретных биома со вставкой одного feature в `structures` каждого:

| Биом | Восстановленная архитектура |
|---|---|
| DENSELY_WOODED_HIGHLANDS | FANTASY_CHARCOAL_KILNS |
| CRYSTAL_HIGHLANDS | FANTASY_CLIFFSIDE_LIBRARIES |
| FANTASY_WHISPERING_VALLEYS | FANTASY_PILGRIM_HOSPICES |
| OAK_FOREST | FANTASY_ROYAL_ARCHIVES |

Ни одна частота, соль, locator, geometric source, прочие feature lists, biome provider equations и материалы не изменены. 1591 файл, новый exact tree `1c321b925ce9796fc46eb5bcfc1bb224752f5b6ada6a0d54b8522c351dc7ad63`, 109 delta paths относительно bench base, 5 относительно прежнего art tree. Старое дерево осталось в предыдущем коммите. 391/391 bounds, 276 static +115 runtime bounded, reach 256, catalog SHA256 `92cc5201659003e0e4a8a4b1df03aad4aaee8a477909acb7e2a06370401d86b1`. Старый профайл smoke по-прежнему проверяет свой exact phone hash; новый `--art-r16` строго проверяет исправленный tree, 169 прямых FEATURE/199 конкретных биомов и совпадение catalog hash с адаптером. Не разрешает старые диагностические narrow/stable flags.

Actual native negative/positive controls: baseline 165, все четыре feature отсутствуют в runtime stage list. Исправленная композиция: 169, 4/4 присутствуют в действительном structures stage именно на четырёх natural provider coordinates (сеeds 20261227/28), см. evidence/feature-routes. 659 native state checks и 80/80 повторов geometry на исправленном дереве с source-compiled catalog-only diagnostic adapter `78cf9527834d7b87fb1566f1837af0691eebe289757f13dac1839ef5d6cb8a1f`, все остальные классы прежнего CI-адаптера неизменны. Новый clean build должен повторить их. Это не proof фактического естественного размещения, доступности интерьеров всех сооружений или клиентской приёмки. Не засчитывать 169 feature IDs как 169 принятых сооружений.

Отдельно на actual full-CI Core (`5c6feb78…`) новый normal-world diff harness: 5/5 fresh, cold and resumed, 983040 cells идентичны; обе остановки exit 0. `verification/core-textures/chunk-probe/full-ci-normal-resume-20261228.json`. Ранее Core-only mismatch на другом binary/seed остаётся незакрытым. Настоящая Terra-генерация, 420s persistence и Nexuz — отдельные проверки.

Проверки: `python -m unittest discover -s recovery-r16/art -p 'test_*.py'` (5 PASS), 79 кандидатных Python тестов PASS, `run-runtime-smoke.sh --art-r16 --config-pack /exact/tree --validate-config-only` PASS, старый art tree отказан. Native proof выполняется в новом CI после чистой компиляции. Full accepted: 0/150 architectural, 0/60 quality-accepted biomes (0/30 ordinary + 0/30 rare); 10 art studies and 53 palette profiles retained.

## Реальный Terra-smoke: обнаружен критический дефект обратного mapping

На seed 20261228, exact routed art и диагностическом adapter с новым catalog, сервер загрузил 13 stages, сгенерировал 5 terrain sample chunks / 1280 columns, continental sample 65.63% land. Через 92 s runner завершился 1: реальный TerraScript `CheckBlockFunction` вызвал `getAsString(true)`, а generic age registration конфликтовал с flower_amount для `minecraft:wildflowers[growth=3]`. Child штатно завершился 0; это не OOM и не тайм-аут. См. `validation/evidence/routed-art-runtime/flower-growth-regression.json`.

Исправлено в `PNXBlockStateDelegate.java`: `pink_petals`, `wildflowers`, `leaf_litter` не регистрируют конкурирующий crop age alias. Их 1..4 flower/segment amount остаются точными, оставшиеся допустимые native growth 4..7 сериализуются как native growth. Другие crop aliases не ослаблены, guards не изменены. На прежнем бинарнике новая проверка воспроизводит исходную ошибку, на source-compiled диагностическом patch (`0f969af3…`) 60 roundtrips, 8 wheat ages, 9 invalid rejected, 659 state registry и native bed controls — PASS; Java 21 alias/delegate contracts PASS. Постоянная проверка в VerifyPackBlockStates. Новый чистый CI и повтор полного Terra smoke требуются; повтор уже запущен с тем же seed/reach, отдельно от старого мира. Не выдавать локальный тест за Nexuz.
