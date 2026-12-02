# PNX–Terra deployment configuration

## Required files

- Install **only** `PNX-Terra-1.0.0.jar` in `plugins/`. The adapter JAR shades Terra 6.6.1 as an implementation dependency. Do **not** install a separate `Terra-common-6.6.1-...-shaded.jar` as a PNX plugin; it is not the PNX adapter plugin and can be rejected by the plugin loader. The configuration preflight now fails if a `Terra-common-*.jar` is also present in `plugins/`.
- The adapter's `plugin.yml` must declare `load: STARTUP`; the deployment script verifies this so the `terra` generator is registered before PNX creates its default overworld.
- Install the migrated ConfigPack under `plugins/PNX-Terra/packs/OVERWORLD/` so that `pack.yml` is at `plugins/PNX-Terra/packs/OVERWORLD/pack.yml`. Terra 6.6.1 resolves packs relative to `Platform.getDataFolder()/packs`; PNXPlatform uses the plugin data folder `plugins/PNX-Terra`.
- Keep the ConfigPack id as `OVERWORLD` (the pinned ConfigPack's exact ID). The adapter preset uses `pack: overworld`; its lookup falls back to uppercase, so both resolve to the same registered pack.

## Select Terra for the default world

Run before starting PNX:

```bash
bash deployment/configure-terra-world.sh --server-root /path/to/server --world world
```

The script inspects `plugin.yml` and the shaded class entries inside the JAR, requires the `PNX-Terra` entry point/API and `load: STARTUP`, verifies the exact ConfigPack ID `OVERWORLD`, then sets generator `terra` for dimension 0 in `worlds/<world>/config.json`. The pack must be inside the plugin data directory because Terra’s `ConfigRegistry.loadAll()` reads `<Platform.getDataFolder()>/packs`. `STARTUP` is required because PNX enables startup plugins before loading levels, and `PNXPlatform` registers the `terra` generator during plugin enable. It preserves the existing seed and all other generator options by default, applies a signed 64-bit seed only when `--seed` is explicitly supplied, and writes one backup before changing an existing config. Nether and End remain on their PNX generators.

If the server uses a different default world folder, pass that folder name with `--world`.

**Important:** this changes the generator for newly generated chunks only. Existing chunks remain as they were. To avoid a mixed vanilla/Terra world, configure a new world name before its first startup and set that same name as the server's default level.

After startup, the server log must contain:

`[PNX-Terra] TerraGenerator successfully attached to world!`

The log line is the runtime confirmation that the selected world is using the Terra generator. A successful plugin load alone does not prove that the default world selected Terra.
