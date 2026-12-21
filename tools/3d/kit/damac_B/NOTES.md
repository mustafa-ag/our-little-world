# Damac Lagoons outside (dubai_damac), style B: notes

## Round 2 (22 Dec 2026) - where this differs from the round 1 notes below, this is right
- Merged origin/claude/v21-phone-cars. Our instanced meshes carry `userData.phSkip` (they are culled by `dmbLod`).
- **Measured, Fast, whole frame**: start view ~345k triangles, 107 calls (120 at night); 8 directions from the start 197k-357k. Of which this
  place 192k / 78 calls (over the first 150k target for the place; the frame target of 400k is met). High: 2.33M / 251 calls. GLB 2.77 MB.
- Houses: near (0-19 m, 9-14k triangles), middle (19-62 m, 3.8-5k, `MID` in lib.py: same openings, reveals, frames, shutters, balconies,
  plain edges), far box with an atlas baked in Cycles under a white sky (colour x occlusion). Sides and backs have framed windows, awnings, climbers.
- Fixed: `left()` in lib.py put every left wall on the right side, so all houses, Mama's too, were open on the left in round 1.
- Wet sand is in the shader (`dmbWet`, vertex distance from the shore `aOff`); asphalt neutral grey.
- Two porch pots moved, one removed, away from where Moomoo stands in the heist finale.
- **Played** (`kit/damac_B/v3.js` through `play.py`, old build and new build): Flowers for Mama start to end (each phase finished with the
  game's own flwCheat, not by hand); pirate_idea resolves to the same spot (-87.81, -20.12) in both and triggers (no quest in the data uses it: a test
  quest step was added in memory); heist finale called directly from 3 approach points; opening shot; 2,139 solids.
- Same in the old build: calling the heist finale and skipping it logs "mama scene: Cannot read properties of null (reading 'position')",
  and from some approaches the drawer or camera spot falls inside a wall. Not investigated.
- High (Cartoon) and Realistic: loaded, dbg empty.
- Weak: far shutters are always teal, so their colour changes at 62 m; middle-distance plants are chunky; type B roofs bare from the air.
- Not done: real phone; missions by hand.

# Round 1 (21 Dec 2026)
Branch claude/v21-damac-b. Look = Cartoon only. Not shown to Mohammed yet, not merged.

## Build chain
- Scripts `kit/damac_B/` (copied to `tools/3d/kit/damac_B/`): `lib.py` helpers, `tiles.py` textures, `p1_ground.py`, `p2_mama.py`, `p3_houses.py`,
  `p4_props.py`, `p5_far.py` (baked facade atlas day/night), `p9_export.py` -> `public/3d/models/damac_B.glb` (2.1 MB). Newest `blend/damac_v###.blend`.
  `data.json` (houses, palms, lamps, roads, solids) was dumped from the running game by `dump.js`.
- Game: `tools/3d/v20/outskirtsb_v20.js` re-registers `fnPlace('dubai_damac')` after neighbourhoods_v20.js (that file is unchanged). The old model file stays.
- Instances: LOD by distance and a view-cone test, refreshed from `scene.onBeforeRender` (so cutscene cameras are right too). `DMB_LOD`, `DMB_CULL`.
- Shutters: vertex colour magenta is a marker, replaced by the instance colour in `dmbPaint`. Walls: 9 tints on dmB_hplaster and dmB_far.
- Own sun: az [-.93,-.37], el 36.

## Measured (Fast, start view, 430x860, shadow pass excluded)
| | triangles | calls |
|---|---|---|
| before | 1,674,524 | 194 |
| after, whole frame | ~1,123,000 | 131 day, 144 night |
| of which this place | 149,485 | 90 |
| whole frame with the parked cars hidden | 261,715 | 111 |
The parked cars (~861k) belong to the car kit; with them the frame is far over the 400k budget.

## Checked
loaded, dbg empty, no page errors, 2,139 solids; 441 house spots within 1 mm of the game's; gate, beds, sprinklers, arena, Mama and the path to
her door pass navOk; Cartoon-Bright-Cartoon twice (object, geometry and texture counts return); day and night pictures.
The pirate_idea centre (Mama + (3,2)) is not itself walkable; collision is unchanged, and it is a talk point.

## Not checked
Missions played through, heist finale scene, opening shot in motion, real phone, High quality.

## Weak
- Neighbours' middle LOD (30-95 m) is plain: type B's arcade becomes flat brown arches; a small pop when it switches.
- Wet sand has a hard edge; the lagoon water outline is the game's own coarse polygon.
- 69 houses and 165 palms stand on road lines in the game's data; the streets are cut around the houses.
- Asphalt looks navy in shade. Type B roofs are bare from the air.
- Mama's house has no walk-in door (none exists in the code).
