# v20 neighbourhoods: Silicon Oasis, Damac Lagoons, Yas Acres, Noya Plaza in the Cartoon look

Hook: `tools/3d/v20/neighbourhoods_v20.js` (one `fnPlace` per place). Models: `public/3d/models/<place>_fn.glb`
(Draco-compressed, see below). Blender scripts: `tools/3d/kit/style_<place>_fn.py`, sharing `style_nb_lib.py`
(game-coordinate mesh buckets, lathe/tube/leaf/blob/rounded box/polygon offset+fillet, export) and `style_nb_build.py`
(the building kit: villa(), block(), window/door/balcony/awning/hip-roof pieces, flowers, bushes, palms).

## What each place gets
- **dubai_oasis (Silicon Oasis, the start)**: every OSM building rebuilt on its own footprint (118 two-storey villas with
  hip terracotta or flat Arabic roofs, framed windows with sills and shutters, doors with surrounds/steps, balconies,
  AC units, pots; 32 apartment blocks/towers with rounded corners, floor bands, framed windows or window strips,
  stacked balconies, street-side shopfronts with striped scalloped awnings, parapets and rooftop kit, crowns on the tall
  ones). Moomoo's SO2 tower redone (peach walls, white rounded slabs, framed windows with curtains, coral/yellow balcony
  rails with flower boxes, teal corner fins, lit SO2 letters on the canopy and the crown, rooftop palms). The raised
  forecourt matches groundAt (.45 platform, ramp to 0 by D/2+8.65), planters on the game's planter solids, canopy
  columns on the column solids. Saddle café: board-and-batten pavilion, striped scalloped awning, lit sign, deck,
  parasol tables, pots, string lights. Bus shelter. 211k tris, 0.95 MB.
- **dubai_damac (Damac Lagoons)**: the GLB holds SHAPES, not a layout. The hook reads the game's own instance matrices
  (from the v17 LOD sets, so the full list) for DAM_SET th_a/th_b/th_c, umbrella and bush, and draws the cartoon shapes
  there (near detailed version within 80 m of the camera, light version beyond; re-split when the camera moves 6 m).
  Townhouses: Mediterranean, hip / gable roofs with tile courses and ridge caps, arched doors with stone surrounds and
  lanterns, shutters, wrought-iron balconies with flowers, flower boxes, climbing bougainvillea, an arched loggia, a roof
  terrace with pergola. Walls are tinted per house (instance colour). Mama's house (`nbmama`, placed at DMC.mama):
  blue shutters and arched door, "Mama's" tile, tower room, garden with lawn, stepping stones, the garden walls and
  gate pillars exactly on the game's solids, bougainvillea spilling over the wall, lemon tree, bench, pots.
  The lagoon water and its sand ring are the game's own (kept).
- **abudhabi_yas (Yas Acres)**: modern villa shape instanced at the game's 182 villas (scale .92 kept from the matrices),
  white tinted walls, big framed glazing, timber door and slat screen, glass balustrade, carport roof (no posts),
  front lawn/path/garden wall with timber gate, back terrace with pool and loungers, rooftop pergola; Baba's villa
  (`nbbaba`, at YSC.villa) with his plaque, olive tree, garden table and chairs, carport posts on the game's solids.
  The 43 other buildings are baked (`nbbaked`). Golf greens, flags and the car are the game's.
- **abudhabi_noya (Noya Plaza)**: all 252 buildings baked with the same kit (flat roofs on the L-shaped houses).
  221k tris, 0.92 MB.

## Hiding
Every cityGroup child is tagged with the build step that made it (`userData.nbT`: the wrapped builder function, or
`after_X` for buildCity's own code right after X). hide() picks by tag (generic facades `after_oldPost`, roof kit
`roofDetail`, the crafted set `placeSO2` / DAM_SET and BABA_SET instanced meshes / `baba_villa` / `mama_house`).
Palms, lamps, trees, benches, cars and people are NOT hidden: the shared cartoon kit (people_v20.js) swaps them
globally. Geometry tests go through `fnkOrigGeo`.

## Draco
The four GLBs are Draco-compressed (about 10x smaller). The hook gives the shared GLTFLoader a DRACOLoader (dynamic
import of three/addons/loaders/DRACOLoader.js, decoder from jsdelivr three@0.170.0) and holds every gl.load until that
import settles (it resolves in a moment; on failure loads go ahead). For the Claude artifact build the decoder path must
stay reachable (same CDN as three itself).

## Night
Materials by name: `nb_glassW` windows glow warm at night (emissive + warm tint), `nb_lamp`, `nb_sign`, `nb_lobby`,
`nb_cafeWarm` brighter; setNight is wrapped (nbNight).

## Rebuild
1. Layout dumps (only needed if the city json or the crafted layout code changes): in the game with ?dbg, eval
   `tools/3d/kit/nb_tools/dump.js` through `__ev`, travel to the place, `__nbDump()` -> save as
   `kit/nb_dump/<loc>.json` (strip the `pad` key). The dumps used are in `tools/3d/kit/nb_dump/`.
2. In Blender (copy the kit files to ~/Pictures/InkDefenders3D/our-little-world-3d/kit/):
   `exec(open(kit+'style_dubai_oasis_fn.py').read(), {'EXPORT': kit+'dubai_oasis_fn.glb'})` (same for the others);
   without EXPORT it renders previews into kit/preview (SHOTS='ab').
3. `python3 tools/3d/v20/v20_patch.py <v19 html> public/3d/index.html`.

## Tested (githack ?dbg, built-in browser pane, frames stepped by hand, screenshots via canvas capture)
- Each place loads its model, hides the old buildings (SO2 35, Damac 29, Yas 16, Noya 14 objects), #dbg empty.
- Look Cartoon -> Realistic -> Cartoon: hidden objects come back, model removed and re-applied.
- blds unchanged (SO2 765 before and after); groundAt on the SO2 forecourt still .45.
- Flowers for Mama: started from Damac, gate cutscene with Mama at the cartoon gate, then bees / sprinklers / boss /
  wind stages each started and stepped with no errors. Heist stage 6 (Mama's garden) starts at Damac with no errors.
- Night at Silicon Oasis (lit windows, lobby, lamps).

## Rough edges (honest)
- The game's own ground (paving texture, dark navy asphalt) is not replaced; under the Cartoon grade it still reads
  semi-realistic next to the cartoon buildings. A cartoon ground (roads with kerbs, verges) would lift these places a lot.
- Window counts on far villas / Noya houses are reduced for the triangle budget; up close they are fine.
- Bush and climber lumps are low-poly icospheres on townhouses (round ones on Mama's house and the SO2 planters).
- Yas villas are one design (tinted); Damac has three townhouse types.
- SO2 and Noya are ~210-220k triangles (over the 150k aim); Damac/Yas depend on the LOD split (~100-150k near the player).
- Sky / bloom / exposure are the shared Cartoon look; in bright sun the walls bleach a bit.
