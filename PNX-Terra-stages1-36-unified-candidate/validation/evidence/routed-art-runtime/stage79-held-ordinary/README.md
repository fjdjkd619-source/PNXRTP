# Stage79: warm-held generation owners must not run ordinary update effects
Stage77/78 protected cold publication and durable group storage, but the
regular Level normal queue still used only chunk-in-use to dispatch.
Actual isolated RED on Stage78 Core89514e8b…: a warm privately retained
COMPLETE owner with PENDING durable hold had an ordinary gravel update
queued; actual ordinary Level tick moved the gravel and spawned a native
falling entity before RUNNING. A direct invocation of the ordinary
per-chunk tick also advanced its scheduler clock. The ordinary queue
entry was consumed. No real player; exact disposable marked four owners.

Patch79: separate ordinary held entries during the drain, append them back
after the drain (no immediate poll/requeue loop); check physical ownership
before getBlock, do not advance ordinary chunk simulation clocks while
publication is pending. Explicit owned normal update path unchanged.
Staged exact Level replay, one Level.class changed vs exact Stage78
overlay; other ZIP members byte-identical and CRC verified. Diagnostic
Core SHA256 71865733bf217ac8e4c570018e162018e9025ea867152fde519333a74c0cfd49.
Three actual native JVMs, controlled child137 in 11.56s red, 13.36s green,
10.61s release. GREEN: four real retained owners, ordinary gravel intact
and queue entry still retained over multiple ticks, direct chunk tick
clock unchanged; owned native second gravel became an actual falling
actor only after the actual durable RUNNING callback. Separate normal
release: ordinary queued entry retained during PENDING, actual native
durable hold release + transient confirmation, afterwards exact ordinary
gravel update executed and other source remained intact.

Scope limits: this fixes native ordinary Level queue and direct chunk
tick boundary. Neighbor scheduled/random and block-entity/global entity
ticking, held queue persistence/pressure, cascading effect settlement,
cold pending authorization and RUNNING recovery still require independent
tests. No production caller, no host or Bedrock client. Clean CI pending.
Reproduce run-native-held-ordinary-updates.py CORE JDK FRESH_OUT
ordinary-red|ordinary-green|ordinary-release.
