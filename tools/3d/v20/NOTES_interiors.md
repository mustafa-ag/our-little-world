# v20 interiors (agent `interiors`): Home · Apartment 1701, Yas Mall, Kite Beach polish

All three only change things with Menu → Look = Cartoon (`FN.on`); Bright and Realistic are untouched.
Hook code: `tools/3d/v20/interiors_v20.js` (picked up by v20_patch.py).

## Home · Apartment 1701 (`home`)
- Script: `tools/3d/kit/style_home_fn.py` (scene `style_home`, game coordinates, helpers copied from the Mama's house script).
  Renders: run as is (`SHOTS='abcdefgh'`, `NIGHT=1` for a night preview). Export: `EXPORT=<path>` -> `public/3d/models/home_fn.glb`
  (~3.1 MB, ~131k tris incl. the city; 80 meshes, one per material; `hm_front` is the front wall).
  The export joins meshes by material with the data API (`join_by_material`, keeps the hardened bevel normals); it takes
  seconds instead of the minutes `bpy.ops.object.join` needed on a busy Blender.
- What is in it: oak floor, a rose accent wall, a one-sided ceiling with downlights (vanishes from above), a full window wall
  with an open sliding door, curtains; a big teal L-sofa with pinched cushions, pillows and a knit throw; round coffee table
  with tray, candles, books, mug, succulent; patterned rug; arc floor lamp; console with lamp, photos and tulips; bookshelf;
  a gallery wall (the Burj at sunset, Kite Beach with a kite, Edinburgh castle, Tiger's portrait, "J+M" heart); kitchen with
  island, three stools, zellige splash, sink, hob, hood, kettle, coffee machine, herbs, retro fridge with magnets and
  polaroids; a little table for two by the window; monstera, fiddle-leaf fig, snake plant, hanging pothos; entry with a
  "hi!" mat, bench, hooks, tote and scarf, clock, "1701" plaque. Tiger: cat tree (sisal posts, barrel cubby, top bed,
  pompom), donut bed in the sun, yarn ball, toy mouse, feather wand, a fish mat with "TIGER" and two bowls.
  Balcony (walkable): tiles, glass railing, two papasan chairs, a tea table, bougainvillea, herbs, lantern.
  Outside: Downtown from the 17th floor (ground at y = -55): ~40 towers (setbacks, round, twisting), sandstone
  Residences close by, the Burj Khalifa (three stepped wings + spire + beacon), the lake and fountain, roads, parks.
- Game side: `fnPlace('home')` hides the box room and the shop furniture (`furniture()` groups are tagged `hmFurn`), adds
  furniture collision (`HM_BLDS`), opens the window-wall collision at the sliding door and adds the balcony to `lands`
  (both undone in `undo`, and she is brought back inside if she was on the balcony). Lights: window daylight, arc lamp, table
  lamp, island pendants, lantern. `hmNight()` (wrapped `setNight`) lights about half of the towers' window bands
  (`hm_tw_win`), darkens the rest of the city, turns lamps down. The city materials have `fog=false`.
  `lookTick` wrapper: hides `hm_front` when the camera is behind it and keeps the camera under the ceiling over the flat.
- Shop furniture ("Make It Yours"): still bought, placed and counted (the quest advances), but in this look the flat comes
  furnished, so the simple pieces are hidden. Idea for later: show cartoon versions only when owned.

## Yas Mall (`yas_mall_in`, Baba's Card)
- Script: `tools/3d/kit/style_mall_fn.py` (scene `style_mall`) -> `public/3d/models/mall_fn.glb` (~4.0 MB, ~168k tris; the
  heaviest of the three, see rough edges). Build ~60-130 s on the shared Blender (5000 objects before the join).
- Polished tile floor with teal/gold inlays, 14 shopfronts (pilasters, glass, door gap, sign boxes with the shop names in
  3D letters, light strips, little stocked shops: dress forms, abayas, heels, bags, perfume and a mabkhara, lipsticks and a
  mirror, glass domes with rings, scarves, a karak café with a menu, a rolled-down shutter for "Returns (Closed)"), a
  mezzanine with glass balustrades and upper shops, a glass barrel vault, an atrium dome with oculus, columns with gold
  rings, two escalators, palms in big planters with flower rings, a two-tier fountain (replaces the middle planter),
  kiosk carts "Sweet Spot" / "Karak to Go" (flat roofs at 2.25: the high bags still sit on them), benches, the till with
  register, card reader and the PAY HERE sign, glass entrance doors with "YAS MALL" and a WELCOME mat.
- Game side: `buildMall` is wrapped to tag what it built (`ymOld`); only those (inside the mall, x < 30) are hidden, so
  Baba's garden for the till cutscene, markers, mission things and people stay. Extra collision `YM_BLDS`: fountain,
  escalators, atrium palms and benches (the Sale Rack crashes into them too). Roof meshes (`ym_roof_*`) and glass cast no
  shadow. Four warm point lights.

## Kite Beach (`kite_beach_in`, anniversary stage 1)
- `tools/3d/kit/style_kitebeach.py` (base) + `style_kitebeach_fn.py`, exported as before with
  `PASS={'DUNE':.12,'NO_KITES':1,'NO_TIGER':1}, EXPORT=<path>` -> `public/3d/models/kitebeach_fn.glb` (2.5 MB, ~49k polys).
- Palms: ringed tube trunks with bark collars, a crown with coconuts, 12 arching fronds each with paired leaflets angled
  down in a V (no more umbrella look from above). Sand: warmer (240,190,116) / (222,158,92). New or rebuilt: lifeguard tower
  (braced legs, railing, cabin with framed windows, pitched roof, ramp with rungs, flag, life ring), scalloped umbrellas with
  ribs and finials, towels with stripes and fringes, flip-flops, gored beach balls (3), a surfboard with outline and fin, a
  cooler, a proper sandcastle (keep, four crenellated towers, walls, gate, moat, flag, bucket and spade), starfish and shells,
  two sun loungers. People-free. The word in the old header comments that the brief bans is gone.

## Tested (githack ?dbg, built-in browser, pane hidden so slow frames)
- Home: loads, Cartoon/Bright swap, furniture collision (`inBuilding`), balcony walkable (`walkable`, `navPath` from the room
  to the balcony), walking out through the sliding door with W, night (`setNight(true)`) lit windows, front wall hiding,
  `#dbg` empty. Moomoo follows inside.
- Mall: model in, 45 old objects hidden, Baba's Card: spree (12 bags, 5 trolleys, high bags on the kiosk roofs), boss
  (Sale Rack aims/charges in the atrium), till cutscene; no errors.
- Beach: anniversary stage 1 starts, 8 kites/charms, waves period 7.5 s, cartoon beach in; no errors.

## Rough edges (honest)
- Mall is over budget (~168k tris / 4 MB); letters are flat, shop stock is simple shapes. The trolleys, bags and the
  Sale Rack are still the mission's old box models (mission code, not the place).
- The city from the flat is procedural low-poly towers; the far towers look a bit samey; the ground is plain.
- Home picture frames are little relief pictures, not photos of them. The papasan chairs' cushions are plain puffs.
- Kite Beach umbrellas are smooth-shaded panels (a little blobby); sail hotel and far towers are the old ones.
- Did not test on a real phone (frame rate).
## Packs used
- None (all shapes are made in the scripts).
