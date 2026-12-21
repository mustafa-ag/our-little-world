# Kite Beach (kite_beach_in), style B: brief (22 Dec 2026)

Look = Cartoon only. Line numbers: `wt/kite/public/3d/index.html` as built from 52cf08b (before our hook).

## Who uses this place
Only the anniversary, stage 1. It cannot be reached from the Map (`interior:1`, 6173; `OUTDOOR` filters it out, 7935). No quest, heart, person or
other mission points to it. Stage 0 turns night on (`annivNight` 4891, called 6379) and nothing turns it off, so **she normally sees this beach at
night**: night has to be as beautiful as day.

## Gameplay locks (must not change)
| What | Where | Value |
|---|---|---|
| place build | `a2BuildBeach` 6184-6205, through `buildHome` 6176 | clears the city, hides `water` and `car` |
| walkable area | `lands`, 6185 | one flat rectangle x -30..30, z -8..12. Nothing else is walkable |
| ground height | `groundAt`, 6177 | 0 everywhere |
| collision | `blds` | none: 0 solids, before and after |
| spawn | 6203 | (0, 0, -3), facing the sea (+z); camera yaw is whatever the last place left, so every direction can be the first view |
| car | `toggleCar`, 6178 | off here |
| stage start | `startBeach`, 6383; `enter`, 6372-6377 | waits for Moomoo and the anniversary kit, then dialogue `A2_TXT.beachHi` |
| hearts | `a2KitesBuild`, 6275 | 8 at (-12,-5) (-6,2) (0,7.5) (5,-1) (10,5) (15,9) (-15,4) (19,-4), 1.25-2.15 m up; their kites swing +-2.6 m at y 8-10.4 |
| wave | `a2WaveTick`, 6291 | period 7.5 s; front runs z 12 -> 5.2 (3.4-5.2 s) -> 12 (7.2 s); she is hit when z > front + .2. The picture must match `A2.wave.front` |
| wave objects | `A2.wave.foam/sheet`, 6194-6198 | moved every tick by the game: keep them alive, only hide them |
| end | `beachTick` 6384 -> `beachPhoto` 6387-6394 | scene at (P.x, min(P.z,6)): camera 3.6 m behind looking up at the sky over the sea, then 3.2 m in front looking back at the promenade ("Smile"); then stage 2, travel to Mama's |
| dialogue camera | frame(), `dlg.who` | 4.3 m to the side of her and Moomoo, so up to z -12.6 |
| walking camera | frame() | no solids, so it can be 2.5-16 m behind her: anything tall just outside the area can end up in front of the lens |
| old art | `a2FnBeach` 6206-6209 | loads `models/kitebeach_fn.glb` when Cartoon is on and *removes* the old props |

## What we do with the old hook
`kiteb_v20.js` replaces `a2FnBeach` with nothing and registers `fnPlace('kite_beach_in')`, whose `buildHome` wrapper (fn_core) already runs for this
place. The plain beach stays underneath, hidden, so Look switching now gives it back. The old GLB file stays in the folder.

## Design
Real-life idea: a pale beach with kite surfers, a wooden boardwalk with food kiosks behind it, a sail-shaped hotel out on the water, towers along the coast.
Everything is our own stylised design, no real logos or shop names.
- Sun: from the front right (over the sea and to the side), 36 degrees: her face is lit in the photo, the sea sparkles.
- Inside the walkable rectangle only flat or tiny things (towels, shells, starfish, seaweed line). Everything solid stands outside it.
- z -8.4..-10.6 loungers and parasols in pairs, palms; -11.2..-14.8 boardwalk (.30 high); -16..-21 four kiosks on a deck and KITE BEACH letters;
  behind that bushes, palms, low white houses, then towers up to 400 m away.
- Sides: lifeguard tower and board rack on the right (-x), volleyball net and a wooden pier with a palm hut on the left (+x). The coast bends forward
  on both sides, so towers stand beside the sea too.
- Sea: one shader, colour by distance from the shore, 3 breaker lines, lacy foam edge that follows `A2.wave.front`, wet sand behind it.
- Sky: show kites with moving tails, kite surfers sailing up and down.
- Night: bulbs over the boardwalk, lit kiosks, letters, pier lanterns, towers lit, moon path on the sea (soft, no hard glints), kites with small lights.

## Budget
Before: 68,935 triangles, 43 calls. Whole frame <= 350k on Fast (aim 250k), <= 190 calls, GLB <= 3.5 MB.
