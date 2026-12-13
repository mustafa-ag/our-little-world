# v20 herodev: "pro" Juju and Moomoo (target look: stylized-realistic, hand-painted)

Branch `claude/v20-herodev` (from claude/3d-world 8c90474). Replaces the chibi cartoon heroes when Look = Cartoon.
Bright and Realistic are unchanged. Tiger is unchanged (tiger_fn.glb).

## Files
- `public/3d/models/juju_pro.glb` (242 KB, 24.7k tris, Draco, one 1024 px JPEG atlas, 66-joint her rig)
- `public/3d/models/moomoo_pro.glb` (383 KB, 28.5k tris, Draco, one 1024 px JPEG atlas, 52-joint Avaturn rig)
- `tools/3d/v20/heroes_v20.js`: loads the pro GLBs; `fnhProMat` = MeshStandardMaterial(map x vertex colour, roughness .66)
  + a soft warm fresnel rim (dimmer at night) via onBeforeCompile; `fnhPrepPro` keeps the UVs and turns COLOR_0 into rgb.
  The old vertex-colour path (`fnhPrep`/`pkMat`) is still used if a kit without a texture is loaded.
- `tools/3d/kit/pro_hero_lib.py` (Blender helpers: import, studio renders, atlas UV packing with per-island texel
  density, bake maps, preview material, export), `style_moomoopro.py`, `style_jujupro.py` (Blender builders),
  `paint_heroes.py` (runs OUTSIDE Blender: numpy/scipy/OpenCV/Pillow; paints the atlases from the baked maps).

## How they are made
- **Moomoo**: his Avaturn avatar (kit/heroes/avaturn_moomoo_idle.glb) on its own skeleton. Head x1.04, hands x1.08, shoes
  x1.06 (vertex scaling by bone weight, the skeleton is untouched). Avaturn hair cards replaced by a sculpted curly mass
  (a scalp-hugging base + ~110 helix curls, voxel-remeshed and decimated, painted per vertex: near-black, warmer tips,
  a sheen on the curl tops). Beard relief: skin lifted 3.5 mm where his photo beard is. Shoes decimated.
- **Juju**: a MakeHuman (MPFB, installed in his Blender) female base, fitted to HER game skeleton (her.glb): torso keeps its
  natural shape and is stretched to her spine heights, limbs are turned to her bone directions/lengths, fingers ride
  rigidly on the hand (her finger joints are unreliable; same as the old cartoon version), head x1.06. Face targets for
  a sculpted, natural look (oval head, fuller lips, small straight nose, eyes only +12%). Her outfit is modelled on it:
  white rib-knit long-sleeved top (a shell of the body with elbow/waist folds, rolled trims at the neckline and cuffs),
  high-waisted long dark-teal A-line skirt (big folds, inward hem, waistband with seams), dark-brown ankle boots
  (shell, flat sole, block heel). Hidden body parts are deleted. Long wavy hair = 32 flattened clumps from a middle part,
  marched down outside the body/top with collision, waved, painted per vertex (darker roots/undersides, a sheen band).
  Weights: body = MPFB's mixamo weights; shells copy the nearest body weights; skirt = hips + a share of each thigh.
- **Atlas painting**: Blender bakes, into the packed atlas layout, the source colour, object-space position, normal, AO
  and part id (`*_col/pos/nrm/ao/part.npy`). paint_heroes.py then paints in 3D: skin flattened + warm AO in creases,
  brows/lash line/lips/iris/catchlights placed from 3D landmarks, his beard/moustache cleaned up from his photo, fabric
  textures (rib knit, denim with golden stitch seams, cotton skirt with hem stitch and side seams, leather sheen),
  soft top-light gradient, cool tinted AO, brighter worn edges from curvature. Hair uses a white texel + vertex colours.

## Rebuild (each Blender call is light, 2-7 s; Cycles bakes on the GPU)
```
K=~/Pictures/InkDefenders3D/our-little-world-3d/kit
exec(style_moomoopro.py, PHASE='gjb')      # geometry, join+atlas, bake -> heroes/pro/mm_*.npy
python3 paint_heroes.py <dir with the npy> mm <out>  -> mm_atlas.png  (copy to heroes/pro/)
exec(style_moomoopro.py, PHASE='vx', EXPORT=K/heroes/pro/moomoo_pro.glb, ATLAS=.../mm_atlas.png)   # +'PS' for renders
Juju: run PHASE 'f','c','h','j' (separate calls are safest), then 'b', paint 'jj', then 'vx' (+'PS').
```
Phases must re-run in order after any geometry change (the atlas layout comes from the pack in 'j').

## Tested (built-in browser, githack ?dbg, commit cc0f320, frames stepped by hand)
- Silicon Oasis day: both bound to the game skeletons and animating; close-ups of each.
- Walk/run with real KeyW events (~6 m), hair and skirt follow.
- Driving: teleported next to the car, toggleCar in, drove ~44 m with KeyW, out again: her pro body visible, originals hidden.
- Cutscene: sceneAnnivDance at night (dance pose, photo pose with his arm round her) - both heroes posed correctly.
- Look switching mid-cutscene: Cartoon -> Bright (originals back, pro hidden) -> Cartoon (pro back). `#dbg` stayed empty.
- Not checked: the full anniversary stages, the latte/bench missions, phone frame rate.

## Rough edges (honest)
- Juju's face is a generic MakeHuman face painted to her colouring (dark brows, brown eyes, red-rose lips, fair skin,
  middle-parted long dark wavy hair); likeness is by colouring/hair/outfit, not her real features (no photo of her face).
- Juju's neckline still shows small white spikes of the top's shell around the trim; brows are a bit pixel-stepped.
- Juju's hair clumps can show the scalp at the parting; clumps can clip the arms in big poses (no physics).
- Moomoo's curly hair reads as a dark curly mass rather than distinct sculpted curl clusters; a little helmet-like at
  the sides. His goatee still shows faint vertical seams from the photo source.
- Long skirt is skinned (hips + thighs), it stretches a little between the legs in wide strides.
- Fingers do not bend on either model (Juju: rigid hand by design; Moomoo keeps the Avaturn finger weights).
- An earlier Juju build crashed his Blender once (joining objects inside a temp_override); the scripts no longer join that way.

## v2 (13 Dec, after "they still read as mannequins")
- **Build:** both legs 8% longer (thigh and shin, not thicker), hips raised so the feet stay on the ground: about 8 heads
  (Moomoo 1.91 m, Juju about 1.68 m without hair). Moomoo: shoulders +5%, waist -6%; Juju: waist -7%, hands +8%,
  head no longer enlarged. The longer legs live in each GLB's OWN rig (`pro_hero_lib.lengthen_legs` applies a pose as
  the new rest). In the game, `fnhBindPro` (heroes_v20.js) keeps that rig as a "puppet": each frame (wrapped
  `renderer.render`) it copies every joint rotation from the game skeleton, and the hips motion scaled to the longer legs
  (k = 1.06 for her, 1.07 for him). Clips, poses, cutscenes, driving and Look switching work unchanged. Props held at the
  game's hand bones can sit a few cm off the pro hands (the shoulders are higher now).
- **Faces:** Juju gets new MakeHuman face targets (oval, high cheekbones, narrow straight nose, open almond eyes with a
  lifted outer corner, cupid's bow, fuller lower lip, small chin). Painted landmarks come from the model itself
  (`jj_meta.json`: eye fronts, the 'lips' vertex group, the head joint). Moomoo's face geometry is smoothed (photo bumps
  gone, eyes kept) and repainted on an even skin tone. His crisp goatee and moustache are cleaned up from the photo
  mask, and his brows are painted as shapes. Both get larger irises (+10-15%) with two catchlights, crisp lash lines and
  a painted key-light form shading (`plane_light`).
- **Hair:** Moomoo has about 93 separate sculpted curl coils on a dark scalp cap. Juju has 32 clumps. Both are UV'd and
  painted in the atlas (`paint_hair`): dark roots and undersides, warmer mid-lengths, darker clump edges, strand lines and
  a crisp highlight band.
- **Clothes:** seams and dashed stitches painted along the pattern pieces (UV island borders) on his shirt, jeans and
  sneakers. Juju: bigger, cleaner skirt folds (9 + 5 waves), a smoother neckline (cut edges averaged along the boundary
  and a thicker rolled trim), and no spikes.
- **Fixes:** the position bake is float32 (float16 made 1 mm steps in brows and lips), and the brow mask is blurred.
- **Sizes:** juju_pro.glb 244 KB and 24.8k tris; moomoo_pro.glb 396 KB and 29.7k tris.
- **Tested** (built-in browser, own tab, commit 4536d34):
  - Silicon Oasis by day, both bound as puppets and animating;
  - running with KeyW;
  - driving in, about 44 m and out (pro body back, originals hidden);
  - sceneAnnivDance at night (dance and hug poses);
  - Look Cartoon → Bright → Cartoon mid-cutscene.
  `#dbg` stayed empty.
- **Still rough:**
  - Moomoo: the hard edge of the dark painted scalp along his forehead hairline.
  - Juju: the scalp shows a little at the parting; some clump edges are faceted.
  - In the hug pose her arm passes through his head (the poses were made for the original proportions).
  - Juju's face is still MakeHuman-based (no photo); the likeness comes from colouring, hair and outfit.

## v3 (13 Dec, after "still not reference-level")
- **Moomoo's hair:** one sculpted hair mass (voxel-remeshed). It is thick and rounded on top and tapers to nothing at the
  sides, back and hairline (distance to the hair border). Curl clumps are bumped into the top. It is UV'd and painted
  (`paint_hair_mass`): dark-brown base, darker carved crevices, warm mid-tones and crisp warm highlight bands. On the
  skin, a soft hairline and side fade with a stubble texture replaces the hard painted edge.
- **Beard:** the goatee and moustache are dark brown (not black) with a soft edge. A stubble halo fades out along the
  jaw, and the skin relief under the beard is raised to 5 mm.
- **Juju's face:** warmer fair skin, soft cheek colour, darker and thicker lashes with a winged liner, fuller rose lips
  with a gentle resting smile (MakeHuman targets), soft arched brows. Soft shadows under the cheekbones and along the
  jaw; the painted form light now only darkens (no grey wash).
- **Juju's hair:** a thin dark cap under the clumps (no scalp at the parting), 8-sided clumps (smoother), more crown
  volume, a halo highlight band round the crown plus the clump bands.
- **In game (heroes_v20.js):**
  - a matte top-light gradient by world normal (x0.8 underneath to x1.08 on top) and a slightly stronger rim (0.4 by
    day, 0.14 at night);
  - the shirt print is half as contrasty.
- **Embraces and props (heroes_v20.js):**
  - `poseApply` is wrapped: when Look = Cartoon, her raised arms open outward a little, so hug poses go round his
    head/shoulders instead of through it (forearms now 15-19 cm from his head centre in the hug);
  - `handPos` is wrapped: held props (latte cups, tools) are placed at the PRO hands (synced on demand).
- **Sizes:** juju_pro.glb 256 KB and 27.3k tris; moomoo_pro.glb 395 KB and 24.3k tris.
- **Tested** (own tab, commit e5b6329), all with `#dbg` empty:
  - the same Juju close-up camera as v2;
  - running;
  - driving in and out;
  - sceneAnnivDance at night (dance and hug);
  - Look Cartoon → Bright → Cartoon mid-scene;
  - handPos agreed with the pro hand.
