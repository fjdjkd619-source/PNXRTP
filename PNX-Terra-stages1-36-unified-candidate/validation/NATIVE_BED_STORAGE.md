# Selected-structure tile ownership and physical storage

Owner-supplied, non-redistributed private content. Reproduce in a new directory on a disposable allow-listed loopback server, with Java 25; no client or deployment is needed:

    python3 validation/run-native-bed-ownership.py "$CORE" "$ADAPTER" "$PRIVATE_OVERWORLD_DIR" /absent/new-fixture --port 28343
    mkdir fresh-classes
    javac --release 25 -proc:none -Xlint:all,-classfile -Werror -cp "$ADAPTER:$CORE" -d fresh-classes validation/{VerifySmokePersistence,VerifyBanditTileStorage}.java
    W=/absent/new-fixture/fresh
    java -cp "fresh-classes:$ADAPTER:$CORE" org.powernukkitx.terra.crosschunk.journal.VerifyBanditTileStorage verify "$W/isolated-placement/bandit.wal" "$W/worlds/world/db" /absent/new-positive-copy

The second command is a separate raw check, not an actor lookup through a running Level. Input must be stopped before copying. The verifier reads all raw CRC-framed WAL rows, all physical winners, complete markers, Bed identifiers, typed dye bytes, actor position and ownership hashes. For a negative control substitute **mutate-negative-copy** and a distinct absent output, then run **verify** on that altered copy with a third absent output. A test failure for the altered stored color is required. All runs only open a new copy with LevelDB; no source DB repair/open occurs.

Matched adapter, Core and pack identities, prior red and restored witnesses are recorded in [the scoped receipt](evidence/exact-r16-closed-storage/private-bandit-native-tiles.json). This bounded fixture selects one root and explicitly preloads its six target chunks in a clean flat world. A real Bedrock client, natural distributions, competing root/multi-block collisions, other evolving block entities, old saves and the normal generation-manager receipt path are not tested by it. Do not copy it onto a live server or change an existing user world to pass the check.
