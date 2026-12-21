# Edinburgh Old Town, style B (`edinburgh_oldtown`)

Line numbers: `wt/oldtown/public/3d/index.html` at 7609f5d. Game coordinates: x east, y up, z south, metres. Map ±380 m.

## Gameplay locks (none of these may change)
| Lock | Where | Value |
|---|---|---|
| Buildings on the rock, plateau, gate, esplanade | `prepareEdi` 1029–1050 | plateau = 10-point hull at y 38, gate (109.8, 18.7), mile (240.8, −10.6), rock-top blocks h 8–18 |
| Ground height | `groundAt` 573 → `ediGround` 1051–1056 | 0 in the town; rock `38·(1−d/R)^.55`, R = 20 ± 6 m round the plateau; ramp gate→mile, full width ±14 m, falloff to ±26 m |
| Collision | `blds`: 851 solids, checksum 502961.97 (`kit/oldtown_B/dump.js`) | 653 buildings, 141 tree/lamp posts (0.7 m, h 8), 56 parked cars (2.4 m, h 1.6), fountain 14 × 14 m h 1.2 (1090) |
| Fountain | `placeEdi` 1083–1090, `pvRossFountain` 3084–3111 | centre (−162.66, −151.53), basin r 7.5, bowls r 3.68 at y 4.4 and r 1.96 at y 7.17: the game's animated water veils hang from these, so these sizes stay |
| Spawn | 1091–1092, `faceSpawn` 572 | (−172.82, −162.56), looks at the fountain with the castle behind it |
| Hazel and Rhiannon (`q_edinburgh`) | 7673 | (−165.45, −161.19), (−172.07, −155.09), beside the fountain |
| Old tap spots | 7611–7615 | spawn + (−24, 14) and (26, −12) |
| Opening shot | 7879 | from 230 m out at y 70 towards the castle at y 48 |
| Heist, stage 1 | `hstCourse` 5894–5900, `hstSneakBuild` 5902–5923, `startSneak` 5992 | made at run time from walkable ground near the spawn: today (−172.8, −162.6) → (−203, −162.8) → (−219.2, −159.1), 46.8 m; three torch guards 3.4 m off the path at 28/53/78 %, bins 2.6 m off; ends 2.3 m from the last point. Forces night (5819) |
| Anniversary stage 3, Sir Haar | `a2EdinPlan` 6321–6324, `a2HaarSpawn` 6325, `startEdin` 6420, `startHaar` 6425 | stops and arena are picked at run time from open walkable ground 10–70 m from the spawn (arena radius 7.5 m): the gardens must stay visually open too |
| Street trees, lamps, cars, people | shared street kit | the game places them; same spots, same solids |

All mission places come from collision + ground height, so keeping `blds`, `ediGround`, `lands` untouched keeps the missions.

## What she sees most
Everything mission-related happens within ~70 m of the spawn, in **Princes Street Gardens**: fountain, lawns, the north
crag with the castle on top (hero), St Cuthbert's (105 m west), the Princes Street front (92–160 m north). The Royal
Mile, the Hub and the Grassmarket (400–500 m) are reached by free roaming and by car.

## Baseline (first Cartoon pass, `--fast`, spawn view)
717k triangles whole frame, 152 calls; place group ~346k, shared trees/lamps ~230k (no LOD on the kit trees). GLB 1.6 MB.

## Look
Style B: warm grey sandstone and harled pastels, painted stone blocks, slate roofs, crow steps, chimney stacks with clay
pots, sash windows with thick dressings, coloured shopfronts with names, wet cobbles with puddles, red doors, lanterns.

## Build
- Tiles + atlas: `p0_tex.html`/`p0_atlas.js` (canvas, seamless; day + night). House colour = vertex tint on near-white tiles.
- Geometry: plain Python (`geo.py`, `p1`…`p5`), cached; Blender joins, makes materials, saves `blend/oldtown_v###.blend`, exports Draco.
- Every facade is one quad per wall with a 4 × 4 window tile fitted to whole bays and storeys (no stretched or cut windows).
- Three layers per map square: `b` always (walls, roofs, stacks, 190 m squares); `m` within ~170 m (crow steps, pots,
  cornices, shop bases, turrets, 95 m squares); `d` within ~65 m (real window surrounds and sills over the painted ones,
  quoins, shopfront joinery, awnings, lanterns).
- Night: window maps repeat every 16 bays / 16 storeys, atlas has its own glow map.

## Budget
Place ≤ 150k triangles drawn at the start view (incl. trees), GLB ≤ 4 MB, whole frame ≤ 350k, calls ≤ 190.
