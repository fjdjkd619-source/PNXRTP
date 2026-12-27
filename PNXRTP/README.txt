PNXRTP 1.5.2 - bounded COMPLETE generation

1.4.2 RTP fix: uses the PNX height-map Y coordinate directly. The previous extra -1 treated the surface block as the player's feet block, rejecting otherwise safe locations.

1.4.1 RTP fix: searches a filtered set of indexed chunks instead of only 40 random samples, inspects multiple candidate positions per chunk, and records useful failure diagnostics. RTP still never generates new chunks.

Target platform
- Exact Nexuz runtime API from CI run 52140570974; see GENERATOR_FIX.md. Not the public 3.0.6 release jar.
- Build with the existing Maven project and pinned PowerNukkitX jar at ${user.home}/storage/downloads/powernukkitx.jar. JDK 25 reads the core classes; the plugin targets Java 21. See GENERATOR_FIX.md for regressions and runtime acceptance.

Language output
- Russian is the default for player and command responses.
- Append ENG to a command to receive English output, suitable for consoles that do not display Cyrillic correctly.
- Examples: /rtp status ENG, /rtp back ENG, /rtpgen status ENG, /rtpgen diagnostics ENG, /rtpgen dashboard ENG, /rtpgen region square ENG.
- Without ENG, command responses remain Russian.

RTP
- Builds a per-world index from LevelDB VERSION records asynchronously.
- `/rtp reindex` (admin only) rebuilds the saved-chunk index for the player's current world, or the default world when run from console. Completed empty indexes are cached; failed scans are reported instead of being treated as empty worlds.
- Selects only indexed saved chunks and calls loadChunk(x,z,false); it does not intentionally generate chunks for teleportation.
- Checks solid ground, two air blocks, and common hazardous block identifiers.
- Supports per-world enable flags, cooldowns, player-avoidance distance, and minimum/maximum RTP distance through config.properties.
- Default RTP distance from the player's current position is 512-10000 blocks; configure rtp.min-distance and rtp.max-distance globally or world.<folder>.min-distance / world.<folder>.max-distance per world.
- /rtp back returns the player to the position they occupied immediately before their most recent successful /rtp in the current server session. The return point is held in memory and is not restored after a server restart.
- Maintains a short per-player/per-world destination history with synchronized access.

Chunk generator
- Gradual spiral scan around the configured center; one generation request is submitted per eligible generator cycle.
- Supports circle and square regions. Circle is the default; square fills the configured radius-aligned square.
- Region center defaults to the selected world's spawn. A custom block-coordinate center can be configured with /rtpgen region <circle|square> <X> <Z>.
- /rtpgen preview displays the active region shape, radius, and center.
- Named regions: /rtpgen region add <name> <circle|square> <centerX> <centerZ> <radius>, /rtpgen region list, /rtpgen region use <name>, /rtpgen region remove <name>. Once a named region is selected, the generator advances to the next saved region after completing the current region. Rotation order follows the saved profile list; after one complete pass it stops. Use /rtpgen reset to clear completed-region state and start the saved sequence again.
- /rtpgen exclude <rtp|generator> add <x1> <z1> <x2> <z2> adds a rectangular exclusion zone in block coordinates; use /rtpgen exclude <rtp|generator> clear to clear global exclusions.
- /rtpgen status reports counters, current session completion rate, memory use, and queue observations.
- Requests explicit COMPLETE futures, including saved and dependency-only coordinates. Only successful non-null futures count as COMPLETE; this does NOT prove that LevelDB has flushed a chunk to disk.
- Memory policy defaults: slow down at 65%, auto-pause at 75%, auto-resume at 60%, stop at 85%. Thresholds are configurable in config.properties.
- TPS-aware control reads PowerNukkitX average TPS and tick usage. It throttles generation below generator.tps.throttle-below (default 18 TPS), pauses below generator.tps.pause-below (default 14 TPS), and resumes above generator.tps.resume-above (default 18 TPS). Hysteresis prevents rapid pause/resume oscillation.
- Daily schedule: /rtpgen schedule <HH:mm> <HH:mm> or /rtpgen schedule off. The schedule uses the server JVM's local timezone and supports windows crossing midnight.
- Optional hourly generation request cap: generator.max-requests-per-hour; 0 disables the cap. The counter resets hourly in memory and is not persisted across restarts.
- Progress, configuration, and RTP history are written through temporary files and replace operations.
- Progress checkpoints are throttled by generator ticks and request count.
- Scheduler/runtime failures are journaled and stop generation safely. Request exceptions/future failures restore the spiral cursor for later retry. Radius completion and named-region rotation require a drained queue.
- Automatic continuation after restart is optional: /rtpgen autostart on|off. It is disabled by default. When enabled, the plugin attempts to start the selected world's generator using the saved progress during plugin enable. Run /rtpgen start manually if the selected world is unavailable during startup.

Administration and diagnostics
- /rtpgen diagnostics shows memory, task flag, pending count, index state, and data-file availability.
- /rtpgen dashboard combines generator status, diagnostics, and performance metrics in one admin view.
- /rtpgen performance shows average TPS, tick usage, memory, pending queue size, and hourly quota.
- /rtpgen validate checks basic configuration ranges and schedule syntax.
- /rtpgen biome <ID|here|off> selects an exact numeric biome ID for RTP; here reads the biome at the admin's current position; -1/off allows any biome. Per-world override: world.<folder>.target-biome-id.
- /rtpgen autostart on|off controls optional generator continuation after a server restart; it is disabled by default.
- /rtpgen map preview renders a 21x21 text map around the active generation center (# indexed, + pending, . not indexed). /rtpgen map still exports CSV.
- Hard max-pending limit: generator.max-pending=1 (range 1-8). The cursor does not advance at capacity. The limit bounds explicit plugin demands, not the core dependency fanout.
- /rtpgen history displays the last ten event-log entries.
- /rtpgen backup creates a timestamped backup of config, progress, RTP history, and events.log under the plugin data folder.
- /rtpgen map exports the saved-chunk index and currently pending chunk observations to a CSV file in the plugin data folder. This is a CSV data export; the in-game preview is a compact text map, not a graphical map.
- events.log records plugin lifecycle and generator events.
- Memory reads cgroup v2/v1 when available; otherwise it falls back to JVM heap usage. The fallback is not total host/container memory.
- The index is a startup existence snapshot, not completion evidence. Successful COMPLETE futures update it. Progress rewinds to the earliest pending coordinate; legacy progress is replayed once from the current region origin. COMPLETE success is not proof of durable disk save.
- Biome filtering uses the numeric biome ID returned by Level.getBiomeId(x,y,z); biome names are not resolved by this command. Use /rtpgen biome here while standing in the desired biome to read and select its numeric ID.
- Exclusion zones are rectangular block-coordinate regions stored in config.properties. Global keys are rtp.exclusions and generator.exclusions; RTP supports world.<folder>.rtp-exclusions overrides.
- Named region profiles are stored in generator.regions. The active profile is stored in generator.region.active.

Install and validation
- Replace only the PNXRTP plugin jar after building and testing it.
- New config keys are created with defaults on first launch; existing config.properties files are retained and receive missing defaults.
- Do not replace the PowerNukkitX server jar.
- Keep a backup of the existing plugin jar and config before testing. Validate on a copy/staging server before production use.


1.5.0 development - protected chunk cleanup preparation
- /rtp cleanup creates a non-destructive cleanup manifest for the current world (or default world from console).
- The protected area is exactly 21x21 chunks: the snapshotted world-spawn chunk plus 10 chunks outward in each cardinal direction (441 chunks total). The center chunk itself is included.
- The protected center is saved separately for each world in config.properties on the first preview. Later spawn changes do not move the protected area automatically.
- cleanup-manifest-<world>.csv lists indexed saved chunks outside the protected square as deletion candidates. The command does not delete any world data.
- The preview requires a completed, successful saved-chunk index. Run /rtp reindex if needed.
- IMPORTANT: actual LevelDB deletion is intentionally not performed by a running server process. The PNX provider keeps the database open and chunk records consist of multiple related keys; deleting them live could race with chunk loads/saves or leave inconsistent data.
- Offline deletion utility: ru.leshaxarisha.pnxrtp.OfflineChunkCleaner. It opens the world's LevelDB directly; the database lock prevents opening it while the PowerNukkitX server still owns the DB.
- Run preview after stopping the server: java -cp "PNXRTP-1.5.0.jar:powernukkitx.jar" ru.leshaxarisha.pnxrtp.OfflineChunkCleaner <world-folder> <protected-center-chunk-x> <protected-center-chunk-z>.
- The center coordinates are the values printed by /rtp cleanup. The utility scans Overworld chunk keys, writes PNXRTP-cleanup-manifest.csv, and does not delete anything in preview mode.
- Only after making a complete copy of the entire world folder, run the same command with --apply --backup-confirmed. It deletes all recognized Overworld chunk-record keys outside the protected square in bounded synchronous LevelDB batches. Other dimensions and global world records are not targeted.
- Stop the server before running either utility mode. If LevelDB reports that it is locked, do not try to bypass the lock; ensure the server is fully stopped.
- The later integrity scan and selective regeneration of malformed chunks are not included in this first cleanup stage yet.


1.5.0 development - offline integrity diagnostics
- The LevelDB key layout was checked against the PowerNukkitX 3.0.6 LevelDBKeyUtil at commit c57499365737654eca32df008751ef6bca5af142.
- The cleaner recognizes ordinary Overworld chunk records as 9-byte keys and section records as 10-byte keys. Both CHUNK_SECTION_PREFIX ('/') and PNX_LIGHT ('}') carry a section-Y byte. PNX_LIGHT records are included in both the chunk inventory and deletion set.
- Read-only integrity scanner: ru.leshaxarisha.pnxrtp.OfflineChunkIntegrityScanner.
- Run only after fully stopping PowerNukkitX:
  java -cp "PNXRTP-1.5.0.jar:powernukkitx.jar" ru.leshaxarisha.pnxrtp.OfflineChunkIntegrityScanner <world-folder>
- Optional report path:
  java -cp "PNXRTP-1.5.0.jar:powernukkitx.jar" ru.leshaxarisha.pnxrtp.OfflineChunkIntegrityScanner <world-folder> <report.csv>
- The scanner opens the existing database with createIfMissing=false and paranoid checks enabled. It never writes or deletes LevelDB records.
- Report classes: OK (no detected structural anomaly), REVIEW (orphaned or unsupported/ambiguous records requiring manual review), CORRUPT_CANDIDATE (a definite malformed key/header/value or an invalid cross-reference detected by the checks).
- The scanner checks key lengths/types, current VERSION value (IChunk.VERSION=40), finalized-state encoding/range, subchunk headers, DATA_2D/DATA_3D minimum lengths, PNX_LIGHT payload framing and corresponding subchunk presence.
- This is a conservative structural scan, not a complete NBT/palette deserializer. CORRUPT_CANDIDATE is evidence for manual review, not permission for automatic deletion. OK does not guarantee that every NBT/entity/palette payload is semantically valid.
- OfflineChunkCleaner now includes PNX_LIGHT ('}') section records. Previously these 10-byte records were omitted because the 10-byte filter accepted only '/'; this fix prevents orphaning light data when deleting a chunk.
- Startup log now reports PNXRTP 1.5.0 instead of the stale 1.4.2 label.

- CI packaging checks explicitly require PNXRTP.class, OfflineChunkCleaner.class, and OfflineChunkIntegrityScanner.class inside the final JAR.

1.5.0 development - separate full-world purge and generator restart
- /rtp purge is a dedicated in-game preview entry point. It requires pnxrtp.admin and prints the existing Overworld preview based on the protected spawn-centered 21x21 snapshot. It does not delete data.
- Full-world deletion is a separate offline utility: ru.leshaxarisha.pnxrtp.OfflineWorldPurger.
- Unlike OfflineChunkCleaner, OfflineWorldPurger recognizes both Overworld chunk keys (9/10 bytes) and dimension-qualified chunk keys (13/14 bytes), based on the exact PowerNukkitX 3.0.6 LevelDBKeyUtil layout at commit c57499365737654eca32df008751ef6bca5af142.
- It preserves the same 21x21 chunk-coordinate square in every recognized dimension. It removes recognized per-chunk records outside that square, including block subchunks and PNX_LIGHT records. Unknown key layouts and global/world/player records are intentionally left untouched.
- PREVIEW (no changes):
  java -cp "PNXRTP-1.5.0.jar:powernukkitx.jar" ru.leshaxarisha.pnxrtp.OfflineWorldPurger <world-folder> <protected-center-chunk-x> <protected-center-chunk-z>
- APPLY (only after stopping PNX and making a complete, separate copy of the entire world folder):
  java -cp "PNXRTP-1.5.0.jar:powernukkitx.jar" ru.leshaxarisha.pnxrtp.OfflineWorldPurger <world-folder> <protected-center-chunk-x> <protected-center-chunk-z> --apply --backup-confirmed
- Optional: append --plugin-data <PNXRTP-plugin-data-folder> to the APPLY command. After successful database close, the tool writes world-purge.marker into that plugin data folder. On the next plugin startup, PNXRTP consumes the marker, resets the saved generator spiral cursor and per-run counters, clears completed-region rotation state, selects the purged world, and attempts to start the generator automatically. Generation still obeys memory/TPS/schedule safeguards. If startup cannot resolve the selected world or start the task, use /rtpgen start after checking /rtpgen status.
- Without --plugin-data, start the server and run /rtpgen world <world-folder-name> if necessary, then /rtpgen reset and /rtpgen start.
- This is destructive. Do not use --apply unless the server is fully stopped, the LevelDB lock is released, and the entire world folder has been copied to a separate backup location. The --backup-confirmed flag is an operator confirmation only; the utility does not verify the backup.
- The manifest PNXRTP-world-purge-manifest.csv records dimension_id, chunk_x, chunk_z and KEEP/DELETE classification. It lists recognized chunk coordinates; it is not a complete inventory of all LevelDB keys.

1.5.1 chunk guard fix: generator skips chunks already in PowerNukkitX FINISHED/sendable state and advances its cursor instead of retrying the same chunk indefinitely.
Build output for this fix branch: PNXRTP-1.5.1.jar (PowerNukkitX 3.0.6 API).
