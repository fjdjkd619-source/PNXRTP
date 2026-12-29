# Stage125 — fatal held world admission is an honest nonzero exit

Independent exact Stage123 held world copy; changed only actual Core Server
and PowerNukkitX class families, compiled Java25, Core SHA
1297d1a76d09442ec01a6f3d529600f0c646e67be15b311dc8e818f08226d8f2.
Adapter e2ee17a0c9c816b93feea329c5e3a9a0d06760a309ce3a32a0cf0d1a201d6f34.
Actual ordinary startup refuses at 13.01 seconds with child exit1, explicit
"Persistently held generation chunk requires explicit recovery"; no Done,
no network admission, no NullPointerException. Previously the same refusal
halted with misleading exit0 and early-shutdown network NPE. The failed
partly initialized level closes without autosave, startup cleanup handles
not-yet-created network, fatal process status preserved. Independent stopped
raw verifier confirms all 600 known participant keys byte-identical to
original warm hold (588 physical + 12 meta, 191 present, 1 frozen Beehive,
0 scheduled/random); both copied and original WAL SHA exactly unchanged.
This is a safe negative control, not successful normal recovery or
publication. Normal graceful-start/stop regression and full CI pending.
