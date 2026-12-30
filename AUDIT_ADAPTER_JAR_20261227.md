# Аудит локального jar адаптера PNX-Terra-1.0.0.jar (2026-12-27)

Объекты:
- `~/.local/state/nexuz/backups/PNX-Terra-1.0.0.jar` (11 937 451 байт, 5720 записей)
- `~/.local/state/nexuz/backups/PNX-Terra-1.0.0-copy.jar` (12 100 008 байт, 6179 записей)
- исходники: `PNXRTP/PNX-Terra-stages1-36-unified-candidate/source/org/powernukkitx/terra/` (83 верхних .java)

## 1. Сравнение набора классов с исходниками
- Top-level terra-классов: в jar 83, в source 83; совпадение 82 из 83 (одна пара расхождений, см. ниже).
- В jar есть ~107 внутренних (inner) классов, которых нет в source как отдельных .java — нормально
  (собираются javac из тех же файлов, напр. TerraGenerator$*, SeasonalClimateModel$*, Journal*).
- НЕ хватает в jar ровно один top-level класс: `org/powernukkitx/terra/crosschunk/bounds/PinnedPackReach`
  (+ его `$Snapshot`). При этом текущий source содержит PinnedPackReach.java, который добавлен
  стейджем 48 (`apply-stages1-48.sh`, строка 438: `install -D ... PinnedPackReach.java`).
  Живой jar скомпилирован ДО стейджа 48: в jar PNXPlatform.class НЕ содержит ссылок на
  `PinnedPackReach` (а source PNXPlatform.java их использует в 8 местах).
  Вывод: jar — артефакт ~стейджей 36–45; source/ теперь новее jar. Пиннинг reach
  (WRITE_REACH 64/80, INPUTS/V2_INPUTS, V2_ROOTS) на сервере НЕ работает в этой сборке.
- ЛИШНИЙ в jar (нет в source) ровно один top-level класс: `crosschunk/state/PnxBlockStateMappingTable`
  (+ 4 inner-класса); в source дереве его .java нет (сборка сделана из другой/более полной копии
  adapter-src). Ссылок на PnxBlockStateMappingTable из BlockStatePropertyBridge/PNXBlockStateDelegate/
  PNXPlatform в jar нет — класс в сборке присутствует, но не в графе вызовов этих классов.

## 2. Проверка конкретных классов и строки r16structures
В ОБОИХ jar:
- TerraGenerator.class — есть; TerraPlugin.class — есть; PNXPlatform.class — есть.
- R16StructureRegistry — НЕТ (0 совпадений по имени и строкам).
- RegistryPage — НЕТ.
- Строки `r16structures` во всём содержимом jar — 0 вхождений в обоих файлах
  (в т.ч. в plugin.yml: plugin.yml в jar без блока commands, только
  name/version/main/api/load/author/description).
Вывод: команда /r16structures физически не может существовать в этих jar —
ни класса, ни регистрации в plugin.yml, ни строки внутри.

## 3. Вложенные аддоны/ресурсы
В обоих jar:
- `addons/` — 36 вложенных jar аддонов Terra (BETA+016961c) + `addons/bootstrap/` с 2 лоадерами
  (`Terra-api-addon-loader-0.1.0-BETA`, `Terra-manifest-addon-loader-1.0.0-BETA`) → всего 37 jar;
  в `resources.yml` перечислены 38 jar = 36 addons + 2 bootstrap. В логе сервера 36 аддонов —
  это addons без bootstrap-лоадеров, совпадает.
- `packs/default.zip` — 1 паковый архив.
- Мета: config.yml, resources.yml, plugin.yml, LICENSE, MANIFEST.
- copy.jar содержит дополнительно 459 записей META-INF/maven/... (shaded-зависимости:
  guava, commons-io, commons-text, jsr305, error_prone_annotations, yaml и т.п.) —
  это та же сборка через ShadowJar (с мусором манифеста зависимостей).
- Различия содержимого по общим записям: MANIFEST (ориг. без Main-Class, copy с
  Main-Class: org.powernukkitx.terra.TerraPlugin), module-info.class и 9 TerraGenerator$*.class
  (переупаковка, идентичные размеры).

## 4. Почему «Unknown command: r16structures»
Источник команды (репо):
- `PNX-Terra-stages1-36-unified-candidate/deployment/structure-admin/`:
  R16StructureRegistry.java + RegistryPage.java + plugin.yml (блок commands.r16structures,
  permission pnxrtp.structures.list, default: op) + build.sh.
- build.sh компилирует эти 2 .java отдельным jar-ом `R16StructureRegistry.jar`
  (javac --release 25 -cp CORE:ADAPTER) и копирует свой plugin.yml.
- Этот артефакт НЕ входит в PNX-Terra-1.0.0.jar: в build.yml (GitHub) собираются только
  `adapter/.../build/libs/PNX-Terra-1.0.0.jar` и core; structure-admin ни в какой
  workflow не подключён. Единственная точка установки — частный staging-кит:
  `deployment/build-private-staging-kit.py` строка 27
  (`copy(a.list_plugin,'plugins/R16StructureRegistry.jar')`, sha256 b859f46c...).
Подтверждено сервером (Nexuz files list /pnx.gen/plugins): в plugins/ лежат только
`PNX-Terra/` (каталог) и `PNX-Terra-1.0.0.jar` (11937451 байт = локальный оригинал).
`R16StructureRegistry.jar` на сервере ОТСУТСТВУЕТ.
Вывод: на живом сервере «Unknown command: r16structures» — команда НЕ включена в
deployed конфиг (нет отдельного R16StructureRegistry.jar), а не вопрос прав или другого имени.
Дополнительно: со встроенным `Terra-command-structures` аддоном команда называется `structures`
(облако `structures`, «Manage or generate structures»), а не `r16structures` — это отдельная
команда Terra CLI, а не та, что в suite. Для появления команды нужен отдельный `R16StructureRegistry.jar`
в plugins/ (собирался build.sh, permission pnxrtp.structures.list, default: op —
без OP-правил/консоли команда будет «Unknown»/denied у non-OP). Проверка:
собрать R16StructureRegistry.jar через build.sh и положить рядом с PNX-Terra-1.0.0.jar
на тестовой копии сервера (исходный не трогать).

## 5. Итоги по соответствию
| Пункт | Статус |
|---|---|
| TerraGenerator / TerraPlugin / PNXPlatform в jar | OK (есть) |
| R16StructureRegistry / RegistryPage в jar | НЕ включены (по design — отдельный jar) |
| Строка r16structures в jar | отсутствует (0) |
| 36 аддонов | OK (36 jar в addons/ + 2 bootstrap-лоадера; resources.yml = 38) |
| packs/default.zip | OK |
| Совпадение классов с source | source новее jar: нет PinnedPackReach (стейдж 48); в jar лишний PnxBlockStateMappingTable |
| Причина Unknown command | нет R16StructureRegistry.jar в plugins/ deployed-конфига |

Рекомендация: пересобрать адаптер на текущем source (стейджи до 55 — закрывает PinnedPackReach
и расхождение PnxBlockStateMappingTable) и/или собрать и поставить отдельный
R16StructureRegistry.jar в plugins/ (build.sh) на тестовой копии; после этого проверить
`/r16structures list fantasy_ 1` (permission pnxrtp.structures.list, default op; консоль/OP).
