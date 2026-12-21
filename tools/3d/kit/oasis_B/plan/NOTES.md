# Silicon Oasis, style B: notes for whoever picks this up

- Model: `wt/oasis/public/3d/models/oasis_B.glb`, hook `tools/3d/v20/oasisb_v20.js` (sorts after neighbourhoods_v20.js, before people_v20.js).
  The old `dubai_oasis_fn.glb` is still there; delete the hook file and rebuild to go back.
- Kit: `kit/oasis_B/` (copied to `tools/3d/kit/oasis_B/` on the branch). Order: p0_data.py (python), p0_setup, tiles, p1_land, p2_base
  (forecourt, lobby, canopy), p2_tower, p3_cafe, p4_town, p5_place (props), p9_export. Each opens the latest `blend/oasis_v###.blend`
  through `tools/agent_test/bl.sh` and saves the next number (p9 saves nothing). `shot.py` = quick renders.
- `kit/oasis_B/data.json` was read from the running game: 150 footprints, 493 palm solids, 316 lamps, roads. If the game data changes, redo it.
- Hidden while in: every cityGroup child made by the build steps listed in OSB_T (except lights). Kept: parked cars, traffic, people, missions.
- Collision: nothing of the game's removed. Added and tagged `osb` (removed on Look change): 4 flower beds, 6 benches, 2 forecourt planters,
  so blds = 765 + 12 = 777 in Cartoon, 765 in Bright.
- Sun az/el for this place only (OSB.az, OSB.el): from the east, so the front of SO2 is lit.
- Design, not fact: no photos were available. SO2's facade, lobby and crown, the cafe building and the diamond balconies on the two
  Binghatti blocks are our own invention on the real footprints and heights.
- Per-instance LOD + view cull in osbLod (refreshes on 1.5 m of movement or about 3 degrees of turn).

## State at the last commit (21 Dec)
- Fast, start view: frame 418-428k triangles (moves with traffic), 153 calls; before 792k / 138. The place itself about 135k; about 224k of the
  frame is parked cars + traffic, not touched here. GLB 2.46 MB.
- The fixed-camera shots of gametest.mjs do not refresh this place's props: use `kit/oasis_B/shots_game.sh <out> <shots.json>`.
- Collision, groundAt match (1097 points, worst .05 = kerbs), clear paths and Cartoon/Bright toggles passed on the build BEFORE the last export
  (kerb removed under the cafe deck, plain colours merged into osB_flat). On the last export only loading, dbg, page errors and the day
  pictures were checked: the re-run of the full check was stopped. Repeat it, and look at night once more, before merging.
- To improve: cafe light still makes a hot spot on the awning (the awning is now in osB_flat, so the roughness rule in the hook misses it);
  the far version of the forecourt planters is an orange lump in the opening shot; shop windows are one repeated texture; plaza paving is plain.
