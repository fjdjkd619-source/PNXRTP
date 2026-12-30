# Stage77: one native physics group receipt and durable hold protocol
Test-only, exact clean Stage76 CI Core
3d0f64b689c315845e44fb9ca307f2e8dc527a476acf56a1f9964466c8ab39a4
(artifact18133576750, 1630/1630 SHA paths, ZIP CRC).
Four normal native owners (18,18),(18,19),(19,18),(19,19), controlled
dry cross-boundary pool, four gravity roots, eight falling gravel blocks,
24 direct update subjects. The hold identity is SHA256 of the entire
canonical PENDING receipt; exact sorted owners. Both PENDING and RUNNING
receipt+terrain+hold in one sync native batch; SETTLED receipt+actual
settled effects+hold removal in one sync batch. The runtime fence remains
closed before external SIGKILL. Six actual JVM processes:
- PENDING child137 in13.57s; cold 9.51s, all four COMPLETE requests refused,
  four physical owners uninitialized, zero public; 786432 cells unchanged.
- actual mid-effect child137 in11.07s, 8 moving native actors at the cutoff,
  ordinary save preserved raw baseline; cold 7.78s, all four held, no
  blind RUNNING retry, 786432 cells/baseline verified.
- actual settled 8/8 gravel, external child137 before transient publish
  in12.57s; cold in11.49s, 4 normal COMPLETE with exact effects digest
  1879ace5e694fc361716814f0ecb3c2232e37b35049582f0535cb56c6ec8e685.
  786432 canonical layer/block cells, raw actor digests checked.
No production group caller. Do not equate this dry pool with general
cascades, fluids, actor removal, natural Terra scheduling, authorized
cold PENDING initialization, uncertain RUNNING recovery or player
network publication. Next: explicit cold-recovery authorization that
cannot initialize uncertain actors or regenerate durable input; test
actual crash-boundary recovery plus full R16 production owner group.
Reproduce:
`python validation/run-native-fenced-initial-physics-group.py CLEAN_CORE JDK FRESH_OUTPUT`.
