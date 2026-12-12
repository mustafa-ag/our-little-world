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

## v3 (third pass)
- **Moomoo's lower face:** the solid black block with an open mouth is gone. It is built in layers on the skin:
  - a faint stubble shade around the jaw;
  - a short, trimmed, dark brown chin beard that hugs the chin, with a lighter soft edge and a narrow soul patch;
  - a neat moustache made of two tapered strokes;
  - a closed, friendly smile: a soft lip line, a hint of upper lip and a fuller lower lip in natural tones.
  24,788 tris, 130 KB.
- **Tiger:** the green patches under the eyes are removed. Each eye now has a thin green iris ring and two white
  highlights. 17,786 tris, 80 KB.
- **Retest** (commit 3b3de8d, own tab):
  - an idle close-up of Moomoo in Downtown;
  - the anniversary stage 2 transform cutscene, with both heroes and the cartoon Tiger;
  - the Look switched Cartoon → Bright → Cartoon with the Tiger stage running: Tiger and both heroes swapped correctly.
  `#dbg` stayed empty.

## v2 (second pass)
- **Both:** the white forehead blotch was a specular highlight in the Blender preview material. Previews now use
  roughness .68, no coat and specular .35, and skin roughness is .72. Eye highlights sit inside the iris.
  Necks read shorter: the head sits lower, and his standing collar and her higher, smaller scoop neckline cover more.
- **Juju:**
  - the mouth is a small tapered smile (#b9485a) with a faint upper-lip hint, and the under-eye lines are gone;
  - the hair is fuller, with round tubular locks (12-sided) that have a soft wave and a curl at the tip;
  - a thin middle-parted fringe frames the face, and the front locks sit out at the cheeks instead of over the face;
  - her fingers curl in a relaxed way.
  - 24,390 tris, 138 KB.
- **Moomoo:**
  - about 260 small tight curls on a rounded hair mass, with no top knot;
  - the goatee is one smooth Catmull-Rom outline (moustache and chin joined) that ends at the chin;
  - the shirt print is tiny soft-white diamonds on an even staggered grid, with no dots;
  - 23,812 tris, 125 KB.
- **Tiger:** smaller ears (.082 x .09 x .058) set a bit lower, one clean highlight plus a small sparkle that is clear of a
  soft green glint. 17,204 tris, 78 KB.

## Tested (v2)
Built-in browser, own tab, githack ?dbg at commit 4022273. Frames were stepped by hand with real key events
(KeyW, ShiftLeft, Space and E). Dialogs and choices were answered through the real UI.
- **Walk, run and jump:** W and Shift, plus a Space jump that rose about 1 m. Her cartoon body animates.
- **Driving:** `nearCar()`, then `toggleCar()` in, drive with W, and out again. After getting out, the cartoon body is
  visible and her_mesh is hidden.
- **Anniversary stage 2, Mama's house:** played through from its real start (`S.got.anv2=2`, travel). The Mama
  dialogue, the transform cutscene (cartoon Tiger with outline), then the Tiger climb, steered with real input:
  - sofa, bookshelf, corner cabinet, dresser, cupboards;
  - all 5 fish treats;
  - the present picked up, carried down and given to Moomoo;
  - the stage then completes into Edinburgh.
  The Look was switched to Bright during the stage (the original Tiger came back) and back to Cartoon (the cartoon
  Tiger was rebuilt).
- **Anniversary stage 1, Kite Beach:** all 8 hearts caught with real input, then the beach cutscene (poses) and the
  photo were played.
- **Latte, Downtown, night:** stage 3 → kiosk → brew cutscene → carry the lattes along the bench path (real run/walk
  input; two earlier attempts failed on heat/spills as designed) → **sceneBench via its real trigger** → fountain
  show → charades answered through the buttons → quest completed. Look was switched to Bright and back to Cartoon in
  the middle of the scene.
- **Day and night:** Silicon Oasis day, Mama's house, Kite Beach day, Downtown night.
- `#dbg` stayed empty throughout.

## Rough edges (v2)
- Finger bones do not deform the cartoon hands (by design, for robustness), so posed hands, such as her hand to her
  mouth in the brew scene, show a relaxed open hand.
- In strong sun his near-black hair can read dark brown from some angles.
- The far-LOD crowd "moomoo" NPC (if any is spawned) is not cartoon.

## v1 notes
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
