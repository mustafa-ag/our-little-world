# v20 europe: Westminster, West End, Amman, Frankfurt, Oadby in the Cartoon look

Agent `europe`, branch `claude/v20-europe`. With Menu → Look = Cartoon each place swaps in its own Blender-built model;
Bright and Realistic are unchanged (everything is hidden, never removed, and comes back on undo).

## What is in each place
- **Westminster** (`london_westminster`, `models/westminster_fn.glb`): Big Ben (shaft with ribs and lancets, gold-framed
  dials with hands and markers that glow at night, gabled clock stage, belfry arcade, slate spire with gold ribs,
  lucarnes, lantern and cross), the Palace (every gothic footprint: buttresses, pinnacles with gold tips, lancet windows,
  merlons, steep slate roofs with rows of ridged roofs and gold cresting, the octagonal Central Tower), the Victoria Tower
  with corner turrets, royal arch and a waving Union flag, the London Eye (double rim, bracing, cables, 32 glass pods,
  A-frame legs), Westminster Bridge's green balustrades and three-globe lamps (same positions as the game's), two K6
  phone boxes, and all other buildings as London buildings (below). Glossy teal Thames (water colours while here).
- **West End · Soho** (`london_westend`, `models/westend_fn.glb`): 1216 buildings as London buildings with painted
  shopfronts (pilasters, fascia signs with letter blocks, glass, striped awnings) on every street side, theatre fronts on
  the 8 theatres (marquee canopy with bulbs, red sign band, poster cases, tall blade sign with bulbs), bunting across the
  narrow streets (only where houses close in on both sides), the mock-Tudor Soho Square hut. The game's phone boxes get
  a cartoon K6 copied onto them (`K_phone_*`).
- **Amman · the Citadel** (`amman`, `models/amman_fn.glb`): Temple of Hercules (stepped podium, three fluted columns with
  acanthus capitals, architrave, fallen drums, the giant stone hand), Umayyad Palace (cross plan, arched portals,
  niches, dome on a drum), Byzantine church ruins (walls, apse, broken columns), the Roman Theatre and the Odeon built on
  exactly the game's walkable tier profile (ammanTh) with aisles, walkway parapets, stage and columns, the great
  flagpole with a waving Jordanian flag (stripes, chevron, 7-point star), and the 618 buildings as limestone houses
  (parapets, water tanks, satellite dishes, solar heaters, arched windows with shutters/grilles, arched doors) on their
  slope heights. The hill terrain, terraces and far jabals stay the game's (their photo plaster texture is switched off
  while Cartoon is on).
- **Frankfurt · Römerberg** (`germany`, `models/germany_fn.glb`): half-timbered house kit (sandstone ground floor and
  arched door, two jettied plaster floors with oak posts, rails and braces, windows with geranium boxes, framed gable,
  steep slate roof, dormers, chimney), stepped-gable Römer kit (5-step gables with finials, arched windows, balcony),
  market-stall kit (snowy roof, garland, bulbs, gingerbread hearts and mugs) — all copied onto the game's own houses /
  stalls with the game's own colour per house; the Justitia fountain (gilded figure with scales and sword, spouts), a
  big fir tree with baubles, lights and a star, the red-sandstone Kaiserdom tower (octagon, gables, spire-cupola), and
  665 town houses in pastel plaster / red sandstone with tiled roofs and shopfronts.
- **Oadby** (`leicester`, `models/leicester_fn.glb`): 1930s semi kit (brick ground floor, pebble-dash upper storey,
  two-storey bays with their own hipped roofs, porch hoods, coloured doors, landing windows, shared chimney with pots,
  low brick garden walls with copings, gate piers and privet), detached and terrace kits, St Peter's spire (clock,
  louvres, broach spire), all copied onto the game's houses with the game's brick / render / door colours; Chloe's house
  is a semi in her colours. The 102 OSM buildings are red-brick English buildings with shopfronts.

London-style buildings (`style_europe_uk.py`): walls exactly on the collision footprint, rusticated or plinth ground
floor, string course, rounded cornice, corner quoins, hipped slate roofs with chimneys and dormers (rectangular plans) or
mansards with dormers and a plant room, white sash windows (35% lit at night), stone lintels, coloured front doors with
fanlights. Party walls (edges whose outside is inside another building) get no windows or mouldings.

## Files
- `tools/3d/v20/europe_v20.js` — the five `fnPlace` hooks, plus: tags what `oldPost/roofDetail/ukRoofs/placeLondon/
  placeAmman/placeFra/placeOadby/placesV16` add (so hide() picks exactly those), wraps `ammanCl/ammanTheatre/fraInst/
  fraClone/oadInst` to remember the runtime house lists, kit copying (`euKitCopy`, `euFraKits`, `euOadKits`), night glow
  (`euNight` via a `setNight` wrapper), detail tiles hidden beyond 170 m (`euTilesTick` via `lookTick`), cartoon water
  colours (`euWater`, re-applied after `waterApply`) and cartoon grass-tuft texture (`euTufts`), all undone in undo().
- `tools/3d/kit/style_europe_lib.py` (shared helpers: G, lathe, tube, rbox, frame2d, leaf, blobs, polygon offset/inset,
  bands, roofs, instancing via geometry nodes for renders, export), `style_europe_uk.py` (London/UK building kit),
  `style_westminster_fn.py`, `style_westend_fn.py`, `style_amman_fn.py`, `style_germany_fn.py`, `style_leicester_fn.py`,
  `europe_data.py` (repeats each prepareXxx on the city json → `kit/europe_<place>.json`; Amman's slope heights and
  landmark spots were read from the running game and are in `AMMAN_RT`), `glb_instance.py` (post-process).
- `public/3d/models/{westminster,westend,amman,germany,leicester}_fn.glb`.

## How to rebuild a place
1. `python3 tools/3d/kit/europe_data.py <westminster|westend|amman|germany|leicester> kit/europe_<place>.json`
2. Copy the lib, uk kit, place script and json to the Mac's kit folder; in Blender run `kit/europe_run.py` with
   `PLACE='<place>', EXPORT=1` (writes `kit/<place>_fn.glb` + `.inst.json`), or `SHOTS='ab', RES=50, PV_C=(x,z,r)` for
   preview renders (only instances within r of (x,z) are made, to keep the shared Blender light). Each build is 1–9 s.
3. `python3 tools/3d/kit/glb_instance.py <place>_fn.glb <place>_fn.glb.inst.json public/3d/models/<place>_fn.glb`:
   turns the `P_*` prototype nodes into EXT_mesh_gpu_instancing nodes (split into 200 m tiles for the heavy ones, rotation
   as normalised shorts). Exports are Draco-compressed by Blender; for a non-Draco export it also quantizes the static
   meshes (KHR_mesh_quantization). Three r170's GLTFLoader reads all of these.
4. `python3 tools/3d/v20/v20_patch.py <base v19> public/3d/index.html`.

## Tested (browser pane, githack ?dbg, hidden pane)
- On the merged build (claude/3d-world + europe, Draco models) all five load with #dbg empty; hide lists checked (what is hidden in each place, e.g. Frankfurt 47 objects: houses,
  stalls, Dom, fountain, tree, roofs, cornices); footprints/building counts match the game (Westminster 227, Frankfurt
  665 + 68 market houses, Amman 618 with all 26 slope heights, Oadby 102 + 505 street houses).
- Look Cartoon → Realistic → Cartoon in Oadby: all 101 hidden objects come back and hide again, no errors.
- Night: Westminster (lit windows, glowing dials, lamp globes, floodlit palace), Oadby. Day views of all five.
- Missions: none of the v18/v19 missions use these places; the old quests here (q_westminster photo at Big Ben, Fadwa in
  Soho, Nour's flat in Frankfurt, Chloe in Oadby) use NPCs, POIs and spots that are untouched (people are never hidden,
  Nour's wreath / Chloe's tea set / the Soho railings and benches stay).

## Rough edges (honest)
- File sizes (Draco meshes + instance lists): Westminster 1.9 MB, West End 3.4 MB (1216 buildings, ~88k instanced
  parts), Frankfurt 2.3 MB, Amman 1.0 MB, Oadby 0.5 MB. Most of it is now the instance lists (20 bytes a part); merging each
  window's frame and glass into one prototype would roughly halve those. The models need the Draco decoder that
  neighbourhoods_v20.js gives the shared loader (export with DRACO=False in europe_run.py to get the quantized,
  decoder-free version instead).
- Drawn triangles: the instanced detail adds roughly as much again as the rest of the scene in Westminster (measured one
  frame: 1.43 M without the model, 2.85 M with it, all passes); far tiles are hidden (170 m) and small parts cast no
  shadows. Not measured on a phone.
- The cartoon house kits (Frankfurt, Oadby) are one design per type, so streets repeat; Oadby bays/porches stick out up to
  0.9 m past the game's collision box (you can brush into them). Römer gables all identical.
- Theatre blade signs / marquee letters are abstract blocks, not words. Gothic window tracery is simple.
- The Eye doesn't turn (the old one did, very slowly). Bunting cords use a few fixed widths.
- Westminster/West End "ghost windows": far stone walls fade into the haze faster than the dark glass.
- Grass tufts: `euTufts` swaps the shared tuft texture for fat bright blades only while one of these places is in; the
  lead may want that for every place (a global look decision).

## Packs used
None: everything is built from code in Blender (no Kenney/Quaternius models).

## Shared-file notes for the lead
- No shared files edited. `europe_v20.js` wraps `setNight`, `lookTick`, `waterApply` and several place functions by
  reassignment (chained, like the other v20 files).
