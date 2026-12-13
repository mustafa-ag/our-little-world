# v20 kitdev: LOOK TEST - one Silicon Oasis street from CC0 modular kits (not merged)

Branch `claude/v20-kitdev` (from `claude/v20-lookdev`, so the lookpro sky / haze / GTAO apply).

## What it is
With Look = Cartoon, at dubai_oasis, three buildings are rebuilt from the Quaternius **Downtown City MegaKit** modular
pieces (walls, windows, doors, storefronts, cornices, columns, AC units, bollards) and the **Stylized Nature MegaKit**
(trees, flowering bushes, flowers, grass), with the kits' own PBR textures (base colour + normal map):
- **SO2 tower** (34 x 26 x 40 m, the game's solid): peach-tinted sand brick, stone floor bands, framed windows (30 %
  light up at night), teal corner fins, teal storefronts, dark-mullioned lobby glass, stone cornice, crown with lit SO2.
  Forecourt on the game's groundAt (.45 platform, ramp to 0), stone planters on the planter solids with trees, bushes,
  flowers; canopy on the two column solids (kit stone columns), teal fascia with lit letters; bollards.
- **Saddle café** (12 x 8 m on its solid): red brick, teal storefront and door, stone corner pilasters and cornice,
  teal/cream scalloped awning, lit sign, flower window boxes. The cartoon deck, tables, parasols and lights stay.
- **Binghatti Diamonds** (its 24-point rounded footprint, 44.8 m): sand brick with white-stone window surrounds,
  metal shopfront ground floor, floor bands, metal cornice, rooftop AC units.
- 6 trees with grass tufts on the pavement (placed only where roads, foot paths and buildings are >= 2.2 m away).
Everything else is the existing cartoon model (`dubai_oasis_fn.glb`): the hook loads it too and drops its 44.6k
triangles inside the kit area (oriented boxes round SO2 / the café, Diamonds' footprint + 1.2 m), on a geometry copy.

## Files
- `tools/3d/kit/kit_so2_tex.py` (python3 + Pillow): kit textures -> `kit/kit_so2_tex/` (<= 1024 px, JPG unless alpha,
  sand-brick and white-stone recolours, a plaster and a paving tile made from the trim sheet). 1.9 MB total.
- `tools/3d/kit/style_kit_so2.py` (Blender, scene `kit_so2`): reads the kit .gltf files directly with numpy (no importer,
  no 2k images loaded), places modules along every footprint edge (bays of 2/4 m stretched to fit, 3 m floors stretched
  to the game's height), maps kit materials to ours per building scheme (interior walls and fake-interior faces dropped,
  glass made opaque/reflective), one mesh per material. Build ~1 s. `EXPORT=<glb>` exports (Draco);
  `SHOTS='abc'` renders previews to kit/preview/kit_so2_<k>.png; `NIGHT=1`.
- `public/3d/models/so2_kit_test.glb`: 4.3 MB (1.85 MB textures + 2.4 MB Draco geometry), 297k triangles, 27 materials.
- `tools/3d/v20/kitdev_v20.js`: takes over neighbourhoods' `fnPlace('dubai_oasis')` registration (wraps fnPlace;
  keeps the original as `KITS.orig` and reuses its hide()), cuts and adds the cartoon model, night glow for kt_glassW /
  kt_sign / kt_lobby, keeps lookpro from painting the kit materials (wraps lookproCat for `kt_` / `nk_` names).
  `kitSet(false)` / `?kit=0` = the plain cartoon model again.

## Shared-file notes for the lead
- No shared file edited. The takeover depends on load order (kitdev_v20.js before neighbourhoods_v20.js).
- `KIT` is already a global in the v19 build (the shared cartoon kit); this file uses `KITS`.

## Tested (githack ?dbg, built-in browser, frames stepped)
- Loads, #dbg empty; blds 765 unchanged; groundAt forecourt .45, ramp mid .23; walking into the SO2 front stops her
  0.4 m from the kit wall (the wall face is exactly on the solid).
- fnSet(false) -> fnSet(true): everything restored and re-applied; kitSet(false/true) switches cleanly.
- Day and night shots from the lookdev cameras (start, forecourt, street, café, night).
- Cost (his Mac, 1024x768, pr 1.5, forced sync, median): kit 21.2-23.9 ms/frame vs cartoon 20.8-23.1 (within noise);
  draw calls 559 vs 457 (+102: 27 materials x shadow/AO/colour passes); triangles drawn per frame 3.27M vs 2.26M
  (all passes). Not measured on a phone; 300k extra triangles for 3 buildings is too heavy for a phone as is.

## Rough edges
- Only 3 buildings: the start view is now a mix of textured kit buildings and flat blue-grid cartoon towers; the
  contrast is strong. The ground (roads, paving) is still the game's.
- The kit is a New-York brownstone kit: Gulf feel comes only from the recolours (sand brick, white stone, teal).
- No balconies, no awnings in the free kit (the café awning is our own geometry), lobby doors are plain.
- No LOD / instancing: every floor is real geometry (most of the 297k triangles are window frames).
