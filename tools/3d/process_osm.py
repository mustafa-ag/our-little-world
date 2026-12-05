import sys, os, json, math, urllib.request, urllib.parse, time
D = sys.argv[1]
NAME = sys.argv[2] if len(sys.argv) > 2 else 'marina'
sys.path.insert(0, os.path.join(D, 'pylib'))
from shapely.geometry import Polygon, LineString, MultiPolygon, box, Point, mapping
from shapely.ops import unary_union, linemerge, split
import shapely

UA = {'User-Agent': 'OurLittleWorld/0.1 (personal game project)'}
LAT0, LON0 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (25.0805, 55.1400)
H = float(sys.argv[5]) if len(sys.argv) > 5 else 520
KX = math.cos(math.radians(LAT0)) * 111320.0
KZ = 110540.0
def xz(lon, lat):
    return ((lon - LON0) * KX, -(lat - LAT0) * KZ)

dlat, dlon = (H + 80) / KZ, (H + 80) / KX
S_, W_, N_, E_ = LAT0 - dlat, LON0 - dlon, LAT0 + dlat, LON0 + dlon
bb = f'({S_:.5f},{W_:.5f},{N_:.5f},{E_:.5f})'
bw = f'({LAT0-3*dlat:.5f},{LON0-3*dlon:.5f},{LAT0+3*dlat:.5f},{LON0+3*dlon:.5f})'
def overpass(q, path):
    if os.path.exists(path): return json.load(open(path))
    for attempt in range(5):
        for ep in ['https://overpass-api.de/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass.private.coffee/api/interpreter']:
            try:
                r = urllib.request.Request(ep, data=('data=' + urllib.parse.quote(q)).encode(), headers=UA)
                data = urllib.request.urlopen(r, timeout=150).read(); jj = json.loads(data)
                open(path, 'wb').write(data); return jj
            except Exception as e:
                print('retry', ep, str(e)[:80]); time.sleep(4)
    raise SystemExit('overpass failed')
mpath = os.path.join(D, 'osm_marina.json') if NAME == 'marina' else os.path.join(D, f'osm_{NAME}.json')
j = overpass(f'[out:json][timeout:120];(way["building"]{bb};relation["building"]{bb};relation["shop"="mall"]{bb};way["highway"]{bb};way["natural"="water"]{bw};relation["natural"="water"]{bw};way["leisure"]{bb};way["landuse"]{bb};way["natural"="beach"]{bw};way["natural"="sand"]{bb};way["golf"]{bb};relation["leisure"="golf_course"]{bb};node["natural"="tree"]{bb};way["natural"="tree_row"]{bb};);out body;>;out skel qt;', mpath)
cpath = os.path.join(D, 'osm_coast.json') if NAME == 'marina' else os.path.join(D, f'osm_coast_{NAME}.json')
if not os.path.exists(cpath):
    q = f'[out:json][timeout:60];way["natural"="coastline"]{bw};out body;>;out skel qt;'
    for attempt in range(4):
        try:
            r = urllib.request.Request('https://overpass-api.de/api/interpreter', data=('data=' + urllib.parse.quote(q)).encode(), headers=UA)
            data = urllib.request.urlopen(r, timeout=120).read(); json.loads(data)
            open(cpath, 'wb').write(data); break
        except Exception as e:
            print('retry coast', e); time.sleep(5)
c = json.load(open(cpath)) if os.path.exists(cpath) else {'elements': []}

nodes = {}
for e in j['elements'] + c['elements']:
    if e['type'] == 'node': nodes[e['id']] = xz(e['lon'], e['lat'])
ways = {e['id']: e for e in j['elements'] if e['type'] == 'way'}
rels = [e for e in j['elements'] if e['type'] == 'relation']

def coords(w):
    return [nodes[n] for n in w['nodes'] if n in nodes]

CORE = box(-H, -H, H, H)

# ---- sea from coastline ----
coast_lines = [LineString([nodes[n] for n in e['nodes'] if n in nodes]) for e in c['elements'] if e['type'] == 'way']
coast = linemerge(unary_union(coast_lines)) if coast_lines else LineString()
BIG = box(-1500, -1500, 1500, 1500)
pieces = list(split(BIG, coast).geoms) if (not coast.is_empty and coast.intersects(BIG)) else [BIG]
bcent = []
for w in ways.values():
    t = w.get('tags', {})
    if 'building' in t:
        cc = coords(w)
        if len(cc) >= 3: bcent.append(Point(sum(p[0] for p in cc) / len(cc), sum(p[1] for p in cc) / len(cc)))
segs_c = []
for e in c['elements']:
    if e['type'] == 'way':
        pts = [nodes[n] for n in e['nodes'] if n in nodes]
        segs_c += [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
def is_sea(p):
    q = p.representative_point(); best = None
    for a, b in segs_c:
        dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1
        t = max(0, min(1, ((q.x - a[0]) * dx + (q.y - a[1]) * dz) / L2)); px, pz = a[0] + dx * t, a[1] + dz * t
        d = (q.x - px) ** 2 + (q.y - pz) ** 2
        if best is None or d < best[0]: best = (d, a, b)
    if best is None: return False
    _, a, b = best
    cross = (b[0] - a[0]) * (q.y - a[1]) - (b[1] - a[1]) * (q.x - a[0])
    return cross > 0  # z axis is flipped vs latitude, so OSM 'land on the left' becomes cross < 0
sea = unary_union([p for p in pieces if is_sea(p)]) if len(pieces) > 1 else Polygon()
print('pieces', len(pieces), [round(p.area) for p in pieces], 'sea area', round(sea.area))

# ---- water polygons ----
water = [sea]
for e in j['elements']:
    t = e.get('tags', {})
    if e['type'] == 'way' and (t.get('natural') == 'water' or t.get('golf') in ('water_hazard', 'lateral_water_hazard')):
        cc = coords(e)
        if len(cc) >= 4: water.append(Polygon(cc).buffer(0))
    if e['type'] == 'relation' and t.get('natural') == 'water':
        outers = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m['role'] == 'outer' and m['ref'] in ways]
        inners = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m['role'] == 'inner' and m['ref'] in ways]
        from shapely.ops import polygonize
        op = unary_union(list(polygonize(unary_union(outers))))
        ip = unary_union(list(polygonize(unary_union(inners)))) if inners else Polygon()
        water.append(op.difference(ip))
water = unary_union([w for w in water if not w.is_empty]).buffer(0)
land = CORE.difference(water).buffer(0)

def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
def rnd(seq): return [[round(x, 1), round(y, 1)] for x, y in seq]
def pj(p):
    p = shapely.geometry.polygon.orient(p.simplify(0.3), 1.0)
    return [rnd(list(p.exterior.coords)[:-1])] + [rnd(list(i.coords)[:-1]) for i in p.interiors]

# ---- roads ----
WID = {'motorway': 22, 'motorway_link': 8, 'trunk': 18, 'primary': 15, 'primary_link': 7, 'secondary': 12, 'secondary_link': 7,
       'tertiary': 10, 'residential': 8, 'unclassified': 7, 'service': 5.5}
road_polys = []; road_lines = []; foot_lines = []
for w in ways.values():
    t = w.get('tags', {}); hw = t.get('highway')
    if not hw: continue
    cc = coords(w)
    if len(cc) < 2: continue
    ls = LineString(cc)
    if hw in WID:
        if t.get('tunnel') == 'yes': continue
        road_polys.append(ls.buffer(WID[hw] / 2, cap_style='round', join_style='round', quad_segs=4))
        if hw in ('primary', 'secondary', 'tertiary', 'residential', 'motorway', 'trunk') and ls.intersects(CORE):
            road_lines.append({'c': hw, 'w': WID[hw], 'p': rnd(ls.intersection(CORE).coords) if ls.intersection(CORE).geom_type == 'LineString' else rnd(cc)})
    elif hw in ('footway', 'pedestrian', 'path') and ls.intersects(CORE):
        foot_lines.append(rnd(cc))
roads = unary_union(road_polys).intersection(CORE).buffer(0)

# ---- surfaces ----
grass = []; sand = []; pools = []; greens = []
from shapely.ops import polygonize
for e in rels:
    if e.get('tags', {}).get('leisure') == 'golf_course':
        outers = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m['role'] == 'outer' and m['ref'] in ways]
        if outers: grass.append(unary_union(list(polygonize(unary_union(outers)))))
for w in ways.values():
    t = w.get('tags', {}); cc = coords(w)
    if len(cc) < 4: continue
    pg = Polygon(cc).buffer(0)
    if t.get('golf') in ('green', 'tee'): greens.append(pg)
    elif t.get('golf') == 'bunker' or t.get('natural') == 'sand': sand.append(pg)
    elif t.get('landuse') in ('grass', 'greenery') or t.get('leisure') in ('park', 'garden', 'pitch', 'golf_course') or t.get('golf') in ('fairway', 'rough'): grass.append(pg)
    elif t.get('natural') == 'beach': sand.append(pg)
    elif t.get('leisure') == 'swimming_pool': pools.append(pg)
grass = unary_union(grass).intersection(land).difference(roads) if grass else Polygon()
sand = unary_union(sand).intersection(land) if sand else Polygon()
pools = unary_union(pools).intersection(land) if pools else Polygon()
greens = unary_union(greens).intersection(land) if greens else Polygon()
trees = [[round(x, 1), round(z, 1)] for e in j['elements'] if e['type'] == 'node' and e.get('tags', {}).get('natural') == 'tree' for (x, z) in [xz(e['lon'], e['lat'])] if abs(x) < H and abs(z) < H]
for w in ways.values():
    if w.get('tags', {}).get('natural') == 'tree_row':
        ls = LineString(coords(w)) if len(coords(w)) > 1 else None
        if ls is None: continue
        for k in range(int(ls.length // 9) + 1):
            p = ls.interpolate(k * 9)
            if abs(p.x) < H and abs(p.y) < H: trees.append([round(p.x, 1), round(p.y, 1)])
golfholes = [rnd(coords(w)) for w in ways.values() if w.get('tags', {}).get('golf') == 'hole']

# ---- buildings ----
blds = []
for w in ways.values():
    t = w.get('tags', {})
    if 'building' not in t or t.get('building') in ('roof', 'construction'): continue
    cc = coords(w)
    if len(cc) < 4: continue
    pg = Polygon(cc).buffer(0)
    if pg.is_empty or not pg.intersects(CORE): continue
    h = None
    try: h = float(t.get('height', '').split()[0])
    except Exception: pass
    if h is None and t.get('building:levels'):
        try: h = float(t['building:levels']) * 3.4 + 4
        except Exception: pass
    if h is None: h = 7 if pg.area < 250 else (24 if pg.area > 20000 else 16)
    for p in polys(pg):
        blds.append({'h': round(h, 1), 'n': t.get('name:en') or t.get('name', ''), 'p': pj(p)})
from shapely.ops import polygonize
for e in rels:
    t = e.get('tags', {})
    if not ('building' in t or t.get('shop') == 'mall'): continue
    outs = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m.get('role') in ('outer', '') and m['ref'] in ways and len(coords(ways[m['ref']])) > 1]
    ins = [LineString(coords(ways[m['ref']])) for m in e['members'] if m['type'] == 'way' and m.get('role') == 'inner' and m['ref'] in ways and len(coords(ways[m['ref']])) > 1]
    if not outs: continue
    pg = unary_union(list(polygonize(unary_union(outs))))
    if ins: pg = pg.difference(unary_union(list(polygonize(unary_union(ins)))))
    pg = pg.buffer(0)
    if pg.is_empty or not pg.intersects(CORE): continue
    h = None
    try: h = float(t.get('height', '').split()[0])
    except Exception: pass
    if h is None and t.get('building:levels'):
        try: h = float(t['building:levels']) * 3.4 + 4
        except Exception: pass
    if h is None: h = 24 if pg.area > 20000 else 16
    for p in polys(pg):
        if p.area < 30: continue
        blds.append({'h': round(h, 1), 'n': t.get('name:en') or t.get('name', ''), 'p': pj(p)})

# ---- spawn near marina edge on a footway, close to center ----
marina = [p for p in polys(water) if not p.intersects(box(-H, -H, -H + 1, H))]
best = None
for fl in foot_lines:
    for pt in fl:
        P = Point(pt)
        if not land.contains(P) or roads.contains(P): continue
        if any(Polygon(b['p'][0]).buffer(1.5).contains(P) for b in blds): continue
        dw = water.distance(P)
        if 4 < dw < 14:
            dc = math.hypot(pt[0], pt[1])
            if best is None or dc < best[0]: best = (dc, pt)
if best is None:
    for fl in foot_lines + [r['p'] for r in road_lines]:
        for pt in fl:
            P = Point(pt)
            if not land.contains(P) or any(Polygon(b['p'][0]).buffer(2).contains(P) for b in blds): continue
            dc = math.hypot(pt[0], pt[1])
            if best is None or dc < best[0]: best = (dc, pt)
spawn = best[1] if best else [0, 0]

pois = []
for b in blds:
    if not b['n']: continue
    pg = Polygon(b['p'][0])
    c0 = pg.centroid
    ext = pg.exterior
    door = None
    for d in (3, 5, 8):
        ring = pg.buffer(d).exterior
        best_pt = None
        for k in range(48):
            pt = ring.interpolate(k / 48, normalized=True)
            if land.contains(pt) and not roads.contains(pt) and not any(Polygon(o['p'][0]).contains(pt) for o in blds):
                dd = Point(spawn).distance(pt)
                if best_pt is None or dd < best_pt[0]: best_pt = (dd, pt)
        if best_pt: door = [round(best_pt[1].x, 1), round(best_pt[1].y, 1)]; break
    pois.append({'n': b['n'], 'c': [round(c0.x, 1), round(c0.y, 1)], 'h': b['h'], 'door': door})
out = {'origin': [LAT0, LON0], 'half': H, 'land': [pj(p) for p in polys(land)], 'roads': [pj(p) for p in polys(roads)],
       'grass': [pj(p) for p in polys(grass)], 'sand': [pj(p) for p in polys(sand)], 'pools': [pj(p) for p in polys(pools)], 'greens': [pj(p) for p in polys(greens)], 'trees': trees, 'golfHoles': golfholes,
       'water': [pj(p) for p in polys(water.intersection(box(-1400, -1400, 1400, 1400)))], 'buildings': blds,
       'roadLines': road_lines, 'footLines': foot_lines, 'spawn': spawn, 'pois': pois, 'name': NAME,
       'attribution': 'Map data (c) OpenStreetMap contributors, ODbL'}
fn = 'city.json' if NAME == 'marina' else f'city_{NAME}.json'
json.dump(out, open(os.path.join(D, fn), 'w'), separators=(',', ':'))
print('OK buildings', len(blds), 'roads', len(out['roads']), 'land', len(out['land']), 'water', len(out['water']), 'spawn', spawn,
      'size', os.path.getsize(os.path.join(D, fn)), 'pois', len(pois))
