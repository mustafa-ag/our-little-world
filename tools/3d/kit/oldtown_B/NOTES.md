# Edinburgh Old Town, style B: notes for HANDOFF.md

- **Files.** Hook `tools/3d/v20/edinburghb_v20.js` (loads after `edinburgh_v20.js`, re-registers `fnPlace('edinburgh_oldtown')`,
  reuses its `eoKeep`). Model `public/3d/models/oldtown_B.glb`. The old `edioldtown_fn.glb` and `edinburgh_v20.js` are untouched:
  delete `edinburghb_v20.js` and rebuild to go back. Build scripts: `kit/oldtown_B/` (copied to `tools/3d/kit/oldtown_B/`).
- **Rebuild.** `kit/oldtown_B/all.sh` (all parts + GLB), `all.sh p2 p5` (some parts), `BL=--blend all.sh p9` also saves
  `blend/oldtown_v###.blend`. `run.sh <out> - --shots shots.json` = page + game test + contact sheet in `kit/preview/oldtown_B/<out>/`.
- **Packed blocks.** Every upright block and picture pane (walls trim, shopfronts, battlements, kerbs, steps) and all 7,660 windows
  are numbers, not meshes: raw bytes in the node `otB_data`, directory in `otB_inst`. `otbCell()` turns a map square into two
  meshes when she comes near and frees small squares behind her. This is what keeps the file near 4 MB.
- **Distances** (`OTB.R`): b/h always, m within 165 m, d within 46 m of the square. Props have 1 to 3 LODs (`otB_inst` d lists).
- **Shared kit.** Street trees and lamps of the shared kit are hidden here: ours stand on the same spots with far versions.
  Parked cars stay, but stop drawing at 150 m (they cost 170k triangles at the fountain); undo restores their distances.
  The same trick would help every other city.
- **Ground** (`p1`): one flat partition, no stacked layers. The setts, flags and lawn tiles come from the world position in the shader.
- **Night.** Facade window maps cover 16 x 16 windows before they repeat, each wall starts at a random phase. Castle is floodlit by
  its own texture as emissive map. Three warm lights follow the lamps/lanterns nearest to her, one sits on the fountain.
- **Gameplay.** Nothing in blds, groundAt, lands, people, markers or EDC changes: see the locks in `BRIEF.md`.
- **Castle gate.** The game's gate point is 22 m inside the plateau, so the gatehouse stands where the ramp's line crosses the edge
  (130, 14) and visual steps follow the real walking height there.
- **Measured (`--fast`, 22 Dec 2026).** Spawn view 215k triangles / 139 calls (was 717k / 152). Busiest of six spots: 274k / 186.
  GLB 3.85 MB. blds 851, bldsum 502961.97, groundsum 172130.21, heist path: same as before the change.
- **Known weak.** Crag is a flat slope with painted relief (kept within ~1.7 m of the walking height). Big empty paving between the
  gardens and the Royal Mile comes from the game's land data. Upper storeys above 9.5 m and all far facades are painted windows.
  Bright/Realistic were only checked for switching, not changed.
