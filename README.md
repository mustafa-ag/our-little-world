# Our Little World

A cute top-down pixel life-sim, made as a gift. You play as her, exploring
little towns, doing sweet side quests, travelling a world map (Home/UAE,
London, Scotland, Countryside, Amman), changing outfits, driving the highway,
and building a life in your own home.

It's a web game that installs to an iPhone home screen (PWA) and feels like a
real app — fullscreen, offline-capable, no App Store needed.

## Run it

```bash
npm install
npm run dev
```

Then open the printed URL (e.g. http://localhost:5173). On your phone, use the
Network URL shown in the terminal (same Wi-Fi).

## Build / preview

```bash
npm run build     # outputs to dist/
npm run preview   # serve the production build locally
```

## Put it on her iPhone (no App Store)

1. Deploy `dist/` to any free static host (Netlify, Vercel, GitHub Pages, Cloudflare Pages).
   - Netlify quick way: drag-and-drop the `dist/` folder at https://app.netlify.com/drop
2. Open the deployed link in **Safari** on her iPhone.
3. Tap the Share button -> **Add to Home Screen**.
4. It installs an app icon and opens fullscreen. Progress saves on her device.

## Controls

- **Phone:** touch-drag the left side to move (virtual joystick). Tap **A** to
  interact / advance dialogue. **Map** opens the world map. **Fit** opens the wardrobe.
- **Laptop:** WASD/arrow keys to move, Space or E to interact.

## How to make it personal (edit these files)

Everything is designed to be easy to customise:

- `src/game/data/npcs.ts` — names, hair/skin/outfit colours, who lives where,
  and their dialogue. The player character is `her` (`PLAYER`).
- `src/game/data/quests.ts` — the side quests (steps, rewards, messages).
- `src/game/data/locations.ts` — the places, their themes, and world-map pins.
- `src/game/palette.ts` — colours and the wardrobe outfits.

## Tech

- [Phaser 3](https://phaser.io/) game engine
- [Vite](https://vitejs.dev/) dev/build
- TypeScript
- [vite-plugin-pwa](https://vite-pwa-org.netlify.app/) for installable/offline

All the pixel art (characters, tiles, buildings, landmarks, cars, furniture,
icons) is generated procedurally in code, so there are no external art assets to
manage. Swap in custom sprite sheets later if you want it to look exactly like
you two.

## 3D version (work in progress)

A realistic 3D take on the game lives in `public/3d/` (served at `/3d/` by `npm run dev`).

- Three.js, loaded from a CDN; no build step needed for this page.
- `models/her.glb`: her character (made in Meshy, rigged, with Idle/Walk/Run/Jump/Nod animations).
- `city.json`: Dubai Marina built from OpenStreetMap data (© OpenStreetMap contributors, ODbL).
- `sky.json` and `tex/`: the sunset sky and surface textures from Poly Haven (CC0).
- `tools/3d/`: the Blender and map-processing scripts used to make the assets.

Controls: WASD to run, Shift to walk, Space to jump, E to get in or out of the car, drag to look, scroll to zoom. On a phone, the left thumb moves and the right side looks around.
