# Аудит артефактов GitHub Actions — fjdjkd619-source/PNXRTP (2026-12-27)

Инструмент: `gh` CLI (токен не выводился и в отчёт не входит).
Запросы: `gh run list`, `gh run view <id> --json jobs`, REST `actions/runs/<id>/artifacts`,
`actions/artifacts?per_page=100&page=1..4`, `gh release list/view`, `gh api repos/.../releases`.

## 1. Последние 30 runs

| run id | workflow | branch | conclusion | createdAt |
|---|---|---|---|---|
| 52074454339 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T07:21:35Z |
| 52073343383 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T07:11:05Z |
| 52072285671 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T07:01:10Z |
| 52071916574 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:57:33Z |
| 52070830015 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:46:32Z |
| 52070224144 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:40:42Z |
| 52069340603 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:32:10Z |
| 52069167866 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | cancelled | 2026-12-27T06:30:36Z |
| 52069038837 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:29:27Z |
| 52068674573 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:25:49Z |
| 52068140676 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:20:42Z |
| 52067612818 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:15:36Z |
| 52067214248 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:11:43Z |
| 52066593744 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T06:05:38Z |
| 52065448186 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:54:19Z |
| 52064812478 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:47:51Z |
| 52064019128 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:39:56Z |
| 52063956977 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:39:16Z |
| 52062728686 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:27:00Z |
| 52061268040 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:12:44Z |
| 52060366107 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T05:04:01Z |
| 52059401364 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:54:13Z |
| 52058813530 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:48:11Z |
| 52057767423 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:37:36Z |
| 52056596390 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:26:07Z |
| 52055556910 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:16:02Z |
| 52054811812 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:08:50Z |
| 52054321508 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T04:04:06Z |
| 52053519817 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T03:56:09Z |
| 52053376148 | Standalone Core + Terra integration build | r16/integration-recovery-20261227 | success | 2026-12-27T03:54:43Z |

Наблюдение: все последние 30 runs — один workflow `Standalone Core + Terra integration build`
(`.github/workflows/standalone-terra-compat.yml`), ветка `r16/integration-recovery-20261227`;
29 success, 1 cancelled (52069167866). Каждый успешный run создаёт **один** job `integration-build`
и **один** артефакт `codespace-special-engine-x9p9577r6jpf9vwr` (~108 МБ).
Отдельных артефактов `PNX-Terra-1.0.0.jar`, ConfigPack и deployment нет — они лежат
**внутри** этого архива: `pnx/powernukkitx.jar`, `adapter/PNX-Terra-1.0.0.jar`,
`terra/Terra-common-*.jar`, `content-pack/terra-overworld-fantasy/`, `deployment/`, `SHA256SUMS.txt`.

## 2. Последние 10 успешных runs старше 2026-12-01

Ни одного run с `conclusion=success` и `createdAt < 2026-12-01` в списке нет: история портала
начинается 2026-12-04 (`PNXRTP required tests`, 47243846924). Ближайшая дата за пределами
декабря — 2026-11-30 23:46:18Z, run `46539539222` «R16 full Gradle build and JAR artifacts»
(branch R16, sha 75fcc53be24c239cbfe3263763e4e6be05a5b73d), job `full-gradle-build`, success,
артефакт `pnx-terra-r16-jars` (108 995 108 байт, не истёк). Он и следующие 9 успешных
(46539539209, 46536528338, 46536527966, 46536528190, 46536481326, 46536481573, 46536481271,
46536458366, 46536458544) — это R16-валидации без артефактов (jobs: patch-chain /
upstream-patch-application+java21-validation), кроме 46539539222.

Первые успешные runs декабрьской серии с `pnx-terra-r16-jars` (fresh, expired=false):
- 46778214850 — «R16 build and JAR artifacts», qa/phase0-ci-integrity, 2026-12-02T00:21:43Z,
  pnx-terra-r16-jars 109 053 826 Б
- 46774141800 — то же, 2026-12-01T23:54:35Z, 109 053 992 Б
- 46774020226 — то же, R16, 2026-12-01T23:53:47Z, 109 054 185 Б

## 3. Доступные артефакты (свежие, не истёкшие)

Всего в GitHub: **299 артефактов, из них ни одного с expired=true** (история с 2026-11-25).
Основные «jar-содержащие» семейства (последний экземпляр):

| артефакт | run id | размер, байт | дата |
|---|---|---|---|
| codespace-special-engine-x9p9577r6jpf9vwr (полный серверный комплект) | 52074454339 | 113 182 228 | 2026-12-27T07:24:35Z |
| обновления того же имени (предыдущие 9 успешных) | 52073343383 … 52068140676 | 113 156 068 … 113 176 553 | 2026-12-27 |
| pnx-terra-standalone-integration | 50123894567 | 112 805 939 | 2026-12-17T18:27:17Z |
| pnx-terra-integration-jars | 50123894545 | 112 805 489 | 2026-12-17T18:22:57Z |
| pnx-terra-standalone-integration | 49604823794 | 112 718 853 | 2026-12-15T17:44:52Z |
| pnx-terra-r16-jars | 46778214850 | 109 053 826 | 2026-12-02T00:28:41Z |
| pnx-terra-r16-jars (старый, R16) | 46539539222 | 108 995 108 | 2026-11-30T23:54:13Z |
| PNXRTP-1.5.0 (plugin, 70 КБ) | 46043033818 | 69 708 | 2026-11-27T17:35:40Z |
| FantasyCommands | 50907983403 | 4 887 | 2026-12-21T21:53:13Z |
| PNX-Plugin-Audit | 46043033881 | 89 871 928 | 2026-11-27T17:36:09Z |
| PNX-Server-Update | 46042172336 | 89 816 269 | 2026-11-27T17:29:24Z |

Прочие семейства: r16-bds-1.26.66.1-binary-audit (54), pnx-terra-integration-full-test-report (18),
standalone-core-overlay-report (16), r16-bds-1.26.66.1-pack-schema-audit (16), PNXRTP-1.4.2 (5),
TorchClean/ChunkLightFix/ChunkDiag/leveldb-* (отчёты и мелкие плагины).

## 4. Скачанное в ~/artifacts-download/

- `run-52074454339/` — 128 МБ: полный комплект последнего успешного run (52074454339, SHA
  9a20572c013e514f419d24908c98ffb2b2b313d5). `sha256sum -c SHA256SUMS.txt` → все 1529 файлов OK,
  а внутренний `find`-порядок не влияет: `status=0`.
- `release-PNX-Terra-ConfigPack/` — GitHub Release `Config-pack-r16` (tag `PNX-Terra-ConfigPack`,
  опубликован 2026-12-23T15:53:01Z, 2 ассета): `PNX-Terra-1.0.0.jar` (11 359 699 Б) и
  `powernukkitx.jar` (93 876 523 Б). Это **отдельные файлы без ConfigPack-архива**.
- `run-46539539222/` — 121 МБ, старый R16-комплект; `sha256sum -c SHA256SUMS.txt` → OK.

Ключевые sha256 (последний комплект, run 52074454339):
```
a5d02d2e63d5f13633bc124c5fd2da096da4a1ee1dfe738ed91468de9d3e1a48  pnx/powernukkitx.jar   (97 657 028 Б)
cbe8a2010b6756d2e6089cbd1c79e645bb91691716ead127dfba99f48e6293c4  adapter/PNX-Terra-1.0.0.jar  (12 167 566 Б)
7b4aef4dc7cea5b15d61ad9078d9182fb7bef5b6ed9ff8d12b3ad39658e5a5b2  terra/Terra-common-6.6.1-BETA+016961c19-shaded.jar (11 649 184 Б)
```
Старый комплект run 46539539222:
```
bef75e53f589cd4fb3bf81129ae22979875785cc3c52fd6c797f8402d6604de0  pnx/powernukkitx.jar
8f0c245ec47c93413934df312992333f26ba9722ae91d75c5c84989f42ed81e0  adapter/PNX-Terra-1.0.0.jar
3d13a860c27e57f932e6b3136aca54ad420c3b24fa149d0e7dfd12b79c8b4e44  terra/Terra-common-6.6.1-BETA+016961c-shaded.jar
```
Release `Config-pack-r16`:
```
10822d818c1f2c7d423092a235f3f04bd0eb915b2298b204ed1697d7a0dd9539  powernukkitx.jar
170a0e6a4dacd9000813fd4236d222454720f082672909113061fbfe1068e55a  PNX-Terra-1.0.0.jar
```

## 5. Годность для деплоя на Nexuz

- `run-52074454339` — единственный полный комплект «ядро + adapter + Terra + ConfigPack +
  deployment» (1529 файлов, 128 МБ): `pnx/powernukkitx.jar` (Main-Class
  `org.powernukkitx.JarStart`), `adapter/PNX-Terra-1.0.0.jar` (plugin.yml main
  `org.powernukkitx.terra.TerraPlugin`, 1657 классов `com/dfsek/terra`, `packs/default.zip`,
  `PinnedPackReach` присутствует — его нет в старом R16 46539539222), ConfigPack Fantasy
  v0.9.56 `id: OVERWORLD` (1508 файлов, `pack.yml` / `meta.yml`), `deployment/`
  (`start.sh` с `PNX_JAVA` и Java 25, `configure-terra-world.sh`, `smoke-test-terra-runtime.sh`).
  Его и надо класть в `/pnx.gen` (вместе с `pnx.yml`, порт 27052) для деплоя; в архиве нет
  `pnx.yml` — он живёт в `/pnx.gen` на сервере.
- Release `Config-pack-r16` (23 декабря) — только 2 JAR (powernukkitx + адapter), без
  ConfigPack-папки; как отдельная выкладка неполный, но `powernukkitx.jar`/`PNX-Terra-1.0.0.jar`
  из него новее (12-23) — если нужен только ядро+адаптер, это самый свежий вариант.
- `pnx-terra-standalone-integration` (50123894567) и `pnx-terra-integration-jars` (50123894545) —
  промежуточные (12-17), полный комплект есть только у `pnx-terra-standalone-integration`.
- `FantasyCommands` (4 887 Б) — отдельный plugin, в деплое комплекта не участвует.
- Итого: для деплоя доступны 55 полных комплектов `codespace-...`, 50 `pnx-terra-standalone-integration`,
  16 `pnx-terra-integration-jars`, 15 `pnx-terra-r16-jars`, 2 JAR из release; ничего не истекло.

## 6. Замечания

- `gh run view <id> --json artifacts` в установленной версии `gh` не поддерживается
  (Unknown JSON field: artifacts) — артефакты получены через REST
  `repos/.../actions/runs/<id>/artifacts`; jobs — через `gh run view --json jobs`.
- Проверка «успешных старше 2026-12-01» дала 0: история runs ограничена 500 последними
  (самый старый в списке — 2026-12-04T01:29:01Z, run 47243846924); 2026-11-30 найден
  отдельным запросом `actions/runs?created=<2026-12-01&status=success`.
