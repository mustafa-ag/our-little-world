# v20 Abu Dhabi places in the Cartoon look (agent `abudhabi`)

Places: `abudhabi_hudayriyat` (Food Trucks mission), `abudhabi_city` (crafted 'ad', ADNOC HQ), `abudhabi_corniche`,
`abudhabi_saadiyat` (cartoon Louvre Abu Dhabi dome), `abudhabi_yasmall` (outdoor Yas Mall area).

## What is built
- `tools/3d/kit/style_abudhabi_kit_fn.py`: shared Blender helpers (game-coordinate G(), lathe, tube, rounded boxes via
  bmesh bevel, lumpy blobs, palm fronds with real leaflets, flat polygons with holes, ribbons, raised strips) plus the
  generic place builder: ground (land slab with quay sides, lawn or paving base, mowing stripes, roads with kerbs and
  dashes, 7 m sidewalks, footpaths only on dry land, plazas round buildings, grass, sand, pools with coping), coast (sand
  skirt and wet band running under the water on beaches, white coping and boulders elsewhere), toy buildings on the game's
  own footprints (plinth, floor bands, rounded corner pilasters, framed windows with sills, a door with a canopy, shop
  fronts with striped scalloped awnings on tall ones, cornice, parapet, AC units and water tanks; ribbon-glazed bands for
  towers, huge footprints and anything > 230 m from the spawn), beach dressing (striped umbrellas, puffy loungers, towels,
  lifeguard towers) and pontoons on posts where foot lines run over the water. Pieces are gathered per material and become
  one mesh per material (few draw calls, fast and light builds: every place builds in 1-4 s).
  Run on its own it builds a street-prop kit (palm, bench, bin, lantern lamp, planters, shrub, bollard); that kit is now
  preview-only, because people_v20.js swaps the street props globally.
- `style_abudhabi_<place>_fn.py`, one per place. Hudayriyat adds the food-truck court (patterned round plaza, festoon
  light poles with bulb strings), the cycle track, and cartoon food trucks (rounded van body, cab with windscreen, head and
  tail lights, chrome bumpers, framed serving hatch with counter and striped scalloped awning, sign board, vent, wheels with
  hubs) with a roof topper each: a giant burger (Smash Dash), a takeaway cup (Saddle), a bowl of luqaimat (Luqma Lab).
  Saadiyat adds the Louvre dome offshore at (-40, -440): shallow silver shell, three crossing families of white ribs plus
  a finer offset set, gold eight-point stars at the crossings, a rim band, underside, four piers, a medina of white cubes
  on a plinth and a glass lobby. City skips the ADNOC HQ footprint.
- `tools/3d/kit/glb_quantize.py`: shrinks a Blender GLB (KHR_mesh_quantization: int16 positions with the scale on the
  node, int8 normals, uint16 indices). About 45 % smaller; three.js reads it natively.
- `tools/3d/v20/abudhabi_v20.js`: `adfPlace(loc,url,opt)` on top of `fnPlace`. hide(): everything the game generated for
  the place except hearts, traffic, pickups, markers, parked cars (KC materials), the AO contact blobs and the street props
  (checked with `fnkOrigGeo`, so the people kit's cartoon props stay). put(): deepens the Blender colours with a power curve
  (the game lights much harder than Blender), caps whites under the bloom threshold, removes sheen, ground materials fully
  rough, depth layers via polygonOffset, a higher whiter sun and clearer sky (SKYPRE.gulf, restored in undo), the sea
  re-toned bright turquoise/blue, windows and lanterns glow at night. Hudayriyat: the court and track meshes follow
  `TK.plan` (the plan is NOT deterministic between sessions, so they are moved at runtime), and `tkTruck` is wrapped so the
  box trucks wear the Blender trucks (name sign, cook and serving zone kept; new wheels go into `u.wheels`, so they spin).
  City keeps ADNOC HQ, its lobby/canopy/lift objects and the distant skyline.
- Models: `public/3d/models/abudhabi_{hudayriyat,city,corniche,saadiyat,yasmall}_fn.glb` (2.2 / 3.0 / 3.6 / 3.2 / 3.3 MB,
  96k / 110k / 134k / 122k / 118k triangles).

## Rebuild
On his Mac, in Blender (each call light, one place per call):
`exec(open(kit/style_abudhabi_<place>_fn.py))` with `EXPORT=<kit>/abudhabi_<place>_fn.glb` (or `SHOTS='abc'` for previews in
kit/preview/). They read `kit/data/city_<file>.json` (copies of public/3d/city_*.json). Then
`python3 tools/3d/kit/glb_quantize.py in.glb public/3d/models/abudhabi_<place>_fn.glb`, then v20_patch.py.

## Tested (githack ?dbg, browser pane hidden, frames stepped by hand)
- All five places load with Look = Cartoon, no dbg errors; Bright/Realistic switch hides the model and restores sky,
  water and objects; switching back re-applies.
- Food Trucks: mission start, walk, arrive, chase (Saddle drives round with spinning cartoon wheels), gulls, boss, cross
  stages all run (stages called directly and stepped), the court and track sit on the runtime plan, trucks swapped.
- Day and night at Hudayriyat (lit windows, glowing lanterns and festoon bulbs). Collision is untouched (blds are not
  modified; buildings stand on the game footprints).

## Rough edges (honest)
- Ground is flat colour: lawns get mowing stripes only; paving has no slab pattern; the sand is plain.
- Windows are boxes stuck on the wall (frame + glass + sill), not recessed; far buildings are just glazed bands.
- Corniche/Yas Mall/city are the generic builder only (no hand-made landmark), Yas Mall's mall is a big striped block.
- Some game shrubs and a lamp stand inside the food-truck court (they were there before too).
- The Louvre dome is hazy from the beach (the game's aerial fog); it is a cartoon reading of the pattern, not the real
  layered stars. Trucks keep the game's boxy cook.
- GLBs are 2-3.6 MB each after quantizing (Draco would halve that again if the loader gets a DRACOLoader).
- Suggestion for the lead: KHR_mesh_quantization relies on GLTFLoader's built-in support (r0.170 has it).

## Packs used
None (all geometry is procedural in the scripts).
