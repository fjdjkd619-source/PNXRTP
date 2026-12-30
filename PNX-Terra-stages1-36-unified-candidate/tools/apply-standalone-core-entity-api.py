#!/usr/bin/env python3
"""Install the deferred generation-entity lifecycle API into the standalone PNX Core tree.

The standalone Core's Entity.java layout differs from the old 3.0.6 patch base.
This script uses unique semantic anchors and refuses ambiguous or partial rewrites.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pnx-root", required=True, type=Path)
    args = parser.parse_args()
    entity = args.pnx_root / "src/main/java/org/powernukkitx/entity/Entity.java"
    if not entity.is_file():
        raise SystemExit(f"Missing standalone Core Entity.java: {entity}")
    source = entity.read_text(encoding="utf-8")

    required = (
        "GENERATION_ENTITY_CREATION",
        "generationActivationPending",
        "generationRegisteredForSave",
        "generationActivationComplete",
        "createEntityForGeneration",
        "registerForGenerationSave",
        "activateAfterGenerationCommit",
    )
    present = [marker in source for marker in required]
    if all(present):
        if "closeForGenerationRollback" not in source:
            raise SystemExit("Deferred entity API exists but Stage 35 rollback API is missing")
        print("[PNX-Terra] Standalone deferred entity API already installed")
        return 0
    if any(present):
        missing = [marker for marker, exists in zip(required, present) if not exists]
        raise SystemExit("Partial deferred entity API detected; refusing to layer another rewrite. Missing: "
                         + ", ".join(missing))

    if "closeForGenerationRollback" not in source:
        raise SystemExit("Stage 35 closeForGenerationRollback API must be installed first")

    source = replace_once(
        source,
        "    public static AtomicLong entityCount = new AtomicLong(1);\n",
        "    public static AtomicLong entityCount = new AtomicLong(1);\n"
        "    private static final ThreadLocal<Boolean> GENERATION_ENTITY_CREATION = ThreadLocal.withInitial(() -> false);\n",
        "generation creation ThreadLocal",
    )
    source = replace_once(
        source,
        "    private volatile boolean initialized;\n",
        "    private volatile boolean initialized;\n"
        "    private boolean generationActivationPending;\n"
        "    private boolean generationRegisteredForSave;\n"
        "    private boolean generationActivationComplete;\n",
        "generation activation fields",
    )

    factory = (
        "    @Nullable\n"
        "    public static Entity createEntity(@NotNull String identifier, @NotNull IChunk chunk, @NotNull CompoundTag nbt, @Nullable Object... args) {\n"
        "        Identifier.assertValid(identifier);\n"
        "        return Registries.ENTITY.provideEntity(identifier, chunk, nbt, args);\n"
        "    }\n"
    )
    generation_factory = (
        "    /** Construct an entity for a durable generation transaction without registering or scheduling it. */\n"
        "    @Nullable\n"
        "    public static Entity createEntityForGeneration(@NotNull String identifier, @NotNull IChunk chunk,\n"
        "                                                   @NotNull CompoundTag nbt) {\n"
        "        boolean previous = GENERATION_ENTITY_CREATION.get();\n"
        "        GENERATION_ENTITY_CREATION.set(true);\n"
        "        try {\n"
        "            return createEntity(identifier, chunk, nbt);\n"
        "        } finally {\n"
        "            if (previous) GENERATION_ENTITY_CREATION.set(true);\n"
        "            else GENERATION_ENTITY_CREATION.remove();\n"
        "        }\n"
        "    }\n"
    )
    source = replace_once(source, factory, factory + generation_factory, "generation entity factory")

    source = replace_once(
        source,
        "        this.nbt = nbt;\n",
        "        this.nbt = nbt;\n"
        "        this.generationActivationPending = GENERATION_ENTITY_CREATION.get();\n",
        "generation activation constructor flag",
    )

    source = replace_once(
        source,
        "            this.initialized = true;\n",
        "            this.initialized = true;\n"
        "            if (this.generationActivationPending) {\n"
        "                EntitySpawnEvent event = new EntitySpawnEvent(this);\n"
        "                this.server.getPluginManager().callEvent(event);\n"
        "                if (event.isCancelled()) this.close(false);\n"
        "                return;\n"
        "            }\n",
        "deferred init registration guard",
    )

    lifecycle = (
        "    /** Register in the chunk save set without exposing the entity to Level ticking or clients. */\n"
        "    public final boolean registerForGenerationSave() {\n"
        "        if (this.closed || !this.generationActivationPending) return false;\n"
        "        if (this.generationRegisteredForSave) return true;\n"
        "        this.chunk.addEntity(this);\n"
        "        this.generationRegisteredForSave = true;\n"
        "        return true;\n"
        "    }\n"
        "\n"
        "    /** Activate a staged entity only after its owning chunk save succeeds. */\n"
        "    public final boolean activateAfterGenerationCommit() {\n"
        "        if (this.closed) return false;\n"
        "        if (this.generationActivationComplete) return true;\n"
        "        if (!this.generationActivationPending || !this.generationRegisteredForSave) return false;\n"
        "        this.level.addEntity(this);\n"
        "        this.scheduleUpdate();\n"
        "        this.lastUpdate = this.level.getTick();\n"
        "        this.spawnToAll();\n"
        "        this.generationActivationPending = false;\n"
        "        this.generationActivationComplete = true;\n"
        "        return true;\n"
        "    }\n"
        "\n"
    )
    source = replace_once(
        source,
        "    public Set<String> typeFamily() {\n",
        lifecycle + "    public Set<String> typeFamily() {\n",
        "deferred entity activation methods",
    )

    if any(marker not in source for marker in required):
        raise SystemExit("Deferred entity API postcondition failed")
    entity.write_text(source, encoding="utf-8")
    print("[PNX-Terra] Installed standalone deferred entity API with guarded semantic anchors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
