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

## State, round 2 (22 Dec), all checks done on the final export
- phone_v20.js merged. This place's props set userData.phSkip=1 and are culled here (osbLod), right before every composer.render():
  90 test poses while turning and moving, 8,491 props that should be seen, 0 missing. On High the LOD distances are x1.7.
- Fast: start view 220-224k triangles / 129-133 calls (night 224k / 146); 8 directions 172-227k / 87-144; opening shot 243k / 137. GLB 2.7 MB.
  The heaviest view tried, high over the plaza, 322k / 165. (High, shadow pass included: 1.49M / 513.)
- Extra build steps: tiles2.py (plain python3: 16 shop fronts + night map, asphalt) and p6_palm.py (own palm, 4 levels).
  ORDER: p5_place.py deletes every osB_ prototype, so always run p6_palm.py after it.
- Plaza pattern (bands, walk, rosette, cafe frame) is a shader on dtB_promenade (osbPlaza in the hook): Blender renders do not show it.
- The cafe's point light is moved lower and further out while the B place is in (osbCafeLight), put back on undo.
- Passed: groundAt vs floor (1097 points, worst .05 = kerbs), Moomoo's spot, door, ramp, cafe spot, clear walks, Cartoon/Bright twice and
  Realistic (765 solids and 111 of 115 objects back each time, GPU buffers steady), High, startCine, day, night, dbg empty, no page errors.
- Coffee minigame: no quest in the 3D game starts it now, so it was started by hand at its own spot on the cafe deck and played to the win.
- To improve: umbrellas hide part of the menu from some angles; the shop fronts are flat pictures with modelled awnings.
