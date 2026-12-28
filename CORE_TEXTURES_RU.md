# PNXRTP: самостоятельное ядро + ресурс-паки

Ветка основана на PNX Core `94366754702c88cdeea4a2f6316a6785c1099251` с восстановленными патчами ядра Stage 1–55 и объединённой ветки `4c77cd1fd1c2c0dd1c5277ca352dd3860d2920c8`. Генератор нового мира по умолчанию — встроенный `normal`. Nether и End используют штатные генераторы. Нет Terra, адаптера или Fantasy R16.

## Установка на чистый сервер

Распакуйте готовый архив в **пустую** директорию. Java 25. Запуск: `java -jar powernukkitx.jar`. Для существующего сервера сначала сделайте резервную копию; миры Terra нельзя автоматически переключать на normal.

- `resource_packs/PNXRTP-Luminara-Atelier-1.0.0.mcpack` — 73 оригинальных текстуры 32×32. Сервер загружает архив напрямую.
- `optional_resource_packs/PNXRTP-Hearthglass-1.0.0-original-overlay.mcpack` — 4 оригинальных текстуры 32×32. Если хотите использовать его, уберите Luminara из активного каталога и положите Hearthglass в `resource_packs/`. Они перекрывают четыре пути, порядок загрузки архивов не гарантирован.
- Оригинальный сторонний PastelCuteWorld отдельно, не переиздаётся в ветке.

Для Nexuz (300% CPU, 6144 MB RAM, 25 GB диск) начальный тестовый бюджет: `-XX:ActiveProcessorCount=3 -Xms512m -Xmx2560m`; это не подтверждённая оптимальная настройка. Оставляйте место нативной памяти. Реальный Bedrock-клиент, длительная эксплуатация и целевой хостинг требуют отдельной проверки.

## Проверки

`./gradlew buildForGithubAction test --tests org.powernukkitx.level.generator.ReplayedBoundedGenerationTest`
`python3 tools/ci/core_texture_smoke.py build/powernukkitx.jar build/core-texture-smoke`

CI запускает новый нативный мир на loopback, проверяет загрузку паков по очереди, нормальную остановку и повторный запуск. Результаты CI не подменяют подключение настоящего клиента.
