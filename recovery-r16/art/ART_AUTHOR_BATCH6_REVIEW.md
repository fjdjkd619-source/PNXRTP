# Author-only visual/geometry review: six current candidate structures

Checkpoint reviewed: branch `work/r16-luna-art-20261229`, HEAD
`1f63d867bcd1d23640ec893e9a992c245122ea4d`.

This is a critical design review of the authoring candidates already present at
that checkpoint. It does **not** approve the art, and it does not imply that
these authored voxel models are integrated into Fantasy R16, compiled as
TerraScript, naturally placed, or accepted in a Bedrock client/server.

## Reproducible checks run

- `validate_source_profiles.py`: 151 profiles, 654 chest records, zero errors.
- `compose_quality_cloudbarley_moonrift_sunring_author_overlay.py --check-registry`:
  passed; 151 / 654 / 1970, 58 routed natural candidates / 93 lab-only.
- Existing independent author-geometry suites passed for the six candidates
  below. Together they report 117 walkable/reachable goals, exact-repeat voxel
  hashes, disconnected-geometry negative rejection, and water-breach negatives
  where applicable. These are geometry-level checks only.
- Actual exterior and section previews were generated locally for review; a
  limited visual pass covered Cloudbarley, Moonrift, Sunring, Deepglass,
  Tidebreak, and Silversong. The preview files are not included in this report.

| Candidate | Dimensions | Occupied cells | Route goals | Review finding / work still needed |
|---|---:|---:|---:|---|
| Cloudbarley Pass | 114×60×84 | 89,657 | 18/18 | Pleasant alpine hamlet silhouette, but it reads as several small dwellings on separate shelves rather than a memorable mountain settlement. Strengthen the connected street/terrace composition and furnish the inn and mill as distinct lived-in interiors. |
| Moonrift Cliff Sanctuary | 71×82×74 | 94,483 | 17/17 | A clear cliff-temple idea and layered vertical profile, but the exterior mass still reads as a compact temple cluster perched on a large plain cliff. Give the crescent cliff and public approach more authored architectural hierarchy; deepen occupied chambers instead of relying on the cliff volume for scale. |
| Sunring Trials | 75×56×76 | 72,684 | 24/24 | The amphitheatre and twin red towers are readable and have more functional circulation than a simple arena. Its circular tiers are still repetitive; distinguish ceremonial, training, judge, service, and champion spaces through different elevations, facades, and furnished interiors. |
| Silversong Lyric House | 100×78×75 | 81,971 | 17/17 | The exterior has the strongest civic identity of this group, and the auditorium cutaway confirms a real stage/gallery layout. Backstage and audience areas still need richer functional furnishing, staged sightlines, dressing rooms, rehearsal/prop spaces, and more rear/side articulation. |
| Deepglass Mine Exchange | 79×77×78 | 82,410 | 16/16 | The gear-and-exchange concept is recognizable, but the large flat foundation dominates the silhouette and the mine/exchange functions are not yet legible from the exterior. Build up layered geological levels and make the extraction, sorting, lift, and exchange spaces visibly distinct and connected. |
| Tidebreak Harbour | 98×56×73 | 47,430 | 25/25 | Water and piers validate well and routes are numerous, but the viewed exterior is a compact dock cluster, not a landmark harbor. Add an inhabited waterfront sequence (warehouse/customs/shipwright/quay public space) and stronger skyline/scale cues while retaining the sealed water geometry. |

## Acceptance boundary

The six files are correctly represented as `synthetic_author_geometry_passed`
in the source-profile manifest. This review leaves that status unchanged and
leaves every artistic finding open. It does not increment a “finished
structures” count. The companion authoring loot descriptions are not proof of
runtime randomized loot or persistence across restart. No core, Terra, adapter,
pack, world, or server was changed or tested here.

The next artistic pass should improve these specific gaps rather than add
unreviewed duplicates or count the current prototypes as final-quality
structures.
