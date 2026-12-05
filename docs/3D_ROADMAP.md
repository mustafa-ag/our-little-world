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

- Places in 3D: Silicon Oasis, Downtown Dubai, Damac Lagoons (OSM has no buildings there yet, so townhouses are generated along the real streets), Dubai Marina (bonus).
- Quests that work end to end: `q_date` (coffee from Dubai Mall), `q_flowers` (flowers for Mama), `q_residences`.
  Supported step types: talk, visit, interact, collect. Quests that need other step types or places show as "coming soon".
- People are placeholder figures with name tags until real models exist.

## Next steps (in order)

1. **People models.** Make Moomoo, Mama, Baba, Fadwa, Nour, Hazel, Rhiannon and Chloe in Meshy with the same Mixamo rig and Idle/Walk/Talk animations, export GLB, and swap them in for `personMesh()`.
2. **More places.** Run `process_osm.py` for every location in `src/game/data/locations.ts` (Yas Island, Abu Dhabi City, Corniche, Saadiyat, Hudayriyat, Dubai Hills, Westminster, West End, Edinburgh Old Town and Dean Village, Oadby, Frankfurt, Amman) and add them to `PLACES` in `index.html`. Add their interact targets to `INTERACT`.
3. **More step types.** takePhoto, giveItem, buyItem, equipOutfit, playMinigame (coffee, shopping spree, family safe), driveWithPassenger, receiveMessage, discoverMemory.
4. **Interiors.** Her home (decorate), the mall, the café.
5. **Cars.** A realistic car from Meshy, spinning wheels, engine sound.
6. **Atmosphere.** Day and night skies, music, ambient sound, pedestrians.
7. **Phone.** Test on her iPhone, tune the Fast mode, add the 3D page to the PWA so it installs like the 2D game.

## Prompt for Claude Code

> Read docs/3D_ROADMAP.md and public/3d/index.html. Continue the 3D version of Our Little World on the `claude/3d-world` branch, starting with step 2 (more places) for Abu Dhabi: build Yas Island, Abu Dhabi City and Saadiyat with tools/3d/process_osm.py, add them to PLACES and INTERACT, make Baba's quests playable, test in a browser, and commit.
