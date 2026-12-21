# Damac Lagoons outside (dubai_damac), style B: brief (21 Dec 2026)

Replaces `models/dubai_damac_fn.glb` (first Cartoon pass) for Look = Cartoon only. Look spec: `../style_B/BRIEF.md`.
Data: `kit/damac_B/data.json`, dumped from the running game by `kit/damac_B/dump.js` (houses, palms, lamps, umbrellas,
bushes, roads, lagoon radius per degree, all 2,139 solids). Line numbers: `wt/damac/public/3d/index.html` at 7609f5d.

## Gameplay locks (do not change)
World: x east, y up, z south. "Local" = Mama's house frame: origin DMC.mama (-92.21, -13.48), rot -2.592, +z = front.
| What | Value | Where |
|---|---|---|
| Lagoon | centre (-133.1, -80.2), R 58, `rad(a)`=R(1+.1 sin(3a+ph)+.05 sin(5a+2ph)); water top y .05; solid ring at rad-1.2, h .3 | 742-764 |
| Mama's house | local, solid ±5.6 × ±6.1, h 12 | 767-773 |
| Garden walls | front local z 10.35-10.85, x ±1.25…±5.7; sides x ±5.5±.2, z 6-10.8; h 1.4. Gate opening ±1.25 | 773-774 |
| Porch light | PointLight local (0, 2.6, 7.5), kept | 775 |
| Spawn | local (0, 15.5) = (-100.31, -26.70), 6 m from the water, looks at the house | 776, 572 |
| Mama | local (.6, 8.2) = (-97.00, -20.16); collision-free garden path | 776, 7678 |
| groundAt | 0 everywhere here: every surface 0-5 cm | 573 |
| Townhouses | 441, footprint ±4 × ±5.5, front +z. th_a 185 (h 9), th_b 81 (h 11), th_c 175 (h 9) | 778-790 |
| Palms / lamps | 1,320 palms (solid .7 m, h 8), 760 lamps (no solid) | 415-425, 795 |
| Umbrellas / bushes | 21 at rad+4; 99 bushes (no solid) | 793-796 |
| Parked cars | 386 solids 2.4 m, h 1.6 (car kit: not mine) | 3680 |
| Opening shot | from across the lagoon at y 34 to Mama's house at y 4 | 7882 |
| Collision total | **2,139** solids, must stay the same | - |

Missions here:
- **Flowers for Mama** (5059-5330): gate = local (0, 12.4) (5140). Beds at rad+6.2/7, sprinklers rad+2.8/7.2, boss arena
  rad+5.5 with a 5.5 m ring, along `span` 92 m of beach on the better side (5141-5150). World spots, one way round:
  beds (-113.6,-22.7) (-123.0,-19.5) (-133.5,-19.0), boss (-182.4,-37.3); other way: beds (-85.8,-31.7) (-75.3,-37.5)
  (-68.5,-47.8), boss (-81.4,-101.1). So the beach strip rad+0…rad+9 stays flat and free of new props.
- **Heist finale** (6061, 6071-6076, scene 6100+): walk to within 3.4 m of Mama; the camera stands 2.9 m to her side at eye
  height, a drawer appears 1.9 m in front. So nothing tall in the garden for |x| < 3.4.
- **pirate_idea** (7610): talk point = Mama + (3, 2).
- **mama_house_in**: there is NO walk-in door in the code. She only gets there by `travel(A2.HOUSE)` in the anniversary
  (6385). The outside door is art, but it must look like the inside one.

## Match with the inside (assets_plan/mamahouse)
Warm white plaster, cream trim (.90 .86 .78), wainscot teal (.10 .42 .48) for shutters and the plinth band, the honey oak
panelled door 1.7 × 2.55 with cream architrave and brass knob, cream window frames with one mullion and a transom,
cement tiles (teal/cream/terracotta) on the porch, curtains tied back, terracotta pots, lemon tree.

## Design
- **Ground**: one flat partition (one Delaunay triangulation, no stacked layers): sand beach with a wet band and a foam line, terracotta edge,
  cream promenade 3 m, lawns, asphalt streets with 4.5 cm kerbs, paved footways, door paths, tree pits, desert outside.
- **Mama's house** (hero): two storeys, hip roof in barrel tiles, tower room, arched porch, balcony, bougainvillea.
- **Townhouses**: 4 types in 9 wall tints, 5 shutter colours; LOD0 modelled, LOD1 light, LOD2 box with a baked facade.
  A hip villa (half of th_a), D garage house with long balcony (other half of th_a), B roof terrace (th_b), C gable with triple arcade (th_c).
- **Plants, lamps, benches**: Downtown B prototypes (`blend/downtown_v027.blend`), plus a bougainvillea bush and parasol set.
- **Night**: lit panes (day/night pane atlas), baked night facades for the far houses, lamps, lanterns.

## Budgets
Measured before (Fast, start view): 1,674,524 triangles, 194 calls, of which parked cars ~870k (car kit), old palms and
lamps ~320k, the old place model ~300k. Target: place ≤ 150k drawn at the start view, GLB ≤ 4 MB.
