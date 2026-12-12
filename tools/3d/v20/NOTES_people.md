# v20 people: NPCs, cars, street props and mission characters in the Cartoon look

Agent `people`, branch `claude/v20-people`. Everything here applies only while Menu → Look = Cartoon (`FN.on`);
Bright and Realistic are unchanged (switching back restores the original geometry and materials).

## What was built
- `public/3d/models/kit_people_fn.glb` (2.2 MB, `tools/3d/kit/style_people_fn.py`): a cartoon people kit on Juju's
  skeleton with the same part names and colour slots as `kit_people.glb`: big round heads (glossy eyes with catch-lights,
  brows, lash flicks, a smile, rosy cheeks, button nose, ears), chunky arms, mitten hands with four fingers and a thumb,
  sneakers with separate white soles, tops with crew collars and cuff rolls, trousers with turn-ups, flared skirts with
  soft folds, kandura with a collar band, abaya with wide sleeves, wrapped hijab (shayla), ghutra + agal, short beard,
  coats with lapels, a blazer, a bobble hat, a fat scarf, round glasses, a shoulder wrap, a satchel. 2 LODs per part.
- `public/3d/models/kit_cars_fn.glb` (1.9 MB, `style_cars_fn.py`): bubbly toy cars (sedan, suv, hatch, coupe) with
  round headlight "eyes" in chrome rims (glow at night as before, kind 0), a smiling grille, rounded red tail lamps
  (kind 1), plates (kind 3/4, UK yellow rear still works), chunky bumpers, wheel-well liners, rounded windows; fat tyres
  with tread blocks and domed hubcaps with bolts. Same object names, wheel positions and radii as kit_cars.glb, so the
  car code (parked instancing, traffic pool, Juju's car, 3 LODs, night lights, wheel spin) is untouched.
  Car paint: the shared paint material gets a candy palette in this look (taxis keep their colours); Juju's own car
  keeps its white.
- `public/3d/models/kit_props_fn.glb` (1.3 MB, `style_props_fn.py`): palms with real fronds (a curved rachis with
  leaflet pairs, a boot of stubs, coconuts, a ringed trunk; far LODs are serrated blades), puffy broadleaf trees with a
  branching trunk and root flare, bushes (green and flowering), hedges, a modern lamp (glowing ball under a hat) and a
  Victorian lantern (glowing glass, gold finial), benches with curly iron sides, bins with a yellow band, bollards,
  a turned terracotta pot plant, a cafe table with two chairs. 2-3 LODs each.
- `tools/3d/v20/people_v20.js`: the swap. Kit sources (`KIT.g`, `KIT.obj`, `KC.T`, the lamp and street-furniture
  caches) are switched to the cartoon ones, then every mesh in the scene whose geometry is one of the originals is pointed
  at its cartoon twin (`userData.fn0` remembers the original) and back on `fnSet(false)`. After each `buildCity` /
  `buildHome` the same pass runs on the new place, so palms, trees, bushes, plants and tables built from the shared
  originals are converted too. Instanced meshes and LOD sets stay exactly as built.
  NPCs: `pplMake` is wrapped (cartoon bake per look, cached per key); existing NPCs swap their skinned geometry in
  place. `fnkLook()` brightens clothes and adds scarves / hats / bright sneakers in cold places; family looks are in
  `FN_FAM` (Mama: blonde bun, round glasses, dark blue, blue wrap; Baba: clean-shaven, black hair, green top; Fadwa:
  hijab; Shan, Nor). Moomoo's NPC key is skipped; Juju (her.glb) and the Avaturn Moomoo are not touched.
  Mission characters (Bean Gang, Full Fat, Abu Shawk, Sheikh Seagull, Mr Whiskers, bees and gulls: `CB.boss`, `CB.beans`)
  get soft standard shading instead of toon bands and lose their ink shells while FN is on (shapes unchanged).

## Rebuild
Blender (shared session; each phase is light, ~5-20 s):
```
exec(open(KIT+'style_people_fn.py').read(), {'PHASE':'f'})   # women's bodies
exec(..., {'PHASE':'m'})                                     # men's bodies
exec(..., {'PHASE':'x'})                                     # hair, covers, extras
exec(..., {'PHASE':'w','EXPORT':KIT+'kit_people_fn.glb','LINEUP':KIT+'preview/people/lineup.png'})
exec(open(KIT+'style_cars_fn.py').read(), {'EXPORT':KIT+'kit_cars_fn.glb','SHOT':...,'ROT':.35})
exec(open(KIT+'style_props_fn.py').read(), {'EXPORT':KIT+'kit_props_fn.glb','SHOT':...})
```
(scenes `style_people`, `style_cars`, `style_props`; they import `kitlib.py` from the kit folder.) Then copy the three
GLBs to `public/3d/models/` and run `v20_patch.py`.

## For the lead (shared files)
- Nothing in fn_core / house / v20_patch needs to change: the URLs default to `models/kit_*_fn.glb`
  (an artifact build can set `AS.fnp`, `AS.fnc`, `AS.fnr` to blob URLs).
- Places whose `hide(o)` tests `o.geometry===MATS.palm.trunk` (or tree / shrub / KIT geometries) should test
  `fnkOrigGeo(o)` instead: the 2.5 s re-hide pass would otherwise see the cartoon geometry. (The first pass runs before my
  swap, so it already works in the common case.)
- Shan and Nor have no NPC entry in gamedata.json; `PPL_LOOKS.shan/.nor` and their cartoon looks are ready for whoever
  places them (`personV16({id:'shan',name:'Shan'})`).

## Tested (githack ?dbg, built-in browser, hidden pane, frames stepped by hand)
- Silicon Oasis day and night: peds, family looks, parked and moving cars, Juju's car (wheels, headlights at night),
  palms, lamps (glow at night), pot plants. Downtown: peds (kandura, abaya). Old Town: coats, scarves, hats.
- Look switching Cartoon → Bright → Cartoon: 85 meshes swap both ways, 0 left behind, NPC geometry swaps both ways.
- Full Fat and the Bean Gang spawned with the Cartoon look: soft shading, no ink. #dbg stayed empty throughout.

## Rough edges (honest)
- Mama's shoulder wrap reads more like a short cape with a knot than a soft shawl.
- The neck is still a little long for the big heads in close-ups; faces are small at normal camera distance.
- Car windows are projected patches (slightly flat at the windscreen corners); no door seams or mirrors (mirrors melted
  into blobs under the voxel smoothing, so they were dropped).
- Mission characters only get the material treatment, not new proper-shape models (Mr Whiskers, Abu Shawk etc. are still
  built from spheres/cones in code).
- NPC LOD0 is ~5-6k triangles (the old kit was ~3k); fine for the 6-14 walkers per place, worth watching on her phone.
- Kenney car-kit was tried as a base (render in kit/preview/people/kenney_cars.png) but its blocky bodies did not fit the
  soft style, so the cars are procedural. No new packs were downloaded.
