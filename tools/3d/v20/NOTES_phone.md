# Area cars: phone setting (Fast), 21 Dec 2026

Code: `tools/3d/v20/phone_v20.js` (new; nothing else in the game code changed). Model: `models/kit_cars_lite_fn.glb` (137 KB, Draco, only
loaded when Graphics = Fast and Look = Cartoon). Active only then (`PH.on`); High, Bright and Realistic run the old code.

## What drew the triangles (start view, Fast, before)
Silicon Oasis 786k: place model ~205k; parked cars ~165k (41 of 43 were on the "far" level, which was 2.8k each because the far
detail mesh has MORE triangles than the middle one); kerb mesh 101k (one mesh for the whole town, always drawn); kit palms ~130k
(not doubled, but drawn for ~150 degrees round the camera while an upright phone sees ~30); traffic ~45k (cars behind the camera too);
grass tufts 31k (on a real phone 10k: the test Chrome counts as a desktop); lamps 31k; Juju + Moomoo 49k; people ~20k.
Yas and Leicester the same pattern; Leicester 2.17M: privet hedges 294k, far tree crowns 254k, tree trunks 140k (people_v20 maps the
far trunk to the middle one because the old kit used one geometry for both levels).

## What it does
1. Light cars, 3 levels (total with wheels): near ~4.3k (was 11k), from 15 m ~1.7k (was 4.3k), from 48 m ~0.7k (was 2.8k).
2. Instanced sets, the place models' own props and shared street pieces: only instances inside the camera's view + 8 degrees, or within 32 m, or whose shadow falls into view (phShade).
3. A lighter far tree crown (150 m+) and lamp (95 m+); far trunk fixed.
4. Kerbs through an index: in view only, straight runs merged from 45 m, none past 190 m.
5. People out of view skipped. LOD distances use the phone factor .72 also in the test Chrome.
`phTick()` runs just before each composer.render(), so camera cuts and `--shots` are right.

## Watch out
- A place's code may rewrite its instance lists any time (dtbLod, nbLayout do): phInst notices the changed version and starts from
  the new list. Don't change a SINGLE instance of a place prop with setMatrixAt while Fast is on: the list is packed to what is in view.
  Set `mesh.userData.phSkip=1` on a mesh that needs that.
- Turn everything off by hand: `phOff();PH.err=2` (back: `PH.err=0`).

## Build and test
`kit/cars_B/make.sh <n> <n+1>` (saves blend/cars_v<n>.blend, cars_v<n+1>.blend, the GLB and the game file); shapes from kit/style_cars_fn.py.
`python3 kit/cars_B/run.py <place> <tag> kit/cars_B/{breakdown,ab,func,func2}.js --fast`; pictures in kit/preview/cars_B.
