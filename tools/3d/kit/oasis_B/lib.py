# Oasis B: shared helpers. Everything from Downtown B's libraries (read only) with our own scene, data, backups and tiles.
# Use: L = {}; exec(open(KIT+'oasis_B/lib.py').read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
import os, json, math, random
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
exec(open(KIT + 'downtown_B/p7_lib.py').read(), globals())
SCN = 'oasis_B'
OS = json.load(open(KIT + 'oasis_B/data.json')); DATA = OS; SP = OS['sp']; CR = OS['CR']; CAFE = OS['cafe']
OTEX = KIT + 'oasis_B/tex/'
def _img(name, srgb):
    p = OTEX + name + '.png'; p = p if os.path.exists(p) else TEX + name + '.png'
    im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return im
TILES.update({'osB_villa0': ('villa0', 12.0, 10.8), 'osB_villa1': ('villa1', 12.0, 10.8), 'osB_villa2': ('villa2', 12.0, 10.8), 'osB_wall': ('wall', 1.8, 1.8), 'dtB_quay': ('stone', 1.0, 1.32)})
TILES['osB_shops'] = ('shops', 18.0, 24.0)
TROUGH.update({'osB_shops': .5, 'osB_villa0': .65, 'osB_villa1': .65, 'osB_villa2': .65, 'osB_wall': .62})
FACT.update({'osB_cream': ((.86, .76, .60), .55, 0, {}), 'osB_teal': ((.02, .30, .33), .4, 0, {}), 'osB_brass': ((.86, .56, .18), .3, .7, {}), 'osB_oakdark': ((.24, .11, .045), .5, 0, {}),
             'osB_rooftile': ((.56, .19, .08), .7, 0, {}), 'osB_sign': ((1.0, .74, .36), .4, 0, {'emit': 1.5}), 'osB_railglass': ((.35, .70, .74), .08, 0, {'alpha': .38}), 'osB_forest': ((.02, .16, .09), .55, 0, {}),
             'osB_blush': ((.80, .36, .20), .7, 0, {}), 'osB_ochre': ((.78, .44, .16), .7, 0, {}), 'osB_window': ((.05, .22, .30), .12, 0, {'coat': .4}), 'osB_dark': ((.035, .045, .06), .45, 0, {}), 'osB_sofa': ((.05, .30, .34), .85, 0, {}), 'osB_rug': ((.70, .24, .12), .95, 0, {}),
             'osB_windowlit': ((.30, .46, .50), .15, 0, {})})
MATS5 += [m for m in ['osB_villa0', 'osB_villa1', 'osB_villa2', 'osB_wall', 'osB_cream', 'osB_teal', 'osB_brass', 'osB_oakdark', 'osB_rooftile', 'osB_sign', 'osB_railglass', 'osB_forest', 'osB_blush', 'osB_ochre', 'osB_window', 'osB_windowlit', 'osB_dark', 'osB_sofa', 'osB_rug',
                      'dtB_paving', 'dtB_promenade', 'dtB_quay', 'dtB_asphalt', 'dtB_lawn', 'dtB_kerb', 'dtB_roadpaint', 'dtB_poolwater', 'dtB_rim', 'dtB_wood', 'dtB_lobby', 'dtB_litpanel', 'dtB_led', 'dtB_clearglass', 'dtB_steel', 'dtB_awning_cream', 'dtB_planter', 'dtB_soil', 'dtB_terracotta'] if m not in MATS5]
FACT.setdefault('dtB_planter', ((.86, .74, .56), .55, 0, {})); FACT.setdefault('dtB_soil', ((.10, .055, .03), .95, 0, {}))
PANE.update({'osB_villa0': (3.0, 4), 'osB_villa1': (3.0, 4), 'osB_villa2': (3.0, 4)})


def frame(o):
    """Local frame of a placed thing for B5: a = local x, b = local z (front positive), y up."""
    co, si = math.cos(o['rot']), math.sin(o['rot']); return ((o['x'], o['z']), (co, -si), (si, co))
def tw(o, x, z): co, si = math.cos(o['rot']), math.sin(o['rot']); return (o['x'] + x * co + z * si, o['z'] - x * si + z * co)
def tl(o, x, z): dx, dz = x - o['x'], z - o['z']; co, si = math.cos(o['rot']), math.sin(o['rot']); return (dx * co - dz * si, dx * si + dz * co)
FSO, FCA = frame(CR), frame(CAFE)
LOC = ((0, 0), (1, 0), (0, 1))                                       # identity frame: model at the origin, place() later


def save(tag=''):
    n = 1
    while os.path.exists(BLEND + 'oasis_v%03d.blend' % n): n += 1
    p = BLEND + 'oasis_v%03d.blend' % n; bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); print('SAVED', os.path.basename(p), tag); return p
backup = save
def say(**k): print('RESULT', json.dumps(k, default=str))
MATS5 += [m for m in list(FACT) + list(TILES) if m not in MATS5]      # every known material can be used in the B5 builder
