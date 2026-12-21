# Our Little World 3D: handoff (10 Dec 2026)

A 3D gift game Mohammed ("Moomoo") is making for Jasmin ("Juju"). She plays on phone or iPad.
This note lets a new chat continue without the old conversation.

## Where things are
- Game: Three.js r0.170 single page, `public/3d/index.html` on branch `claude/3d-world` of this repo.
  Published as the Claude artifact "Our Little World 3D" (slug f86e1a3b-efc5-4abe-ad4f-78580960d4bf), last game version v17.
- The game file is built by a chain of Python patch scripts in `tools/3d/` (asserted string replacements; new code goes
  just before `// ---------- Story: people, quests, places`; functions are overridden by reassignment).
- Blender work lives on his Mac in `~/Pictures/InkDefenders3D/our-little-world-3d/kit/` (scripts mirrored in `tools/3d/kit/`).
  Never touch his Ink Defenders Blender file. Ask before downloads. Never type passwords or handle keys.

## Characters: decision made
After many tries (hand-sculpted, then MakeHuman/MPFB, then a CellCog image-to-3D test), the chosen route is **Avaturn**
(hub.avaturn.me): avatar from a selfie, exported as GLB. He signed in himself and exported his own avatar.
- `public/3d/models/avaturn_moomoo.glb`: dressed avatar, T-pose. 5 skinned meshes: `avaturn_body` (trimmed under
  clothes), `avaturn_hair_0`, `avaturn_hair_1`, `avaturn_shoes_0`, `avaturn_look_0` (outfit). 26.8k tris, 13 textures.
- `public/3d/models/avaturn_moomoo_idle.glb`: same, plus one animation `IdleV4.2(maya_head)`.
- `public/3d/models/avaturn_moomoo_body.glb`: full body only (18.2k tris), same skeleton.
- Skeleton: 52 joints, Mixamo names without prefix (`Hips`, `Spine`..`LeftHandIndex3`, `LeftToeBase`). The game's
  characters use `mixamorig:` names, so map by stripping the prefix. Height 1.84, Hips at y 0.967. No morph targets.
- Outfit changes: export another dressed avatar and swap `avaturn_look_0` / `avaturn_shoes_0` onto the same body.
- Other family members are NOT made yet in Avaturn. He wants: Mama (blonde, fair, glasses, black/blue clothes, shoulder
  wrap), Baba (fair Jordanian, clean-shaven, black hair), brothers Shan and Nor (college age, brown skin, short hair),
  sister Fadwa (a bit darker, slim, hijab, normal clothes), himself (olive skin, curly black hair, goatee, promise ring).
- Older attempts (kept, not in the game): `tools/3d/kit/hero_mama.py`, `hero_mpfb.py` (MakeHuman family builder),
  CellCog test model in `kit/cellcog/moomoo/`. MPFB add-on and several MakeHuman packs are installed in his Blender.

## What he asked for next
"Just use him for now, we start with missions":
1. Put the Avaturn Moomoo avatar into the game on the existing animations (strip `mixamorig:` when binding clips; drop
   non-hips position tracks if proportions fight; keep the old kit people as far LODs).
2. Start building missions (the game already has quests such as `q_flowers` with Mama in `dubai_damac`).
   Ask him what the first missions should be before designing them.

## Not verified
- Real frame rate on her phone. Avaturn face blendshapes (none in these exports). Whether Avaturn offers a hijab.

## Update, 10 Dec 2026 (late): v18
- `tools/3d/v18/` builds v18 from v17: `python3 tools/3d/v18/v18_patch.py <v17 index.html> <out> <moomoo glb url>`
  (repo copy: url `models/avaturn_moomoo_idle.glb`; artifact: its `/_blob/…` asset url, currently `/_blob/3b111e343009484be209f760f8ceb3aa`).
  Files, in load order: `core` (toon materials, limb poses, cutscene control), `moomoo` (Avaturn companion, animation
  retarget, grid A* pathing), `mission` (mission framework, Coffee Run), `combat` (swing, Bean Gang, Full Fat boss),
  `look` (Cartoon / Realistic), `scenes` (latte and bench cutscenes, charades), `mall` (Yas Mall interior, Baba's Card).
- Moomoo's avatar follows Juju everywhere. Missions start from Menu → Missions, or from the giver (Moomoo anywhere, Baba at Yas Acres).
- Old quests removed: `q_date`, `q_coffee_run`, `q_baba_card`, `q_baba_spree` (replaced by `q_coffee_run3d`, `q_baba_spree3d`).
- Cartoon look is the default (Menu → Look): toon characters, flat ground textures, brighter light, a screen filter.
  Buildings still use the v15 facade textures.
- **How to test** (no 3D in the cloud tools, and the artifact needs a Claude sign-in): push the branch, then open
  `https://rawcdn.githack.com/mustafa-ag/our-little-world/<commit>/public/3d/index.html?dbg` in the desktop app's browser pane.
  `?dbg` exposes `window.__ev(code)` (eval inside the game's scope) for driving and inspecting the game. The pane must be
  displayed for screenshots. Errors in the new code show as a red line bottom-left (`dbgNote`).
- Juju's model is short (head at 1.36 m) and her idle leans forward; that is her clip, not a bug.
- Next ideas he liked: Flowers for Mama, the Edinburgh jewel heist, food trucks at Hudayriyat. Family avatars still to make in Avaturn.
- `anniv` (loaded last): word fireworks (`fwSay(text)`, `fwBloom()`) and the mission "Happy Anniversary" (`q_anniv`).
  It starts by itself when the game is opened on 11 December (once per year per device, `S.got.anniv`), and is always
  in Menu → Missions. The sky lines are `ANV_SKY`, the memory lines `ANV_MEM`, the end cards `CARDS` in `sceneAnnivTrailer`.
  Flow: sky words (cutscene) → the rocket ride (`RK`, `rkStart/rkTick/rkStop/rkFire`) → he holds her, kiss, photo (no dance: he asked for it out) → her own
  fireworks → end cards → "Do not disturb" card. He asked for a sex scene; that was kept to the door-sign joke.
  The rocket ride replaced the falling hearts, which he found boring ("more fun than just chasing stuff"): the two of
  them ride a firework rocket on a set loop over the Downtown lake (`rkPlan` picks the widest loop that only passes
  over low things), she steers inside it, flies through six heart gates (each writes one `ANV_MEM` line in fireworks on
  the course ahead) and shoots rain clouds with Boom / F / jump. No fail state: a missed gate comes round again.
  Her own fireworks now always go up over the lake centre (`DTF.c`) and the camera turns to them (`FW.yawT`), because
  aiming them along her view put them inside buildings.
  Testing while the browser pane is hidden (it then runs ~1 frame a second): fake the clock and step frames by hand,
  `clock.getDelta=()=>{clock.elapsedTime+=.05;return .05}` then call `frame()` in a loop with `requestAnimationFrame`
  stubbed out for the loop.

### v18 missions added on 11 Dec (three agents in parallel, one file each)
- Build list is now core, moomoo, mission, combat, look, scenes, mall, anniv, flowers, trucks, heist (`V18_EXTRA=name,name` adds
  more for a trial build). New missions register themselves in `MQ_MENU` (mission_v18.js) and replace the old tap-style quest
  in their own `mqInject` wrapper.
- `flowers_v18.js` — "Flowers for Mama" (`q_flowers3d`, `MISSIONS.mama_flowers`, Damac Lagoons): gate cutscene → bees guarding
  three beds (watering can) → sprinkler valves → boss Abu Shawk (hit his seed pods back) → carry the bouquet through gusts →
  hug and tea cutscene. `flwCheat()` ends whatever is running, for testing.
- `trucks_v18.js` — "Food Trucks" (`q_trucks3d`, `MISSIONS.food_trucks`, Hudayriyat): catch the order flung from Smash Dash →
  run beside Saddle's hatch as it drives round → gulls dive at Moomoo's food tower (spatula) → boss Sheikh Seagull → cross the
  cycle track → picnic cutscene and photo. Layout is planned at runtime in `TK.plan`.
- `heist_v18.js` — "The Great Family Jewel Heist" (`q_heist3d`, `MISSIONS.jewel_heist`): moustache cutscene → Old Town at night,
  torch cones and bins → Fadwa's flat (`fadwa_flat_in`): fairy-light wires, creaky boards → the safe opened by stomping play-mat
  squares in order → boss Mr Whiskers (bat wool at him) → timed escape → Mama's garden cutscene at Damac.
  Jump to a stage: `S.active='q_heist3d';S.step=0;S.got.heist_stage=N;spawnQuestThings()`.
- Each agent left a node harness (fake THREE/DOM + autopilot) in `/home/claude/work/<name>/` in its session; those are not in the repo.
- Things learned: Juju's Idle clip turns her head and upper body a lot, so anything stuck to her head must use the Head bone's
  own axes (matrixWorld columns), not `ps.face` (the moustaches). His Avaturn rig has no `HeadTop_End`; its Head joint sits at
  lip height. Reaching her mouth with his hand via `scnAim` kept going over her head, so in the picnic he flicks the fry instead.
- The anniversary now ends with a P.S. firework ("I want my 500 AED btw" plus a winking face, `fwFace`), and day comes back when
  she leaves Downtown afterwards (`annivNight`).
- Not done yet: the other old tap-style quests (ADNOC x2, Apartment 1701, London, Westminster, Edinburgh girls, Nour, Chloe,
  Saadiyat, Make It Yours).


## Update, 11 Dec 2026 (evening): v19, the long anniversary
- He found the anniversary too short and asked for a much longer mission (25-30 min) with a fun boss, Juju turning into
  their cat Tiger (grey, long-haired; he showed a cute chibi standing-cat picture as the style), the world going bright and
  cartoony from then on, and a journey through their places: Kite Beach, Downtown, inside Mama's house, their Edinburgh trip.
- Build: `python3 tools/3d/v19/v19_patch.py <v18 index.html> <out> [kit url]` (adds `AS.ak`, the Menu text, and
  `tools/3d/v19/anniv2_v19.js` before the Story marker). It replaces `MISSIONS.anniv`; the v18 anniversary helpers
  (fireworks, intro scene, rocket ride, embrace scene, end cards) are reused.
- Models: made in Blender by `tools/3d/kit/build_anniv.py` (mirrored on his Mac in the kit folder; builds in its own scene
  `anniv_kit`, never touches other files) -> `public/3d/models/anniv_kit.glb`: `tiger` (parts tg_head, tg_arm_l/r,
  tg_leg_l/r, tg_tail1..3, animated in code), `haar` (Sir Haar the cloud boss: hr_frown, hr_smile, hr_brows), `hr_hail`,
  `kite`, `umbrella`, `sail`.
- Flow, stage in `S.got.anv2` (0 Downtown sky words · 1 Kite Beach: 8 heart charms under kites, waves every 7.5 s ·
  2 Mama's house (`mama_house_in`): Tiger transformation (`S.got.anv2t`), climb sofa -> bookshelf -> wall shelf -> cupboards
  (or counter/fridge), fish treats, 3 cups to knock off, robot hoover, bring the present down · 3 Edinburgh: 3 stops then
  Sir Haar (hail shadows, red-line swoop, hit while dizzy, 12 hp in 3 moods) · 4 Downtown: rocket ride, embrace and kiss,
  her 7 fireworks, end cards). All her text is in `A2_TXT`. The bright look is `a2Pop(on)` (an extra ShaderPass).
- Mission state keys on MS are prefixed `a2` (MS.cups belongs to the Coffee Run). The firework stall at 7/7 is fixed
  (ends 3.5 s after the 7th even if she keeps tapping). Photos continue whether she taps Keep it or Close (`a2Photo`).
- Tested end to end in the browser pane with ?dbg on branch claude/anniv-v19, then moved onto claude/3d-world.
- Menu → Look now cycles Bright (the older outlined cel look) → Cartoon (the new soft look, beta) → Realistic; he asked for those names and not to call it Fortnite anywhere in the game (`tools/3d/v19/lookfn_v19.js`, `FN`, `fnSet`). He chose
  "style B" (soft 3D shading, no ink, glossy sea, warm sun, punchy colour) from two Blender test renders of Kite Beach and
  wants it as an option, not a replacement. With Look = Cartoon (it was called Bright when first built), Kite Beach swaps in `models/kitebeach_fn.glb`, built by
  `tools/3d/kit/style_kitebeach.py` + `style_kitebeach_fn.py` (run the latter with PASS={'DUNE':.12,'NO_KITES':1,'NO_TIGER':1}
  and EXPORT=<path>; without EXPORT it renders previews). Next: the same treatment, place by place, ideally with free
  stylized asset packs (kenney.nl / quaternius.com are blocked from the cloud workspace; ask him to allow them or download
  through the browser on his Mac), then cartoon versions of Juju and Moomoo.

## Update, 12 Dec 2026: v20, the Cartoon look place by place (Mama's house done)
- Goal: every place gets its own Blender-built style-B version, swapped in only when Menu → Look = Cartoon (`FN.on`).
  Bright and Realistic keep the old version. Order he gave: Mama's house → Downtown Dubai (day and night) → Edinburgh Old
  Town → the apartment → every other place in gamedata.json → cartoon Juju and Moomoo, NPCs and cars. Show him a Blender
  render of each place and wait for his OK before building it fully. He wants proper shapes for every detail: no plain
  spheres or boxes standing in for things (a cushion is a puffy pinched cushion, a pot is turned, a leaf has a leaf shape).
- Build: `python3 tools/3d/v20/v20_patch.py <v19 index.html> <out> [mama house glb url]` (adds `AS.amh` and
  `tools/3d/v20/house_v20.js`). Full chain: `git show f6f42954…:public/3d/index.html > /tmp/v18.html`, then v19_patch.py,
  then v20_patch.py. (A shallow clone needs `git fetch --depth=1 origin f6f429542a4273ac9f185c0098d2387be82246bd` first.)
  Add the next places to the v20 folder as their own `<place>_v20.js` files, loaded by v20_patch.py.
- Mama's house: `tools/3d/kit/style_mamahouse_fn.py` builds scene `style_mamahouse` (renders to kit/preview/ with
  SHOTS='abcdefgh'; with EXPORT=<path> it applies bevels, joins meshes by material and exports) ->
  `public/3d/models/mamahouse_fn.glb` (1.4 MB, 72k tris, 58 meshes). The script works in GAME coordinates
  (G(x,y,z) = Blender (x,-z,y)), so the GLB goes in at the origin, unrotated. Shape helpers in it worth reusing for
  other places: `lathe` (turned pots, vases, kettles, legs), `tube` (stalks, handles, spouts), `cushion` (puffy pinched
  cushions), `leaf`, `extrude2d` (hearts, ears, clock hands), `curtain`.
- The front wall (with the door) is its own mesh `mh_front`; `lookTick` hides it while the camera is behind it (z > 5.7).
- A2_PLATS now matches the furniture: the deep wall shelf is a corner cabinet [-7.4,-4.6,-6.4,-2.7] plus a dresser
  [-6.4,-4.6,-4.6,-3.6] (top 2.75 for both, same jump gaps), and the sofa arms (.75) and four chairs (.5) are platforms.
  Cup 2 moved to z -4.05 and fish 3 to x -6.9 (in an `a2HouseThings` wrapper).
- Lights in the Cartoon house: a cool daylight point light at the big window, and warm ones by the sofa and the kitchen.
  The old orange point light and the orange window texture are gone in this look.
- Switching the look while inside swaps the room and leaves mission things in place (`fnSet` wrapper).
- Tested on claude/v20-mamahouse in the browser pane (githack ?dbg): the room loads, groundAt matches every platform,
  the fish, the cup, picking up the present, the un-Tiger scene and stage 2 → 3 all work, Look switching works both ways.
  Note: githack now shows an "External Content Notice" page first; click "Open the page". The pane was hidden, so frames were
  stepped by hand (see the v18 notes).
- Rough edges: the floor in-game is still quite warm under the Cartoon grade; the sun hardly makes a patch inside; the
  framed pictures are simple shapes, not real photos of them.
- Still open: the A2_TXT memory lines (ask him), where Juju plays (ask him), and asking him to allow kenney.nl and
  quaternius.com (or download through his Mac's browser) for NPCs, cars and the later places.

## Update, 12 Dec 2026 (evening): v20, every place has a Cartoon version
- Built by seven agents in parallel, each on its own branch, then merged by the lead. Each agent left notes in
  tools/3d/v20/NOTES_<agent>.md (what was built, how to rebuild, tests, rough edges). Read those before touching a place.
- Build: `python3 tools/3d/v20/v20_patch.py <v19 index.html> public/3d/index.html`. It loads fn_core_v20.js, house_v20.js,
  then every other *_v20.js in name order: abudhabi, downtown, edinburgh, europe, ground, interiors, neighbourhoods, people.
- Shared pieces:
  - fn_core_v20.js: `fnPlace(loc,{url,hide,put,undo})` registry; models swap in after buildCity/buildHome, old objects are
    hidden (never removed), and Look switching restores them.
  - neighbourhoods_v20.js gives the shared GLTF loader a Draco decoder (jsdelivr, same CDN as three.js); every gl.load waits
    for it (falls through if it fails). Most cartoon GLBs are now Draco.
  - people_v20.js: cartoon NPCs (incl. Mama, Baba, Fadwa, Shan, Nor looks), cars and street props, swapped globally.
    Places that test old palm/tree/kit geometry in hide() must use fnkOrigGeo(o).
  - ground_v20.js: with Look = Cartoon, roads get a medium neutral grey and paving gets big warm slabs (the region tint from
    streetV15 made roads navy-black under the grade). Bright/Realistic get the tint back.
- Places done: Mama's house, home (Apartment 1701), Yas Mall, Kite Beach (palms and sand fixed), Silicon Oasis, Damac
  Lagoons, Yas Acres, Noya, Hudayriyat (+ cartoon food trucks), Abu Dhabi Corniche, The Corniche, Saadiyat, Yas Mall outside,
  Downtown (day/night, rocket ride and fireworks checked), Sheikh Zayed Road, Old Town (pass 2), Fadwa's flat, Westminster,
  West End, Amman, Frankfurt, Oadby.
- Marina (marina_fn.glb) and Dubai Hills (hills_fn.glb, built by the lead from the downtown agent's style_hills_fn.py) are
  done too, hooked in downtown_v20.js; both tested in-game (load, Look switching, Marina at night).
- ground_v20.js also tones every cartoon model's own road material (/asphalt|road/ in the material name) to a neutral
  slate grey (the places' own models had strong navy roads).
- Dean Village (edidean_fn.glb) and Heriot-Watt (ediuni_fn.glb) are done too (edinburgh agent, same builder as Old Town,
  PLACE switch). Every place in PLACES now has a Cartoon version.
- Next candidates: Dean's river water still the game's own grey (make it glossy in Cartoon); phone performance check;
  cartoon Juju and Moomoo (needs his OK and photos); real A2_TXT memories; mall mission props and Mr Whiskers/Abu Shawk.
- Re-compressing a finished GLB: import it into a temp scene in Blender, export with Draco, then
  `python3 tools/3d/kit/glb_fixnames.py <original.glb> <draco.glb> <out.glb>` (Blender adds .001 to names; the game looks
  some up by name).
- Testing tips: open your OWN tab (tabs_create) — several agents share the pane. githack can stall on a fresh commit
  (gamedata.json took 38 s once): wait, it isn't a code bug. With the pane hidden, remove #load by hand after start and
  step frames with the clock stub. All agents share localStorage, so S.loc may point anywhere.
- Asset packs on his Mac (CC0): assets/kenney/<28 packs>, assets/quaternius/{downtowncitymegakit,stylizednaturemegakit,
  medievalvillagemegakit}. Agents ended up building everything in code; the packs are there for later.
- Rough edges collected from the agents: Old Town is still ~260k tris and its gardens look washed out in strong sun;
  Westminster's instanced detail doubles drawn triangles; West End GLB 3.4 MB; Silicon Oasis/Noya ~210k tris; Damac/Yas
  villas one or three designs; Oadby bays stick out up to 0.9 m past collision; mission props in the mall (bags,
  trolleys, Sale Rack) and Mr Whiskers/Abu Shawk are still the old simple shapes; framed pictures are not real photos.
- Never been measured on her phone: do that before calling it done.

## Update, 13 Dec 2026: cartoon Juju, Moomoo and Tiger (heroes_v20.js)
- With Look = Cartoon, Juju (juju_fn.glb), Moomoo (moomoo_fn.glb) and Tiger (tiger_fn.glb, the only outlined thing) swap in.
  Built by tools/3d/kit/style_{juju,moomoo,tiger}_fn.py + style_hero_lib.py, bound to the game's own skeletons (her mixamo rig,
  his 52-joint Avaturn rig; Tiger keeps the old part names/pivots), so every clip, pose and cutscene drives them.
  Notes and tests in tools/3d/v20/NOTES_heroes.md (walk/run/jump, driving, anniversary stages 1 and 2, latte + bench + charades,
  Look switching mid-scene, day and night all played through).
- v3 (13 Dec): Moomoo has a closed smile, neat moustache and short trimmed chin beard; Tiger has green iris rings and
  two highlights per eye. Known: finger bones don't bend the cartoon hands.
- He was asked for photos of their faces and hair to sharpen the likeness.

## Update, 13 Dec 2026: new art direction, style test (nothing in the game changed)
- New working rules are in `../CLAUDE.md` (project folder on his Mac): style options first, ortho refs, BRIEF.md +
  parts.json per asset, one part per script, numeric gap checks, baked textures, Draco, phone budget, his OK before merging.
- Target: his two refs in `../ref/` (map style + character style only). The kitdev and herodev branches stay unmerged (he
  rejected both looks); keep their instancing/LOD, shared-skeleton and ground fixes.
- Style test scene (street corner, building, palm, Juju stand-in from her.glb): built in Blender scene `style_test`,
  backups `../blend/style_test_v00{1,2}.blend`, looks in `../kit/style_test_looks.py` (OPT A clean painted, B textured
  stylized, C cel bands, D cel + ink). Renders in `../kit/preview/style_test/`. **He picked B** (spec:
  `../assets_plan/style_B/BRIEF.md`).
- Style B tiles: `../kit/style_B_tex.py` makes seamless 1024 px colour + normal tiles (wall, stone, paving, asphalt) from
  the same recipe as the procedural material, in Blender's numpy (block indices wrap, noise is FFT-filtered, so no
  seams; checked numerically). `../kit/style_B_apply.py` gives meshes world-scaled box UVs (metres ÷ tile size) and
  swaps those materials to the image tiles (PHONE=True: no normal maps). Baked and phone renders match the procedural B
  closely (`../kit/preview/style_test/optB_procedural_vs_baked_vs_phone.png`). Backup `../blend/style_test_v003.blend`.
  Ship colour tiles as JPG (the asphalt PNG is 1.2 MB).
- Next place in B: **Mama's house** (his pick). Blueprint in `../assets_plan/mamahouse/` (BRIEF.md, parts.json,
  TASK_1_shell.md), measured drawings from the game's own numbers in `../ref/mamahouse/*.svg` (`../kit/mamahouse_refs.py`).
  Proposed game change: extend the back-wall and left-wall A2_PLATS footprints to the walls (tops unchanged).
- Mama's house B, phase 1 (shell) built in Blender scene `mamahouse_B` by `../kit/mamahouse_B/` (lib, tiles, p1_floor,
  p1_walls, p1_trim, p1_window, p1_front, review). 16.6k tris; backups `../blend/mamahouse_v001-009.blend`; status and
  deviations in `../assets_plan/mamahouse/TASK_1_shell.md`. Not in the game yet.

### Mama's house B: phase 2 (kitchen) built (13 Dec 2026), not in the game yet
Blender scene `mamahouse_B`, scripts `kit/mamahouse_B/p2_*.py`, status and checks in
`assets_plan/mamahouse/TASK_2_kitchen.md`. Every Tiger platform top in the kitchen (counter .95, cupboards 3.45,
fridge 2.3, corner cabinet and dresser 2.75) and every cup/fish/present spot was checked by ray cast. House at 33.6k triangles.

### Mama's house B: phase 3 (living room) built (13 Dec 2026), not in the game yet
Scripts `kit/mamahouse_B/p3_*.py`, checks in `assets_plan/mamahouse/TASK_3_living.md`. Sofa, cushions, coffee table,
rug, built-in bookcase (147 books, 12 shared meshes), floor lamp. Every Tiger platform in the room checked with a ray
grid (sofa back and arms reshaped so the cloth stays within 4 cm of the flat platform tops). House at 50.8k triangles.

### Mama's house B: phase 4 (dining) built (13 Dec 2026), not in the game yet
`kit/mamahouse_B/p4_table.py`, `p4_chairs.py` (one chair mesh, 4 linked copies). All five dining platforms checked
(table 0.75, pads 0.50). House at 63.3k triangles. Details in `assets_plan/mamahouse/TASK_4_dining.md`.

### Mama's house B: phase 5 (props, plants, window view) built (13 Dec 2026), not in the game yet
Scripts `kit/mamahouse_B/p5_*.py`, details in `assets_plan/mamahouse/TASK_5_props.md`; third-party: Poly Haven
Potted Plant 02 (CC0), recorded in `assets_plan/LICENSES.md`. Window view is now a render of the style-B street.
All mission spots verified clear. Whole house 85.1k triangles. Next: phase 6 (light, bake, export, house_v20.js hook).

### Mama's house B: phase 6, in the game (13 Dec 2026, branch claude/v20-mamahouse-b, not yet on claude/3d-world)
- `public/3d/models/mamahouse_B.glb` (2.15 MB, Draco, 85,064 tris, 36 materials, two nodes `mhB_room` + `mhB_front`),
  exported by `kit/mamahouse_B/p6_prep.py` (leaf colour baked into its image, view as emissive) and `p6_export.py`
  (joined copy in scene `mamahouse_B_export`; colour images as JPEG copies, leaf PNG with alpha at 512; normal maps left
  out: phones skip them). v20_patch sets `AS.amh` to it; house_v20.js finds `mhB_front` (or the old `mh_front`).
- A2_PLATS: furniture against a wall now reaches the wall in every Look (counter, cupboards, fridge, dresser z0 -5;
  corner cabinet x0 -8, z0 -5; bookshelf x0 -8). Tops unchanged, mission items unchanged.
- The old `mamahouse_fn.glb` stays in models/ (unused unless AS.amh points to it).
- Pass 2 (fdbb588): soft clearcoat (≥ .35) set on load, kitchen light lower and forward (no glare dots). Anniversary stage 2
  played through on the test branch with simulated input (all platforms, 5 fish, 3 cups, present, un-Tiger, on to
  Edinburgh). Helper used: `__leg(x,z,jump)` steps frames steering toward x,z (forward = (-sin yaw, -cos yaw)).

### Downtown B (style B rebuild), started 20 Dec 2026, Blender only so far (nothing in the game yet)
- Blueprint: `assets_plan/downtown/BRIEF.md`, `parts.json`, refs `ref/downtown/*.svg|png` (kit/downtown_refs.py).
- Phase 1 ground done in Blender scene `downtown_B` (kit/downtown_B/p1_*.py, backups blend/downtown_v001–004):
  one flat partition (no stacked layers: the camera's 0.1/6000 depth range makes cm-apart surfaces flicker far away),
  coping + quay walls on every shore, pool rims; 57k tris. Details and checks in `assets_plan/downtown/TASK_1_ground.md`.
- Phase 2 mall done in Blender (kit/downtown_B/p2_*.py, backups downtown_v005–007): swept shell round L[76], 72 hero
  shopfront bays, pilasters, roof domes; 49k tris; collision line respected (see TASK_2_mall.md).
- Phase 3 entrance + Lakeside Coffee kiosk done in Blender (kit/downtown_B/p3_*.py, backups downtown_v008–009): 29k tris,
  inside the game's solids, latte cutscene space kept clear. The game's sun leaves the entrance front in shade: see
  TASK_3_entrance.md (Downtown needs its own sun azimuth, phase 9).
- Phase 4 promenade furniture done in Blender (kit/downtown_B/p4_*.py, backups downtown_v010–011): railing, lamps, benches, bins,
  each with a far LOD; 47.9k tris drawn. Spots in kit/downtown_B/cache/furniture.json replace the old dt rail/bench matrices
  (`dtfnRails`). The 0.5 m solids are the benches, not planters. Planters moved to phase 8. Details: TASK_4_furniture.md.
- Phase 5 Souk Al Bahar and west arm done in Blender (kit/downtown_B/p5_*.py, backups downtown_v012–016): arcades, two gates,
  towers, domes, wind towers; boardwalk, 2 ticket kiosks on the 7 m solids, 2 moored abras. 37.7k tris, Downtown total 223.7k
  of 300k. Collision unchanged. Details: TASK_5_souk.md.
- Phase 6 Burj Khalifa done in Blender (kit/downtown_B/p6_*.py, backups downtown_v017–018): same recipe as `buildBurj`, one
  outline per tier, 18.3k tris + far version 3.7k; Downtown total 242k of 300k. Beacon, haze and night notes for phase 9 in
  TASK_6_burj.md.
- Phase 7 city done in Blender (kit/downtown_B/p7_*.py, backups downtown_v019–020): 75 buildings on the collision outlines
  (kinds in cache/city.json) + The Address Downtown; 34.1k tris, Downtown total 276k of 300k. Facades are painted tiles:
  shrink to 512 px at export. Details: TASK_7_towers.md.
- Phase 8 started (p8_palms.py, p8_check.py, cache/plants.json): 497 palms + 53 round planters done in Blender; bushes and
  flowers from four Poly Haven CC0 plants (rebuilt leaves, vertex colours): 209 bushes, planter greenery, kiosk pots, 4 plaza beds
  (p8_bushes.py, p8_place.py; backups v021–023). Downtown 300.0k tris. Phase 9 adds their solids. Details: TASK_8_plants.md.

### Downtown B: phase 9, in the game (21 Dec 2026, branch claude/v20-downtown-b, not yet on claude/3d-world)
- `public/3d/models/downtown_B.glb` (2.80 MB, Draco 17-bit positions) from `../kit/downtown_B/p9_night.py` + `p9_export.py`
  (mirrored in tools/3d/kit/downtown_B/ with the cache JSON); hooked by `tools/3d/v20/dtb_v20.js`, which re-registers
  `fnPlace('dubai_downtown')` (loads after downtown_v20.js and reuses its lake code). `AS.dtb` can point elsewhere.
- Props are prototypes `P_<kind>_<lod>` + spots in node `dtB_inst` (extras), instanced with a per-instance LOD from the camera.
- Collision: the old 503 palm solids are swapped for B solids (planters, beds, pots, palms); restored on Look change (`dtbSolids`).
- Downtown's own sun while B is in (skyApply wrapper, `DTB.az`). Colours toned in dtbPut (the game blows pale stone out).
- The old `downtown_fn.glb` stays in models/ (unused for Downtown; SZR, Marina, Hills still use downtown_v20.js).
- Local testing: `.claude/launch.json` in the project folder serves repo/public on :8123 (faster than githack).
  Details, checks and weaknesses: `../assets_plan/downtown/TASK_9_game.md`.
- Later the same day: `p9_sign.py` (mall letters get dtB_signgold, lit at night), `p9_roof.py` (roof membrane tile, 82 skylights,
  walkways), Downtown sun at 28 degrees (`DTB.el`), far bushes at 120 m. GLB 2.97 MB. Backup blend/downtown_v025.blend.

- 21 Dec 2026: claude/3d-world fast-forwarded to 92485cb (Downtown B phase 9 + roof, lit letters, sun 28°) with his OK. Verified live on raw.githack (claude/3d-world): Downtown loads, el 28, blds 667, #dbg empty.
- 21 Dec 2026 (later): p10_night.py night maps span 4x4 / 8x8 tiles (DTB_NIGHTK), lawn shader variation (dtbLawn). GLB 3.11 MB. Test branch claude/v20-downtown-b.
- 21 Dec 2026 (later): flats-based night maps, irregular skylights, new grass tile, dtbUndo frees GPU buffers, sin-free lawn hash, env rebuild on Downtown sun change. Plan for next place: assets_plan/NEXT_PLACES.md.
- 21 Dec 2026 (later): phone trim: static split in 450 m squares (p9_export CELL), dtbDupKit hides old kit palms doubled under ours; start view Fast 498k -> ~360-384k, calls 139 -> ~190.
- 21 Dec 2026 (night): phone_v20.js + models/kit_cars_lite_fn.glb (Fast + Cartoon only): light car levels, only what the camera sees, far tree/lamp copies, kerbs in view. Start view Fast: Oasis 786k -> 376k, Downtown 381k -> 252k, Damac 1.62M -> 374k. All 6 missions start as before. Still > 400k: Leicester, Dean, West End, Old Town. Don't setMatrixAt single instances of place props while Fast is on, or set userData.phSkip=1. Notes: tools/3d/v20/NOTES_phone.md.
- 22 Dec 2026: Silicon Oasis style B: oasisb_v20.js + models/oasis_B.glb (2.7 MB), sources tools/3d/kit/oasis_B/ (plan/NOTES.md). Start view Fast 220k tris / 129 calls. blds 777 in Cartoon (12 extra solids: beds, benches, planters), 765 in Bright. Old dubai_oasis_fn.glb kept. gametest --shots does not refresh Oasis props: use kit/oasis_B/shots_game.sh.
- 22 Dec 2026: githack shows an 'External Content Notice' page to browsers that have not opened the link before (tap Open the page); automated tests of githack links must use the browser pane. GitHub Pages proposed, not enabled; saves are per origin (localStorage olw3d*), so a move needs a progress transfer.
- 22 Dec 2026: Damac Lagoons style B: outskirtsb_v20.js + models/damac_B.glb (2.8 MB), sources tools/3d/kit/damac_B/, notes assets_plan/damac/NOTES.md. Start view Fast 345k tris / 107 calls, blds 2139 unchanged. dmbWater(): lagoon roughness .24 at night (.05 by day and when undone), or the porch light glares as a square. Known, also in the old build: heist finale camera can sit in a wall from some approaches.
