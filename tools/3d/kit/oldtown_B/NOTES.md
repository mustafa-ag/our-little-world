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
  Parked cars are left to phone_v20.js now (round 2: my own 150 m car cut is gone).
- **Phone path (round 2).** My instanced props carry `userData.phSkip=1` (phone_v20 leaves them alone). `otbLod` does its own
  skipping with the phone code's view wedge (`phCone0`, `phIn`, `phShade` for tree/lamp shadows) only when `PH.on` (Fast);
  on High everything within the LOD distances is drawn and distances are x1.5. `otbLod` runs inside `composer.render`, so camera
  cuts and shots are always right. Test `kit/oldtown_B/flick.js`: pictures while turning vs the same view with skipping off.
- **Square building (round 2).** `otbCellJob` is a generator; `otbWork()` (from lookTick) builds the nearest waiting square for
  `OTB.ms`=1.5 ms a frame, starting `OTB.pre`=30 m before it shows. A camera jump of 25 m or more (travel, cuts) builds at once.
- **Shops (round 2).** 24 window displays (`shops.js`, atlas now 2048x1536): two per sign, chosen by the sign
  (`p2 shop()`: s(2n), s(2n+1)); the same sign is not repeated within 70 m. THE CLOSE CAFÉ became THE CHEESE CLOSE.
- **Crag (round 2).** `p3 rock()`: 423 columns x 27 rows, stepped blocks of 5-12 m with their own ledge heights, some ledges closed
  into tall faces, flat at the ramp. Faceted in the shader (`otbCrag`: tile per facet, grass on flat facets, moss streaks).
  Bushes on ledges (`cache/ledges.json` -> p5). Castle/fountain stone: `otbCalm` (blurred tile mix + large warm/cool patches).
- **Ground** (`p1`): one flat partition, no stacked layers. The setts, flags and lawn tiles come from the world position in the shader.
- **Night.** Facade window maps cover 16 x 16 windows before they repeat, each wall starts at a random phase. Castle is floodlit by
  its own texture as emissive map. Three warm lights follow the lamps/lanterns nearest to her, one sits on the fountain.
- **Gameplay.** Nothing in blds, groundAt, lands, people, markers or EDC changes: see the locks in `BRIEF.md`.
- **Castle gate.** The game's gate point is 22 m inside the plateau, so the gatehouse stands where the ramp's line crosses the edge
  (130, 14) and visual steps follow the real walking height there.
- **Measured (`--fast`, 22 Dec 2026).** Spawn view 215k triangles / 139 calls (was 717k / 152). Busiest of six spots: 274k / 186.
  GLB 3.85 MB. blds 851, bldsum 502961.97, groundsum 172130.21, heist path: same as before the change.
- **Known weak.** The crag's ledges are visual: walking height is still the game's smooth slope. Big empty paving between the
  gardens and the Royal Mile comes from the game's land data. Upper storeys above 9.5 m and all far facades are painted windows.
  Bright/Realistic were only checked for switching, not changed.
