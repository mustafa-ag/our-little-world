# v20 heroes: cartoon Juju, Moomoo and Tiger (Look = Cartoon only)

Branch `claude/v20-heroes` (from claude/3d-world 3772965). Bright and Realistic are unchanged.

## Files
- `tools/3d/v20/heroes_v20.js`: the runtime swap.
- `tools/3d/kit/style_hero_lib.py`: shared Blender helpers.
- `tools/3d/kit/style_juju_fn.py`, `style_moomoo_fn.py`, `style_tiger_fn.py`: the three builders.
- `public/3d/models/juju_fn.glb` (130 KB, 21.7k tris, Draco), `moomoo_fn.glb` (117 KB, 21.6k tris, Draco),
  `tiger_fn.glb` (78 KB, 17.2k tris, Draco).

## How it works
- Juju and Moomoo are each one skinned mesh. They are authored in Blender on the game's own skeletons: her.glb's
  mixamo rig, and his Avaturn 52-joint rig from avaturn_moomoo_idle.glb (copied to kit/heroes/ on the Mac). Each skeleton
  is imported in its bind pose, so the kit's mesh space is the original mesh's space.
- In the game, `fnhBind()` makes a SkinnedMesh on the host's own skeleton:
  - it uses the same `skeleton`, `bindMatrix` and `bindMatrixInverse` as the host;
  - joint indices are remapped by bone name.
  The original meshes are only hidden. So every clip, limb pose (core), cutscene, hand-hold, carry, drive and tiger
  swap keeps working on the same bones.
- `fnhEnsure()` runs every 0.5 s from `lookTick`:
  - loads the three GLBs when Look = Cartoon;
  - binds her and Moomoo as soon as they exist (Moomoo loads late);
  - shows or hides the bodies when the look changes.
- Tiger: `a2Clone('tiger')` returns the cartoon tiger while the look is on. It has the same part names and pivots as
  anniv_kit, so `a2TigerTick` animates it unchanged. `fnhTigerSwap()` rebuilds `A2.tiger` when the look is switched
  mid-stage.
  - Each part gets a thin ink outline: a slightly inflated back-face copy. It uses a ShaderMaterial, so a2TigerMake's
    tint leaves it alone.
- Colours: COLOR_0 vertex colours. uv.y is roughness, read by `fnhPrep()`. The material is the crowd's `pkMat()`.

## Rebuild (shared Blender: each call is light, about 2-7 s)
```
exec(style_juju_fn.py, {'PHASE':'b'}); exec(..., {'PHASE':'h'}); exec(..., {'PHASE':'w','EXPORT':KIT+'heroes/juju_fn.glb','SHOT':KIT+'preview/heroes/'})
same for style_moomoo_fn.py (phases b, h, w).
exec(style_tiger_fn.py, {'EXPORT':KIT+'heroes/tiger_fn.glb','SHOT':...})
```
Each script builds only in its own scene (style_juju, style_moomoo, style_tiger). Copy the GLBs to public/3d/models/.

## What they look like
- **Juju:**
  - long dark wavy hair with a middle part: a soft curtain plus flat wavy locks with curled tips, and locks over her
    shoulders in front;
  - big brown eyes with lashes and two highlights, soft brows, a small nose, red smiling lips, rosy cheeks;
  - her white long-sleeved top with a small scoop neck and cuffs, the long dark teal A-line skirt with folds, dark brown
    ankle boots;
  - hands with five fingers.
- **Moomoo:**
  - olive skin and chunky black curls;
  - a filled goatee cut from his own face surface, thick brows, a smile;
  - the light-blue shirt with collar, placket, buttons, chest pocket and a white-diamond / dark-red dot pattern, sleeves
    rolled to the forearm;
  - black belt with a silver buckle, dark jeans with turn-ups, navy skate sneakers with white soles, side stripes and
    laces;
  - the silver promise ring on his left ring finger.
- **Tiger:** a smooth chibi grey cat:
  - big shiny eyes with a green glint, pink nose and blush, a "w" mouth, whiskers;
  - ears with pink insides and light tips, cheek fluff, a nape ruff, a layered pale chest ruff;
  - round paws with pink toe beans, a plume tail;
  - forehead stripes;
  - a thin ink outline.

## Tested
Built-in browser, own tab, githack ?dbg, hidden pane, frames stepped by hand.
- **Silicon Oasis, day:** both bodies bound and animating: idle, his walk, crouch pose in the tiger scene. Hands now
  ride on the hand bones.
- **Night:** both bodies are lit by the lamps.
- **Look switching:** Cartoon → Bright → Cartoon swaps both bodies and Tiger both ways. The originals come back with
  no extra meshes.
- **Tiger:** `a2TigerSet(true)` with Cartoon on shows the cartoon Tiger with its outline, and it swaps back.
- `#dbg` stayed empty.
- **Not checked in depth:** a full anniversary stage, the latte/bench cutscenes (sceneBench returned at once at my test
  spot), and driving (her body is hidden while she drives, as before).

## Rough edges
- Both heads sit on a fairly long neck for cartoon proportions, because the bodies follow the real skeletons.
- Her fingers are straight in the bind pose and can look stiff.
- Moomoo's goatee edge is a little jagged (cut from triangles). His shirt pattern dots are separate little chips.
- Tiger's eye glint could be cleaner. Ears are still large.
- The far-LOD crowd "moomoo" NPC (if any is spawned) is not cartoon.
- Juju and Moomoo look different from the cartoon crowd in a few details. The crowd has bigger heads and no fingers.
