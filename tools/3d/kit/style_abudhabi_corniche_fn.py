# The Corniche (abudhabi_corniche), style B ("Cartoon" in the game): the game's own map, rebuilt as a bright toy town:
# chunky buildings on the game's footprints (framed windows, sills, floor bands, striped shop awnings, cornices, roof
# units; ribbon-glazed towers), warm paved walks, lawns, roads with kerbs and dashes, a glossy shore, and the beach dressed
# with striped umbrellas, loungers, towels and lifeguard towers.
# Needs style_abudhabi_kit_fn.py and kit/data/city_corniche.json. SHOTS / EXPORT as in the other place scripts.
import bpy, os, json, math, random
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
_g = globals()
_g['LIB_ONLY'] = 1
exec(compile(open(os.path.join(KITD, 'style_abudhabi_kit_fn.py')).read(), 'style_abudhabi_kit_fn.py', 'exec'), _g)
city = json.load(open(os.path.join(KITD, 'data', 'city_corniche.json')))
sc = new_scene('style_abudhabi_corniche')
P = place_mats()
K = palette()
build_ground(city, P, base='paving')
build_buildings(city, P, seed=11)
beach_dressing(city, P, K, every=15, inland=9)
pontoons(city, P)
sp = city['spawn']
VIEWS = {'a': ((sp[0] - 25, 10, sp[1] + 25), (sp[0] + 20, 2, sp[1] - 20)), 'b': ((sp[0] + 30, 70, sp[1] + 120), (sp[0] + 60, 0, sp[1] - 80)),
         'c': ((sp[0] + 4, 2.2, sp[1] + 6), (sp[0] + 40, 6, sp[1] - 30))}
result = finish(sc, 'corniche', [], VIEWS)
