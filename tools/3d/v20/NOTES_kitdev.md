# v20 kitdev: ALL of Silicon Oasis from CC0 modular kits (not merged)

Branch `claude/v20-kitdev` (built on `claude/v20-lookdev`: lookpro sky / haze / GTAO apply). Agent kitso2 continued the
approved look test (3 buildings) into the whole place. Look = Cartoon only; Bright / Realistic untouched.

## What is built (models/oasis_kit.glb, game coordinates, Draco)
- **Every tower and block** on its game footprint and height: Quaternius Downtown City MegaKit window bays (window +
  plain wall + floor band = one 4 m module), shopfronts with own striped scalloped awnings on the street side, metal and
  stone cornices, doors, rooftop AC units, own balconies (solid parapet in teal / terracotta, metal top rail). Five
  schemes: red brick, sand brick, peach brick (SO2), white render, sandstone; teal / terracotta accents, teal corner fins
  on some. Binghatti Diamonds' rounded corners use plain pieces.
- **118 villas**: render walls (villa atlas, 4 warm tints), Medieval Village MegaKit windows (white painted frames) with
  open shutters in teal / terracotta / blue / green, kit door with our stone surround, step and little canopy, stone
  plinth and string course, own hip roofs in the kit's round terracotta tiles with ridge / hip caps and white fascia,
  low rendered garden walls with stone coping and gate pillars, flowering bushes by the door, a tree in some back gardens.
  The two odd 5-point footprints get flat roofs with a parapet.
- **SO2**: inset windows + balconies on the front, the forecourt on the game's groundAt (.45 platform, ramp), planters on
  the planter solids with kit trees / bushes / flowers, the canopy on the column solids, lit SO2 letters, crown pavilion.
- **Saddle café** (kit storefront, red-brick sides, striped awning, sign) with its terrace: timber deck, 4 tables with
  chairs, striped parasols, planters, string lights. **Bus shelter** (own, at the game's shelter spot).
- **Ground**: sandy paving slabs (medieval cut-stone, warmed), asphalt (downtown kit asphalt, lifted to mid grey) on
  the game's road polygons WITH their holes, grass, bevelled stone kerbs along every road outline, dashed centre lines,
  edge lines, zebras at junctions. The game's land / road / grass / dash / kerb / edge-line meshes are hidden.
- **Plants**: Stylized Nature MegaKit trees (3 kinds), bushes, flowers, grass tufts (129 street / park trees, kept
  1.8 m off roads and foot paths); own date palms (alpha fronds, leaf-base trunk) at the game's 493 palm spots (their
  solids stay the game's). Lamps, people, cars, the pool, water: the game's / shared kits.

## Performance design (phone first)
- GPU instancing: the GLB holds `proto_<module>__<material>` meshes and a packed instance table (node `kit_inst`,
  extras: 16-bit positions / yaw / scale / group / scheme / lit flag, base64, ~0.8 MB of the GLB). One InstancedMesh
  per (module, scheme, material); `role_*` materials are resolved per scheme. 29k instances, ~100 instanced meshes.
- LOD groups: every facade (edge x 4 floors), villa facade and 40 m cell is a 3D box (+ outward normal). Modules are drawn
  only when the group is near (78 m desktop / 47 m phone), the camera is in front of the facade and the box is in the
  view frustum (re-checked when the camera moves 3 m or turns ~10 deg; matrices are copied in slices). Otherwise only the
  baked shell is drawn: a prism 0.3 m behind the module wall mapped with `kt_far.jpg`, an atlas rendered in Blender
  from the very same modules (FARTEX=1); villas' shell IS their wall, with painted windows exactly behind the 3D ones.
  Trees switch to a far version (1/6 of the leaf cards, bark decimated with the blender-skills make_lods tool), palms to
  an 8-frond version, bushes / flowers / grass stop at 35-55 m.
- Phone / tablet / Graphics = Fast: 0.6 x distances, no normal maps, plain bay instead of the inset window, building
  modules cast no shadow (the shell casts the building's shadow). Bake meshes split 4 x 4 for frustum culling.
- One shared texture set `models/tex/kit/` (kit_tex.py, <= 1024 px, 38 files, 2.1 MB; phones skip the 13 normal maps):
  every kit-built place can use it; materials are built in the hook from the spec table in the GLB extras.

## Measured (githack ?dbg, built-in browser, frames stepped by hand with a forced GPU sync; pane hidden so rAF FPS is not
## meaningful; numbers are his Mac's GPU, not a phone)
| start view | calls / frame | triangles main pass | all passes | frame ms (median) |
|---|---|---|---|---|
| phone emulation (375x812, tier phone), kit | 160 | 463k (kit 126k, rest of game ~320k) | 650k | 9.8 |
| phone emulation, old cartoon model | 153 | 734k | 1.12M | 8.5 |
| desktop 1024x768 pr 1.5, kit | 592 | 1.17M | 1.80M | 18.0 |
| desktop, old cartoon model | 505 | 1.59M | 2.44M | 20.8 |
Download: oasis_kit.glb 2.65 MB + textures 2.1 MB (phones ~1.6 MB) = 4.3-4.8 MB (target <= 8 MB).
The <= 400k main-pass target is met by the kit itself (126k) but NOT by the whole frame on the phone path: parked cars
(~145k), the shared lamps (~33k), people and the heroes already take ~320k at the start view.

## Tested
- Loads, #dbg empty; blds 765 unchanged; groundAt forecourt .45, ramp .23, outside 0; collision unchanged (inBuilding).
- Look Cartoon -> Bright -> Cartoon: all 46 hidden objects come back, the model is removed and re-applied; kitSet(false/true).
- Start cinematic (first frame shot), Moomoo's greeting dialogue, the coffee mini-game at the café spot: no errors.
- Day / night (lit windows by per-instance flag, SO2 lobby and letters, café bulbs), phone emulation and back to desktop.

## Rebuild
1. `python3 tools/3d/kit/kit_tex.py <assets/quaternius> kit/kit_tex` (on the Mac VM; Pillow).
2. Blender: `exec(open(kit+'style_kit_oasis.py').read(), {'FARTEX':1,'EXPORT':kit+'oasis_kit.glb'})` (~10 s, scene
   `kit_oasis` + `kit_oasis_far`; FARTEX re-renders kt_far.jpg / kt_villa.jpg into kit/kit_tex).
3. Copy the GLB to public/3d/models/, kit/kit_tex/* to public/3d/models/tex/kit/, run v20_patch.py.
Test helper (not built): tools/3d/v20/kitdev_shots.js (same-camera views).

## blender-skills used
- blender-game-optimization: `make_lods` (collapse) builds the far tree bark (1705 -> ~380 tris); `mesh_stats` gave the
  baseline (bake 122k tris, 32 materials over the mobile material budget -> bake chunking / material count noted).
- blender-asset-qa: `qa_check` on the ground meshes found 27 coplanar overlaps in the road paint (crossing stripes) ->
  stripes now sit on 3 staggered heights; it also flags the far shell's single-pixel strips (zero-area UVs, intended).
- blender-export-pipelines / godot-web: glTF with Draco, extras for the instance table and material specs, images
  stripped (export_image_format NONE) because the shared texture set is loaded by the game.
- blender-environment-kits / pbr-materials / texture-baking / lighting-lookdev / stylized-npr / core: read; the module
  grid (2 m x 3 m, wall face at z=0) and the far-atlas bake (ortho EEVEE render of the modules under flat white light) follow them.

## Rough edges (honest)
- Whole-frame triangles on the phone path at the start are 463k (kit share 126k), above the 400k aim (see above).
- More draw calls than the cartoon model on desktop (592 vs 505 all passes): ~100 instanced meshes + chunked bake.
- Villa windows do not light up at night (their 3D glass sits behind the wall shell); tower windows and SO2 do.
- Garden walls are visual only (no collision, gameplay kept identical): Juju can walk through them.
- The towers are still the New-York brownstone kit recoloured; the Gulf feel comes from colours, balconies and awnings.
- Large paved plazas read uniform (one paving texture everywhere); asphalt in shadow turns navy under the Cartoon grade.
- The far shell shows a flat painted facade: the switch at the LOD distance is visible on close inspection.
- Superseded look-test files kept for history: style_kit_so2.py, kit_so2_tex.py (so2_kit_test.glb removed).
