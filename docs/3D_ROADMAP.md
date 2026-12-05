# Our Little World 3D: roadmap and handoff

The 3D version lives in `public/3d/` (open `/3d/` with `npm run dev`). It is one HTML page with Three.js from a CDN, plus data and models next to it.

## How it fits together

- `public/3d/index.html`: the whole game: rendering, her character, places, people, quests, dialogue, travel map, saving (localStorage key `olw3d`).
- `public/3d/gamedata.json`: the story content, exported from the 2D game's TypeScript data so both versions share one source.
  Regenerate after editing `src/game/data/*`:
  `node --experimental-strip-types --import ./tools/3d/ts-resolve.mjs tools/3d/export-gamedata.mts`
- `public/3d/city_*.json`: real places built from OpenStreetMap by `tools/3d/process_osm.py`
  (`python process_osm.py <out_dir> <name> <lat> <lon> <half_size_m>`, needs `shapely`). Output: land, water, roads, buildings with heights, named places (`pois`) with a door point, spawn.
- `public/3d/models/her.glb`: her Meshy character, rigged (Mixamo skeleton), animations Idle, Walk, Run, Jump, Nod.
- `public/3d/models/props.glb` (Poly Haven lamp, café set, plant), `car.glb`, `sky.json` (Poly Haven HDRI packed as base64), `tex/` (Poly Haven CC0 textures).

## Built so far

- **All 20 places** from the 2D game are in 3D, built from OpenStreetMap: Silicon Oasis, Downtown, Damac Lagoons (generated townhouses on real streets), Sheikh Zayed Road, Dubai Hills, Yas Island (Yas Acres), Noya, Yas Mall, Abu Dhabi City (ADNOC HQ), the Corniche, Saadiyat, Hudayriyat, Westminster, West End, Edinburgh Old Town, Dean Village, Heriot-Watt, Oadby, Frankfurt, Amman, plus Dubai Marina as a bonus and her apartment (1701) as an interior.
- Regional looks: palms and Gulf facades in the UAE, brick and trees in England, grey stone in Edinburgh, pastel plaster in Frankfurt, limestone in Amman.
- **All 17 quests are playable.** Step types: talk, visit, interact, collect, takePhoto (real screenshot as a polaroid), playMinigame (coffee timing, shopping spree, Grandma's safe), giveItem, buyItem, decorate.
- Shop with coins, home decorating (sofa, plant, lamp, rug, TV, photo frame), memories list, night mode, synthesized music and city sound, camera that stays out of walls, saving.
- People are still placeholder figures with name tags.

## Next steps (in order)

1. **People models.** Make Moomoo, Mama, Baba, Fadwa, Nour, Hazel, Rhiannon, Chloe and Alya in Meshy with the same Mixamo rig and Idle/Walk animations, export GLB, and swap them in for `personMesh()`.
2. **A realistic car** from Meshy, with spinning wheels.
3. **Landmarks.** Burj Khalifa, Elizabeth Tower, Edinburgh Castle and the Grand Mosque are plain extruded shapes; replace them with proper models.
4. **Terrain.** Edinburgh and Amman are hilly but currently flat.
5. **Phone.** Test on her iPhone, tune Fast mode, add the 3D page to the PWA so it installs like the 2D game.

## Prompt for Claude Code

> Read docs/3D_ROADMAP.md and public/3d/index.html. Continue the 3D version of Our Little World on the `claude/3d-world` branch. Start with step 1: load the character GLBs in models/people/ (one per person id) in place of personMesh(), with Idle and Walk animations, test in a browser, and commit.
