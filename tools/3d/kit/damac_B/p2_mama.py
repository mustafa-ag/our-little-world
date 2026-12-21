# Damac B, part 2: Mama's townhouse and garden, house-local coords (front +z), LOD0 (mama) and LOD1 (mama_1). Collection dm_mama.
# Locks: solid +-5.6 x +-6.1; garden walls z 10.35-10.85 (|x| 1.25-5.7), x +-5.5+-.2; nothing tall for |x| < 3.4 in the garden.
import os
L = {}; exec(open(os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/damac_B/lib.py')).read(), L); globals().update({k: v for k, v in L.items() if not k.startswith('__')})
P, H_ = 'dmB_paint', 'dmB_plaster'
X, Z = 5.4, 5.8; ZB = 5.9; Y1 = 6.75
R4 = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
CORN = [(0, 0), (.10, .04), (.10, .16), (.16, .20), (.26, .30), (.26, .44)]
BAND = [(0, 0), (.10, .03), (.10, .19), (0, .25)]


def text(b, s_, F, u, v, h, d, col):
    """Flat lettering from Blender's built-in font, as a mesh in the frame."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s_; cu.size = 1; cu.align_x = 'CENTER'; cu.resolution_u = 2; ob = bpy.data.objects.new('t', cu); scene().collection.objects.link(ob); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); y = [q.co.y for q in me.vertices]; k = h / (max(y) - min(y))
    b.add(P, [F(u + q.co.x * k, v + (q.co.y - min(y)) * k, d) for q in me.vertices], [list(f.vertices) for f in me.polygons], col); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)


def house(lod):
    b = B(lod, 21); F = front(Z); L0 = lod == 0
    # door: honey oak, six panels, a fanlight, cream architrave (as inside)
    w, h, ry = 1.7, 2.35, .62; a, c = -w / 2, w / 2
    arc = [(math.cos(k / 12 * math.pi) * w / 2, h + math.sin(k / 12 * math.pi) * ry) for k in range(1, 12)]; hole = [(a, 0), (c, 0), (c, h), *arc, (a, h)]; d = -.24 if L0 else .012
    b.add('dmB_oak', [F(a, 0, d), F(c, 0, d), F(c, h, d), F(a, h, d)], [[0, 1, 2, 3]]); b.add('dmB_pane', [F(*p, d) for p in [(c, h), *arc, (a, h)]], [list(range(13))], uv=[[(.27 + .2 * (p[0] / w + .5), .04 + .3 * (p[1] - h)) for p in [(c, h), *arc, (a, h)]]])
    if L0:
        for y0, y1 in ((.16, .72), (.84, 1.50), (1.62, 2.22)):
            for u0, u1 in ((-.72, -.09), (.09, .72)): b.cb('dmB_oak', F, u0, y0, d, u1, y1, d + .045, .035)
        b.cb('dmB_oak', F, -.04, .1, d, .04, 2.28, d + .03, .01); b.cb(P, F, a, h - .05, d, c, h + .07, d + .09, .02, 'trim')
        for k in (1, 2, 3): an = k * math.pi / 4; q = Vector((math.cos(an) * w / 2, math.sin(an) * ry)); s_ = Vector((-q.y, q.x)).normalized() * .022; b.add(P, [F(-s_.x, h - s_.y, d + .03), F(s_.x, h + s_.y, d + .03), F(q.x + s_.x, h + q.y + s_.y, d + .03), F(q.x - s_.x, h + q.y - s_.y, d + .03)], [[0, 3, 2, 1]], 'trim')
        b.lathe(P, [(.05, 0), (.05, .02)], F(.62, 1.05, d + .02), 8, 'brass'); b.tube(P, [F(.62, .95, d + .02), F(.62, .95, d + .10), F(.62, 1.22, d + .10), F(.62, 1.22, d + .02)], .018, 6, 'brass')
        ring = [F(math.cos(k / 14 * 6.2832) * .15, 1.66 + math.sin(k / 14 * 6.2832) * .15, d + .07) for k in range(15)]; b.tube(P, ring, .035, 6, 'leafl')     # a little wreath
        for k in range(5): b.blossom(Vector(F(math.cos(k * 1.257 + .3) * .15, 1.66 + math.sin(k * 1.257 + .3) * .15, d + .10)), Vector((0, 0, 1)), .05, 'pink')
    for s_ in (-1, 1):
        u0, u1 = (c, c + .26) if s_ > 0 else (a - .26, a); b.cb(P, F, u0, .22, 0, u1, h - .02, .12, .03, 'trim'); b.cb(P, F, u0 - .04, 0, 0, u1 + .04, .24, .17, .03, 'trim', bottom=False); b.cb(P, F, u0 - .05, h - .04, 0, u1 + .05, h + .12, .18, .035, 'trim')
    b.arch(F, 0, h + .02, w / 2, ry, .28, .12, 'trim', n=11)
    if L0: b.cb('dmB_stone', F, -.16, h + ry - .04, .02, .16, h + ry + .40, .20, .035)
    hs = [hole, b.window(F, -3.2, 1.05, 1.6, 1.65, 'teal', box='pink', cell=0), b.window(F, 3.2, 1.05, 1.6, 1.65, 'teal', box='pink', cell=4),
          b.window(F, -3.2, 4.25, 1.35, 1.6, 'teal', cell=3), b.window(F, 3.2, 4.25, 1.35, 1.6, 'teal', cell=1), b.window(F, 0, 3.62, 1.5, 2.1, 'teal', sill=False, head='arch', cell=5)]
    b.wall(H_, F, R4(-X, 0, X, Y1), hs, .18); b.balcony(F, -1.75, 1.75, 3.62, .95, 1.0)
    for i, S_ in enumerate((right(X), left(X))):
        sg = -1 if i == 0 else 1                                                           # front is at u = -z (right), +z (left)
        h2 = [b.window(S_, sg * 2.9, 1.05, 2.4, 1.75, 'teal' if False else None, cell=(3, 0)[i]), b.window(S_, sg * -2.2, 1.05, 1.3, 1.6, 'teal'), b.window(S_, sg * 2.9, 4.25, 1.3, 1.55, 'teal'), b.window(S_, sg * -2.2, 4.25, 1.3, 1.55, 'teal')]
        b.wall(H_, S_, [(-Z if i == 0 else -ZB, 0), (ZB if i == 0 else Z, 0), (ZB if i == 0 else Z, Y1), (-Z if i == 0 else -ZB, Y1)], h2, .16)
    K = back(-ZB); b.wall(H_, K, R4(-X, 0, X, Y1), [b.window(K, u, 4.25, 1.3, 1.5, 'teal', fine=False) for u in (-3.2, 0, 3.2)] + [b.window(K, -3.2, 1.05, 1.8, 1.6, fine=False), b.door(K, 1.2, 1.1, 2.2, 'teal', arch=False, surround=.16)], .16)
    # stone plinth, teal dado with a cream cap (the inside's wainscot carried round the outside)
    for (F_, u0, u1) in ((F, -X - .1, -1.17), (F, 1.17, X + .1), (right(X), -Z - .1, ZB + .1), (left(X), -ZB - .1, Z + .1), (K, -X - .1, .4), (K, 2.0, X + .1)):
        b.cb('dmB_stone', F_, u0, 0, -.05, u1, .46, .10, .035, bottom=False); b.cb(P, F_, u0 + .05, .46, -.05, u1 - .05, .80, .05, .015, 'teal', bottom=False); b.cb(P, F_, u0 + .02, .80, -.05, u1 - .02, .87, .08, .02, 'trim')
    b.cornice(-X, -ZB, X, Z, 3.30, BAND); b.cornice(-X, -ZB, X, Z, Y1 - .40, CORN)
    if L0:
        for x in (-X, X):                                                                  # quoins on the front corners
            for k in range(14):
                q = .52 if k % 2 == 0 else .34; y = .90 + k * .43
                if 3.2 < y + .2 < 3.7 or y > 6.0: continue
                u0, u1 = (x - .05, x + q) if x < 0 else (x - q, x + .05); b.cb('dmB_stone', F, u0, y, -.05, u1, y + .40, .055, .03)
        for i in range(17): u = -5.2 + i * .65; b.cb(P, front(Z + .0), u - .06, Y1 - .16, .24, u + .06, Y1 - .02, .52, .02, 'wood')                        # rafter ends
    b.hip(-X, -ZB, X, Z, Y1 + .12, 2.5, .6)
    # tower room, chimney
    tx0, tz0, tx1, tz1, ty = 1.5, -4.6, 4.9, -1.2, 10.0
    for F_, u0, u1 in ((front(tz1), tx0, tx1), (right(tx1), -tz1, -tz0), (back(tz0), -tx1, -tx0), (left(tx0), tz0, tz1)):
        m = (u0 + u1) / 2; b.wall(H_, F_, R4(u0, 7.0, u1, ty), [b.window(F_, m + e, 8.85, .62, .62, head='arch', cell=5 + 0) for e in (-.55, .55)], .14)
    b.cornice(tx0, tz0, tx1, tz1, ty - .28, [(0, 0), (.1, .04), (.1, .14), (.18, .28)]); b.hip(tx0, tz0, tx1, tz1, ty + .1, 1.15, .4)
    if L0: b.lathe(P, [(.10, 0), (.16, .10), (.07, .22), (.12, .36), (.0, .60)], ((tx0 + tx1) / 2, ty + 1.22, (tz0 + tz1) / 2), 8, 'terra', top=False)
    b.box(H_, -3.6, 7.2, -2.6, -2.8, 9.7, -1.8, .04); b.box(P, -3.72, 9.7, -2.72, -2.68, 9.86, -1.68, .04, 'trim', bottom=True)
    for s_ in ((-1, 1) if L0 else ()): b.lathe(P, [(.13, 0), (.10, .30), (.15, .34), (.15, .40)], (-3.2 + s_ * .18, 9.86, -2.2), 8, 'terra')
    # lanterns and the name tile
    for s_ in (-1, 1): b.lantern(F, s_ * 1.42, 2.12)
    if L0:
        g_ = front(10.85); b.cb(P, g_, 1.27, .80, .0, 1.71, 1.18, .045, .02, 'teal'); b.cb(P, g_, 1.30, .83, .04, 1.68, 1.15, .06, .01, 'white'); text(b, 'Mama', g_, 1.49, .93, .115, .065, (.03, .12, .45))
    b.climber(F, [(-4.98, .75, .42), (-5.05, 1.6, .48), (-4.95, 2.5, .50), (-5.02, 3.4, .50), (-4.90, 4.3, .48), (-4.98, 5.2, .45), (-4.8, 5.95, .40), (-4.1, 6.12, .34)], dens=1.1)
    b.climber(F, [(5.02, .75, .40), (4.98, 1.55, .46), (5.05, 2.4, .48), (4.95, 3.2, .42), (4.5, 3.5, .36), (3.8, 3.52, .32)], dens=1.1)
    return b


def garden(b):
    L0 = b.lod == 0
    for s_ in (-1, 1):                                                                     # walls: plaster on a stone foot, rounded cream cap, pillars with lamps
        f = front(10.76); a, c = (1.70, 5.70) if s_ > 0 else (-5.70, -1.70); b.cb('dmB_stone', f, a, 0, -.36, c, .30, .06, .03, bottom=False); b.cb('dmB_stone', back(10.44), -c, 0, -.05, -a, .30, .06, .03, bottom=False)
        b.box(H_, a, .28, 10.44, c, 1.14, 10.76, .015); b.box(P, a, 1.14, 10.36, c + (0 if s_ > 0 else 0), 1.28, 10.84, .05, 'trim', bottom=True)
        x0, x1 = (5.34, 5.66) if s_ > 0 else (-5.66, -5.34); b.box('dmB_stone', x0 - .05, 0, 6.0, x1 + .05, .30, 10.5, .03); b.box(H_, x0, .28, 6.0, x1, 1.14, 10.5, .015); b.box(P, x0 - .08, 1.14, 6.0, x1 + .08, 1.28, 10.40, .05, 'trim', bottom=True)
        for px, ph, r in ((s_ * 1.49, 1.55, .25), (s_ * 5.50, 1.42, .24)):
            b.box('dmB_stone', px - r - .04, 0, 10.6 - r - .04, px + r + .04, .34, 10.6 + r + .04, .035); b.box(H_, px - r, .32, 10.6 - r, px + r, ph, 10.6 + r, .035); b.box(P, px - r - .07, ph, 10.6 - r - .07, px + r + .07, ph + .13, 10.6 + r + .07, .045, 'trim', bottom=True)
        x = s_ * 1.49; b.lathe(P, [(.11, 0), (.05, .06), (.05, .14), (.13, .18)], (x, 1.68, 10.6), 8, 'iron'); b.lathe('dmB_glow', [(.10, 0), (.15, .30)], (x, 1.86, 10.6), 6); b.lathe(P, [(.20, 0), (.12, .10), (.03, .17), (.03, .24)], (x, 2.16, 10.6), 6, 'iron')
        b.lathe(P, [(.10, 0), (.16, .12), (.16, .20), (.07, .32), (.0, .36)], (s_ * 5.5, 1.55, 10.6), 10 if L0 else 5, 'terra', top=False)
        for k in range(7 if L0 else 4): b.tuft((s_ * (2.2 + k * (.52 if L0 else .95)), 1.20, 10.66 + .08 * (k % 2)), .34 if L0 else .5, .34, 'pink')                              # bougainvillea over the wall
        # beds: stone edging, soil, flowers in drifts
        beds = [(1.9 if s_ > 0 else -5.3, 9.72, 5.3 if s_ > 0 else -1.9, 10.36), (4.66 if s_ > 0 else -5.3, 6.9, 5.3 if s_ > 0 else -4.66, 9.6)]
        for bx0, bz0, bx1, bz1 in beds:
            b.box('dmB_stone', bx0, 0, bz0, bx1, .16, bz1, .03); b.quad(P, flat(.162), bx0 + .09, -bz1 + .09, bx1 - .09, -bz0 - .09, 0, 'soil'); lx, lz = bx1 - bx0, bz1 - bz0; n = int(max(lx, lz) / (.42 if L0 else 1.1))
            for k in range(n):
                t = (k + .5) / n; p = (bx0 + lx * t, .15, (bz0 + bz1) / 2 + .06 * (-1) ** k) if lx > lz else ((bx0 + bx1) / 2 + .06 * (-1) ** k, .15, bz0 + lz * t); b.tuft(p, .24 if L0 else .4, .30 + .10 * b.r.random(), ('red', 'cream', 'pink', 'lemon')[(k // 2 + (s_ > 0) * 2) % 4], leaves=15)
    b.box('dmB_stone', -1.55, 0, 5.98, 1.55, .035, 7.5, .015); b.quad('dmB_cement', flat(.037), -1.45, -7.40, 1.45, -5.62)                                                   # porch
    for k in range(6): z0 = 7.62 + k * .78; b.box('dmB_stone', -.78 + .05 * (-1) ** k, 0, z0, .78 + .05 * (-1) ** k, .032, z0 + .68, .02)
    for s_ in (-1, 1): b.pot(s_ * 1.32, .03, 6.30, 1.25, col='pink' if s_ > 0 else 'red')
    if L0:                                                                                 # iron arch over the gate, flowers at its feet only
        for z in (10.48, 10.72): b.tube(P, [(math.cos(k / 14 * math.pi) * 1.49, 2.36 + math.sin(k / 14 * math.pi) * 1.05, z) for k in range(15)], .022, 5, 'iron')
        for k in range(1, 14): q = (math.cos(k / 14 * math.pi) * 1.49, 2.36 + math.sin(k / 14 * math.pi) * 1.05); b.tube(P, [(*q, 10.48), (*q, 10.72)], .012, 4, 'iron')
    for k, (an, r) in enumerate(((.10, .30), (.32, .30), (.55, .24), (2.62, .24), (2.84, .30), (3.04, .32))): b.tuft((math.cos(an) * 1.52, 2.24 + math.sin(an) * 1.05, 10.6), r, r * 1.1, 'pink')
    # lemon tree in the left corner, a bench under the left window, big pots
    b.tube(P, [(-4.35, 0, 9.05), (-4.30, .6, 9.05), (-4.38, 1.2, 9.0), (-4.32, 1.75, 9.05)], .10, 7, 'wood', .06)
    for x, y, z, r in ((-4.35, 1.75, 9.05, .62), (-4.85, 1.62, 9.0, .48), (-3.95, 1.68, 9.2, .48), (-4.3, 1.6, 8.6, .48), (-4.35, 2.25, 9.05, .46)): b.tuft((x, y, z), r, r * 1.0, None, leaves=34)
    for k in range(9 if L0 else 3): an = k * 2.4; b.lathe(P, [(.0, 0), (.055, .05), (.06, .09), (.0, .17)], (-4.35 + math.cos(an) * (.62 + .2 * (k % 2)), 1.72 + .13 * (k % 5), 9.05 + math.sin(an) * .66), 6, 'lemon', top=False)
    bx, bz = -3.2, 6.42
    for x in (-.70, .70):
        b.box(P, bx + x - .04, 0, bz - .20, bx + x + .04, .44, bz + .24, .02, 'iron'); b.box(P, bx + x - .04, .44, bz - .22, bx + x + .04, .92, bz - .15, .02, 'iron')
    for k in range(4): b.box(P, bx - .85, .44, bz - .16 + k * .105, bx + .85, .49, bz - .07 + k * .105, .012, 'woodl', bottom=True)
    for k in range(3): b.box(P, bx - .85, .56 + k * .125, bz - .15, bx + .85, .66 + k * .125, bz - .11, .012, 'woodl', bottom=True)
    if L0:
        for x, c_ in ((-.45, 'teal'), (.42, 'cream')): b.box(P, bx + x - .19, .49, bz - .10, bx + x + .19, .84, bz + .03, .06, c_, bottom=True)                       # cushions
    b.pot(3.2, 0, 6.55, 1.5); b.pot(4.2, 0, 6.5, 1.1, col='cream'); b.pot(2.3, 0, 6.45, .95, col='lemon')
    return b


if __name__ == '__main__':
    c = coll('dm_mama')
    for lod in (0, 1): o = garden(house(lod)).obj('mama%s' % ('_1' if lod else ''), c); print('MAMA', o.name, tris(o), bbox(o), [m.name for m in o.data.materials])
