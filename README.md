# Fantasy R16 — Terra World Config Pack

A medieval-fantasy world-generation configuration pack for Terra. The project transforms the inherited overworld content into a coherent fantasy setting while retaining only configuration features supported by the pack and its verified Terra toolchain.

## R16 acceptance targets

- **150 distinct structures** with recognizable architecture, coherent plans, differentiated silhouettes, usable interiors where appropriate, and placement suited to their environments.
- **60 authored biomes:** 30 grounded/ordinary regional biomes reworked into the fantasy setting and 30 rare or strongly fantastical biomes.
- **A coherent fantasy overworld:** terrain palettes, vegetation, landforms, cave systems, water features, settlements, ruins, and landmarks must reinforce the identity of each region.
- **Base content redesign:** inherited vanilla structures and biome decoration must not dominate the world or contradict the medieval-fantasy atmosphere.
- **Honest acceptance:** file counts and YAML parsing are not acceptance. Runtime, visual, target block-registry, chunk-edge, and performance checks are reported separately and never claimed unless actually run.

## Scope boundaries

This is a config-pack project. Do not modify Terra, PowerNukkitX core, or the PNX-Terra adapter from this repository.

Do not attempt unsupported runtime systems as config-only features. Dynamic regional weather fronts, super-weather, simulated regional climate systems, time-changing seasons, persistent quest progression, global structure reservations, guaranteed atomic cross-chunk placement, arbitrary BlockEntity persistence, and custom block textures/models are out of scope unless the target runtime exposes and verifies the required capability. Static biome climate values and visual colors may be authored as ordinary configuration data; they are not a weather or climate simulation.

Do not invent Terra APIs, YAML keys, addon IDs, block IDs, or TerraScript functions. Preserve a documented gap when the required capability cannot be established from the checked-in source and supported runtime documentation.

## Repository layout

- `biomes/` — biome profiles and inherited biome building blocks.
- `biome-distribution/` — regional biome placement.
- `structures/` — TerraScript and other structure resources.
- `features/` — feature placement and structure registration.
- `palettes/` — terrain material palettes.
- `math/` — shared samplers and mathematical configuration.
- `tools/`, `reports/`, `docs/` — reproducible audits, evidence, and project decisions.

## Acceptance workflow

1. Inspect source and inherited configuration before editing.
2. Redesign a coherent tranche of biomes or structures, including its feature links and distribution.
3. Run the repository's static validators and targeted audits.
4. Record exact changed paths, results, warnings, and unverified runtime requirements.
5. Count an item as accepted only after the required evidence exists. Static validation alone never grants acceptance.

See [R16 Fantasy Acceptance Scope](docs/R16_FANTASY_ACCEPTANCE_SCOPE.md), [R16 status](R16-STATUS.txt), and [engine/adapter gaps](docs/R16_ENGINE_ADAPTER_GAPS.md).
