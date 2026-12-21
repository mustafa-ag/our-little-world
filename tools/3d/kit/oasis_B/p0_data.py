# Oasis B, part 0: the game's own numbers -> data.json.  python3 p0_data.py <base.json> <dump2.json>
import json, sys, math, os
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
e = json.load(open(sys.argv[1]))['evalfile']; o = json.load(open(sys.argv[2]))['evalfile']; C = e['city']
dump = json.load(open(KIT + 'nb_dump/dubai_oasis.json'))
cen = lambda r: [round(sum(p[k] for p in r) / len(r), 3) for k in (0, 1)]
sh = next(k for k in dump['kids'] if k['n'] == 'shelter')
D = {'sp': C['spawn'], 'CR': e['CR'], 'cafe': e['CR']['cafe'], 'shelter': {'x': sh['p'][0], 'z': sh['p'][2], 'rot': sh['p'][3]}, 'cine': e['cineFrom'],
     'L': [{'n': b['n'], 'h': b['h'], 'y0': b.get('y0', 0), 'r': b['p'][0]} for b in C['buildings']],
     'P': [cen(b['r']) for b in e['blist'] if b['h'] == 8], 'cars': [cen(b['r']) for b in e['blist'] if b['h'] == 1.6],
     'solids': [{'h': b['h'], 'r': b['r']} for b in e['blist'] if b['h'] not in (8, 1.6)][150:],
     'lamps': [s for c in o if c['mat'] == 'KitMat' and c['t'] == 'after_roofDetail' and c['list'] for s in [[m[12], m[14], round(math.atan2(m[8], m[10]), 3), round(math.hypot(m[0], m[1], m[2]), 3)] for m in c['list']]],
     'roads': C['roads'], 'roadLines': C['roadLines'], 'grass': C['grass'], 'pools': C['pools'], 'water': C['water'], 'land': C['land'], 'footLines': C['footLines'], 'half': C['half'], 'pois': C['pois']}
json.dump(D, open(KIT + 'oasis_B/data.json', 'w'), separators=(',', ':'))
print({k: len(v) if hasattr(v, '__len__') else v for k, v in D.items()})
