# Dry stepped entrance: proposed on real terrain, compiled exact-site proof

The previous straight 48-block tunnel rejected all 8 rotations across two
actual Rootwound Hollow native locator sites. A bounded deterministic search
now uses integer positions, cardinal steps with at most one-block elevation
change, actual solid footing, explicit two-block headroom plus staircase
headroom, six-neighbor fluid checks, only whitelisted geological excavation,
and a natural connected pocket of 32 distinct dry walkable columns. It
rejects unknown material, floorless void, entirely solid search domain and
a solid/fluid barrier. It never writes; 33×33×48 search prism, 50000 visited
cap, maximum 80 route positions and bounded 2048-position pocket probe.
A repeated native run produced byte-identical route and summary TSVs.

Native results, exact separate Echo draft a05edbbf… clean Core0de88ce9 and
adapter5200d241: **7/8** proposal turns, both q0 native orientations achieved
(11 route positions and 23 rock excavations / 19 positions and 32
excavations). One bounded no-route q2 remains a refusal. These are dry
local cave pockets, **not** known connections to the surface or a player.

The original 332939 explicit structures have no write collision with added
gate headroom (35 explicit AIR cells z=-59) or planned exterior excavations.
Two separate exact-site TerraScript variants are reproducible through
compose_echo_ingress_site.py. The added script runs all observed native
getBlock preconditions before its first write; script and current active
Study11 are untouched unless explicitly copied into a fresh diagnostic pack.
The q0 seeds each execute full compiled geometry in a detached actual
native recorder with exact PlacementRuntimeGuard profiles, not an
approximation or simulated noise check. All expected original blocks
match native IDs, all eight native actor states remain, and the explicit
added air cells match. Four negative controls (fluid in proposed rock or
missing required floor, both sites) each refused with zero writes.
Initial second-site route audit falsely rejected endpoint beyond minimum
written coordinate; traversal-only bound expanded to planner's fixed
extent -107, write/read guard was not expanded by that traversal check.
Final both sites 17/17 goals including endpoint on actual detached base.

| seed | exact guard reads | native cells pre/post | exterior carved | route goals |
|---|---:|---|---:|---:|
| 20261227 | 100 | 332939 → 332997 (35 gate air) | 23 | 17/17 |
| 20261228 | 160 | 332939 → 333006 (35 gate air) | 32 | 17/17 |

Actual guard script reads 333097 / 333166 respectively (write inspection
plus explicit preflight). No user world, no actual native server placement,
no unbound production activation. Both variants are **site-specific**
diagnostics and not suitable as a distributed world generation pack.
Remaining: generalize safe bounded plan inside stable immutable terrain
generation/guarded transaction (or locator), verify deterministic schedule,
safe support geometry under underground floors, actual decorated placement
and real durable actor/world/client acceptance. No claim that all 150
structures or 60 biomes meet the art gate.
