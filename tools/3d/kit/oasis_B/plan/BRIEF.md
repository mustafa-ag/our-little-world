# Silicon Oasis (dubai_oasis), style B: brief

Replaces `models/dubai_oasis_fn.glb` (first Cartoon pass) for Look = Cartoon. Bright and Realistic keep the old city.
Look: `assets_plan/style_B/BRIEF.md` (approved). Plan: section 3 of `assets_plan/NEXT_PLACES.md`. Exact sizes: `parts.json`.
Data: `kit/oasis_B/data.json`, taken from the running game (footprints, roads, 765 solids, lamp and palm spots, café, shelter).

**This is the first thing Juju sees.** The start view (third person behind her, 22 m from the tower doors) and the opening
shot (camera at local (-6, 61), y 22, looking at the tower at y 18) get the most detail.

No photos of the real SO2 or Saddle café exist here. Everything below that is not a footprint, a height or a name from the
game's data is OUR design, not a claim about the real buildings.

## Locked by gameplay
- SO2 solid 34 x 26 m, h 40, at CR (-67.09, -40.52), rot .7873. Nothing walkable-looking inside it.
- `groundAt`: .45 for |lx| <= 10.54 and lz 13..20, ramp to 0 at lz 21.65; 0 everywhere else.
- Planters 3 x 8.5 m at lx +-12.24, lz 13.25..21.75, h .8. Canopy columns .5 x .5 at lx +-10.2, lz 19.35..19.85, h 5.
- Café solid 12.4 x 8.4, h 4.4 at (-60.64, 8.26) rot -3.01. Café local z 4.2..11.5 stays walkable (tables at (+-2.6, 6.4 / 9.6)
  and pots at (+-5.4, 4.8 / 11) as the game has them). Coffee minigame spot: café local (0, 5.2). Keep clear.
- Moomoo stands at SO2 local (1.2, 15.2), y .45. Keep 1 m clear round him.
- Collision is not changed at all: every palm stays on its .7 m solid, cars stay, 765 solids before and after.

## Look
- **SO2:** warm sand stone podium with a deep glazed lobby (a real room behind clear glass: marble, slatted wood wall, a curved
  stone and wood reception desk, pendant lamps, sofas), brass revolving door, timber-lined canopy with downlights and lit letters.
  Tower: cream slabs with rounded corners, deep balconies with glass rails and planting, teal fins, a glass centre spine; a tall
  stone crown frame with big lit SO2 letters inside the opening shot, roof pergola and palms above.
- **Forecourt:** pale marble-and-sand paving with brass inlay on the .45 platform, a low ramp, stone planters with palms and flowers.
- **Saddle:** a warm oak board-and-batten pavilion with a dark green stripe awning, lit sign, counter, espresso machine, deck,
  four parasol tables, string lights.
- **Town:** family villas (3 storeys, sand / cream / blush, terracotta hips or roof terraces), mid-rise homes with stacked
  balconies and shops with awnings, two faceted "Binghatti" blocks as landmarks, a supermarket, three far towers.
- Paving slabs, asphalt with kerbs and dashes, bright lawns, deep green palms.

## Budget (phone, Fast)
Place drawn at the start view <= 150k triangles, GLB <= 4 MB, <= 80 draw calls of our own.
SO2 <= 25k, café <= 14k, ground <= 25k, hero neighbours <= 40k, villas <= 35k, far <= 15k, props instanced with LODs.

## Order
data -> ground + forecourt -> SO2 podium/lobby -> SO2 tower/crown -> café -> neighbours -> villas/far -> planting + furniture ->
export + hook. A backup `blend/oasis_v###.blend` after each part, numeric checks each time, a few small renders.
