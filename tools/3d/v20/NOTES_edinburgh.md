# v20 Edinburgh (agent `edinburgh`): Old Town and Fadwa's flat in the Cartoon look

## Done
- **Old Town** (`edinburgh_oldtown`): `tools/3d/kit/style_edioldtown_fn.py` -> `public/3d/models/edioldtown_fn.glb`
  (5.5 MB, ~375k triangles, 60 materials = ~60 draw calls + 3 instanced protos). Hooked in `tools/3d/v20/edinburgh_v20.js`
  with `fnPlace('edinburgh_oldtown', …)`.
  - All 653 buildings on their exact game footprints and heights (data: `tools/3d/kit/style_edioldtown_data.json`, the city
    json after `prepareEdi`, plus the one extra castle block the game adds). Zones: Old Town (Royal Mile, Grassmarket) with
    harled pastels and sandstone, crow-stepped gables, slate/pantile roofs, chimney stacks with pots, flower boxes, painted
    shopfronts and doors, wall lanterns; New Town (Princes St) Georgian honey sandstone with parapets and slate mansards and
    dormers; castle blocks in grey stone with battlements. Windows: sash windows with frames, bars and sills near the places
    she goes, simpler further away, plain glass far away. Party walls get no windows (shared edges detected).
  - Castle rock = `ediGround` exactly (same function), one smooth mesh coloured per vertex (lawn melting into crags),
    boulders, 45 trees on its slopes (instanced, no collision: nobody walks there), the bushes where the game had them.
  - Castle: curtain walls with battlements on the plateau edge, round towers with conical slate caps, a gatehouse with
    two drum towers, an arch and a portcullis, a saltire over the palace; esplanade parapets and lamps.
  - Ross Fountain rebuilt at the game's sizes (turned teal ironwork, scalloped bowls, gilded figures and scrolls, glossy
    water, flower beds); the game's animated water veils stay (only its solid parts are hidden in put()).
  - The Hub (Tolbooth spire), lawns, gravel garden paths, setts on roads and Old Town footways, kerbs.
  - Street trees, street lamps and parked cars are NOT in the GLB: they stay the game's (people_v20.js swaps them).
  - Night: lit windows (material `eo_glassL`) and lamp glass glow, 4 warm point lights follow her (nearest lamps and lanterns
    plus the fountain) and a hemisphere fill; by day the hemisphere fill (0.75) lifts the shade of the closes. All lights
    are created once in put() (no shader recompiles on day/night) and removed in undo().
- **Fadwa's flat** (`fadwa_flat_in`): `tools/3d/kit/style_fadwaflat_fn.py` (Blender, helpers copied from the Mama's-house
  script) -> `public/3d/models/fadwaflat_fn.glb` (1.5 MB, 74k tris). Hall: green panelled door with fanlight, coir mat,
  coats on hooks, shoe rack, column radiator, sconces, six little paintings (castle, heart, Tiger, sea, saltire, flower),
  oak boards, tartan runner in three pieces (the creaky boards at z 4-6.4 and 17.6-19 stay bare so the mission's marks
  show). Room: sleigh bed with Fadwa asleep in a pink hijab, bedside lamp, wardrobe with hat boxes, dresser with round
  mirror, cast-iron fireplace with fire, bookshelf with the three jars, cat bed with wool, sash window with shutters and
  fairy lights looking at the castle at night, plants, rug, a foam puzzle mat round the mission's six squares.
  The mission's own things stay (squares, safe, napping Mr Whiskers, Zzz, wires, creaks, hoover); walls only face inwards.

## Rebuild
- Old Town without Blender: `python3 tools/3d/kit/style_edioldtown_fn.py public/3d/models/edioldtown_fn.glb`
  (plain-Python geometry + its own GLB writer: flat parts without normals, byte normals, 16-bit indices, positions on a
  1.4 cm int16 grid via KHR_mesh_quantization; also writes `style_edioldtown_extra.json` with the wall lanterns, slope trees,
  esplanade lamps). Then regenerate the arrays at the top of edinburgh_v20.js from data + extra json (EO_LAMPS, EO_BUSHES,
  EO_TREES2, EO_LANT, EO_LAMPS2). `python3 style_edioldtown_fn.py out.glb x,z,R` writes a cropped preview GLB.
  Inside Blender the same script builds scene `style_edioldtown` (heavy: ~375k tris; prefer crops for renders).
- Flat: in Blender, exec style_fadwaflat_fn.py with EXPORT=<glb>; without EXPORT it renders previews (SHOTS='abcd').

## Tested (browser pane, githack ?dbg, frames stepped by hand while hidden)
- Old Town loads with Look = Cartoon, dbg empty; Look Cartoon <-> Bright switches both ways (hidden objects come back).
- groundAt / inBuilding unchanged (game functions untouched). Day and night views.
- Heist stage 1 (Old Town at night): torch cones, bins, the goal ring all show and run.
- Sir Haar (anniversary stage 3): arena in the open gardens, boss enters and talks, no errors.
- Flat: loads, heist stage 2 (wires, creaks, hoover) and stage 5 (escape) run; switching to it with Cartoon on.

## Rough edges (honest)
- The Old Town GLB is 5.5 MB / ~375k tris: above the ~3 MB / 150k aim (it is a 760 m city with 653 buildings).
  Far windows are already plain quads; next cuts would be fewer far windows or splitting near/far.
- Streets are often in deep shade under this game's low sun; ground colours were lightened, still greyish in closes.
- The castle rock is smooth, not craggy; the castle courtyard is busy blocks (the game's filler buildings).
- No benches, railings, Scott Monument or National Gallery columns yet. Window boxes only near the Royal Mile.
- Blender renders of the Old Town are of crops (light calls), lit simply; the in-game shots are the better reference.
- Dean Village and Heriot-Watt were not started.

## Shared-file notes for the lead
- None required. edinburgh_v20.js keeps the shared street kit (trees, lamps, cars) by testing `userData.fn0`, `fnkOrigGeo`
  and the kit material names, so people_v20.js swaps them as everywhere else.
- Packs: none used in the GLBs (all geometry is procedural in the scripts).

## Second pass (Old Town)
- Size: 1.6 MB Draco GLB (~260k tris before compression, from 375k). Far blocks (outside the detail zones round her routes)
  are plain massing with one painted glass band per floor; full sash windows, flower boxes, shopfronts and lanterns only
  near the gardens, the castle gate, Castlehill/the Royal Mile and the Grassmarket. Footprints and heights unchanged.
- Draco route (no encoder in the cloud): `python3 style_edioldtown_fn.py half_W.glb W` and `… half_E.glb E`, each half
  imported into Blender and exported with Draco (level 7, positions 14 bit), then `glbmerge` (a small Python GLB merger,
  in the cloud session) joins the two into edioldtown_fn.glb. Blender suffixes material names (eo_court.002): the JS
  strips them. The uncompressed one-step build still works for testing.
- Colour: warmer sandstones, brighter harl pastels (ochre, pink, sage, blue, lavender, mint), lighter cobbles and plinths,
  bunting across the Old Town streets, hanging baskets on the wall lanterns, more window boxes; daytime sky fill 1.05.
- Rock: the steep parts are faceted crags (flat shaded, warm grey/brown per facet) with rock shelves and moss tops, mossy
  faceted boulders; the surface is still exactly ediGround everywhere, the shelves only on cliffs steeper than ~50°.
- Castle: named blocks get slate roofs (crow-stepped gables or mansards) instead of flat tops; the palace and big blocks
  get round corner turrets with conical caps; the Great Hall a steep roof and tall windows; battlements only on the
  gatehouse, Portcullis/Argyle, David's Tower and the memorial.
- Tested: loads (Draco), day/night lights and glow, heist stage 1 (cones, bins), Sir Haar starts. The browser pane was
  hidden this pass, so the v2 images are Blender renders of cropped areas.
- Still open: Dean Village and Heriot-Watt (not started); the far-zone window bands look plain up close by design.

## Dean Village and Heriot-Watt
- One builder for all three places: style_edioldtown_fn.py with PLACE ('dean' / 'uni'); thin wrappers
  style_edidean_fn.py and style_ediuni_fn.py. Data: style_edidean_data.json / style_ediuni_data.json (the city json after
  prepareDean / prepareHW, made with a small node runner of those two game functions). Extra: style_edidean_extra.json
  (wall lanterns, riverbank bushes) -> the EDN_LANT / EDN_BUSH arrays in edinburgh_v20.js.
- Dean Village (models/edidean_fn.glb, 1.1 MB Draco, ~187k tris): 983 buildings on their footprints; honey sandstone,
  cream and pastel harl, slate and red pantile roofs, crow-stepped gables, chimney pots, window boxes, wall lanterns with
  hanging baskets near the river, Well Court in red sandstone with red roofs and conical-capped corner turrets; flowering
  bushes along the Water of Leith (instanced). Kept from the game: ground, the river water, the old bridge, the Well Court
  clock tower and stair (crafted set), trees/lamps (shared kit). Hidden: the OSM buildings (nbT oldPost/after_oldPost),
  ukRoofs and the DN_* roof and storey decorations.
- Heriot-Watt (models/ediuni_fn.glb, 130 KB Draco, ~22k tris): 75 campus blocks as modern buildings: white render, grey
  and brick, ribbon windows with mullions and sills, coloured accent panels, glass entrances with canopies, flat roofs with
  parapets and plant boxes. Kept: lawns, the loch, swans, benches, sign, trees, lamps. Hidden: the OSM buildings and the
  roof clutter (after_roofDetail objects above 8 m, the 0x6c7276 roofs).
- Night: lit windows and lanterns, two warm lights follow her (Dean lanterns), a soft sky fill by day; all made once in
  put() and removed in undo() (edxPut / edxUndo).
- Tested (own tab): both load with empty #dbg, day and night, Look Cartoon <-> Bright both ways, the Well Court marker
  spot stays outside buildings. Rough: Heriot-Watt has no extra greenery of its own (the game's lawns and kit trees);
  Dean's far blocks use the painted window bands.
