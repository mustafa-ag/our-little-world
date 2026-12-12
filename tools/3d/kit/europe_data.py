"""Prepares the data the europe Cartoon builders need (run in the repo, not in Blender):
   python3 tools/3d/kit/europe_data.py <place> <out.json>
It repeats what the game's prepareXxx(city) does to city.buildings (landmarks taken out, heights changed), so the
cartoon buildings sit on exactly the footprints the game uses for collision (blds: outer ring, height h + y0)."""
import json, sys, math, re, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', '3d')

def centroid(r):
    return [sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)]

def foot_ang(r):
    best, ang = 0, 0
    for i in range(len(r)):
        a, b = r[i], r[(i + 1) % len(r)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > best:
            best, ang = L, math.atan2(b[1] - a[1], b[0] - a[0])
    return ang

def in_poly(x, z, poly):
    ins = False
    for ring in poly:
        n = len(ring)
        j = n - 1
        for i in range(n):
            xi, zi = ring[i]; xj, zj = ring[j]
            if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
                ins = not ins
            j = i
    return ins

def take(city, rx):
    for i, b in enumerate(city['buildings']):
        if re.search(rx, b.get('n', ''), re.I):
            b = city['buildings'].pop(i)
            return {'c': centroid(b['p'][0]), 'ang': foot_ang(b['p'][0])}
    return None

def westminster(city):
    out = {}
    out['bigben'] = take(city, r'^elizabeth tower$')
    out['victoria'] = take(city, r'^victoria tower$')
    out['eye'] = take(city, r'london eye')
    G = re.compile(r'palace of westminster|westminster hall|st\.? stephen|parliament|jewel tower|chapter house|westminster abbey|st margaret|supreme court|portcullis|church house|middlesex|methodist central', re.I)
    for b in city['buildings']:
        if G.search(b.get('n', '')):
            b['v'] = 13
            b['h'] = 34 if re.search('abbey', b['n'], re.I) else 26 if re.search('palace|westminster hall', b['n'], re.I) else max(b['h'], 18)
    # Westminster Bridge parapets: same walk as placeLondon (3 m steps along road lines, off the land)
    rails = []
    for r in city['roadLines']:
        p = r['p']
        for i in range(len(p) - 1):
            a, b = p[i], p[i + 1]
            dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz)
            if l < 1:
                continue
            nx, nz = -dz / l, dx / l
            s = 0.0
            while s < l:
                x, z = a[0] + dx * s / l, a[1] + dz * s / l
                if not any(in_poly(x, z, L) for L in city['land']):
                    for sd in (-1, 1):
                        rails.append([round(x + nx * (r['w'] / 2 + .4) * sd, 2), round(z + nz * (r['w'] / 2 + .4) * sd, 2),
                                      round(-math.atan2(dz, dx), 4), 1 if round(s / 3) % 6 == 0 else 0])
                s += 3
    out['rails'] = rails
    return out

def westend(city):
    # placeLondon 'we': the Soho Square hut stands at the centre of the lawn nearest her arrival, turned to its longest edge
    sp = city['spawn']
    best, bd = None, 1e9
    for g in city['grass']:
        c = centroid(g[0])
        d = math.hypot(c[0] - sp[0], c[1] - sp[1])
        if d < bd:
            bd, best = d, (g, c)
    out = {}
    if best and bd < 90:
        out['hut'] = {'c': best[1], 'ang': foot_ang(best[0][0]), 'ring': best[0][0]}
        out['spawn_game'] = [best[1][0], best[1][1] - 12]
    return out


AMMAN_RT = {  # read from the running game (prepareAmman/placeAmman work them out from the hill they build at runtime)
    'temple': {'c': [-167.5, 83.1], 'ang': -0.2526, 'y': 36}, 'umayyad': {'c': [-238.8, -100.2], 'ang': -2.056, 'y': 36},
    'church': {'c': [-144.8, -3.6], 'ang': 0.2, 'y': 36}, 'th': {'c': [250.6, 327.9], 'rot': -2.1004, 'R': 55, 'r0': 12.1, 'hh': 22, 'tiers': 34},
    'odeon': {'c': [308, 232.8], 'rot': -0.543, 'y': 4}, 'flag': [-103.1, 88.3], 'flagY': 36, 'spawn_game': [-222.9, -70.1],
    # buildings on the slope: centroid -> (y0, h) after prepareAmman
    'slope': "-228.6,43.6,36.00,16.00;1.1,23.3,1.36,21.96;-105.3,134.1,13.60,25.90;-151.2,164.6,3.32,23.81;-168.6,168.2,2.07,19.24;-187.3,170.9,1.22,16.13;-144.8,-3.6,35.76,7.24;-145.0,62.2,36.00,7.00;-225.4,-38.8,36.00,7.00;279.8,368.9,14.88,16.82;295.3,381.9,20.20,10.55;-111.1,141.4,15.20,23.30;-122.1,143.0,23.09,15.42;-119.0,132.1,30.11,12.50;-107.1,149.0,10.16,13.71;342.1,347.5,7.58,16.86;339.5,339.4,8.58,18.27;362.9,369.7,0.23,9.57;365.4,334.6,1.75,8.71;357.9,330.9,3.17,11.97;207.7,378.7,7.00,18.18;333.9,383.2,5.86,13.23;223.2,43.3,0.85,12.36;213.0,47.8,2.61,14.49;-95.9,90.2,36.00,7.00;115.2,-0.8,4.59,18.93"}


def amman(city):
    pois = city.get('pois', [])
    poi = lambda rx: next((p for p in pois if re.search(rx, p['n'], re.I)), None)

    def take_near(rx, near):
        bi, bd = -1, 1e9
        for i, b in enumerate(city['buildings']):
            c = centroid(b['p'][0])
            ok = bool(re.search(rx, b.get('n', ''), re.I))
            d = math.hypot(c[0] - near[0], c[1] - near[1]) if near else 0
            if (ok or (near and d < 30)) and d < bd:
                bd, bi = d, i
        if bi >= 0:
            city['buildings'].pop(bi)
    for rx in ('temple of hercules', 'umayyad', 'roman theat', 'odeon'):
        p = poi(rx)
        take_near(rx, p['c'] if p else None)
    sl = {}
    for e in AMMAN_RT['slope'].split(';'):
        x, z, y0, h = map(float, e.split(','))
        sl[(round(x, 1), round(z, 1))] = (y0, h)
    n = 0
    for b in city['buildings']:
        c = centroid(b['p'][0])
        k = min(sl, key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1]))
        if math.hypot(k[0] - c[0], k[1] - c[1]) < 1.0:
            b['y0'], b['h'] = sl[k]
            n += 1
    out = {k: v for k, v in AMMAN_RT.items() if k != 'slope'}
    out['slope_matched'] = n
    return out


def frankfurt(city):
    # prepareFra: the Römerberg's stepped-gable and half-timbered houses leave the building list (the game draws them as
    # crafted houses; the cartoon ones are copied onto those at runtime), the Dom tower is crafted, churches get v=15
    sq = [38, 0]
    step = re.compile(r'^(haus zum römer|alt-limpurg|haus löwenstein|haus frauenstein|haus silberberg|haus zum goldenen schwan|klein-limburg)', re.I)
    poi_names = set(p['n'] for p in city.get('pois', []) if -40 < p['c'][0] < 210 and -110 < p['c'][1] < 135 and p['h'] <= 21.5)
    keep, out = [], {'sq': sq, 'houses': []}
    for b in city['buildings']:
        n = b.get('n', '')
        c = centroid(b['p'][0])
        a = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(b['p'][0], b['p'][0][1:] + b['p'][0][:1])) / 2)
        is_step = bool(step.search(n))
        is_fw = not is_step and n in poi_names and a < 320 and not re.search(r'kirche|church|chapel|kunsthalle|museum|markthalle|u-bahn|akademie|rathaus|parkhaus|dom|turm', n, re.I)
        if re.search(r'^dom tower$', n, re.I):
            out['dom'] = {'c': c, 'ang': foot_ang(b['p'][0])}
            continue
        if re.search(r'cathedral|nikolai|st\. paul|leonhard|liebfrauen|katharinen|catherine', n, re.I):
            b['v'] = 15
            if re.search('cathedral', n, re.I):
                b['h'] = max(b['h'], 26)
        if not is_step and not is_fw:
            keep.append(b)
            continue
        out['houses'].append({'c': c, 'type': 'stepgable' if is_step else 'fachwerk', 'name': n})
    # placesPreV16 (pvFraPre): the cathedral's nave is crafted too
    for i, b in enumerate(keep):
        if re.search(r'imperial cathedral|kaiserdom|st\.? bartholom', b.get('n', ''), re.I):
            out['nave'] = centroid(keep.pop(i)['p'][0])
            break
    city['buildings'] = keep
    return out


def oadby(city):
    # prepareOadby: St Peter's is the church (v 13, h 11); low buildings are all 7.4 m
    for b in city['buildings']:
        if re.search(r'^st peter$', b.get('n', ''), re.I):
            b['v'], b['h'] = 13, 11
        elif b['h'] <= 8:
            b['h'] = 7.4
    return {}


PLACES = {'leicester': ('city_oadby.json', oadby), 'germany': ('city_frankfurt.json', frankfurt), 'amman': ('city_amman.json', amman), 'westminster': ('city_westminster.json', westminster), 'westend': ('city_westend.json', westend)}

if __name__ == '__main__':
    place, dst = sys.argv[1], sys.argv[2]
    f, prep = PLACES[place]
    city = json.load(open(os.path.join(ROOT, f)))
    extra = prep(city)
    bl = []
    for b in city['buildings']:
        bl.append({'r': b['p'][0], 'h': max(4, b['h']), 'y0': b.get('y0', 0), 'n': b.get('n', ''), 'v': b.get('v')})
    data = {'place': place, 'spawn': city['spawn'], 'buildings': bl, 'land': city['land'], 'water': city['water'],
            'roads': city['roads'], 'grass': city['grass'], 'roadLines': city['roadLines'], 'half': city['half']}
    data.update(extra)
    if place == 'westminster':
        data['spawn_game'] = [177.506, -22.108]   # placeLondon moves her onto the bridge
    json.dump(data, open(dst, 'w'))
    print(place, 'buildings', len(bl), 'hsum', sum(b['h'] for b in city['buildings']), {k: (len(v) if isinstance(v, list) else v) for k, v in extra.items()})
