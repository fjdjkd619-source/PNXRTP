# PNXRTP standalone PowerNukkitX core worklog

## Source baseline

- Upstream repository: https://github.com/PowerNukkitX/PowerNukkitX
- Upstream branch: `beta`
- Imported upstream commit: `7e92d94b01bd75fe0e8741f73fcaf05b924e8233`
- Imported upstream tree: `6e200290956a8afb9bf30491fb680b3d55555068`
- Destination branch: `pnx-core-standalone`
- This is a source-tree snapshot, not an imported copy of the upstream Git commit history.
- Upstream CI workflow files are retained under `upstream-ci/workflows/` instead of `.github/workflows/`; runtime source files were not intentionally changed during import.

## Changes made

### Pathfinding and movement

- Corrected A* node ordering to use overflow-safe cost comparison.
- Fixed decrease-key handling: nodes are removed from and reinserted into the priority queue after their F score changes.
- Made route tasks finish even when a search fails or throws, and stopped publishing stale routes after unsuccessful searches.
- Serialized access to the mutable route finder and ignored results when the entity's current target no longer matches the searched target.
- Added retry behavior after failed route searches.
- Fixed workstation movement target calculation when a villager is already at or very near its job site, avoiding non-finite movement vectors.

### Villagers and trading

- Restored the villager profession before applying profession-dependent defaults.
- Rebuilt trade offers after profession, trade seed and clothing have been restored from NBT.
- Cleared obsolete recipe IDs when changing professions and prevented unemployed/nitwit villagers from receiving trade offers.
- Corrected persistence and metadata synchronization for trade experience, trade tier and maximum trade tier.
- Fixed the second ingredient count in two-input trade recipes.
- Limited willing-villager pairing to unpaired villagers in the same village and within 16 blocks.
- Fixed the gossip behavior tick counter and stopped work behavior when its workstation is lost.

### Build correction

- Fixed the profession-registry initialization task to use the executor supplied to the registry initialization method.

## Regression tests added

- `SimpleFlatAStarRouteFinderTest`
- `RouteFindingTaskTest`
- `TradeRecipeBuildUtilsTest`
- `EntityVillagerV2RegressionTest`

## Verification

- Runtime/build environment: Java 21, Gradle 9.9.3.
- Command: `gradle clean build --no-daemon --stacktrace`.
- Result: **BUILD SUCCESSFUL**.
- Test result: **1,412 tests completed; all passed**.
- Successful Actions run: https://github.com/fjdjkd619-source/PNXRTP/actions/runs/46782789726
- Verified source HEAD for that run: `d0ec7a312c1e3f3176ce716d5a85c81ecc5bd54b`.
- No live-server/runtime smoke test or BDS parity certification has been performed yet.

## Isolation

- The existing generator project and its `main` branch were not modified.
- All PowerNukkitX source changes in this worklog are confined to `pnx-core-standalone`.
