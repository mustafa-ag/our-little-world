# v20 Cartoon look: Downtown Dubai (agent `downtown`)

## What it is
With Menu → Look = Cartoon, `dubai_downtown` swaps the OSM-extruded city, the shader Burj, the crafted `dt` set (entrance,
kiosk, rails, benches) and the generic ground/lamps for a Blender-built town:
- **Burj Khalifa**: the stepped Y plan of the game's `buildBurj` (3 wings round a hexagonal core, set back in a spiral,
  27 tiers of 21.5 m, drums, the spire to 828 m, the red beacon), chunky silver ledges, silver pilasters, a few planted
  round pools at its foot. Night: LED rings on every third ledge and the drums/spire, warm lit window blocks.
- **The Dubai Mall**: storefronts (lit at night), cream walls, a glass band, pilasters with capitals, a gold LED cornice,
  skylight domes and roof gardens. **Waterfront entrance** at `DTC.ent`: two stone pylons with arched lit panels, gold
  bands, the lintel with "THE DUBAI MALL" in gold letters, a mullioned glass wall, three revolving doors, the glass canopy
  with its light strip, the marble forecourt with gold inlay.
- **Souk Al Bahar**: sand walls, arched windows with frames and sills, a lit arched arcade of shops facing the lake with
  turned columns and hanging lanterns, stepped crenellations, wind towers (barjeel) and domes on the roof.
- **The Address Downtown**: its podium plus the slim stadium-plan tower with cream fins and the tapering stepped crown
  and spire. Other towers: glass in three colours with white slab bands, corner fins and three crown styles (stepped glass
  with mast, framed top, open post crown), aviation lights. Mid-rises: shopfronts with curved striped awnings, framed
  windows with sills near the lake, ribbon windows further out, parapets, AC units and water tanks on the roofs.
  Old Town / the Palace: Arabic style (arched windows, wooden doors with lanterns, crenellations, wind towers, a dome).
- **Ground**: paving with quay walls, roads with lane dashes and kerbs, raised lawns, pools with white rims, a promenade
  along the lake (cream coping band + terracotta band), a tile grid round the arrival plaza and along the lake, round
  flower beds on the plaza, two abra boats on the lake's west arm.
- **Lakeside Coffee** kiosk at `DTC.kiosk` (striped awning, giant cup with steam, menu board, stools, three café tables with
  parasols at the game's table spots).
- Instanced prototypes (`proto_*` in the GLB): glass **rails** and **benches** at the dt set's own spots (copied from its
  hidden InstancedMeshes, also when the set arrives late), navy **lamps** and **bushes** at the spots stored in the
  `dtfn_inst` node's extras. Palms, cars, NPCs and street props are the shared cartoon ones from `people_v20.js`
  (my hide() keeps anything `FNK` swaps: `userData.fn0` or `FNK.byFrom`).
- Night (`night`): window/shop/LED/lamp/lantern/sign materials get their emissive in `dtfnTick` (table `DTFN_GLOW`),
  soft underwater lights round the fountain jets (brighter during a show), warm shimmering reflection streaks on the water
  off the promenade. Day: the global water gets a brighter cartoon teal while the model is in (restored in undo).

## Files
- `tools/3d/kit/style_downtown_fn.py` – the Blender build (scene `style_downtown`, never touches other scenes).
- `tools/3d/v20/downtown_v20.js` – the hook (`fnPlace('dubai_downtown', …)`), instancing, night, water.
- `public/3d/models/downtown_fn.glb` – ~1.0 MB (Draco), ~200k triangles (plus instanced rails/benches/lamps/bushes),
  one mesh per material (~62 draw calls), Draco-compressed (the shared loader gets its decoder from neighbourhoods_v20.js; DRACO=False exports with KHR_mesh_quantization instead).
- Input data on the Mac: `kit/dt_fn_data.json` (also in /mnt/user-data/outputs/v20/downtown/).

## How to rebuild
1. Data (only if the city or collision changes): in the game with `?dbg`, Look = Bright, travel to Downtown, then dump
   `blds` (outer rings + heights: big footprints `L`, palm posts `P`, small solids `M`), `DTF.c`, `DTF.J`, `DTC.shore`,
   `DTC.ent`, `DTC.kiosk`, `CITY.spawn`, `DTC.burj`, `CITY.pois`, and merge with `land/roads/grass/pools/roadLines/
   footLines/half` of `public/3d/city_downtown.json` into `kit/dt_fn_data.json` (keys as used at the top of the script).
2. In Blender (each call is light, ~3-9 s):
   `g={'EXPORT': '<kit>/downtown_fn.glb'}; exec(compile(open(p).read(),p,'exec'),g)`; previews: `SHOTS='abcdef'`,
   `NIGHT=1`, `RES=(1280,720)`, `SAMPLES=16` → `kit/preview/downtown_fn_<day|night>_<shot>.png`.
   `STOP='<stage>'` stops after a stage (ground, buildings, burj, mall, souk, kiosk, green, protos) for quick counts.
3. Copy the GLB to `public/3d/models/downtown_fn.glb`, rebuild index.html with v20_patch.py.

## Gameplay kept
- Every footprint and height is the game's own collision (`blds`): near buildings simplified by ≤0.6 m, the mall ≤0.5 m,
  far ones ≤1.6 m. groundAt is 0 everywhere (paving top at 0, tiles/roads/lawns only a few cm up).
- Nothing tall near the rocket ride's ring round `DTF.c` (decor there is under 5 m); the lake stays where `DTF` expects
  it; the fountain jets, `DTF.col/pts`, traffic, hearts, parked cars, people, lights and mission things are never hidden.

## Tested (githack ?dbg, pane hidden, frames stepped by hand)
- Loads with no dbg errors; Look Cartoon ↔ Bright switches cleanly (hidden objects come back, water colour restored).
- Day and night views; `setNight(true)` lights windows, Burj LEDs, mall cornice, souk arcade, lamps; fountain show glows.
- Rocket ride: `MS.spot=annivSpot(); rkStart(()=>{})` then `rkTick` stepped 160 frames: the loop (R=44, alt 17) flies over
  the lake past Souk Al Bahar with nothing in the way; heart gates fine. Fireworks over `DTF.c` (fwLaunch) clear the town.
- Coffee Run: `startBeans()` spawns the Bean Gang on the plaza by the new kiosk, no errors.

## Rough edges (honest)
- ~200k tris: above the 150k aim (the file is 1.0 MB with Draco) (lots of window frames, ledges, the Burj). Cutting further means losing
  detail; the far buildings already use cheaper windows.
- Palms on some roofs are the game's own roof palms (now cartoon ones from people_v20) and stand on bare roofs.
- Far mid-rise towers use ribbon windows rather than framed ones; the Burj's lit window blocks are big and square.
- The mall roof is mostly flat cream with domes and gardens (seen from the rocket ride).
- Blender previews' sky is a plain gradient; the in-game sky is the game's own.

## Sheikh Zayed Road (dubai_szr)
- `tools/3d/kit/style_szr_fn.py` (scene `style_szr`, data `kit/szr_fn_data.json`, same helpers copied from the Downtown
  script) → `public/3d/models/szr_fn.glb` (~0.56 MB (Draco), ~102k tris). Hooked by the same code in `downtown_v20.js`
  (`fnPlace('dubai_szr', …)`); the shared cartoon road lamps are used there (mine are skipped).
- Mall of the Emirates on its collision footprint: lit storefronts, cream walls, a glass band, pilasters, a gold LED
  cornice, the arched glass entrance facing the arrival point with "MALL OF THE EMIRATES" in gold, revolving doors, a glass
  canopy, skylight domes; **Ski Dubai** as a long white/silver striped half-round tube rising from the roof (28 → 80 m)
  with its lit top window and name. The Metro Red Line viaduct runs down the median of Sheikh Zayed Road on Y piers
  (box girder, deck, parapets with a red stripe, rails) with a three-car toy train; the game's station footprint gets a
  ribbed gold shell roof over lit glass walls. Kempinski and the Al Barsha towers use the tower styles; mid-rises with
  awnings; roads with dashes (two lanes on the wide ones), kerbs and zebra crossings; lawns with bushes and flowers.
- Tested: loads with no dbg errors; day and night views (lit windows, mall cornice, station); spawn view by the mall.
- Rough edges: the viaduct piers have no collision (they stand in the road median, where nobody walks); Ski Dubai's
  position is found automatically inside the roof (a long run along Sheikh Zayed Road's direction), not surveyed.

## Dubai Marina (dubai_marina)
- `tools/3d/kit/style_marina_fn.py` (scene `style_marina`, data `kit/marina_fn_data.json`; generated from the Downtown
  helpers by a small assembler, then the stone-clad tower variant was added by hand) → `public/3d/models/marina_fn.glb`
  (Draco, ~0.95 MB, ~174k tris). Hooked in `downtown_v20.js` (`fnPlace('dubai_marina', …)`).
- The Marina and JBR towers: glass in three colours with white slab bands, corner fins and three crown styles, plus
  stone-clad towers (warm stone spandrels with glass ribbons); far towers use 14.4 m bands and no fins. JBR's podiums
  with shopfronts and striped awnings; Dubai Marina Mall with its sign and arched glass front.
- The Marina Walk along every quay: cream coping and terracotta bands, glass rails (instanced, 1306), navy lamps (163),
  benches (152); 38 motor yachts (lofted hulls with boot stripe, teak deck, two-level cabin, flybridge, rails) and 31 open
  boats moored side-on along the quays near the arrival point; warm night reflections on the water off the quays.
- The JBR beach: about 70 parasols with pairs of sun loungers on the sand. No Cayan tower in the data, so none added.
- Tested: loads (after the game had finished its own loading) with the rails, lamps, benches, yachts and boats instanced.


## Shared-file requests for the lead
- None required. (Optional: `AS.dtfn` in v20_patch.py if the artifact build needs a blob URL; the hook uses the literal
  `models/downtown_fn.glb` / `models/szr_fn.glb`.)
