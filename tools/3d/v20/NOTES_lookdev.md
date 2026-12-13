# v20 lookdev: the target look, steps 1 (render pass) and 2 (painted material library)

Scope: environment only, proven on Silicon Oasis (dubai_oasis). Characters are another agent's job.

## Files
- `tools/3d/v20/lookpro_v20.js`: loaded by v20_patch.py like every *_v20.js (after interiors, before neighbourhoods).
- `tools/3d/kit/style_paintlib.py`: bakes the painted texture library (run in Blender, or plain python3 + Pillow).
- `public/3d/models/tex/paint_atlas.jpg` (2048x2048, 4x4 tiles of 512 px, 540 KB) and `paint_atlas_256.jpg`
  (1024x1024, tiles of 256 px, 180 KB) for phones / Graphics = Fast.
- `tools/3d/v20/lookdev_shots.js`: test helper only (not in the build): the before/after cameras.

## When it is on
Only with Look = Cartoon AND `LOC` in `LP.where` (now `['dubai_oasis']`). `LP.where=['*']` turns it on everywhere
(checked once on Downtown: it loads and patches 47 materials, no errors, not tuned there). Everything is re-checked
in lookTick; turning it off (Look change, other place, LP.where) removes the shader patch from every material, takes
the clouds out, puts GTAO back to the game's own settings and re-runs skyApply. Tested: Realistic -> Cartoon -> Realistic
gives bit-identical exposure, hemi, sun, sky colours, fog, bloom, GTAO and grade values.

## Render pass (lpSky / lpGtao / clouds)
- Sun raised to 40 deg (same azimuth), warmer and stronger (4.0); hemi fill 0xe2e8ff/0xd0a882 at 1.0; exposure .58.
- Sky: deep blue zenith (.03,.26,1.25), pale blue-lilac horizon (.7,.8,1.12) which is also the haze colour (the game's
  aerial-perspective fog takes the sky colour near the horizon), aerial amount .16. The env map is made from a softer
  zenith so shadows don't turn navy.
- Clouds: 4 painted cumulus (canvas, top-lit puffs, flat shaded base) on 22 cards round the horizon at 3.2 km, 6-32 deg
  up, one draw call, follow the camera, sink into the haze near the horizon; dark and faint at night. The dome's noise
  clouds are cut to thin wisps.
- GTAO (was already on with Graphics = High on desktop): radius 1.6, scale 1.25, blend 1, 12 samples. Off on the low path.
- Bloom .36 / threshold .88; grade sat 1.2, con 1.07, cooler shadows, less vignette; the Cartoon pass amount .3.
- Low path (`SKY.tier!=='desktop'` or Graphics = Fast): no GTAO, 256 px atlas, one texture fetch per pixel
  (dominant projection instead of 3-way triplanar).

## Painted materials (lookproPaint)
- One `DataArrayTexture` (16 layers) built from the atlas at load. Layers: 0 plaster, 1 brick, 2 stone, 3 roof tiles,
  4 slate, 5 wood planks, 6 paving, 7 asphalt, 8 grass, 9 sand, 10 metal, 11 fabric, 12 foliage, 13 ceramic tile,
  14 cobbles, 15 bark. They are DETAIL maps (mean 0.5), multiplied x2 over each material's own colour, so the palette stays.
- Category from the material name: `lookproCat(name)` strips the place prefix (`nb_`, `dtfn_`, `eo_f_` ...) and `.001`,
  skips glass/lit/LED/lamp/sign/water/flowers/skin/sky, then matches LP_RULES (brick, slate, roof, sett, pave, tile,
  asphalt, grass, sand, trunk/bark, leaf/palm, stone, wood, metal, awning/fabric). Unmatched opaque materials of the
  place's cartoon model become plaster; other cityGroup things (shared kit palms etc.) only when they match. The drawn
  ground (MATS paving/quay/asphalt/grass/sand) gets a soft detail on top of its canvas pattern.
- Shader (onBeforeCompile, chained with any existing one, cache key `|lp1`): world-space triplanar (roofs and slate
  follow their slope: courses run along the eaves; flat roofs fall back to plaster), large-scale colour variation,
  top-light gradient (+ yellow tops / cool undersides for foliage), darker base near the ground, edge brightening from
  normal curvature (bevels, rounded corners), roughness variation. Per-category numbers in LP_CAT:
  [layer, metres per tile, strength, slope mapping, base darkening, edge light, top light].
  Live tuning in ?dbg: `LP.tune('plaster',{str:1.2,size:2})`.
- Silicon Oasis: 69 materials patched, 9 extra programs.

## Rim light for characters
`lookproRim(mat,{color,amt,pow})` / `lookproRimOff(mat)` (also on window). Fresnel rim added to outgoingLight, stronger
on the side away from the sun (`LP.rimU.uRimSunV`, updated every frame), weaker at night. Tested on Juju's and Moomoo's
materials (compiles, visible pale rim on the skirt/arms), then removed: the character agent decides where to use it.

## Cost (his Mac, 1024x768 at pixel ratio 1.5, GPU time per frame with forced sync, median of 3 x 40 frames)
- High path: 18.5 ms with lookpro vs 21.8 ms without (noise is +-3 ms; i.e. no measurable cost; GTAO uses 12 samples
  instead of 16, which pays for the material shader). Draw calls +1 (clouds). Triangles +44.
- Low path (phone emulation 375x812, pr 1.35): 6.5 ms vs 5.4-10 ms without: no measurable cost here either.
- Memory: texture array 2048-atlas = 16 layers x 512^2 x RGBA + mips ~ 22 MB GPU; phone atlas ~ 5.6 MB. Download
  +540 KB (desktop) or +180 KB (phone). Never measured on a real phone.

## Rough edges / what's still missing for the target look
- The cartoon GLBs are mostly flat colour boxes without bevels, so the edge brightening rarely triggers; real chunky
  bevels/trims need to be in the models (or a screen-space edge pass).
- Detail reads well within ~15 m (plaster dabs, wood, bark, roof tiles, cracks in asphalt, paving); further away the
  scene still reads as flat colour blocks. The big blue-window towers still look like plain grids.
- Paving categories double the model's own slab geometry (fine on SO2's forecourt, may clash elsewhere).
- Asphalt/ground tone is owned by ground_v20.js; I only add detail on top.
- Foliage: the palms are still single-layer frond meshes; the target's layered, clustered canopies need new models.
- Clouds are cards: from very high cameras (rocket ride) they could look flat.
- Other places: rules are generic but only SO was tuned; roll out with LP.where=['*'] and look at each.
